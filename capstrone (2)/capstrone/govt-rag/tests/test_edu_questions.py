# -*- coding: utf-8 -*-
"""The 105-question Education Certificate question bank and its "all questions" list."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import edu_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "education_faq" / "questions_105.json").read_text(encoding="utf-8"))


class TestEduQuestionBank(unittest.TestCase):
    def test_105_questions_7_sections_both_languages(self):
        qs = [q for c in DOC["categories"] for q in c["questions"]]
        self.assertEqual(sorted(q["id"] for q in qs), list(range(1, 107)))   # Q106 sits in section 1
        self.assertEqual([c["code"] for c in DOC["categories"]], [str(i) for i in range(1, 8)])
        for q in qs:
            self.assertTrue(q["en"] and q["bn"], q["id"])
        by_id = {q["id"]: q for q in qs}
        self.assertEqual(by_id[66]["en"], "How can I correct my father's name on my PSC certificate?")
        self.assertEqual(by_id[105]["bn"], "জন্মনিবন্ধনের জন্মতারিখের সঙ্গে এইচএসসি (HSC) সার্টিফিকেটের জন্মতারিখ না মিললে কী করব?")
        self.assertEqual((by_id[106]["en"], by_id[106]["bn"]), ("What are the full meanings of SSC, HSC, JSC and PSC?", "SSC, HSC, JSC এবং PSC-এর পূর্ণরূপ কী?"))

    def test_trigger(self):
        for q in ["Education all questions", "education er all questions", "educational certificate question list",
                  "শিক্ষা সকল প্রশ্ন", "শিক্ষা সনদের সব প্রশ্ন"]:
            self.assertTrue(edu_faq.is_all_questions_query(q), q)
        for q in ["Online GD all questions", "driving licence all question", "শিক্ষানবিশ লাইসেন্সের সব প্রশ্ন",
                  "How can I correct my name on an SSC certificate?"]:
            self.assertFalse(edu_faq.is_all_questions_query(q), q)

    def test_english_and_bangla_lists(self):
        en = edu_faq.respond_all_questions("Education all questions", "en")
        self.assertEqual(en["language"], "en")
        self.assertEqual(sum(1 for l in en["answer"].splitlines() if l[:1].isdigit()), 106)
        self.assertIn("*Father's Name Correction*\n66. How can I correct my father's name on my PSC certificate?", en["answer"])
        bn = edu_faq.respond_all_questions("শিক্ষা সকল প্রশ্ন", "bn")
        self.assertEqual(bn["language"], "bn")
        self.assertEqual(sum(1 for l in bn["answer"].splitlines() if l[:1].isdigit()), 106)
        self.assertIn("**সাধারণ তথ্য (Basic Information)**", bn["answer"])
        self.assertIn("*বাবার নাম সংশোধন*\n66. পিএসসি (PSC)", bn["answer"])
        self.assertNotIn("শীঘ্রই", bn["answer"])


class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_routing(self):
        r = self.ask("Education all questions", self.ctx)
        self.assertEqual((r.get("edu_faq"), r["answer_language"]), ({"kind": "all_questions"}, "en"))
        r = self.ask("শিক্ষা সকল প্রশ্ন", self.ctx)
        self.assertEqual((r.get("edu_faq"), r["answer_language"]), ({"kind": "all_questions"}, "bn"))
        self.assertIn("gd_faq", self.ask("Online GD all questions", self.ctx))
        self.assertIn("dl_faq", self.ask("driving licence all question", self.ctx))
        # a specific education question is answered by the Education FAQ matcher, not the list
        self.assertEqual(self.ask("amar SSC certificate e nam vul", self.ctx)["edu_faq"]["faq_ids"], [36])


if __name__ == "__main__":
    unittest.main()
