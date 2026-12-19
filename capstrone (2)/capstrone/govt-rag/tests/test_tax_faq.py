# -*- coding: utf-8 -*-
"""Income Tax FAQ matcher (app/retrieval/tax_faq.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import tax_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "income_tax_faq" / "tax_faq_100.json").read_text(encoding="utf-8"))
ANS = json.loads((ROOT / "data" / "income_tax_faq" / "answers.json").read_text(encoding="utf-8"))["answers"]


def ask(q):
    return tax_faq.respond(q) or tax_faq.respond(q, strength="weak")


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
        import tax_faq_eval_set as es
        from app.evaluation.run_tax_faq_eval import verdict
        for cat, items in es.CATEGORIES.items():
            for q, exp in items:
                r = ask(q)
                ok, _ = verdict(r, exp)
                self.assertTrue(ok, (cat, q, exp, r and (r["kind"], r["faq_ids"])))
                if cat in es.LANG_OF and r is not None:
                    self.assertEqual(r["language"], es.LANG_OF[cat], q)

    def test_banglish_gets_bangla_answer(self):
        r = ask("Aykor return ki?")
        self.assertEqual((r["faq_ids"], r["language"]), ([1], "bn"))
        self.assertIn(ANS["1"]["bn"], r["answer"])

    def test_scenarios(self):
        self.assertEqual(ask("Amar income 17 lakh, tax koto?")["kind"], "need_info")
        self.assertEqual(ask("income 17 lakh, eligible investment 4.3 lakh, rebate koto?")["faq_ids"], [54])
        r = ask("৫০ লক্ষ টাকা আয়ে কত কর?")
        self.assertEqual((r["kind"], set(r["faq_ids"])), ("clarify", {24, 25}))
        self.assertEqual(ask("Dhaka North e 8 mash kaj korechi, Savar e 4 mash. Kon location select korbo?")["faq_ids"], [59])
        self.assertEqual(ask("I worked 4 months in Dhaka North and 8 months in Savar. Which location should I select?")["faq_ids"], [58])

    def test_not_income_tax(self):
        for q in ["How do I pay land development tax?", "জমির খাজনা কীভাবে দেব?", "remove spouse name after divorce",
                  "Can a person who has acquired foreign citizenship retain eligibility for a Bangladeshi NID card?"]:
            r = ask(q)
            self.assertTrue(r is None or r["kind"] not in ("answer", "need_info"), q)


if __name__ == "__main__":
    unittest.main()
