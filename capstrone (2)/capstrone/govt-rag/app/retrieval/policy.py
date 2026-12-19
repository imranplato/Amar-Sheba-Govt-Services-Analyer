# -*- coding: utf-8 -*-
"""Authority + freshness policy. Given retrieved chunks, this module
decides which are USABLE at all (filter) and annotates the rest with
trust-relevant flags -- it does NOT decide final ranking.

v2 fix (from the technical audit): the original version was *also*
used to re-sort retrieved chunks by trust_score in app/api/main.py and
scripts/demo_offline.py. That inverted the intended safety property:
in the real demo run, the stale, superseded 2010 MRP passport gazette
(authority 1) scored trust_score=79 and ranked #1 for "current
e-Passport fee" queries, ABOVE the actually-current fee page
(trust_score=20). A named regression test (`test_policy.py::
test_stale_high_authority_gets_penalized_vs_fresh_lower_authority`)
only checked that the reason string mentioned staleness, not that the
gazette was excluded or ranked below the current page -- so this
shipped despite having a test with the right name.

Fixed here two ways:
 1. A chunk with `superseded_by` set is now `usable=False` outright --
    it should never ground an answer to "what is the current X",
    though it can still be surfaced separately as history if a caller
    wants that (not done by any current caller).
 2. Callers (see app/pipeline.py) no longer re-sort retrieved chunks
    by trust_score. Retrieval/rerank relevance decides ORDER; this
    module only decides usable/not-usable and attaches flags the
    prompt and UI use to annotate the chunks actually ranked well by
    relevance.
"""
from dataclasses import dataclass, field
from datetime import date, datetime

VERIFICATION_TRUST = {"verified": 3, "needs_review": 2, "provider_asserted": 1, "unverified": 0, "conflicting": -1}


@dataclass
class PolicyDecision:
    chunk_id: str
    usable: bool
    trust_score: float
    reasons: list[str] = field(default_factory=list)
    conflict_group: str | None = None


def _days_old(iso_date) -> int | None:
    if not iso_date:
        return None
    try:
        d = datetime.fromisoformat(iso_date).date() if isinstance(iso_date, str) else iso_date
        return (date.today() - d).days
    except Exception:
        return None


def score_chunk(chunk: dict, service_filter=None) -> PolicyDecision:
    reasons = []
    usable = True
    authority_level = chunk.get("authority_level", 8)
    verification = chunk.get("verification_status", "unverified")

    if verification == "unverified":
        reasons.append("unverified source -- deprioritized, not excluded")
    if verification == "conflicting":
        usable = False
        reasons.append("marked conflicting -- excluded until resolved")

    if chunk.get("superseded_by"):
        usable = False
        reasons.append(f"superseded by {chunk.get('superseded_by')} -- excluded from current answers")
    elif chunk.get("is_stale"):
        reasons.append("flagged stale with no known replacement on file")
        if chunk.get("topic") == "fees":
            reasons.append("stale AND fee-topic with no known replacement -- requires hedged answer")

    is_fee_or_deadline = chunk.get("topic") in ("fees", "eligibility") or chunk.get("fees")
    if is_fee_or_deadline and verification == "provider_asserted":
        reasons.append("volatile fact (fee/eligibility) with provider_asserted-only provenance -- answer must hedge and invite verification")

    # A chunk with no last_verified date at all is not "fresh by default" --
    # it has simply never been checked. The old version only penalized
    # chunks that HAD a last_verified date older than 180 days, so a
    # never-verified chunk (freshness_penalty=0) scored higher than one
    # verified 700 days ago (freshness_penalty>0). Treat "never verified"
    # as maximally stale for this penalty, not as neutral.
    age_days = _days_old(chunk.get("last_verified"))
    if age_days is None:
        freshness_penalty = 2.0
        reasons.append("never independently verified (no last_verified date)")
    elif age_days > 180:
        freshness_penalty = min(2.0, age_days / 365.0)
        reasons.append(f"last_verified {age_days} days ago")
    else:
        freshness_penalty = 0.0

    trust_score = ((9 - authority_level) * 10 + VERIFICATION_TRUST.get(verification, 0) * 3
                   - freshness_penalty * 5 - (10 if chunk.get("is_stale") else 0))

    return PolicyDecision(chunk_id=chunk["chunk_id"], usable=usable, trust_score=trust_score, reasons=reasons)


def apply_policy(chunks: list[dict]) -> list[PolicyDecision]:
    decisions = [score_chunk(c) for c in chunks]

    by_key: dict[tuple, list[dict]] = {}
    for c in chunks:
        key = (c.get("service_id"), c.get("subtopic"))
        by_key.setdefault(key, []).append(c)

    conflict_ids = set()
    for key, group in by_key.items():
        if len(group) < 2:
            continue
        items_seen = {}
        for c in group:
            for fee in c.get("fees", []):
                item = fee.get("item")
                amt = fee.get("amount")
                if item in items_seen and items_seen[item] != amt:
                    conflict_ids.update(x["chunk_id"] for x in group)
                items_seen[item] = amt

    decision_by_id = {d.chunk_id: d for d in decisions}
    for cid in conflict_ids:
        if cid in decision_by_id:
            decision_by_id[cid].conflict_group = "amount_mismatch_same_subtopic"
            decision_by_id[cid].reasons.append("CONFLICT: another retrieved chunk states a different amount for the same fee item")

    return sorted(decisions, key=lambda d: -d.trust_score)
