# -*- coding: utf-8 -*-
"""Regression tests for the Online GD FAQ intent matcher (app/retrieval/gd_faq.py).
Offline, character n-gram semantic layer; app/evaluation/run_gd_faq_eval.py has the full report."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from app.retrieval import gd_faq  # noqa: E402
from app.retrieval.gd_faq import GdFaqMatcher  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.gd_faq_blind_set import BLIND  # noqa: E402
from tests.gd_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, EMERGENCY, MULTI, NEGATIVE_OTHER, NO_GD_CONTEXT, PARAPHRASES,
)

GD = ROOT / "data" / "online_gd_faq"
ANSWER_KINDS = ("answer", "partial", "multi")


def _match(m, q):
    qa = analyze_query(q)
    return m.match(q, qa.likely_services, qa.language)


def _load(name):
    return json.loads((GD / name).read_text(encoding="utf-8"))


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = _load("gd_faq_120.json")
        cls.faqs = {f["id"]: f for f in cls.doc["faqs"]}

    def test_121_questions_12_segments_both_languages(self):
        self.assertEqual(sorted(self.faqs), list(range(1, 122)))
        self.assertEqual([c["code"] for c in self.doc["categories"]], [str(i) for i in range(1, 13)])
        for f in self.faqs.values():
            for k in ("question_en", "question_bn", "answer_en", "answer_bn"):
                self.assertTrue(f[k].strip(), (f["id"], k))

    def test_question_bank_unchanged(self):
        for c in _load("questions_120.json")["categories"]:
            for q in c["questions"]:
                self.assertEqual(self.faqs[q["id"]]["question_en"], q["en"])
                self.assertEqual(self.faqs[q["id"]]["question_bn"], q["bn"])

    def test_english_answers_verbatim_and_updated_q1_q41(self):
        en = _load("answers_en.json")
        for qid, f in self.faqs.items():
            self.assertEqual(f["answer_en"], f"**{f['question_en']}**\n\n{en[str(qid)]}")
        self.assertIn("Step 12: Collect and Save the GD Copy", self.faqs[1]["answer_en"])
        self.assertIn("13. Download and save the GD copy when it becomes available.", self.faqs[41]["answer_en"])
        superseded = _load("answers_en_superseded.json")
        self.assertEqual(sorted(superseded), ["1", "41"])
        self.assertNotIn(superseded["1"], self.faqs[1]["answer_en"])

    def test_bangla_answers_paired_by_meaning(self):
        bn = _load("answers_bn.json")
        pairs = {int(k): v for k, v in self.doc["bn_paired_by_meaning"].items()}
        self.assertEqual(pairs, {40: 81, 69: 91, 72: 71, 90: 19, 94: 70})
        for qid, f in self.faqs.items():
            if qid in self.doc["bn_missing"]:
                self.assertIn("ইংরেজি উত্তর", f["answer_bn"])
                continue
            src = pairs.get(qid, qid)
            self.assertEqual(f["answer_bn"], f"**{f['question_bn']}**\n\n{bn[str(src)]}", qid)
        # Q90 (change mobile number) now carries the Bangla mobile-number answer, Q19 (password) does not
        self.assertIn("মোবাইল নম্বর পরিবর্তন", self.faqs[90]["answer_bn"])
        self.assertIn("ধাপ ১২", self.faqs[1]["answer_bn"])
        self.assertEqual(sorted(self.doc["bn_missing"]), [19, 101, 119])


class TestMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = GdFaqMatcher()

    def test_every_original_question_matches_itself(self):
        no_ctx = set(NO_GD_CONTEXT)
        for fid, f in self.m.faqs.items():
            for lang in ("en", "bn"):
                q = f["question_" + lang]
                if q in no_ctx:
                    continue
                r = _match(self.m, q)
                self.assertEqual((r.kind, r.faq_ids), ("answer", [fid]), f"Q{fid} {lang}")

    def test_paraphrases(self):
        total = correct = wrong = 0
        for fid, cases in PARAPHRASES.items():
            for _tag, q in cases:
                r = _match(self.m, q)
                total += 1
                if r.kind in ANSWER_KINDS:
                    correct += r.faq_ids[0] == fid
                    wrong += r.faq_ids[0] != fid
        self.assertGreaterEqual(correct / total, 0.97, f"{correct}/{total}")
        self.assertEqual(wrong, 0)

    def test_project_owner_examples(self):
        for q in ["আমি অনলাইনে জিডি করতে চাই, কীভাবে করব?", "Online GD kivabe korbo?", "How can I file an Online GD?",
                  "জিডি করার সম্পূর্ণ নিয়ম কী?", "What is the process of filing a general diary online?"]:
            self.assertEqual(_match(self.m, q).faq_ids, [1], q)
        for q in ["পাসপোর্ট হারালে কি জিডি করা যায়?", "Passport hariye gele ki korbo?", "I lost my passport. How do I report it?",
                  "পাসপোর্ট হারানোর পর অনলাইনে অভিযোগ করব কীভাবে?"]:
            self.assertEqual(_match(self.m, q).faq_ids, [53], q)

    def test_q121_full_meaning_of_gd(self):
        for q in ["GD er full meaning ki", "what is the full meaning of GD?", "জিডির পূর্ণরূপ কী?", "GD full form"]:
            self.assertEqual(_match(self.m, q).faq_ids, [121], q)
        self.assertEqual(_match(self.m, "What is a GD?").faq_ids, [2])
        self.assertTrue(gd_faq.respond("GD er full meaning ki", [], "banglish")["answer"]
                        .endswith("সাধারণ ডায়েরি বা General Diary (GD)"))
        self.assertTrue(gd_faq.respond("what is the full meaning of GD?", [], "en")["answer"]
                        .endswith("General Diary (GD)"))

    def test_lookalikes(self):
        for q, exp in CONFUSABLE:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [exp]), q)

    def test_multi_intent(self):
        for q, exp in MULTI:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("multi", exp), q)

    def test_ambiguous(self):
        for q in AMBIGUOUS:
            self.assertIn(_match(self.m, q).kind, ("clarify", "menu"), q)

    def test_no_false_positives(self):
        for q in NEGATIVE_OTHER:
            self.assertNotIn(_match(self.m, q).kind, ANSWER_KINDS, q)

    def test_blind_set_never_wrong_beyond_known_case(self):
        wrong = []
        for _lang, q, fid in BLIND:
            r = _match(self.m, q)
            if r.kind in ANSWER_KINDS and r.faq_ids[0] != fid:
                wrong.append(q)
        # one known disagreement: "details for lost PHONE gd" gets the lost-phone answer (Q54) instead of Q108
        self.assertLessEqual(len(wrong), 1, wrong)


class TestEmergency(unittest.TestCase):
    def test_emergencies_carry_999_guidance(self):
        for q, exp in EMERGENCY + [("Someone is attacking me right now!", None), ("আমাকে কেউ মারধর করছে, বাঁচান", None)]:
            qa = analyze_query(q)
            r = gd_faq.respond(q, qa.likely_services, qa.language)
            self.assertIsNotNone(r, q)
            self.assertTrue("999" in r["answer"] or "৯৯৯" in r["answer"], q)
            if exp:
                self.assertEqual(r["faq_ids"], [exp], q)

    def test_answer_language(self):
        self.assertEqual(gd_faq.respond("online gd kivabe korbo?", [], "banglish")["language"], "bn")
        self.assertEqual(gd_faq.respond("How do I check my online GD status?", [], "en")["language"], "en")
        self.assertEqual(gd_faq.respond("জিডির স্ট্যাটাস কীভাবে দেখব?", [], "bn")["language"], "bn")
        self.assertEqual(gd_faq.respond("online gd এর status কীভাবে দেখব?", [], "mixed")["language"], "bn")


class TestPipelineRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def _who(self, q):
        r = self.ask(q, self.ctx)
        for k in ("gd_faq", "dl_faq", "nid_faq"):
            if k in r:
                return k, r[k].get("faq_ids"), r
        return None, None, r

    def test_gd_answers(self):
        self.assertEqual(self._who("what is the process of online gd")[:2], ("gd_faq", [1]))
        k, ids, r = self._who("Passport hariye gele ki korbo?")
        self.assertEqual((k, ids, r["answer_language"]), ("gd_faq", [53], "bn"))

    def test_gd_mention_wins_over_driving_license(self):
        self.assertEqual(self._who("I lost my driving license, how do I file a GD?")[:2], ("gd_faq", [57]))

    def test_nid_and_driving_license_unchanged(self):
        self.assertEqual(self._who("ami jodi amar driving license haray feli?")[:2], ("dl_faq", [72]))
        self.assertEqual(self._who("Amar NID card er chobi kivabe change korbo?")[:2], ("nid_faq", [77]))
        self.assertEqual(self._who("Can I apply for a driving license if I do not have an NID card?")[:2], ("dl_faq", [24]))

    def test_unmatched_falls_back_to_rag(self):
        k, _ids, r = self._who("How do I apply for an e-passport?")
        self.assertIsNone(k)
        self.assertTrue(r["answer"])

    def test_emergency_never_gets_which_service(self):
        k, ids, r = self._who("Someone is attacking me right now!")
        self.assertEqual(k, "gd_faq")
        self.assertIn("999", r["answer"])


if __name__ == "__main__":
    unittest.main()
