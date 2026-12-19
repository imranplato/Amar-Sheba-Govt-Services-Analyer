# -*- coding: utf-8 -*-
"""Land Services FAQ matcher (app/retrieval/land_faq.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import land_faq  # noqa: E402

DOC = json.loads((ROOT / "data" / "land_faq" / "land_faq_50.json").read_text(encoding="utf-8"))
ANS = json.loads((ROOT / "data" / "land_faq" / "answers.json").read_text(encoding="utf-8"))["answers"]


class TestDataset(unittest.TestCase):
    def test_owner_answers_verbatim(self):
        self.assertEqual(sorted(f["id"] for f in DOC["faqs"]), list(range(1, 51)))
        for f in DOC["faqs"]:
            self.assertTrue(f["answer_en"].endswith(ANS[str(f["id"])]["en"]), f["id"])
            self.assertTrue(f["answer_bn"].endswith(ANS[str(f["id"])]["bn"]), f["id"])


class TestMatcher(unittest.TestCase):
    def test_original_questions_and_owner_headings(self):
        for f in DOC["faqs"]:
            for lang in ("en", "bn"):
                for q in {f["question_" + lang], ANS[str(f["id"])]["question_" + lang]}:
                    r = land_faq.respond(q)
                    self.assertEqual((r["kind"], r["faq_ids"], r["language"]), ("answer", [f["id"]], lang), q)

    def test_eval_and_blind_sets(self):
        import land_faq_blind_set as bs
        import land_faq_eval_set as es
        from app.evaluation.run_land_faq_eval import verdict
        for ds in (es, bs):
            for cat, items in ds.CATEGORIES.items():
                for q, exp in items:
                    r = land_faq.respond(q)
                    ok, _ = verdict(r, exp)
                    self.assertTrue(ok, (cat, q, exp, r and (r["kind"], r["faq_ids"])))
                    if cat in ds.LANG_OF and r is not None:
                        self.assertEqual(r["language"], ds.LANG_OF[cat], q)

    def test_same_keyword_different_intent(self):
        for q, fid in [("What is mutation?", 2), ("Mutation fee?", 4), ("How long does mutation take?", 5),
                       ("Mutation documents?", 3), ("Mutation status?", 6)]:
            self.assertEqual(land_faq.respond(q)["faq_ids"], [fid], q)

    def test_owner_examples(self):
        for q in ["নামজারি করতে কত টাকা লাগে?", "Namjari korte koto taka lagbe?", "How much does land mutation cost?", "Mutation fee koto?",
                  "Jomir namjari korar khoroch koto?"]:
            self.assertEqual(land_faq.respond(q)["faq_ids"], [4], q)
        for q in ["জমির খাজনা কীভাবে দেব?", "How can I pay land tax?", "Khajna online e kivabe dibo?", "Land development tax payment process"]:
            self.assertEqual(land_faq.respond(q)["faq_ids"], [19], q)

    def test_bare_topic_asks_back(self):
        self.assertEqual(land_faq.respond("namjari")["kind"], "clarify")


if __name__ == "__main__":
    unittest.main()
