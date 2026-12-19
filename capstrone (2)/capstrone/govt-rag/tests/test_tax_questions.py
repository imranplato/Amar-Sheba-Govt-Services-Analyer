# -*- coding: utf-8 -*-
"""The Income Tax question bank (100 questions, 10 segments) and its "all questions" list."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import tax_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "income_tax_faq" / "questions.json").read_text(encoding="utf-8"))


class TestTaxQuestionBank(unittest.TestCase):
    def test_100_questions_10_segments_both_languages(self):
        qs = {q["id"]: q for c in DOC["categories"] for q in c["questions"]}
        self.assertEqual(sorted(qs), list(range(1, 101)))
        self.assertEqual([c["code"] for c in DOC["categories"]], [str(i) for i in range(1, 11)])
        for q in qs.values():
            self.assertTrue(q["en"] and q["bn"], q["id"])
        self.assertEqual((qs[1]["en"], qs[1]["bn"]), ("What is an income tax return?", "আয়কর রিটার্ন কী?"))
        self.assertEqual(qs[50]["en"], "Which investments qualify for tax rebate?")
        # part 1's Q051-Q065 (online filing) were removed by the owner; Q051-Q100 are part 2's own questions
        self.assertEqual(qs[51]["en"], "What is the maximum DPS investment allowed for tax rebate?")
        self.assertEqual(qs[100]["bn"], "ই-রিটার্নের সমস্যায় কোথায় সহায়তা পাব?")
        all_en = [q["en"] for q in qs.values()]
        self.assertNotIn("How can I file my income tax return online in Bangladesh?", all_en)
        # the two "Investment Tax Rebate" parts form one Segment 5 (Q048-Q055)
        seg5 = next(c for c in DOC["categories"] if c["code"] == "5")
        self.assertEqual(([q["id"] for q in seg5["questions"]], seg5["title_en"]),
                         (list(range(48, 56)), "Segment 5: Investment Tax Rebate (Q048–Q055)"))

    def test_trigger(self):
        for q in ["Income tax all questions", "income tax all questions", "income tax er all questions", "tax all questions",
                  "e-return all questions", "আয়কর সকল প্রশ্ন", "ট্যাক্স এর সব প্রশ্ন"]:
            self.assertTrue(tax_faq.is_all_questions_query(q), q)
        for q in ["Education all questions", "Online GD all questions", "driving licence all question", "How do I pay income tax?"]:
            self.assertFalse(tax_faq.is_all_questions_query(q), q)

    def test_lists(self):
        en = tax_faq.respond_all_questions("Income tax all questions", "en")
        self.assertEqual(en["language"], "en")
        self.assertEqual(sum(1 for l in en["answer"].splitlines() if l.startswith("Q")), 100)
        self.assertIn("**Segment 1: Return Filing Basics (Q001–Q018)**\nQ001. What is an income tax return?", en["answer"])
        bn = tax_faq.respond_all_questions("আয়কর সকল প্রশ্ন", "bn")
        self.assertEqual(bn["language"], "bn")
        self.assertEqual(sum(1 for l in bn["answer"].splitlines() if l.startswith("Q")), 100)
        self.assertIn("**বিভাগ ১: রিটার্ন দাখিলের প্রাথমিক বিষয়াবলি (Q001–Q018)**\nQ001. আয়কর রিটার্ন কী?", bn["answer"])


class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_routing(self):
        r = self.ask("income tax all questions", self.ctx)
        self.assertEqual((r.get("tax_faq"), r["answer_language"]), ({"kind": "all_questions"}, "en"))
        r = self.ask("আয়কর সকল প্রশ্ন", self.ctx)
        self.assertEqual((r.get("tax_faq"), r["answer_language"]), ({"kind": "all_questions"}, "bn"))
        self.assertIn("edu_faq", self.ask("Education all questions", self.ctx))
        self.assertIn("gd_faq", self.ask("Online GD all questions", self.ctx))


if __name__ == "__main__":
    unittest.main()
