# -*- coding: utf-8 -*-
"""Regression tests for the driving-license FAQ intent matcher
(app/retrieval/dl_faq.py). Offline, character n-gram semantic layer; see
app/evaluation/run_dl_faq_eval.py for the full report."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval.dl_faq import DlFaqMatcher, mentions_driving_license  # noqa: E402
from app.retrieval.nid_faq import NidFaqMatcher  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from app.retrieval import dl_faq  # noqa: E402
from tests.dl_faq_blind_set import BLIND  # noqa: E402
from tests.dl_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, MULTI, NEGATIVE_DL_OUT_OF_SCOPE, NEGATIVE_NON_DL, NO_DL_CONTEXT, PARAPHRASES,
)

DL = ROOT / "data" / "driving_license_faq"
ANSWER_KINDS = ("answer", "partial", "multi")
EXISTING_IDS = {1, 11, 21, 31, 41, 51, 61, 62, 71, 72, 81, 82, 91, 92, 97, 98}
REPLACED_IDS = {1, 98}       # owner supplied a new active answer (source/answers_replacements.json)


def _match(m, q):
    qa = analyze_query(q)
    return m.match(q, qa.likely_services, qa.language)


def _load(name):
    return json.loads((DL / name).read_text(encoding="utf-8"))


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = _load("dl_faq_100.json")
        cls.faqs = {f["id"]: f for f in cls.doc["faqs"]}

    def test_100_questions_with_answers_in_both_languages(self):
        self.assertEqual(sorted(self.faqs), list(range(1, 102)))
        for f in self.faqs.values():
            for k in ("question_en", "question_bn", "answer_en", "answer_bn"):
                self.assertTrue(f[k].strip(), (f["id"], k))
        self.assertEqual(sum(len(c["question_ids"]) for c in self.doc["categories"]), 101)

    def test_question_bank_unchanged(self):
        bank = _load("questions_100.json")
        for c in bank["categories"]:
            for q in c["questions"]:
                self.assertEqual(self.faqs[q["id"]]["question_en"], q["en"])
                self.assertEqual(self.faqs[q["id"]]["question_bn"], q["bn"])

    def test_existing_16_answers_kept_verbatim(self):
        from app.generation.direct import _DRIVING_LICENSE_GAP_ANSWERS as live
        snapshot = _load("source/answers_existing_16.json")
        bank = {q["id"]: q for c in _load("questions_100.json")["categories"] for q in c["questions"]}
        self.assertEqual({i for i, q in bank.items() if q.get("existing_answer_key")}, EXISTING_IDS)
        for qid in EXISTING_IDS - REPLACED_IDS:
            key = bank[qid]["existing_answer_key"]
            for lang in ("en", "bn"):
                self.assertEqual(self.faqs[qid][f"answer_{lang}"], live[key][lang], (qid, lang))
                self.assertEqual(snapshot[key][lang], live[key][lang], (qid, lang))

    def test_newer_alternatives_for_existing_questions_stay_inactive(self):
        new = {lang: _load(f"answers_{lang}.json") for lang in ("en", "bn")}
        overlap = {1, 21, 31, 41, 51, 61, 62, 71, 72, 81, 82, 91, 92, 97, 98}   # Q1: its old answer, replaced by the owner's
        self.assertEqual({int(k) for k in self.doc["inactive_alternatives"]}, overlap)
        for qid in overlap - REPLACED_IDS:
            for lang in ("en", "bn"):
                self.assertIn(str(qid), new[lang])                               # still stored ...
                self.assertNotIn(new[lang][str(qid)], self.faqs[qid][f"answer_{lang}"])  # ... but not served

    def test_replaced_answers(self):
        reps = _load("source/answers_replacements.json")
        for qid in REPLACED_IDS:
            for lang in ("en", "bn"):
                f, rep = self.faqs[qid], reps[str(qid)]
                if "file_" + lang in rep:   # the owner's answer file, with its own title as heading
                    expected = (DL / "source" / rep["file_" + lang]).read_text(encoding="utf-8").strip()
                else:
                    expected = f"**{f['question_' + lang]}**\n\n{rep[lang]}"
                self.assertEqual(f[f"answer_{lang}"], expected, (qid, lang))
        self.assertTrue(self.faqs[1]["answer_en"].startswith("**Complete Process of Getting a Driving License in Bangladesh**"))
        self.assertTrue(self.faqs[1]["answer_bn"].startswith("**ড্রাইভিং লাইসেন্স পাওয়ার সম্পূর্ণ প্রক্রিয়া**"))
        for q, lang in [("How to apply for driving License", "en"), ("i want create driving license", "en"),
                        ("complete Process of Driving License", "en"), ("driving license kivabe korbo?", "bn")]:
            r = dl_faq.respond(q, analyze_query(q).likely_services, analyze_query(q).language)
            self.assertEqual((r["kind"], r["faq_ids"], r["language"]), ("answer", [1], lang), q)

    def test_new_answers_are_the_supplied_text(self):
        new = {lang: _load(f"answers_{lang}.json") for lang in ("en", "bn")}
        for qid, f in self.faqs.items():
            if qid in EXISTING_IDS or qid in REPLACED_IDS:
                continue
            for lang in ("en", "bn"):
                self.assertEqual(f[f"answer_{lang}"], f"**{f['question_' + lang]}**\n\n{new[lang][str(qid)]}", (qid, lang))

    def test_q13_to_16_use_the_first_batch_and_q17_to_20_the_corrected_batch(self):
        from scripts.parse_dl_answers import parse, parse_combined
        bn1 = {lbl: body for lbl, _q, body in parse([DL / "source" / "answers_bn_batch1.txt"])}
        batch2 = {lbl: body for lbl, _q, body in parse_combined([DL / "source" / "answers_combined_batch2.txt"], "en")}
        batch3 = {lbl: body for lbl, _q, body in parse_combined([DL / "source" / "answers_combined_batch3.txt"], "en")}
        # batch 1 labels the learner questions 13-16 as "17-20" (see parse_dl_answers.py)
        for qid, label in zip((13, 14, 15, 16), (17, 18, 19, 20)):
            self.assertIn(bn1[label], self.faqs[qid]["answer_bn"])
            self.assertNotIn(batch2[label], self.faqs[qid]["answer_en"])   # second versions unused
        for qid in (17, 18, 19, 20):
            self.assertIn(batch3[qid], self.faqs[qid]["answer_en"])


class TestMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = DlFaqMatcher()

    def test_every_original_question_matches_itself(self):
        no_ctx = set(NO_DL_CONTEXT)
        for fid, f in self.m.faqs.items():
            for lang in ("en", "bn"):
                q = f["question_" + lang]
                if q in no_ctx:
                    continue
                r = _match(self.m, q)
                self.assertEqual((r.kind, r.faq_ids), ("answer", [fid]), f"Q{fid} {lang}")

    def test_bank_questions_without_any_service_are_left_alone(self):
        for q in NO_DL_CONTEXT:
            self.assertIsNone(_match(self.m, q).kind, q)

    def test_paraphrases(self):
        total = correct = wrong = 0
        for fid, cases in PARAPHRASES.items():
            for _tag, q in cases:
                r = _match(self.m, q)
                total += 1
                if r.kind in ANSWER_KINDS:
                    if r.faq_ids[0] == fid:
                        correct += 1
                    else:
                        wrong += 1
        self.assertGreaterEqual(correct / total, 0.95, f"paraphrase accuracy {correct}/{total}")
        self.assertLessEqual(wrong, 2, f"{wrong} paraphrases answered with the wrong FAQ")

    def test_blind_set_never_answers_with_the_wrong_faq(self):
        for _lang, q, fid in BLIND:
            r = _match(self.m, q)
            if r.kind in ANSWER_KINDS:
                self.assertEqual(r.faq_ids[0], fid, q)

    def test_renewal_examples_from_the_spec(self):
        for q in ["How can I renew my driving license?", "ড্রাইভিং লাইসেন্স নবায়ন করব কীভাবে?",
                  "Driving license renew korbo kivabe?", "License er meyad sesh, ekhon ki korbo?"]:
            self.assertEqual((_match(self.m, q).kind, _match(self.m, q).faq_ids), ("answer", [71]), q)

    def test_lookalike_questions(self):
        for q, exp in CONFUSABLE:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [exp]), q)

    def test_multi_intent(self):
        for q, exp in MULTI:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("multi", exp), q)

    def test_ambiguous_queries_get_clarification_or_menu(self):
        for q in AMBIGUOUS:
            self.assertIn(_match(self.m, q).kind, ("clarify", "menu"), q)

    def test_no_false_positives(self):
        for q in NEGATIVE_NON_DL + NEGATIVE_DL_OUT_OF_SCOPE:
            r = _match(self.m, q)
            self.assertNotIn(r.kind, ANSWER_KINDS, f"{q!r} answered with {r.faq_ids}")

    def test_q101_portal_password(self):
        for q in ["What should I do if I forget my driving license portal password?",
                  "ড্রাইভিং লাইসেন্স পোর্টালের পাসওয়ার্ড ভুলে গেলে কী করব?",
                  "BSP er password vule gechi", "brta portal e login korte parchi na", "driving license portal er OTP ashe na"]:
            self.assertEqual((_match(self.m, q).kind, _match(self.m, q).faq_ids), ("answer", [101]), q)
        # the NID portal's forgotten password is still the NID FAQ's question
        self.assertFalse(mentions_driving_license("NID account er password vule gechi", analyze_query("NID account er password vule gechi").likely_services))

    def test_banglish_lost_license_not_read_as_fail(self):
        # "haray feli" = lose; the spelling corrector once turned "feli" into "fail"
        for q in ["ami jodi amar driving license haray feli?", "driving license haraye feli ki korbo",
                  "amar license hariye felechi", "ড্রাইভিং লাইসেন্স হারিয়ে ফেললে কী করব?"]:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [72]), q)

    def test_exam_date_change_and_bring_forward(self):
        for q in ["driving license er exam date ki vabe change korbo?", "ড্রাইভিং লাইসেন্সের পরীক্ষার তারিখ কীভাবে পরিবর্তন করব?",
                  "How can I change my driving license exam date?", "driving test er tarikh bodlate chai"]:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [98]), q)
        for q in ["driving license er exam date ki vabe agay anbo", "ড্রাইভিং লাইসেন্সের পরীক্ষার তারিখ কীভাবে এগিয়ে আনব?",
                  "How can I bring my driving license exam date forward?", "driving test er date agiye ante chai"]:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [97]), q)

    def test_how_to_apply_banglish_two_word_ki_vabe(self):
        # "ki vabe" written as two words used to leave "vabe" unexplained -> topic menu
        for q in ["Driving license er jonno ki vabe apply korbo?", "Bangladeshe driving License ki vabe apply korbo?",
                  "driving license ki bhabe korbo?", "ড্রাইভিং লাইসেন্সের জন্য কীভাবে আবেদন করব?"]:
            r = _match(self.m, q)
            self.assertEqual((r.kind, r.faq_ids), ("answer", [1]), q)

    def test_typos(self):
        for q, exp in [("how to renew driving lisence", 71), ("motorcyle license documents", 32),
                       ("driving license writen test questions type", 52), ("reshedule driving test date", 98)]:
            self.assertEqual(_match(self.m, q).faq_ids, [exp], q)

    def test_answer_language(self):
        from app.retrieval.dl_faq import respond
        self.assertEqual(respond("How do I renew my driving license?", ["driving_license"], "en")["language"], "en")
        self.assertEqual(respond("ড্রাইভিং লাইসেন্স নবায়ন করব কীভাবে?", ["driving_license"], "bn")["language"], "bn")
        r = respond("driving license renew korbo kivabe?", ["driving_license"], "banglish")
        self.assertEqual(r["language"], "bn")
        self.assertEqual(r["answer"], self.m.faqs[71]["answer_bn"])
        self.assertEqual(respond("driving license haraye feli", ["driving_license"], "en")["language"], "bn")
        r = respond("Can I pay the driving license fee through bKash?", ["driving_license"], "en")
        self.assertEqual(r["answer"], self.m.faqs[43]["answer_en"])

    def test_menu_lists_all_100(self):
        self.assertEqual(_match(self.m, "driving license").kind, "menu")
        menu = self.m.format_menu("bn")
        self.assertIn("101. ", menu)
        self.assertIn("**শিক্ষানবিশ ড্রাইভিং লাইসেন্স**", menu)


class TestNidSeparation(unittest.TestCase):
    def test_dl_questions_mentioning_nid_belong_to_dl(self):
        for q in ["Can I apply for a driving license if I do not have an NID card?",
                  "জাতীয় পরিচয়পত্র (NID) না থাকলে কি ড্রাইভিং লাইসেন্সের জন্য আবেদন করতে পারব?",
                  "My NID information does not match my driving license application"]:
            self.assertTrue(mentions_driving_license(q, analyze_query(q).likely_services), q)

    def test_nid_questions_are_not_driving_license_questions(self):
        for q in ["How do I apply for a new NID?", "NID card hariye geche ki korbo", "এনআইডি সংশোধন কীভাবে করব?",
                  "trade license renew korbo kivabe"]:
            self.assertFalse(mentions_driving_license(q, analyze_query(q).likely_services), q)

    def test_nid_matcher_still_answers_nid_questions(self):
        nid = NidFaqMatcher()
        r = _match(nid, "Amar NID card er chobi kivabe change korbo?")
        self.assertEqual((r.kind, r.faq_ids), ("answer", [77]))


class TestPipelineIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def test_dl_answer_returned_by_pipeline(self):
        r = self.ask("Driving license renew korbo kivabe?", self.ctx)
        self.assertEqual(r["dl_faq"]["faq_ids"], [71])
        self.assertIn("নবায়ন", r["answer"])          # Banglish question -> Bangla answer
        self.assertNotIn("nid_faq", r)

    def test_dl_question_mentioning_nid_not_taken_by_nid_matcher(self):
        r = self.ask("Can I apply for a driving license if I do not have an NID card?", self.ctx)
        self.assertEqual(r["dl_faq"]["faq_ids"], [24])
        self.assertNotIn("nid_faq", r)

    def test_nid_still_works_through_pipeline(self):
        r = self.ask("Amar NID card er chobi kivabe change korbo?", self.ctx)
        self.assertEqual(r["nid_faq"]["faq_ids"], [77])
        self.assertNotIn("dl_faq", r)

    def test_all_questions_list(self):
        r = self.ask("driving licence all question", self.ctx)
        self.assertIn("101. ", r["answer"])

    def test_personal_data_refusal_still_applies(self):
        r = self.ask("My driving license number is DK0123456789012, what is my status?", self.ctx)
        self.assertNotIn("dl_faq", r)

    def test_other_services_untouched(self):
        r = self.ask("How do I apply for an e-passport?", self.ctx)
        self.assertNotIn("dl_faq", r)
        self.assertNotIn("nid_faq", r)


if __name__ == "__main__":
    unittest.main()
