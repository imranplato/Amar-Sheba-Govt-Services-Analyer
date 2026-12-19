# -*- coding: utf-8 -*-
"""Confidence / abstention logic. Deterministic and auditable -- not
the LLM's self-reported confidence, which isn't reliable. Abstention
is decided BEFORE generation is attempted when evidence is too weak.

v2 fix (from the technical audit): the original gate refused unless
the best BM25 RAW score cleared a threshold. Since BM25 is purely
lexical, this made the gate structurally incapable of ever passing a
Banglish query or a heavy paraphrase, REGARDLESS of which embedding
model is configured -- a real bge-m3 embedder could find the right
chunk by meaning, and the gate would still refuse it because BM25
found no shared vocabulary. The gate now also accepts a strong FUSED
(RRF) score as an alternative path to passing, since the fused score
incorporates the vector list too. This still needs recalibration once
a real (non-mock) embedder is wired in -- see
scripts/audit/exp_banglish.py for the current sandbox numbers this was
tuned against."""
from dataclasses import dataclass
import re as _re

MIN_EVIDENCE_CHUNKS = 1
MIN_BM25_RAW_SCORE = 7.5   # unchanged: still catches clear lexical matches cheaply
MIN_FUSED_SCORE = 0.020    # calibrated against scripts/audit/exp_banglish.py in this
                            # sandbox (mock embedder) -- RECALIBRATE against a real
                            # embedder + a real labeled in/out-of-scope query set
                            # before production use; this is a starting point, not
                            # a validated production threshold.


@dataclass
class ConfidenceAssessment:
    confidence: float
    grounded: bool
    should_abstain: bool
    abstain_reason: str | None = None


def assess(evidence_chunks, query_analysis, retrieval_scores: dict | None = None,
           fused_scores: dict | None = None) -> ConfidenceAssessment:
    if len(evidence_chunks) < MIN_EVIDENCE_CHUNKS:
        return ConfidenceAssessment(confidence=0.0, grounded=False, should_abstain=True,
                                     abstain_reason="No relevant evidence retrieved for this query.")

    if retrieval_scores is not None or fused_scores is not None:
        best_raw = max((retrieval_scores or {}).get(c["chunk_id"], 0.0) for c, _ in evidence_chunks)
        best_fused = max((fused_scores or {}).get(c["chunk_id"], 0.0) for c, _ in evidence_chunks)
        # Pass if EITHER signal indicates real relevance -- a lexical hit
        # (BM25) or a strong fused rank (which reflects the vector list
        # too). Only refuse when BOTH signals are weak.
        if best_raw < MIN_BM25_RAW_SCORE and best_fused < MIN_FUSED_SCORE:
            return ConfidenceAssessment(
                confidence=0.05, grounded=False, should_abstain=True,
                abstain_reason=("Retrieved chunks have near-zero keyword/semantic overlap with the "
                                 "query -- this looks like an out-of-scope question, not a real match."),
            )

    # v2 fix (found via the held-out eval, not caught by the existing
    # tests, which only ever used a high trust_score=79 fixture): with
    # service_penalty=0.15, a typical PROVIDER_ASSERTED chunk
    # (trust_score~23, i.e. nearly this entire corpus per the dataset
    # audit -- 0/338 records are "verified") produces confidence =
    # 23/80 - 0.15 = 0.1375, just under the 0.15 abstain line, for ANY
    # query where service detection is ambiguous. That silently
    # refused well-retrieved, on-topic Bangla queries in the held-out
    # eval (e.g. education-certificate and land-complaint questions)
    # for no reason related to evidence quality. Service ambiguity is
    # already handled at retrieval time (broader candidate pool when
    # no single service matches); it should nudge confidence down
    # slightly, not erase most of the corpus's achievable confidence.
    service_penalty = 0.05 if (query_analysis.is_ambiguous and not query_analysis.likely_services) else 0.0

    trust_scores = [d.trust_score for _, d in evidence_chunks]
    best_trust = max(trust_scores)
    any_conflict = any(getattr(d, "conflict_group", None) for _, d in evidence_chunks)
    any_unusable = all(not d.usable for _, d in evidence_chunks)

    if any_unusable:
        return ConfidenceAssessment(confidence=0.0, grounded=False, should_abstain=True,
                                     abstain_reason="All retrieved evidence is marked unusable.")

    if any_conflict:
        return ConfidenceAssessment(confidence=0.35, grounded=True, should_abstain=False, abstain_reason=None)

    confidence = min(1.0, max(0.0, (best_trust / 80.0) - service_penalty))
    should_abstain = confidence < 0.15

    return ConfidenceAssessment(
        confidence=round(confidence, 2), grounded=True, should_abstain=should_abstain,
        abstain_reason="Best available evidence has very low trust score." if should_abstain else None,
    )


ABSTENTION_MESSAGE_TEMPLATES = {
    "bn": "দুঃখিত, আপনার প্রশ্নের নির্ভরযোগ্য উত্তর দেওয়ার মতো পর্যাপ্ত তথ্য আমাদের কাছে নেই। {reason} সরাসরি সংশ্লিষ্ট অফিসের সাথে যোগাযোগ করার পরামর্শ দেওয়া হচ্ছে।",
    "en": "I don't have reliable enough information to answer that confidently. {reason} I'd recommend checking directly with the relevant office.",
}


# Hybrid FAQ -> knowledge-base fallback: shown when no FAQ matched AND no knowledge-base
# record is relevant enough to show (app/pipeline.py run()). Fixed text, no sources.
KB_FALLBACK_MESSAGES = {
    "en": "Sorry, this information is not available in my current knowledge base. "
          "Please try asking another question.",
    "bn": "দুঃখিত, এই তথ্যটি আমার বর্তমান নলেজ বেসে নেই। অনুগ্রহ করে অন্য একটি প্রশ্ন করুন।",
}


def build_abstention_message(assessment: ConfidenceAssessment, language: str = "en") -> str:
    template = ABSTENTION_MESSAGE_TEMPLATES.get(language, ABSTENTION_MESSAGE_TEMPLATES["en"])
    return template.format(reason=assessment.abstain_reason or "")


# ---------------------------------------------------------------------------
# Deterministic verification caveat.
#
# Per explicit product decision: for any chunk without a real,
# independently-verifiable source, the ANSWER ITSELF must tell the user
# the figure/date/rule may have changed and should be looked up against
# the current official source -- not just noted internally in
# confidence_notes, and not left to the LLM's discretion via the system
# prompt (rule 9 there is a second layer, not the only layer). This
# function is called unconditionally by app/generation/generator.py
# after generation, so it applies even if the LLM ignores the prompt.
# ---------------------------------------------------------------------------

VERIFICATION_CAVEAT_TEMPLATES = {
    "bn": (
        "\n\n⚠️ উল্লেখ্য: এই তথ্যের সঠিকতা কোনো সরকারি অফিসিয়াল সূত্র (ওয়েবসাইট/গেজেট/সার্কুলার) থেকে "
        "স্বাধীনভাবে যাচাই করা যায়নি। ফি, তারিখ বা নিয়ম পরিবর্তিত হয়ে থাকতে পারে -- সিদ্ধান্ত নেওয়ার আগে "
        "সংশ্লিষ্ট অফিসিয়াল ওয়েবসাইট বা অফিসে সরাসরি যাচাই করে নিন।"
    ),
    "en": (
        "\n\n⚠️ Note: this information could not be independently verified against an official government "
        "source (website/gazette/circular). Fees, dates, or rules may have changed since -- please confirm "
        "with the official website or office directly before relying on this."
    ),
}


#: Topics where an unverified figure can cause real harm if it's wrong
#: (wrong fee -> rejected payment; wrong deadline -> missed filing).
#: The caveat is reserved for these so it doesn't fire on ~98% of
#: answers and get tuned out by users -- see the technical audit,
#: Section 9 ("Replace the blanket warning with a per-source badge").
#: Non-volatile topics (how a screen looks, which button to click)
#: still show a lighter per-source "team-compiled" badge in the API
#: response citations, just not this inline warning text.
HIGH_VOLATILITY_TOPICS = {"fees", "eligibility", "documents", "processing_time"}


def needs_verification_caveat(evidence_chunks) -> bool:
    """True if a HIGH-VOLATILITY fact (fee, deadline, document
    requirement, eligibility rule) used to ground this answer comes
    from a chunk that is not genuinely verified, sourced and dated."""
    for chunk, _decision in evidence_chunks:
        if chunk.get("topic") not in HIGH_VOLATILITY_TOPICS and not chunk.get("fees"):
            continue
        if chunk.get("verification_status") != "verified":
            return True
        if not chunk.get("source_url"):
            return True
    return False


# v3: the topic-based check above misses a fee that lives in a record tagged
# overview/procedure/faq (found in real testing: "BDT 518" was shown with no
# warning). These helpers look at what the ANSWER actually says.
_MONEY = _re.compile(
    r"(?:BDT|Tk\.?|taka|টাকা|৳)\s*[0-9০-৯]|[0-9০-৯][0-9০-৯,.]*\s*(?:BDT|Tk\b|taka|টাকা|৳)",
    _re.IGNORECASE,
)
_CITED = _re.compile(r"\[E(\d+)\]")


def _is_unverified(chunk) -> bool:
    return chunk.get("verification_status") != "verified" or not chunk.get("source_url")


def states_unverified_amount(answer_text: str, evidence_chunks) -> bool:
    """True if the answer states a money amount and any record it cites is not
    verified. If the answer cites nothing, every retrieved record is checked."""
    if not _MONEY.search(answer_text):
        return False
    idx = {int(n) for n in _CITED.findall(answer_text)}
    cited = [evidence_chunks[i - 1][0] for i in sorted(idx) if 1 <= i <= len(evidence_chunks)]
    pool = cited or [c for c, _ in evidence_chunks]
    return any(_is_unverified(c) for c in pool)


def apply_verification_caveat(answer_text: str, evidence_chunks, language: str = "en") -> str:
    if not answer_text:
        return answer_text
    if not (needs_verification_caveat(evidence_chunks) or states_unverified_amount(answer_text, evidence_chunks)):
        return answer_text
    template = VERIFICATION_CAVEAT_TEMPLATES.get(language, VERIFICATION_CAVEAT_TEMPLATES["en"])
    return answer_text + template