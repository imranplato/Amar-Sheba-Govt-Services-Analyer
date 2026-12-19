# -*- coding: utf-8 -*-
"""Hybrid FAQ -> knowledge-base fallback (app/pipeline.py run(), _gate_kb_answer).

Scenario 1: an FAQ match is answered by the FAQ matcher -- retrieval / reranking never run.
Scenario 2: no FAQ match, a relevant KB record -> that stored record is shown (with its source).
Scenario 3: no FAQ match, nothing relevant -> the fixed fallback message, no sources.

Runs on the mock stack (no models); a calibrated reranker is simulated with fixed scores.
The real-model calibration of RAG_MIN_RERANK_SCORE is documented in app/pipeline.py."""
import unittest

from fastapi.testclient import TestClient

from app.api import main as api
from app.generation.confidence import KB_FALLBACK_MESSAGES
from app.pipeline import RAG_MIN_RERANK_SCORE, RAG_RERANK_POOL, _gate_kb_answer, build_context, run
from app.reranking.reranker import RerankedResult, record_text_for_rerank

FALLBACK_EN = ("Sorry, this information is not available in my current knowledge base. "
               "Please try asking another question.")
FALLBACK_BN = "দুঃখিত, এই তথ্যটি আমার বর্তমান নলেজ বেসে নেই। অনুগ্রহ করে অন্য একটি প্রশ্ন করুন।"

PLATFORM_RECORD = "qa_ac740c5bf9cb"   # "Which government services are covered on this platform?"

# one FAQ question per sector (all answered by their FAQ matcher)
FAQ_QUESTIONS = {
    "nid_faq": "How can I apply for a new NID?",
    "land_faq": "নামজারি করতে কত টাকা লাগে?",
    "passport_faq": "passport fee koto?",
    "gd_faq": "How do I file a GD for a lost phone?",
    "dl_faq": "driving license renew korte ki lage?",
    "tax_faq": "How do I submit my income tax return online?",
    "edu_faq": "SSC certificate e namer banan vul",
}


class FakeCalibratedReranker:
    """Stands in for the cross-encoder: fixed 0..1 scores (default for unlisted records)."""
    calibrated = True

    def __init__(self, scores=None, default=0.0):
        self.scores, self.default, self.calls, self.sizes = scores or {}, default, 0, []

    def rerank(self, query, candidates, top_k=5):
        self.calls += 1
        self.sizes.append(len(candidates))
        ranked = sorted(candidates, key=lambda c: -self.scores.get(c["chunk_id"], self.default))[:top_k]
        return [RerankedResult(c["chunk_id"], self.scores.get(c["chunk_id"], self.default)) for c in ranked]


class _Counting:
    def __init__(self, inner):
        self.inner, self.calls = inner, 0

    def retrieve(self, *a, **k):
        self.calls += 1
        return self.inner.retrieve(*a, **k)


class HybridFallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = build_context(use_settings=False)
        cls.real_retriever, cls.real_reranker = cls.ctx.retriever, cls.ctx.reranker

    def tearDown(self):
        self.ctx.retriever, self.ctx.reranker = self.real_retriever, self.real_reranker

    def _with(self, reranker):
        self.ctx.retriever = _Counting(self.real_retriever)
        self.ctx.reranker = reranker
        return self.ctx

    # Scenario 1 ------------------------------------------------------------------------
    def test_faq_match_runs_no_retrieval_and_no_rerank(self):
        rr = FakeCalibratedReranker(default=0.0)   # would turn any KB answer into the fallback
        ctx = self._with(rr)
        for key, q in FAQ_QUESTIONS.items():
            with self.subTest(q=q):
                r = run(q, ctx)
                self.assertIn(key, r)
                self.assertFalse(r["abstained"])
                self.assertNotIn(r["answer"], (FALLBACK_EN, FALLBACK_BN))
        self.assertEqual(ctx.retriever.calls, 0)
        self.assertEqual(rr.calls, 0)

    # Scenario 3 ------------------------------------------------------------------------
    def test_irrelevant_question_gets_fallback_without_sources(self):
        ctx = self._with(FakeCalibratedReranker(default=0.01))
        for q, msg in (("What is the weather in Dhaka today?", FALLBACK_EN),
                       ("Who won yesterday's cricket match?", FALLBACK_EN),
                       ("আজকের আবহাওয়া কেমন?", FALLBACK_BN)):
            with self.subTest(q=q):
                r = run(q, ctx)
                self.assertEqual(r["answer"], msg)
                self.assertTrue(r["abstained"])
                self.assertFalse(r["grounded"])
        self.assertGreater(ctx.retriever.calls, 0)

    def test_fallback_texts(self):
        self.assertEqual(KB_FALLBACK_MESSAGES["en"], FALLBACK_EN)
        self.assertEqual(KB_FALLBACK_MESSAGES["bn"], FALLBACK_BN)

    # Scenario 2 ------------------------------------------------------------------------
    def test_confident_record_shown_even_without_single_service(self):
        # used to be refused with "I couldn't tell which government service..."
        ctx = self._with(FakeCalibratedReranker({PLATFORM_RECORD: 0.9}, default=0.0))
        r = run("Which government services does this platform cover?", ctx)
        self.assertFalse(r["abstained"])
        self.assertEqual(r["retrieved_ids"], [PLATFORM_RECORD])
        # the stored record itself (its own question as heading), nothing generated
        self.assertTrue(r["answer"].startswith("**" + ctx.chunk_lookup[PLATFORM_RECORD]["_orig_question_en"]))

    def test_rerank_pool_is_capped(self):
        rr = FakeCalibratedReranker(default=0.0)
        run("What is the weather in Dhaka today?", self._with(rr))
        self.assertTrue(rr.sizes and max(rr.sizes) <= RAG_RERANK_POOL)

    # gate unit tests ---------------------------------------------------------------------
    def _decisions(self, *ids):
        from app.retrieval.policy import apply_policy
        return {d.chunk_id: d for d in apply_policy([self.ctx.chunk_lookup[i] for i in ids])}

    def test_gate_keeps_relevant_shown_record(self):
        res = {"answer": "x", "abstained": False, "shown_chunk_ids": [PLATFORM_RECORD], "confidence": 0.7}
        out = _gate_kb_answer(res, [RerankedResult(PLATFORM_RECORD, 0.8)], self._decisions(PLATFORM_RECORD),
                              self.ctx.chunk_lookup, "en")
        self.assertIs(out, res)

    def test_gate_replaces_irrelevant_shown_record(self):
        other = next(i for i in self.ctx.chunk_lookup if i != PLATFORM_RECORD)
        res = {"answer": "x", "abstained": False, "shown_chunk_ids": [other], "confidence": 0.7}
        reranked = [RerankedResult(PLATFORM_RECORD, 0.9), RerankedResult(other, 0.0)]
        out = _gate_kb_answer(res, reranked, self._decisions(PLATFORM_RECORD, other), self.ctx.chunk_lookup, "en")
        self.assertEqual(out["shown_chunk_ids"], [PLATFORM_RECORD])
        # nothing relevant at all -> fallback
        reranked = [RerankedResult(other, RAG_MIN_RERANK_SCORE - 0.01)]
        out = _gate_kb_answer(res, reranked, self._decisions(other), self.ctx.chunk_lookup, "bn")
        self.assertEqual(out["answer"], FALLBACK_BN)
        self.assertTrue(out["abstained"])

    def test_gate_leaves_non_record_replies_alone(self):
        res = {"answer": "faq", "abstained": False, "confidence": 1.0, "nid_faq": {"kind": "answer"}}
        self.assertIs(_gate_kb_answer(res, [], {}, self.ctx.chunk_lookup, "en"), res)

    def test_gate_certificate_field_menu_needs_relevance(self):
        res = {"answer": "which field?", "abstained": False, "confidence": 0.7, "kb_menu": "certificate_field"}
        self.assertIs(_gate_kb_answer(res, [RerankedResult(PLATFORM_RECORD, 0.9)], {}, self.ctx.chunk_lookup, "en"),
                      res)
        out = _gate_kb_answer(res, [RerankedResult(PLATFORM_RECORD, 0.02)], {}, self.ctx.chunk_lookup, "en")
        self.assertEqual(out["answer"], FALLBACK_EN)

    # language-aware rerank text ----------------------------------------------------------
    def test_rerank_text_follows_query_language(self):
        c = self.ctx.chunk_lookup[PLATFORM_RECORD]
        en = record_text_for_rerank("Which services are covered?", c)
        bn = record_text_for_rerank("কোন সেবা পাওয়া যায়?", c)
        self.assertTrue(en.startswith(c["_orig_question_en"]))
        self.assertTrue(bn.startswith(c["_orig_question_bn"]))
        self.assertLessEqual(len(en), 1200)

    # API -----------------------------------------------------------------------------------
    def test_api_fallback_has_no_sources_and_faq_unchanged(self):
        self._with(FakeCalibratedReranker(default=0.0))
        api._state["ctx"] = self.ctx
        try:
            client = TestClient(api.app)
            body = client.post("/ask", json={"question": "What is the weather in Dhaka today?"}).json()
            self.assertEqual(body["answer"], FALLBACK_EN)
            self.assertEqual(body["sources"], [])
            self.assertTrue(body["abstained"])
            self.assertEqual(set(body), {"answer", "language", "service", "sources", "confidence",
                                         "grounded", "abstained"})
            faq = client.post("/ask", json={"question": FAQ_QUESTIONS["nid_faq"]}).json()
            self.assertEqual(faq["answer"], run(FAQ_QUESTIONS["nid_faq"], self.ctx)["answer"])
            self.assertFalse(faq["abstained"])
        finally:
            api._state["ctx"] = None


if __name__ == "__main__":
    unittest.main()
