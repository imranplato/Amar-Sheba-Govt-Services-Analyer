# -*- coding: utf-8 -*-
"""The Passport question bank (100 questions, 11 segments) and its "all questions" list."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import passport_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "passport_faq" / "questions.json").read_text(encoding="utf-8"))


class TestPassportQuestionBank(unittest.TestCase):
    def test_100_questions_11_segments(self):
        qs = {q["id"]: q for c in DOC["categories"] for q in c["questions"]}
        self.assertEqual(sorted(qs), list(range(1, 101)))
        self.assertEqual([c["code"] for c in DOC["categories"]], [str(i) for i in range(1, 12)])
        self.assertEqual(qs[1]["bn"], "বাংলাদেশের ই-পাসপোর্ট আবেদনের প্রধান পাঁচটি ধাপ কী কী?")
        self.assertEqual(qs[100]["bn"], "পাসপোর্টের তথ্য কি এনআইডি থেকে ভিন্ন কিছুতে পরিবর্তন করা যায়?")
        self.assertEqual(DOC["categories"][0]["title_bn"], "সেগমেন্ট 1: আবেদনের প্রাথমিক বিষয় ও অনলাইন অ্যাকাউন্ট (Q001–Q011)")

    def test_trigger(self):
        for q in ["passport all questions", "Passport all question", "e-passport all questions", "passport er sob prosno",
                  "passport er sob proshno dekhao", "pasport all questions", "পাসপোর্টের সব প্রশ্ন", "পাসপোর্ট সকল প্রশ্ন",
                  "ই-পাসপোর্টের প্রশ্নগুলো দেখাও"]:
            self.assertTrue(passport_faq.is_all_questions_query(q), q)
        for q in ["income tax all questions", "Education all questions", "How do I renew my passport?", "passport fee koto?"]:
            self.assertFalse(passport_faq.is_all_questions_query(q), q)

    def test_list_languages(self):
        for q, lang in [("পাসপোর্টের সব প্রশ্ন", "bn"), ("passport er sob prosno", "bn"), ("passport all questions", "en")]:
            r = passport_faq.respond_all_questions(q)
            self.assertEqual(r["language"], lang, q)
            self.assertEqual(sum(1 for l in r["answer"].splitlines() if l.startswith("Q")), 100)
            if lang == "bn":
                self.assertIn("**সেগমেন্ট 1: আবেদনের প্রাথমিক বিষয় ও অনলাইন অ্যাকাউন্ট (Q001–Q011)**\n"
                              "Q001. বাংলাদেশের ই-পাসপোর্ট আবেদনের প্রধান পাঁচটি ধাপ কী কী?", r["answer"])
            else:
                self.assertIn("Q001. What are the five main steps to apply for a Bangladesh e-Passport?", r["answer"])
                self.assertIn("Q100. Can I change my passport information to something different from my NID?", r["answer"])

    def test_answers_both_languages(self):
        ans = json.loads((ROOT / "data" / "passport_faq" / "answers.json").read_text(encoding="utf-8"))["answers"]
        self.assertEqual(sorted(int(k) for k in ans), list(range(1, 101)))
        for k, a in ans.items():
            self.assertTrue(a.get("en") and a.get("bn"), k)
        self.assertTrue(ans["77"]["en"].startswith("1) Check the correction eligibility rules"))
        self.assertTrue(ans["77"]["en"].endswith("7) submit at the passport office and complete biometric enrolment."))


class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_routing(self):
        for q, lang in [("passport all questions", "en"), ("পাসপোর্টের সব প্রশ্ন", "bn"), ("passport er sob prosno", "bn")]:
            r = self.ask(q, self.ctx)
            self.assertEqual((r.get("passport_faq"), r["answer_language"]), ({"kind": "all_questions"}, lang), q)
        self.assertIn("tax_faq", self.ask("income tax all questions", self.ctx))
        self.assertIn("edu_faq", self.ask("Education all questions", self.ctx))
        self.assertIn("gd_faq", self.ask("Online GD all questions", self.ctx))
        self.assertIn("dl_faq", self.ask("driving license all questions", self.ctx))


if __name__ == "__main__":
    unittest.main()
