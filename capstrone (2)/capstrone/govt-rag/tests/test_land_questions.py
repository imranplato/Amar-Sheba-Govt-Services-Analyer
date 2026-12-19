# -*- coding: utf-8 -*-
"""The Land Service question bank (50 questions, 7 segments) and its "all questions" list."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import land_faq, tax_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "land_faq" / "questions.json").read_text(encoding="utf-8"))


class TestLandQuestionBank(unittest.TestCase):
    def test_50_questions_7_segments_both_languages(self):
        qs = {q["id"]: q for c in DOC["categories"] for q in c["questions"]}
        self.assertEqual(sorted(qs), list(range(1, 51)))
        self.assertEqual([c["code"] for c in DOC["categories"]], [str(i) for i in range(1, 8)])
        self.assertEqual(qs[1]["en"], "How can I apply for land mutation after purchasing land?")
        self.assertEqual(qs[1]["bn"], "জমি ক্রয় করার পর নিজের নামে নামজারি কীভাবে করব?")
        self.assertEqual(qs[50]["bn"], "ভূমি সংক্রান্ত যেকোনো সমস্যায় সরকারি হেল্পলাইন নম্বর কত?")
        self.assertEqual(DOC["categories"][2]["title_bn"], "Segment 3: ভূমি উন্নয়ন কর / খাজনা (প্রশ্ন ১৯–২৬)")

    def test_trigger(self):
        for q in ["Land Tax", "land tax", "Land tax all questions", "land service", "land all questions", "bhumi tax", "bhumi kor",
                  "Bhumi Kor", "vumi kor", "bhumi seba", "ভূমি কর", "ভূমি সেবা", "ভূমিসেবা", "ভূমি উন্নয়ন কর", "জমির খাজনা",
                  "ভূমি সেবার সব প্রশ্ন", "bhumi kor er sob prosno", "land development tax questions"]:
            self.assertTrue(land_faq.is_all_questions_query(q), q)
        for q in ["How can I pay land tax online?", "income tax all questions", "passport all questions", "jomir khajna kivabe dibo?",
                  "What is land mutation?"]:
            self.assertFalse(land_faq.is_all_questions_query(q), q)
        # the Income Tax list must not take it
        self.assertTrue(tax_faq.is_all_questions_query("Land tax all questions"))   # (Income Tax regex alone would) ...

    def test_lists(self):
        for q, lang in [("Land Tax", "en"), ("bhumi kor", "bn"), ("ভূমি কর", "bn"), ("bhumi tax", "bn")]:
            r = land_faq.respond_all_questions(q)
            self.assertEqual(r["language"], lang, q)
            self.assertEqual(sum(1 for l in r["answer"].splitlines() if l[:1].isdigit()), 50)
        self.assertIn("**Segment 1: Land Mutation (Questions 1–10)**\n1. How can I apply for land mutation after purchasing land?",
                      land_faq.respond_all_questions("Land Tax")["answer"])
        self.assertIn("**Segment 1: নামজারি (প্রশ্ন ১–১০)**\n1. জমি ক্রয় করার পর নিজের নামে নামজারি কীভাবে করব?",
                      land_faq.respond_all_questions("ভূমি কর")["answer"])


class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_routing(self):
        for q, lang in [("Land Tax", "en"), ("Land tax all questions", "en"), ("bhumi kor", "bn"), ("ভূমি কর", "bn")]:
            r = self.ask(q, self.ctx)
            self.assertEqual((r.get("land_faq"), r["answer_language"]), ({"kind": "all_questions"}, lang), q)
        self.assertIn("tax_faq", self.ask("income tax all questions", self.ctx))     # ... but the Land list runs first
        self.assertIn("passport_faq", self.ask("passport all questions", self.ctx))
        # a real question is not a list request: it gets its answer (Q19)
        self.assertEqual(self.ask("How can I pay land tax online?", self.ctx)["land_faq"]["faq_ids"], [19])


if __name__ == "__main__":
    unittest.main()
