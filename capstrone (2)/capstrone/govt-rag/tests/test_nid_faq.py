# -*- coding: utf-8 -*-
"""Regression tests for the NID FAQ intent matcher (app/retrieval/nid_faq.py).
Run offline with the character n-gram semantic layer; see
app/evaluation/run_nid_faq_eval.py for the full report (and --embedding for bge-m3)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval.nid_faq import NidFaqMatcher, reply_language  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.nid_faq_blind_set import BLIND  # noqa: E402
from tests.nid_faq_eval_set import (  # noqa: E402
    CONFUSABLE, MULTI, NEGATIVE_NID_OUT_OF_SCOPE, NEGATIVE_NON_NID, PARAPHRASES,
)

ANSWER_KINDS = ("answer", "partial", "multi")


def _match(m, q):
    qa = analyze_query(q)
    return m.match(q, qa.likely_services, qa.language)


class TestDataset(unittest.TestCase):
    def test_100_questions_with_both_languages(self):
        doc = json.loads((ROOT / "data" / "nid_faq" / "nid_faq_100.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(f["id"] for f in doc["faqs"]), list(range(1, 102)))   # Q101 added later
        for f in doc["faqs"]:
            for k in ("question_en", "question_bn", "answer_en", "answer_bn"):
                self.assertTrue(f[k].strip(), (f["id"], k))
        self.assertEqual(sum(len(c["question_ids"]) for c in doc["categories"]), 101)

    def test_original_23_answers_unchanged(self):
        doc = json.loads((ROOT / "data" / "nid_faq" / "nid_faq_100.json").read_text(encoding="utf-8"))
        src = json.loads((ROOT / "data" / "nid_faq" / "source" / "answers_1_23.json").read_text(encoding="utf-8"))
        faqs = {f["id"]: f for f in doc["faqs"]}
        reps = json.loads((ROOT / "data" / "nid_faq" / "source" / "answers_replacements.json").read_text(encoding="utf-8"))
        for qid, a in src.items():
            if qid in reps:          # the owner replaced this answer (source/answers_replacements.json)
                continue
            self.assertEqual(faqs[int(qid)]["answer_en"], a["answer_en"])
            self.assertEqual(faqs[int(qid)]["answer_bn"], a["answer_bn"])

    def test_q3_new_registration_owner_answer(self):
        doc = json.loads((ROOT / "data" / "nid_faq" / "nid_faq_100.json").read_text(encoding="utf-8"))
        src = ROOT / "data" / "nid_faq" / "source"
        q3 = {f["id"]: f for f in doc["faqs"]}[3]
        self.assertEqual(q3["answer_en"], (src / "q3_new_registration_en.md").read_text(encoding="utf-8").strip())
        self.assertEqual(q3["answer_bn"], (src / "q3_new_registration_bn.md").read_text(encoding="utf-8").strip())
        m = NidFaqMatcher()
        for q in ["amar NID nai, ami ki vabe banabo?", "NID ki vabe banabo?", "full complete process of NID", "I want to apply for NID",
                  "আমার এনআইডি নেই, কীভাবে বানাব?", "How do I get a new NID?"]:
            self.assertEqual((_match(m, q).kind, _match(m, q).faq_ids), ("answer", [3]), q)
        # a lost card is re-issued, never "register again"; accounts are their own questions
        self.assertNotIn(3, _match(m, "NID card hariye geche, notun ki vabe banabo?").faq_ids)
        self.assertEqual(_match(m, "How can I create an account on the Bangladesh NID Services website?").faq_ids, [44])
        self.assertNotIn(3, _match(m, "Can I open a bank account with my NID?").faq_ids)


class TestMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = NidFaqMatcher()

    def test_every_original_question_matches_itself(self):
        for fid, f in self.m.faqs.items():
            for lang in ("en", "bn"):
                r = _match(self.m, f["question_" + lang])
                self.assertEqual((r.kind, r.faq_ids), ("answer", [fid]), f"Q{fid} {lang}")

    def test_paraphrases_never_answered_with_the_wrong_faq(self):
        total = correct = 0
        for fid, cases in list(PARAPHRASES.items()) + list(BLIND.items()):
            for _tag, q in cases:
                r = _match(self.m, q)
                total += 1
                if r.kind in ANSWER_KINDS:
                    self.assertEqual(r.faq_ids[0], fid, f"wrong FAQ for {q!r}: {r.faq_ids}")
                    correct += 1
        self.assertGreaterEqual(correct / total, 0.95, f"paraphrase accuracy {correct}/{total}")

    def test_question_77_examples_from_the_spec(self):
        for _tag, q in PARAPHRASES[77]:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [77]), q)

    def test_q101_full_form(self):
        for q in ["NID full form ki?", "what is the full form of NID?", "এনআইডির পূর্ণরূপ কী?", "What does NID stand for?"]:
            self.assertEqual((_match(self.m, q).kind, _match(self.m, q).faq_ids), ("answer", [101]), q)
        self.assertEqual(_match(self.m, "What is a Voter ID Card or National ID (NID)?").faq_ids, [1])

    def test_two_word_ki_vabe(self):
        # "ki vabe" as two words used to leave "vabe" unexplained
        for q, exp in [("NID card ki vabe korbo?", 3), ("nid er jonno ki vabe apply korbo?", 3), ("notun voter ki bhabe hobo?", 3),
                       ("voter id ki vabe korbo?", 3), ("এনআইডি কার্ড কিভাবে করব?", 3), ("NID card ki vabe download korbo?", 12),
                       ("nid card er nam ki vabe thik korbo?", 18)]:
            self.assertEqual(_match(self.m, q).faq_ids, [exp], q)
        # a correction without a field still gets the correction menu, not the new-NID process
        self.assertEqual(_match(self.m, "nid correction ki vabe korbo?").kind, "menu")

    def test_confusable_pairs(self):
        for q, exp in CONFUSABLE:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [exp]), q)

    def test_multi_intent(self):
        for q, exp in MULTI:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("multi", exp), q)

    def test_no_false_positives(self):
        for q in NEGATIVE_NON_NID + NEGATIVE_NID_OUT_OF_SCOPE:
            r = _match(self.m, q)
            self.assertNotIn(r.kind, ANSWER_KINDS, f"{q!r} answered with {r.faq_ids}")

    def test_non_nid_questions_are_not_handled(self):
        for q in NEGATIVE_NON_NID:
            self.assertIsNone(_match(self.m, q).kind, q)

    def test_one_part_answered_other_part_flagged(self):
        r = _match(self.m, "My father's name is wrong on my NID, and how long does the correction take?")
        self.assertEqual((r.kind, r.faq_ids), ("partial", [19]))

    def test_all_questions_and_topic_menu(self):
        self.assertEqual(_match(self.m, "NID all questions").kind, "all_questions")
        self.assertEqual(_match(self.m, "এনআইডির সব প্রশ্ন দেখাও").kind, "all_questions")
        self.assertEqual(_match(self.m, "NID").kind, "menu")
        menu = self.m.format_menu("en")
        self.assertIn("101. What is the full form of NID?", menu)
        self.assertIn("**NID Eligibility & Legal Issues**", menu)


class TestReplyLanguage(unittest.TestCase):
    def test_language_rules(self):
        self.assertEqual(reply_language("এনআইডির ছবি পরিবর্তন করব কীভাবে?", "bn"), "bn")
        self.assertEqual(reply_language("How do I change my NID photo?", "en"), "en")
        self.assertEqual(reply_language("Amar NID card er chobi kivabe change korbo?", "banglish"), "bn")
        self.assertEqual(reply_language("NID এর ছবি change করব কীভাবে?", "mixed"), "bn")


class TestPipelineIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_faq_answer_returned_by_pipeline(self):
        r = self.ask("Amar NID card er chobi kivabe change korbo?", self.ctx)
        self.assertEqual(r["nid_faq"]["faq_ids"], [77])
        self.assertIn("ছবি", r["answer"])  # Banglish question -> Bangla answer

    def test_personal_data_refusal_still_applies(self):
        for q in ["What is my NID number?", "My NID number is 1990123456789012, what is my voter area?"]:
            r = self.ask(q, self.ctx)
            self.assertTrue(r["abstained"], q)
            self.assertEqual(r.get("pre_gate_reason"), "personal_data", q)

    def test_general_nid_number_question_not_refused(self):
        r = self.ask("How do I correct my father's NID number in my records?", self.ctx)
        self.assertEqual(r["nid_faq"]["faq_ids"], [67])

    def test_correction_fee_not_answered_with_registration_fee(self):
        r = self.ask("বাবার নাম ঠিক করতে কত টাকা লাগে?", self.ctx)
        self.assertNotEqual(r.get("nid_faq", {}).get("faq_ids"), [6])

    def test_other_services_untouched(self):
        r = self.ask("How do I renew my driving license?", self.ctx)
        self.assertNotIn("nid_faq", r)


if __name__ == "__main__":
    unittest.main()
