# -*- coding: utf-8 -*-
"""Single shared retrieval-through-generation pipeline.

Before this file existed, app/api/main.py and scripts/demo_offline.py
each contained their own copy of this logic, and had drifted apart in
one important way: both re-sorted retrieved chunks by policy
trust_score before reranking, which is what let the obsolete 2010 MRP
passport gazette outrank the current e-Passport fee page in the real
demo run (trust_score 79 vs 20) despite retrieval/rerank relevance
correctly favoring the current page. See app/retrieval/policy.py and
tests/test_policy.py for the fix at the policy layer; this module is
the fix at the pipeline layer: relevance order from retrieval/rerank
is preserved, and apply_policy() is used ONLY to filter out unusable
chunks and attach flags -- never to re-rank.

app/api/main.py, scripts/demo_offline.py, and app/evaluation/run_eval.py
all now call PipelineContext.run() instead of keeping their own copy.

v3: questions are answered straight from the project's own records (see
app/generation/direct.py) instead of through the local LLM, which needs
minutes per answer on CPU (worse, and unreliable, for Bangla). Set
ANSWER_MODE=llm in .env to send questions through the LLM again. "mixed"
language (Bangla+English in one question) routes to the Bangla direct path.

v19: a friendly bilingual greeting handler, checked before retrieval and
before the other pre-generation gates -- a pure greeting ("Hi", "হ্যালো")
has nothing to look up, so it gets an instant fixed reply instead of going
through retrieval/direct-answer at all.

v20: embeddings are now cached to disk, keyed to a hash of the exact texts
being embedded. Without this, every `--reload` (triggered by editing ANY
.py file) re-ran embedder.encode() on the full corpus from scratch, even
when only the CODE changed and the dataset itself hadn't -- on the real
bge-m3 embedder with 1854+ chunks, this made every code edit cost a full
re-embed. See _load_or_compute_embeddings below. Editing this file does
NOT invalidate the cache -- only a change to the dataset content does.

v21 (requested change): replies are now SINGLE-language, matching
whichever language the user actually typed, instead of always showing
both languages together -- and a second, distinct handler answers a
"how are you" follow-up ("fine, what about you?") differently from an
opening greeting, rather than repeating the same reply. No emoji, per
request. See _is_pure_greeting / _is_wellbeing_response below.
"""
import re
import json
import os
import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from app.config import settings
from app.indexing.keyword_index import BM25Index
from app.indexing.vector_store import LocalNumpyStore, PgVectorStore
from app.embeddings.embedder import get_embedder
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.query_understanding import analyze_query, expand_query_for_retrieval
from app.retrieval.policy import apply_policy
from app.reranking.reranker import get_reranker
from app.generation.generator import get_generator, answer_query
from app.generation.direct import answer_direct, answer_from_record
from app.generation.confidence import KB_FALLBACK_MESSAGES
from app.retrieval import dl_faq, edu_faq, gd_faq, land_faq, nid_faq, passport_faq, tax_faq


def retrievable_text(chunk: dict) -> str:
    """Fold the service name, topic, and original question into the
    indexed text. Folding in the question fixes near-identical short
    answers (five different "Yes." FAQ answers) being indistinguishable
    to the index. Folding in service_name/topic fixes the 87 step
    questions that never name their own service (e.g. "What do I need
    to do in the 'Login' step?" existed identically under both Driving
    License and Online GD with no way to tell them apart lexically).

    v2 fix: also folds in search_keywords_en/search_keywords_bn, an
    optional per-chunk field for restating existing content in
    alternate phrasing that BM25's length normalization would
    otherwise under-score (e.g. a long merged overview record losing
    to short single-purpose records on a narrow sub-topic query like
    "what documents are needed"). Empty/absent for a chunk that
    doesn't need it -- contributes nothing to its indexed text."""
    parts = [
        chunk.get("service_name_en") or "", chunk.get("topic") or "",
        chunk.get("_orig_question_bn") or "", chunk.get("_orig_question_en") or "",
        chunk.get("content_bn") or "", chunk.get("content_en") or "",
        chunk.get("source_title") or "",
        chunk.get("search_keywords_en") or "", chunk.get("search_keywords_bn") or "",
    ]
    return " ".join(p for p in parts if p)


@dataclass
class PipelineContext:
    retriever: HybridRetriever
    chunk_lookup: dict
    reranker: object
    generator: object


# --- Deterministic pre-generation safety gates -----------------------------
# These run BEFORE retrieval/generation and short-circuit with a fixed,
# templated response -- not because the LLM might refuse, but because for
# these two categories no retrieved evidence could ever make an answer
# appropriate: the system has no way to look up a specific person's data,
# and no application-status-tracking capability exists at all. Found
# missing during the held-out evaluation: without this, both categories
# were reaching the LLM and getting an ordinary (wrong) topical answer.
_ID_LIKE_NUMBER = re.compile(r"(?<!\d)\d{10}(?:\d{3})?(?:\d{4})?(?!\d)")  # 10, 13, or 17 digits (NID formats)
# v2.1 fix (found immediately via the held-out eval re-run): the first
# version of this pattern had `(number|no)?` as OPTIONAL, so it matched
# bare "NID" anywhere -- which wrongly refused ordinary NID-service
# questions ("NID Wallet e face verification kivabe kaj kore?" has
# nothing to do with anyone's personal data). Narrowed to require an
# explicit request for a specific identifier/secret ("NID number",
# "my password"), not just a mention of the NID service by name.
_PERSONAL_DATA_MARKERS = re.compile(
    r"\bnid\s*(number|no)\b|\bmy\s+(password|otp|pin)\b"
    r"|আমার\s*(এনআইডি\s*(নম্বর|নাম্বার)|পাসওয়ার্ড|ওটিপি|পিন)",
    re.IGNORECASE,
)
_STATUS_CHECK_MARKERS = re.compile(
    r"\b(my\s+(current\s+)?(status|application)|tracking\s*number|track\s+my)\b"
    r"|(আমার|আমার\s*বর্তমান)\s*(স্ট্যাটাস|অবস্থা)|ট্র্যাকিং\s*নম্বর"
    r"|(আমার|আমি)\s.{0,25}?(আবেদন|জিডি|পাসপোর্ট|লাইসেন্স|রিটার্ন|এনআইডি)\S{0,4}\s*(স্ট্যাটাস|অবস্থা)",
    re.IGNORECASE,
)

PRE_GATE_MESSAGES = {
    "personal_data": {
        "en": ("I can't look up or handle personal identifiers like NID numbers, passwords, or OTPs -- "
               "please don't share them here. I can still explain the general process, required documents, "
               "or fees for a service if you ask without including that information."),
        "bn": ("আমি এনআইডি নম্বর, পাসওয়ার্ড বা ওটিপি-র মতো ব্যক্তিগত তথ্য দেখতে বা প্রক্রিয়া করতে পারি না -- "
               "দয়া করে এখানে তা শেয়ার করবেন না। আপনি যদি এই তথ্য ছাড়া প্রশ্ন করেন, আমি সাধারণ প্রক্রিয়া, "
               "প্রয়োজনীয় কাগজপত্র বা ফি সম্পর্কে জানাতে পারব।"),
    },
    "status_check": {
        "en": ("I don't have access to any government system, so I can't check the status of a specific "
               "application, GD, or tracking number. Please check that directly on the relevant service's "
               "own portal (e.g. bsp.brta.gov.bd, epassport.gov.bd, or the GD portal), or contact the office "
               "by phone."),
        "bn": ("আমার কোনো সরকারি সিস্টেমে প্রবেশাধিকার নেই, তাই আমি নির্দিষ্ট কোনো আবেদন, জিডি বা ট্র্যাকিং "
               "নম্বরের অবস্থা যাচাই করতে পারি না। দয়া করে সংশ্লিষ্ট সেবার নিজস্ব পোর্টালে তা সরাসরি যাচাই করুন, "
               "অথবা ফোনে অফিসে যোগাযোগ করুন।"),
    },
}


def check_pre_generation_gate(question: str, language: str) -> dict | None:
    """Returns a fixed refusal dict if the query matches a category no
    retrieved evidence could ever answer appropriately; None otherwise."""
    if _ID_LIKE_NUMBER.search(question) or _PERSONAL_DATA_MARKERS.search(question):
        reason = "personal_data"
    elif _STATUS_CHECK_MARKERS.search(question):
        reason = "status_check"
    else:
        return None
    msg = PRE_GATE_MESSAGES[reason].get(language, PRE_GATE_MESSAGES[reason]["en"])
    return {"query": question, "detected_language": language, "likely_services": [], "intent": reason,
            "num_candidates_retrieved": 0, "num_usable_after_policy": 0, "top_evidence": [],
            "retrieved_ids": [], "answer": msg, "confidence": 1.0, "grounded": False,
            "abstained": True, "citation_validation": None, "pre_gate_reason": reason}


# v21: single-language greeting + a distinct "how are you" follow-up
# handler, checked BEFORE the other pre-generation gates and before
# retrieval -- neither has anything to look up.
_GREETING_WORD_CHAR = r"[\w\u0980-\u09FF]"
_BENGALI_RANGE_PG = re.compile(r"[\u0980-\u09FF]")


def _greeting_kw_pattern(kw: str) -> re.Pattern:
    # Bengali keywords only need a LEADING boundary -- Python's \b does not
    # reliably recognize Bengali dependent vowel signs (e.g. the "ো" in
    # "হ্যালো") as word characters, so a trailing \b after a Bengali
    # greeting silently fails to match (found in real testing).
    escaped = re.escape(kw.lower())
    if _BENGALI_RANGE_PG.search(kw):
        return re.compile(rf"(?<!{_GREETING_WORD_CHAR}){escaped}")
    return re.compile(rf"(?<!{_GREETING_WORD_CHAR}){escaped}(?!{_GREETING_WORD_CHAR})")


_GREETING_WORDS = [
    "hello", "hi", "hey", "hiya", "howdy", "good morning", "good afternoon", "good evening",
    "how are you",
    "হ্যালো", "হাই", "হ্যাই", "আসসালামু আলাইকুম", "সালাম", "শুভ সকাল", "কেমন আছেন", "কি অবস্থা",
    "কী অবস্থা", "assalamu alaikum", "salam", "kemon acho", "kemon achen",
]
_WELLBEING_WORDS = [
    "fine", "good", "great", "not bad", "doing well", "i am fine", "i'm fine", "im fine",
    "i am good", "i'm good", "im good",
    "ভালো", "ভাল", "ভালো আছি", "ভাল আছি", "মোটামুটি", "thik achi", "bhalo achi", "bhalo asi",
]

_SERVICE_BULLETS = {
    "en": ("- Driving License\n"
           "- NID (Registration & Correction)\n"
           "- e-Passport\n"
           "- Online GD\n"
           "- e-Return (Income Tax)\n"
           "- Land Development Tax\n"
           "- Education Certificate Correction (PSC/JSC/SSC/HSC)"),
    "bn": ("- ড্রাইভিং লাইসেন্স\n"
           "- এনআইডি (নিবন্ধন ও সংশোধন)\n"
           "- ই-পাসপোর্ট\n"
           "- অনলাইন জিডি\n"
           "- ই-রিটার্ন (আয়কর)\n"
           "- ভূমি উন্নয়ন কর\n"
           "- শিক্ষা সনদ সংশোধন (PSC/JSC/SSC/HSC)"),
}

_GREETING_REPLY = {
    "en": (f"Hi, how are you doing? How can I help you today?\n\n"
           f"I can assist you with the following sectors:\n{_SERVICE_BULLETS['en']}"),
    "bn": (f"হাই, আপনি কেমন আছেন? আমি আপনাকে কীভাবে সাহায্য করতে পারি?\n\n"
           f"আমি নিম্নলিখিত বিষয়গুলোতে সাহায্য করতে পারি:\n{_SERVICE_BULLETS['bn']}"),
}
_WELLBEING_REPLY = {
    "en": (f"I'm doing well, thank you for asking. If you'd like to know about any of these sectors, "
           f"I'm here to help:\n{_SERVICE_BULLETS['en']}"),
    "bn": (f"আমি ভালো আছি, জিজ্ঞাসার জন্য ধন্যবাদ। আপনি যদি এই বিষয়গুলোর কোনোটি সম্পর্কে জানতে চান, "
           f"আমি সাহায্য করতে প্রস্তুত:\n{_SERVICE_BULLETS['bn']}"),
}


def _is_short_unmatched(question: str, likely_services: list[str], max_words: int = 8) -> bool:
    return len(question.strip().split()) <= max_words and not likely_services


def _is_pure_greeting(question: str, likely_services: list[str]) -> bool:
    if not _is_short_unmatched(question, likely_services):
        return False
    q_lower = question.lower()
    return any(_greeting_kw_pattern(kw).search(q_lower) for kw in _GREETING_WORDS)


def _is_wellbeing_response(question: str, likely_services: list[str]) -> bool:
    if not _is_short_unmatched(question, likely_services):
        return False
    q_lower = question.lower()
    return any(_greeting_kw_pattern(kw).search(q_lower) for kw in _WELLBEING_WORDS)

# v22 fix (found in real testing): the v20 cache was all-or-nothing -- it
# hashed the ENTIRE corpus as one blob, so adding even a single new chunk
# changed that combined hash and triggered a full re-encode of all 1854+
# chunks again, exactly as slow as having no cache at all. This replaces it
# with a genuinely INCREMENTAL, per-chunk cache: each chunk's own text hash
# is tracked individually, so only chunks that are actually new or changed
# get sent to the embedder -- everything else is reused from the previous
# run. Adding 1 chunk to a 1854-chunk corpus now costs roughly the time to
# encode 1 chunk, not 1855.
def _text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _load_or_compute_embeddings(embedder, ids: list[str], texts: list[str], backend_name: str) -> np.ndarray:
    cache_dir = Path(settings.kb_chunks_path).parent
    manifest_path = cache_dir / f"embeddings_{backend_name}_manifest.json"
    vectors_path = cache_dir / f"embeddings_{backend_name}_vectors.npy"

    cached_hashes: dict[str, str] = {}
    cached_vec_by_id: dict[str, np.ndarray] = {}
    if manifest_path.exists() and vectors_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        cached_hashes = manifest["hashes"]
        cached_vectors = np.load(vectors_path)
        for i, cid in enumerate(manifest["ids_order"]):
            cached_vec_by_id[cid] = cached_vectors[i]

    to_encode_idx, to_encode_texts, current_hashes = [], [], {}
    for i, (cid, text) in enumerate(zip(ids, texts)):
        h = _text_hash(text)
        current_hashes[cid] = h
        if not (cid in cached_hashes and cached_hashes[cid] == h and cid in cached_vec_by_id):
            to_encode_idx.append(i)
            to_encode_texts.append(text)

    dim = next(iter(cached_vec_by_id.values())).shape[0] if cached_vec_by_id else getattr(embedder, "dim", None)
    final_vectors = np.zeros((len(ids), dim)) if dim else None
    for i, cid in enumerate(ids):
        if i not in to_encode_idx and cid in cached_vec_by_id:
            final_vectors[i] = cached_vec_by_id[cid]

    if to_encode_texts:
        new_vecs = embedder.encode(to_encode_texts)
        if final_vectors is None:
            final_vectors = np.zeros((len(ids), new_vecs.shape[1]))
            for i, cid in enumerate(ids):
                if i not in to_encode_idx and cid in cached_vec_by_id:
                    final_vectors[i] = cached_vec_by_id[cid]
        for pos, i in enumerate(to_encode_idx):
            final_vectors[i] = new_vecs[pos]

    manifest_path.write_text(json.dumps({"ids_order": ids, "hashes": current_hashes}), encoding="utf-8")
    np.save(vectors_path, final_vectors)
    return final_vectors



def build_context(use_settings: bool = False) -> PipelineContext:
    """use_settings=True builds the configured production backends
    (sentence_transformers / pgvector / a real LLM provider) -- these
    require network access and a running Postgres instance and are not
    executable in the review sandbox this project was built in.
    use_settings=False (default) builds the same mock/local stack the
    offline demo and evaluation use, so behaviour here is directly
    comparable to those reported numbers."""
    chunks_path = Path(settings.kb_chunks_path)
    with open(chunks_path, encoding="utf-8") as f:
        chunks = json.load(f)
    chunk_lookup = {c["chunk_id"]: c for c in chunks}
    ids = [c["chunk_id"] for c in chunks]
    texts = [retrievable_text(c) for c in chunks]

    bm25 = BM25Index().fit(ids, texts)

    if use_settings:
        embedder = get_embedder(settings.embedding_backend, model_name=settings.embedding_model)
        vector_store = PgVectorStore(settings.database_url) if settings.vector_store_backend == "pgvector" else LocalNumpyStore()
        if isinstance(vector_store, LocalNumpyStore):
            vectors = _load_or_compute_embeddings(embedder, ids, texts, settings.embedding_backend)
            vector_store.upsert(ids, vectors, [{}] * len(ids))
        reranker = get_reranker(settings.reranker_backend, model_name=settings.reranker_model)
        generator = get_generator(settings.llm_provider)
        # Give the NID FAQ matcher real semantic similarity (bge-m3). It ignores
        # the mock embedder and keeps its character n-gram fallback instead.
        nid_faq.get_matcher().attach_embedder(embedder)
        dl_faq.get_matcher().attach_embedder(embedder)
        gd_faq.get_matcher().attach_embedder(embedder)
        edu_faq.get_matcher().attach_embedder(embedder)
        tax_faq.get_matcher().attach_embedder(embedder)
        passport_faq.get_matcher().attach_embedder(embedder)
        land_faq.get_matcher().attach_embedder(embedder)
    else:
        embedder = get_embedder("mock", dim=256)
        vector_store = LocalNumpyStore()
        vectors = _load_or_compute_embeddings(embedder, ids, texts, "mock")
        vector_store.upsert(ids, vectors, [{}] * len(ids))
        reranker = get_reranker("passthrough")
        generator = get_generator("stub")

    retriever = HybridRetriever(bm25, vector_store, embedder, chunk_lookup)
    return PipelineContext(retriever=retriever, chunk_lookup=chunk_lookup, reranker=reranker, generator=generator)


def _nid_result(question: str, qa, nid: dict) -> dict:
    """Pipeline response for a reply produced by the NID FAQ matcher."""
    answered = nid["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": nid["answer"], "confidence": nid["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": nid["language"],
            "nid_faq": {"kind": nid["kind"], "faq_ids": nid["faq_ids"], "reason": nid["reason"]}}


def _gd_result(question: str, qa, gd: dict) -> dict:
    """Pipeline response for a reply produced by the Online GD FAQ matcher."""
    answered = gd["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": gd["answer"], "confidence": gd["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": gd["language"],
            "gd_faq": {"kind": gd["kind"], "faq_ids": gd["faq_ids"], "reason": gd["reason"],
                       "emergency": gd.get("emergency", False)}}


def _edu_result(question: str, qa, edu: dict) -> dict:
    """Pipeline response for a reply produced by the Education Certificate FAQ matcher."""
    answered = edu["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": edu["answer"], "confidence": edu["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": edu["language"],
            "edu_faq": {"kind": edu["kind"], "faq_ids": edu["faq_ids"], "reason": edu["reason"],
                        "answer_source": edu.get("answer_source")}}


def _edu_record_result(question: str, qa, edu: dict, chunk: dict) -> dict:
    """An Education FAQ intent whose answer IS an existing knowledge-base record (the
    certificate-correction complete process): shown exactly like a retrieved record --
    stored question, formatted answer, "Source: [E1]", citation -- with that record as
    the evidence."""
    from app.generation.direct import answer_from_record
    decision = apply_policy([chunk])[0]
    res = answer_from_record(chunk, decision, edu["language"])
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 1, "num_usable_after_policy": int(decision.usable),
            "top_evidence": [{"chunk_id": chunk["chunk_id"], "source_title": chunk["source_title"],
                              "service_id": chunk["service_id"], "authority_level": chunk["authority_level"],
                              "verification_status": chunk["verification_status"],
                              "trust_score": round(decision.trust_score, 1), "policy_reasons": decision.reasons}],
            "retrieved_ids": [chunk["chunk_id"]], "answer": res["answer"], "confidence": res["confidence"],
            "grounded": True, "abstained": False, "citation_validation": None, "citations": res["citations"],
            "answer_language": edu["language"],
            "edu_faq": {"kind": edu["kind"], "faq_ids": edu["faq_ids"], "reason": edu["reason"],
                        "answer_source": edu.get("answer_source"), "kb_record": chunk["chunk_id"]}}


def _tax_result(question: str, qa, tax: dict) -> dict:
    """Pipeline response for a reply produced by the Income Tax FAQ matcher."""
    answered = tax["kind"] in ("answer", "multi", "partial", "need_info")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": tax["answer"], "confidence": tax["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": tax["language"],
            "tax_faq": {"kind": tax["kind"], "faq_ids": tax["faq_ids"], "reason": tax["reason"], "anchor": tax.get("anchor")}}


def _passport_result(question: str, qa, pp: dict) -> dict:
    """Pipeline response for a reply produced by the Passport FAQ matcher."""
    answered = pp["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": pp["answer"], "confidence": pp["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": pp["language"],
            "passport_faq": {"kind": pp["kind"], "faq_ids": pp["faq_ids"], "reason": pp["reason"]}}


def _land_result(question: str, qa, ld: dict) -> dict:
    """Pipeline response for a reply produced by the Land Services FAQ matcher."""
    answered = ld["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": ld["answer"], "confidence": ld["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": ld["language"],
            "land_faq": {"kind": ld["kind"], "faq_ids": ld["faq_ids"], "reason": ld["reason"]}}


def _dl_result(question: str, qa, dl: dict) -> dict:
    """Pipeline response for a reply produced by the driving-license FAQ matcher."""
    answered = dl["kind"] in ("answer", "multi", "partial")
    return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
            "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
            "top_evidence": [], "retrieved_ids": [], "answer": dl["answer"], "confidence": dl["confidence"],
            "grounded": answered, "abstained": False, "citation_validation": None,
            "answer_language": dl["language"],
            "dl_faq": {"kind": dl["kind"], "faq_ids": dl["faq_ids"], "reason": dl["reason"]}}


# Hybrid FAQ -> knowledge-base fallback (only reached when no FAQ answered, see run()).
# RAG_MIN_RERANK_SCORE: the cross-encoder relevance a KB record needs to be shown;
# calibrated on the real bge-reranker-v2-m3 with labelled answerable / not-answerable questions:
# correct records scored 0.88-1.00, the highest wrong record 0.77 ("trade license" -> "What if
# I lose my trade license?"); held-out check: 6/8 answerable shown, 2 fell back (0.46, 0.78).
# RAG_RERANK_POOL: how many retrieved candidates the cross-encoder scores (CPU cost).
RAG_MIN_RERANK_SCORE = 0.8
RAG_RERANK_POOL = 10


def _kb_fallback(language: str) -> dict:
    return {"answer": KB_FALLBACK_MESSAGES["bn" if language == "bn" else "en"], "grounded": False,
            "confidence": 0.0, "citations": [], "citation_validation": None, "abstained": True,
            "shown_chunk_ids": []}


def _gate_kb_answer(result: dict, reranked: list, decision_by_id: dict, chunk_lookup: dict,
                    language: str) -> dict:
    """Relevance gate on the stored-record answer (calibrated reranker only).
    - FAQ replies produced inside answer_direct (no KB record shown): unchanged.
    - The certificate-correction field menu ("which field is wrong?"): kept only when the
      best record is relevant enough, else the fallback (it used to be shown for death /
      police-clearance certificate questions the KB knows nothing about).
    - KB records shown and every one is relevant enough: unchanged.
    - Otherwise the single most relevant record is shown if it clears the threshold --
      also when answer_direct had declined only because no single service was detected
      or the lexical scores were low -- else the fixed knowledge-base fallback message.
    The answer is always a stored record's own text; nothing is generated."""
    shown = result.get("shown_chunk_ids") or []
    top = reranked[0] if reranked else None
    relevant = top is not None and top.rerank_score >= RAG_MIN_RERANK_SCORE
    if result.get("kb_menu"):
        return result if relevant else _kb_fallback(language)
    if not shown and not result.get("abstained"):
        return result
    scores = {r.chunk_id: r.rerank_score for r in reranked}
    if shown and all(scores.get(cid, 0.0) >= RAG_MIN_RERANK_SCORE for cid in shown):
        return result
    if relevant and top.chunk_id in chunk_lookup:
        out = answer_from_record(chunk_lookup[top.chunk_id], decision_by_id[top.chunk_id], language)
        out["confidence"] = round(top.rerank_score, 3)
        return out
    return _kb_fallback(language)


def run(question: str, ctx: PipelineContext, answer_language: str | None = None,
        top_k: int = 10, candidate_k: int = 20) -> dict:
    """The one place retrieval -> policy -> rerank -> generation happens.
    Relevance order (from hybrid retrieval, refined by rerank) is
    NEVER overridden by trust_score -- policy only filters and flags."""
    qa = analyze_query(question)
    # "mixed" (Bangla + English words in one question) is answered in Bangla too, so it
    # takes the fast direct path below instead of the slow LLM path.
    language = answer_language or ("bn" if qa.language in ("bn", "mixed") else "en")

    # v21: single-language reply, matching the input -- "mixed" (both scripts
    # present) defaults to Bangla since Bangla content dominates that case;
    # "banglish" (romanized Bangla) defaults to English, since there's no
    # romanized-Bangla reply template.
    reply_lang = "bn" if qa.language in ("bn", "mixed") else "en"

    if _is_pure_greeting(question, qa.likely_services):
        return {"query": question, "detected_language": qa.language, "likely_services": [], "intent": None,
                "num_candidates_retrieved": 0, "num_usable_after_policy": 0, "top_evidence": [],
                "retrieved_ids": [], "answer": _GREETING_REPLY[reply_lang], "confidence": 1.0, "grounded": False,
                "abstained": False, "citation_validation": None}
    if _is_wellbeing_response(question, qa.likely_services):
        return {"query": question, "detected_language": qa.language, "likely_services": [], "intent": None,
                "num_candidates_retrieved": 0, "num_usable_after_policy": 0, "top_evidence": [],
                "retrieved_ids": [], "answer": _WELLBEING_REPLY[reply_lang], "confidence": 1.0, "grounded": False,
                "abstained": False, "citation_validation": None}

    # NID/Voter FAQ (100 verified Q&As, app/retrieval/nid_faq.py). Runs BEFORE
    # the pre-generation gate: that gate refuses anything mentioning "NID
    # number"/"tracking number", which would otherwise block ordinary how-to
    # questions such as "how do I correct my father's NID number" (Q67) or
    # "I lost my application tracking number" (Q39). A message containing an
    # actual ID-like number is still refused first, as before.
    # Land Service question list (app/retrieval/land_faq.py) -- before the Income Tax list,
    # which would otherwise take "land TAX all questions".
    land_all = land_faq.respond_all_questions(question, qa.language, answer_language)
    if land_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": land_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": land_all["language"], "land_faq": {"kind": "all_questions"}}

    dl_all = dl_faq.respond_all_questions(question, qa.language, answer_language)
    if dl_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": dl_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": dl_all["language"], "dl_faq": {"kind": "all_questions"}}

    gd_all = gd_faq.respond_all_questions(question, qa.language, answer_language)
    if gd_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": gd_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": gd_all["language"], "gd_faq": {"kind": "all_questions"}}

    edu_all = edu_faq.respond_all_questions(question, qa.language, answer_language)
    if edu_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": edu_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": edu_all["language"], "edu_faq": {"kind": "all_questions"}}

    tax_all = tax_faq.respond_all_questions(question, qa.language, answer_language)
    if tax_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": tax_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": tax_all["language"], "tax_faq": {"kind": "all_questions"}}

    passport_all = passport_faq.respond_all_questions(question, qa.language, answer_language)
    if passport_all is not None:
        return {"query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
                "intent": qa.intent, "num_candidates_retrieved": 0, "num_usable_after_policy": 0,
                "top_evidence": [], "retrieved_ids": [], "answer": passport_all["answer"], "confidence": 1.0,
                "grounded": False, "abstained": False, "citation_validation": None,
                "answer_language": passport_all["language"], "passport_faq": {"kind": "all_questions"}}

    # Driving-license FAQ (100 Q&As, app/retrieval/dl_faq.py) -- same flow as
    # the NID FAQ below. It runs first: a driving-license question that also
    # mentions an NID ("can I apply without an NID card?") belongs to it, and
    # the NID matcher is not consulted for driving-license questions at all.
    #
    # Online GD FAQ (120 Q&As, app/retrieval/gd_faq.py): a question that names
    # GD / জিডি / general diary goes to it FIRST ("I lost my driving license,
    # how do I file a GD?" is GD Q57, not the driving-license lost-licence
    # answer). Otherwise it runs LAST, for loss / theft / missing-person /
    # threat / 999 questions the driving-license and NID FAQs did not claim.
    answered_kinds = ("answer", "multi", "partial", "all_questions")
    dl = nid = gd = edu = tax = passport = land = None
    has_id_number = bool(_ID_LIKE_NUMBER.search(question))
    gd_first = not has_id_number and gd_faq.mentions_gd(question)

    # Income Tax FAQ (100 Q&As, app/retrieval/tax_faq.py): a question that names income
    # tax itself (tax / আয়কর / return / rebate / surcharge / TIN / e-Return ...) is matched
    # FIRST -- the Education FAQ would otherwise take "savings CERTIFICATE", "TIN
    # CERTIFICATE" or "English-medium SCHOOL" questions. Questions that name a driving
    # licence, GD or an exam level stay with those FAQs. "need_info" (an exact tax figure
    # needs details the user hasn't given) and a 50-lakh example asked without the
    # taxpayer category are replied to directly; other clarifications wait until the
    # knowledge base has had its chance (below).
    if not has_id_number and not gd_first and not tax_faq.defers_to_driving_license(question, qa.likely_services)             and not tax_faq.defers_to_education(question):
        tax = tax_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        if tax is not None and (tax["kind"] in answered_kinds + ("need_info",) or tax["reason"].startswith("scenario")):
            return _tax_result(question, qa, tax)

    # Passport FAQ (100 Q&As, app/retrieval/passport_faq.py): a question that says passport /
    # e-passport is matched next -- before the Education / NID / Online GD FAQs, which would
    # otherwise take "SSC certificate for my parents' names in the passport", "no NID, can I
    # get a passport?" or "my passport was lost". A question that names GD stays with Online
    # GD, one that names a driving licence with the driving-license FAQ. A fee or delivery
    # question that needs the page count / validity / delivery type is asked back directly;
    # other clarifications wait until the knowledge base has had its chance.
    if not has_id_number and not gd_first and not passport_faq.defers_to_driving_license(question, qa.likely_services) \
            and (tax is None or tax["kind"] not in answered_kinds):
        passport = passport_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        if passport is not None and passport["kind"] == "answer" and passport["faq_ids"] == [72]:
            # a lost / stolen passport is reported through Online GD, which answers it first
            # (unchanged behaviour); the Passport answer is used when Online GD has none
            gd_lost = gd_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
            if gd_lost is not None and gd_lost["kind"] in answered_kinds:
                return _gd_result(question, qa, gd_lost)
        if passport is not None and (passport["kind"] in answered_kinds or passport["reason"].startswith("scenario")):
            return _passport_result(question, qa, passport)

    # Land Services FAQ (50 Q&As, app/retrieval/land_faq.py): a question about land / জমি /
    # ভূমি / namjari / khatian / khajna / dolil ... is matched next -- before the Education FAQ
    # (which would take "certified copy of a khatian" or "warish certificate") and the NID /
    # Online GD FAQs. A question that names GD stays with Online GD. Clarifications wait until
    # the knowledge base has had its chance, except for a bare topic word.
    if not has_id_number and not gd_first and (tax is None or tax["kind"] not in answered_kinds) \
            and (passport is None or passport["kind"] not in answered_kinds) and land_faq.mentions_land(question, qa.language):
        land = land_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        # a bare topic word ("namjari", "khatian") is asked back directly: which question?
        if land is not None and (land["kind"] in answered_kinds or land["reason"].startswith("bare topic")):
            return _land_result(question, qa, land)

    # Education Certificate FAQ (105 Q&As, app/retrieval/edu_faq.py) runs first for a
    # question about education certificates (the matcher itself refuses anything that
    # isn't -- a bare "documents for name correction" stays the NID question, and
    # "fix my NID" / "register for NID" are left to the NID FAQ). A driving-license
    # question never reaches it. When the question names GD, Online GD keeps it unless
    # the education answer is the GD question itself (Q24 "is a GD required for a
    # duplicate certificate?").
    if not has_id_number and not dl_faq.mentions_driving_license(question, qa.likely_services):
        edu = edu_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        if edu is not None and edu["kind"] in answered_kinds:
            if not gd_first or (edu["kind"] == "answer" and edu_faq.answer_covers_gd(edu["faq_ids"][0])):
                if edu.get("kb_record") and edu["kb_record"] in ctx.chunk_lookup:
                    return _edu_record_result(question, qa, edu, ctx.chunk_lookup[edu["kb_record"]])
                return _edu_result(question, qa, edu)

    if gd_first:
        gd = gd_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        if gd is not None and gd["kind"] in answered_kinds:
            return _gd_result(question, qa, gd)
    gd_claimed = gd is not None

    if not has_id_number and not gd_claimed:
        dl = dl_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
    if dl is not None and dl["kind"] in answered_kinds:
        return _dl_result(question, qa, dl)

    if not has_id_number and not gd_claimed and dl is None \
            and not dl_faq.mentions_driving_license(question, qa.likely_services):
        nid = nid_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
    if nid is not None and nid["kind"] in answered_kinds:
        return _nid_result(question, qa, nid)

    if not has_id_number and not gd_first and dl is None and nid is None \
            and not dl_faq.mentions_driving_license(question, qa.likely_services):
        gd = gd_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language)
        if gd is not None and gd["kind"] in answered_kinds:
            return _gd_result(question, qa, gd)

    # Income Tax topics named without a tax word (house rent income, gold at market value,
    # Dhaka North / Savar ...): only when no other FAQ responded, and only a complete answer.
    if not has_id_number and tax is None and all(x is None for x in (dl, nid, gd, edu))             and not dl_faq.mentions_driving_license(question, qa.likely_services):
        tax_weak = tax_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language,
                                   strength="weak")
        if tax_weak is not None and tax_weak["kind"] in ("answer", "multi", "need_info"):
            return _tax_result(question, qa, tax_weak)
    # Passport topics named without the word "passport" (a mission abroad, A-Challan, the
    # activation email ...): same rule -- no other FAQ responded, complete answers only.
    if not has_id_number and tax is None and passport is None and all(x is None for x in (dl, nid, gd, edu)) \
            and not dl_faq.mentions_driving_license(question, qa.likely_services):
        passport_weak = passport_faq.respond(question, qa.likely_services, qa.language, answer_language=answer_language,
                                             strength="weak")
        if passport_weak is not None and passport_weak["kind"] in ("answer", "multi"):
            return _passport_result(question, qa, passport_weak)

    pre_gate = check_pre_generation_gate(question, language)
    if pre_gate is not None:
        return pre_gate

    if dl is not None and dl["kind"] == "menu":
        return _dl_result(question, qa, dl)
    if nid is not None and nid["kind"] == "menu":
        return _nid_result(question, qa, nid)
    if gd is not None and gd["kind"] == "menu":
        return _gd_result(question, qa, gd)
    if tax is not None and tax["kind"] == "menu":
        return _tax_result(question, qa, tax)
    if passport is not None and passport["kind"] == "menu":
        return _passport_result(question, qa, passport)
    if land is not None and land["kind"] == "menu":
        return _land_result(question, qa, land)

    # For Banglish queries, retrieval runs against a domain-term-expanded
    # version of the query (see expand_query_for_retrieval); the ORIGINAL
    # question is still what's used for intent/service detection above,
    # for generation below, and for anything shown to the user.
    retrieval_query = expand_query_for_retrieval(question, qa)
    hits = ctx.retriever.retrieve(retrieval_query, service_filter=qa.likely_services or None,
                                   top_k=candidate_k, candidate_k=30)
    raw_bm25 = {h.chunk_id: h.bm25_raw_score for h in hits}
    fused_scores = {h.chunk_id: h.fused_score for h in hits}
    hit_chunks = [ctx.chunk_lookup[h.chunk_id] for h in hits if h.chunk_id in ctx.chunk_lookup]

    decisions = apply_policy(hit_chunks)
    decision_by_id = {d.chunk_id: d for d in decisions}
    # Filter only -- do NOT re-sort by trust_score. Retrieval/rerank
    # relevance order is preserved for every usable chunk.
    usable_in_relevance_order = [c for c in hit_chunks if decision_by_id[c["chunk_id"]].usable]

    # A calibrated reranker (the cross-encoder; its score is a 0..1 relevance probability)
    # scores only the first RAG_RERANK_POOL candidates and its score decides below whether a
    # record is relevant enough to show. The passthrough reranker (no model) keeps the old
    # behaviour: its "scores" are rank positions.
    calibrated = getattr(ctx.reranker, "calibrated", False)
    rerank_pool = usable_in_relevance_order[:RAG_RERANK_POOL] if calibrated else usable_in_relevance_order
    reranked = ctx.reranker.rerank(question, rerank_pool, top_k=top_k)
    final_chunks = [ctx.chunk_lookup[r.chunk_id] for r in reranked]
    evidence = [(c, decision_by_id[c["chunk_id"]]) for c in final_chunks]

    # Questions are answered straight from the project's own records (no LLM), in
    # either language: on this hardware the local model takes minutes per answer
    # (worse for Bangla, and its Bangla is unreliable). Set ANSWER_MODE=llm in .env
    # to send questions through the LLM instead. English retrieval quality on real
    # (non-mock) retrieval is unconfirmed -- see app/generation/direct.py.
    use_direct = os.environ.get("ANSWER_MODE", "direct").lower() != "llm"
    if use_direct:
        result = answer_direct(evidence, qa, language=language,
                                retrieval_scores=raw_bm25, fused_scores=fused_scores)
        if calibrated:
            result = _gate_kb_answer(result, reranked, decision_by_id, ctx.chunk_lookup, language)
        elif result.get("abstained"):
            result = {**result, "answer": KB_FALLBACK_MESSAGES["bn" if language == "bn" else "en"]}
        shown = set(result.get("shown_chunk_ids", []))
        if shown:  # only list the records that were actually shown as sources
            final_chunks = [c for c in final_chunks if c["chunk_id"] in shown]
    else:
        result = answer_query(question, evidence, qa, ctx.generator, language=language,
                               retrieval_scores=raw_bm25, fused_scores=fused_scores)

    # The NID matcher wasn't sure which FAQ was meant. The regular KB pipeline
    # got the first chance above; if it couldn't answer either, ask the user
    # which of the closest FAQ questions they meant instead of abstaining.
    if nid is not None and nid["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _nid_result(question, qa, nid)
    if dl is not None and dl["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _dl_result(question, qa, dl)
    if gd is not None and gd["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _gd_result(question, qa, gd)
    if edu is not None and edu["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _edu_result(question, qa, edu)
    if tax is not None and tax["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _tax_result(question, qa, tax)
    if passport is not None and passport["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _passport_result(question, qa, passport)
    if land is not None and land["kind"] == "clarify" and (result.get("abstained") or not result.get("answer")):
        return _land_result(question, qa, land)

    return {
        "query": question, "detected_language": qa.language, "likely_services": qa.likely_services,
        "intent": qa.intent,
        "num_candidates_retrieved": len(hits), "num_usable_after_policy": len(usable_in_relevance_order),
        "top_evidence": [
            {"chunk_id": c["chunk_id"], "source_title": c["source_title"], "service_id": c["service_id"],
             "authority_level": c["authority_level"], "verification_status": c["verification_status"],
             "trust_score": round(decision_by_id[c["chunk_id"]].trust_score, 1),
             "policy_reasons": decision_by_id[c["chunk_id"]].reasons}
            for c in final_chunks
        ],
        "retrieved_ids": [c["chunk_id"] for c in final_chunks],
        "answer": result.get("answer"), "confidence": result["confidence"],
        "grounded": result["grounded"], "abstained": result["abstained"],
        "citation_validation": result.get("citation_validation"),
    }