# -*- coding: utf-8 -*-
"""The 120-question Online GD bank and the "Online GD all questions" list."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import gd_faq  # noqa: E402

BANK = json.loads((ROOT / "data" / "online_gd_faq" / "questions_120.json").read_text(encoding="utf-8"))


class TestBank(unittest.TestCase):
    def test_121_questions_in_12_segments_both_languages(self):
        self.assertEqual(len(BANK["categories"]), 12)
        qs = [q for c in BANK["categories"] for q in c["questions"]]
        self.assertEqual(sorted(q["id"] for q in qs), list(range(1, 122)))   # Q121 added later, in segment 1
        for q in qs:
            self.assertTrue(q["en"].strip() and q["bn"].strip(), q["id"])
        for c in BANK["categories"]:
            self.assertEqual(len(c["questions"]), 11 if c["code"] == "1" else 10, c["code"])
            self.assertTrue(c["title_en"] and c["title_bn"], c["code"])

    def test_text_as_supplied(self):
        qs = {q["id"]: q for c in BANK["categories"] for q in c["questions"]}
        self.assertEqual(qs[1]["en"], "I want to know the complete process of filing an Online GD in Bangladesh.")
        self.assertEqual(qs[120]["bn"], "অনলাইনে জিডি করতে না পারলে জরুরি পুলিশি সহায়তা কীভাবে পাব?")
        self.assertEqual(BANK["categories"][10]["title_bn"], "হারানো জিনিসপত্র ও ব্যক্তিগত সম্পদ")


class TestAllQuestions(unittest.TestCase):
    def test_requests_recognised(self):
        for q in ["Online GD all questions", "Onlinge GD all questions", "online gd all question", "GD all questions",
                  "অনলাইন জিডির সব প্রশ্ন দেখাও", "জিডি সকল প্রশ্ন", "online gd er sob prosno", "general diary all questions"]:
            self.assertTrue(gd_faq.is_all_questions_query(q), q)

    def test_other_requests_not_taken(self):
        for q in ["driving licence all question", "NID all questions", "How do I file an online GD?", "all questions"]:
            self.assertFalse(gd_faq.is_all_questions_query(q), q)

    def test_list_in_both_languages(self):
        en = gd_faq.respond_all_questions("Online GD all questions", "en")
        self.assertEqual(en["language"], "en")
        self.assertIn("**Emergency Police Number and Assistance**", en["answer"])
        self.assertIn("120. What should I do if I need urgent police assistance but cannot file an Online GD?", en["answer"])
        bn = gd_faq.respond_all_questions("অনলাইন জিডির সব প্রশ্ন", "bn")
        self.assertEqual(bn["language"], "bn")
        self.assertIn("**জরুরি পুলিশ নম্বর ও সহায়তা**", bn["answer"])
        self.assertEqual(gd_faq.respond_all_questions("online gd er sob prosno dekhao", "banglish")["language"], "bn")

    def test_pipeline(self):
        from app.pipeline import build_context, run
        r = run("Onlinge GD all questions", build_context(use_settings=False))
        self.assertEqual(r.get("gd_faq"), {"kind": "all_questions"})
        self.assertIn("120. ", r["answer"])


if __name__ == "__main__":
    unittest.main()
