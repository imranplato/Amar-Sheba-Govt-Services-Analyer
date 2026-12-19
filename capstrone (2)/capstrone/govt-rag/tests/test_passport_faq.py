# -*- coding: utf-8 -*-
"""Passport FAQ matcher (app/retrieval/passport_faq.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import passport_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "passport_faq" / "passport_faq_100.json").read_text(encoding="utf-8"))
ANS = json.loads((ROOT / "data" / "passport_faq" / "answers.json").read_text(encoding="utf-8"))["answers"]


def ask(q):
    return passport_faq.respond(q) or passport_faq.respond(q, strength="weak")


class TestDataset(unittest.TestCase):
    def test_owner_answers_verbatim(self):
        self.assertEqual(sorted(f["id"] for f in DOC["faqs"]), list(range(1, 101)))
        for f in DOC["faqs"]:
            self.assertTrue(f["answer_en"].endswith(ANS[str(f["id"])]["en"]), f["id"])
            self.assertTrue(f["answer_bn"].endswith(ANS[str(f["id"])]["bn"]), f["id"])


class TestMatcher(unittest.TestCase):
    def test_original_questions_both_languages(self):
        for f in DOC["faqs"]:
            for lang in ("en", "bn"):
                r = ask(f["question_" + lang])
                self.assertEqual((r["kind"], r["faq_ids"], r["language"]), ("answer", [f["id"]], lang), f["question_" + lang])

    def test_eval_set(self):
        import passport_faq_eval_set as es
        from app.evaluation.run_passport_faq_eval import verdict
        for cat, items in es.CATEGORIES.items():
            for q, exp in items:
                r = ask(q)
                ok, _ = verdict(r, exp)
                self.assertTrue(ok, (cat, q, exp, r and (r["kind"], r["faq_ids"])))
                if cat in es.LANG_OF and r is not None:
                    self.assertEqual(r["language"], es.LANG_OF[cat], q)

    def test_fee_and_delivery_selection(self):
        self.assertEqual(ask("48 page 5 bochorer passport er fee koto?")["faq_ids"], [41])
        self.assertEqual(ask("64 page 10 bochorer passport er dam koto?")["faq_ids"], [44])
        r = ask("passport er fee koto?")
        self.assertEqual((r["kind"], sorted(r["faq_ids"])), ("clarify", [41, 42, 43, 44]))
        r = ask("ami bidesh theke passport apply korbo, fee koto?")
        self.assertEqual((r["kind"], sorted(r["faq_ids"])), ("clarify", [46, 47]))
        self.assertEqual(ask("10 bochorer passport regular delivery koto dine pabo?")["faq_ids"], [38])
        r = ask("passport koto dine pabo?")
        self.assertEqual((r["kind"], r["faq_ids"]), ("clarify", [38, 39, 40]))

    def test_ages(self):
        self.assertEqual(ask("amar bacchar boyosh 5 bochor, ki photo lagbe?")["faq_ids"], [61])
        self.assertEqual(ask("amar boyosh 19, NID chara passport korte parbo?")["faq_ids"], [63])
        self.assertEqual(ask("Do I need to pay more to correct a 10 year old passport?")["faq_ids"], [93])

    def test_banglish_gets_bangla_answer(self):
        r = ask("E passport kivabe apply korbo?")
        self.assertEqual((r["faq_ids"], r["language"]), ([1], "bn"))
        self.assertIn(ANS["1"]["bn"], r["answer"])

    def test_not_passport(self):
        for q in ["How do I renew my driving license?", "How to correct my NID name?", "What is the income tax return deadline?"]:
            r = ask(q)
            self.assertTrue(r is None or r["kind"] != "answer", q)


if __name__ == "__main__":
    unittest.main()
