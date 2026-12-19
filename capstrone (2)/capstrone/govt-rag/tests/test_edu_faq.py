# -*- coding: utf-8 -*-
"""Regression tests for the Education Certificate FAQ intent matcher (app/retrieval/edu_faq.py).
Offline, character n-gram semantic layer; app/evaluation/run_edu_faq_eval.py prints the full report."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import edu_faq  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.edu_faq_blind_set import BLIND  # noqa: E402
from tests.edu_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, MIXED, MULTI, NEGATIVE_OTHER, NO_EDU_CONTEXT, PARAPHRASES, TYPOS,
)

EDU = ROOT / "data" / "education_faq"
ANSWER_KINDS = ("answer", "multi", "partial")


def _ask(q):
    qa = analyze_query(q)
    return edu_faq.respond(q, qa.likely_services, qa.language)


def _load(name):
    return json.loads((EDU / name).read_text(encoding="utf-8"))


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = _load("edu_faq_105.json")
        cls.faqs = {f["id"]: f for f in cls.doc["faqs"]}

    def test_105_questions_7_sections_answers_in_both_languages(self):
        # the 105 bank questions + Q106/Q107 (own name on JSC / PSC, owner-supplied, not in the list)
        self.assertEqual(sorted(self.faqs), list(range(1, 111)))
        self.assertEqual(sorted(k for k, f in self.faqs.items() if not f["in_bank"]), [107, 108, 109, 110])
        self.assertEqual([c["code"] for c in self.doc["categories"]], [str(i) for i in range(1, 8)])
        self.assertEqual(self.doc["missing"], {"en": [], "bn": []})
        for f in self.faqs.values():
            for k in ("question_en", "question_bn", "answer_en", "answer_bn"):
                self.assertTrue(f[k].strip(), (f["id"], k))

    def test_question_bank_unchanged(self):
        for c in _load("questions_105.json")["categories"]:
            for q in c["questions"]:
                self.assertEqual(self.faqs[q["id"]]["question_en"], q["en"])
                self.assertEqual(self.faqs[q["id"]]["question_bn"], q["bn"])

    def test_owner_answers_verbatim(self):
        en, bn = _load("answers_en.json"), _load("answers_bn.json")
        self.assertEqual(sorted(int(k) for k in en), self.doc["answers_from_owner"])
        self.assertEqual(sorted(en), sorted(bn))
        for k in en:
            f = self.faqs[int(k)]
            self.assertTrue(f["answer_en"].endswith("\n\n" + en[k]), k)
            self.assertTrue(f["answer_bn"].endswith("\n\n" + bn[k]), k)
        # Q93 (verification vs attestation) and Q98 (English translation) in both languages
        self.assertIn("Certificate verification and certificate attestation are two different processes", self.faqs[93]["answer_en"])
        self.assertIn("যাচাই (Certificate Verification) এবং সত্যায়ন (Certificate Attestation)", self.faqs[93]["answer_bn"])
        self.assertIn("certified English translations may be necessary", self.faqs[98]["answer_en"])
        self.assertIn("অনুমোদিত ইংরেজি অনুবাদ", self.faqs[98]["answer_bn"])
        self.assertIn("https://bdris.gov.bd/", self.faqs[101]["answer_en"])

    def test_knowledge_base_answers_verbatim_and_on_topic(self):
        kb = {c["chunk_id"]: c for c in json.loads((ROOT / "data" / "processed" / "kb_chunks_all.json").read_text(encoding="utf-8"))}
        for f in self.faqs.values():
            src = f["answer_source"]["en"]
            if src.startswith("kb:"):
                recs = [kb[i] for i in src[3:].split(" + ")]
                self.assertTrue(f["answer_en"].endswith("\n\n" + "\n\n".join(c["content_en"] for c in recs)), f["id"])
                self.assertTrue(f["answer_bn"].endswith("\n\n" + "\n\n".join(c["content_bn"] for c in recs)), f["id"])
        # father's / mother's name answers really are about the parent's name (not own name)
        # Q66-69: the owner's father's-name answers; Q70-73: the same text with father -> mother
        for (fid, mid), lvl in zip(((66, 70), (67, 71), (68, 72), (69, 73)), ("PSC", "JSC", "SSC", "HSC")):
            f, m = self.faqs[fid], self.faqs[mid]
            self.assertIn(f"If your father's name is incorrect on your", f["answer_en"])
            self.assertIn(lvl, f["answer_en"])
            self.assertIn("**Step 1 —", f["answer_en"])
            self.assertIn("**ধাপ ১ —", f["answer_bn"])
            self.assertIn("If your mother's name is incorrect on your", m["answer_en"])
            self.assertIn("মায়ের নাম ভুল থাকলে", m["answer_bn"])
            for text in (m["answer_en"], m["answer_bn"]):
                self.assertNotRegex(text.split("\n\n", 1)[1], r"father|Father|বাবার")
            self.assertEqual(m["answer_en"].split("\n\n", 1)[1],
                             f["answer_en"].split("\n\n", 1)[1].replace("father's", "mother's").replace("Father's", "Mother's")
                             .replace("his correct name", "her correct name"))
            self.assertEqual(m["answer_bn"].split("\n\n", 1)[1], f["answer_bn"].split("\n\n", 1)[1].replace("বাবার", "মায়ের"))

    def test_repeated_questions_share_answer(self):
        self.assertEqual(self.faqs[76]["duplicate_of"], 51)
        self.assertEqual(self.faqs[76]["answer_en"], self.faqs[51]["answer_en"].replace(self.faqs[51]["question_en"], self.faqs[76]["question_en"]))


class TestMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = edu_faq.get_matcher()
        cls.canon = staticmethod(lambda i: cls.m.duplicate_of.get(i, i))

    def test_canonical_questions(self):
        for fid, f in self.m.faqs.items():
            langs = ["en"] + (["bn"] if f["question_bn_same_meaning"] else [])
            for lang in langs:
                q = f["question_" + lang]
                if q in NO_EDU_CONTEXT:
                    continue
                r = _ask(q)
                self.assertIsNotNone(r, q)
                self.assertEqual((r["kind"], self.canon(r["faq_ids"][0]), r["language"]), ("answer", self.canon(fid), lang), q)

    def test_project_owner_examples(self):
        for q, lang in [("How can I correct my father's name on my SSC certificate?", "en"),
                        ("আমার এসএসসি সার্টিফিকেটে বাবার নাম ভুল আছে, কীভাবে ঠিক করব?", "bn"),
                        ("Amar SSC certificate e babar naam vul ache, kivabe thik korbo?", "bn"),
                        ("SSC certificate e babar naam vul.", "bn"), ("SSC certificate-e father name wrong, ki korbo?", "bn"),
                        ("এসএসসি সনদে বাবার নাম ভুল এসেছে।", "bn"), ("How do I fix my father's name in my SSC certificate?", "en")]:
            r = _ask(q)
            self.assertEqual((r["kind"], r["faq_ids"], r["language"]), ("answer", [68], lang), q)
        for q in ["Amar certificate e abbur naam bhul ache.", "My father's name is incorrect on my academic certificate."]:
            self.assertEqual(_ask(q)["faq_ids"], [38], q)

    def test_new_phrasings(self):
        total = correct = wrong = 0
        for fid, cases in PARAPHRASES.items():
            for tag, q in cases:
                r = _ask(q)
                total += 1
                if r is not None and r["kind"] in ANSWER_KINDS:
                    good = self.canon(r["faq_ids"][0]) == self.canon(fid)
                    correct += good
                    wrong += not good
                    if good:
                        self.assertEqual(r["language"], "en" if tag == "en" else "bn", q)
        self.assertGreaterEqual(correct / total, 0.97, f"{correct}/{total}")
        self.assertEqual(wrong, 0)

    def test_blind_set_never_wrong(self):
        wrong = []
        correct = 0
        for _lang, q, fid in BLIND:
            r = _ask(q)
            if r is not None and r["kind"] in ANSWER_KINDS:
                if self.canon(r["faq_ids"][0]) == self.canon(fid):
                    correct += 1
                else:
                    wrong.append(q)
        self.assertEqual(wrong, [])
        self.assertGreaterEqual(correct / len(BLIND), 0.95)

    def test_lookalikes_typos_mixed(self):
        for q, exp in CONFUSABLE + TYPOS:
            r = _ask(q)
            self.assertEqual((r and r["kind"], r and self.canon(r["faq_ids"][0])), ("answer", self.canon(exp)), q)
        for q, exp in MIXED:
            r = _ask(q)
            self.assertEqual((r["kind"], r["faq_ids"], r["language"]), ("answer", [exp], "bn"), q)

    def test_multi_intent(self):
        for q, exp in MULTI:
            r = _ask(q)
            self.assertEqual((r["kind"], r["faq_ids"]), ("multi", exp), q)

    def test_ambiguous_and_other_services_get_no_answer(self):
        for q in AMBIGUOUS + NEGATIVE_OTHER + NO_EDU_CONTEXT:
            r = _ask(q)
            self.assertTrue(r is None or r["kind"] not in ANSWER_KINDS, (q, r and r["faq_ids"]))


class TestPipelineRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.pipeline import build_context, run
        cls.ctx, cls.ask = build_context(use_settings=False), staticmethod(run)

    def _who(self, q):
        r = self.ask(q, self.ctx)
        for k in ("edu_faq", "nid_faq", "dl_faq", "gd_faq"):
            if k in r:
                return k, r[k].get("faq_ids"), r
        return None, None, r

    def test_education_answers(self):
        k, ids, r = self._who("Amar SSC certificate e babar naam vul ache, kivabe thik korbo?")
        self.assertEqual((k, ids, r["answer_language"]), ("edu_faq", [68], "bn"))
        k, ids, r = self._who("What is the difference between certificate verification and attestation?")
        self.assertEqual((k, ids, r["answer_language"]), ("edu_faq", [93], "en"))
        self.assertEqual(self._who("Is a General Diary (GD) required to apply for a duplicate certificate?")[:2], ("edu_faq", [24]))

    def test_other_services_unchanged(self):
        self.assertEqual(self._who("Can I file an Online GD for lost educational certificates?")[:2], ("gd_faq", [56]))
        self.assertEqual(self._who("Online GD all questions")[0], "gd_faq")
        self.assertEqual(self._who("ami jodi amar driving license haray feli?")[:2], ("dl_faq", [72]))
        self.assertEqual(self._who("Amar NID card er chobi kivabe change korbo?")[:2], ("nid_faq", [77]))
        self.assertEqual(self._who("NID card ki vabe korbo?")[:2], ("nid_faq", [3]))
        self.assertNotEqual(self._who("Can someone apply for voter/NID registration if their educational certificates contain different names?")[0], "edu_faq")
        for q in NO_EDU_CONTEXT:
            self.assertNotEqual(self._who(q)[0], "edu_faq", q)

    def test_vague_education_question_keeps_the_field_menu(self):
        k, _ids, r = self._who("amar SSC certificate e vul ache")
        self.assertNotEqual(k, "edu_faq")
        self.assertIn("SSC", r["answer"])

    def test_teacher_complete_process_shows_the_stored_record(self):
        # the owner's 19 variations (stored as phrasings) + phrasings that are NOT stored
        m = edu_faq.get_matcher()
        variations = [(q, "en") for q in m.faqs[109]["alt_expressions"]["en"]] + \
                     [(q, "bn") for q in m.faqs[109]["alt_expressions"]["bn"] + m.faqs[109]["alt_expressions"]["banglish"]]
        variations += [("I teach at a college, what is the full procedure to correct a student's certificate?", "en"),
                       ("As a headmaster, how do we apply for a student's name correction?", "en"),
                       ("শিক্ষার্থীর সনদ সংশোধনের পুরো নিয়ম কী? আমি প্রধান শিক্ষক", "bn"),
                       ("ami college er shikkhok, student er sonod correction er niyom ki?", "bn")]
        self.assertEqual(len(variations), 24)   # 9 en (incl. "Certificate correction complete process") + 6 bn + 5 Banglish + 4 unseen
        for q, lang in variations:
            r = self.ask(q, self.ctx)
            self.assertEqual((r.get("edu_faq", {}).get("faq_ids"), r.get("answer_language")), ([109], lang), q)
            self.assertEqual(r["retrieved_ids"], ["qa_74570f2b4b9f"], q)
            self.assertEqual([c["marker"] for c in r["citations"]], ["[E1]"], q)
            self.assertTrue(r["answer"].rstrip().endswith("[E1]"), q)
        en = self.ask("Certificate correction complete process", self.ctx)["answer"]
        for part in ("Stage 1 — Correction application", "Stage 2 — Certificate/document retrieval",
                     "Note: because the application must go through the institution"):
            self.assertIn(part, en)
        self.assertIn("পর্যায় ১ — সংশোধনের আবেদন", self.ask("Ami teacher. Student er certificate kivabe correction korbo?", self.ctx)["answer"])

    def test_teacher_own_certificate_and_specific_intents(self):
        for q in ["I am a teacher. How can I correct my own certificate?", "I am a teacher, how do I correct my certificate?",
                  "আমি শিক্ষক, আমার নিজের সার্টিফিকেটে নাম ভুল, কীভাবে ঠিক করব?", "certificate correction"]:
            self.assertNotEqual(self.ask(q, self.ctx).get("edu_faq", {}).get("faq_ids"), [109], q)
        for q in ["How can I correct my father's name on my SSC certificate?", "I am a teacher. My SSC certificate has my father's name wrong",
                  "আমি শিক্ষক, আমার এসএসসি সনদে বাবার নাম ভুল"]:
            self.assertEqual(self._who(q)[:2], ("edu_faq", [68]), q)
        self.assertEqual(self._who("I am a teacher, how do I correct my NID name?")[0], "nid_faq")

    def test_dob_on_all_certificates(self):
        f = edu_faq.get_matcher().faqs[110]
        cases = [(q, "en") for q in f["alt_expressions"]["en"]] + \
                [(q, "bn") for q in f["alt_expressions"]["bn"] + f["alt_expressions"]["banglish"]] + \
                [("My DOB is wrong on every certificate from PSC to HSC", "en"), ("সব সনদে আমার জন্মতারিখ ভুল, কী করব?", "bn")]
        self.assertEqual(len(cases), 17)   # the owner's 15 + 2 unseen
        for q, lang in cases:
            r = self.ask(q, self.ctx)
            self.assertEqual((r.get("edu_faq", {}).get("faq_ids"), r["answer_language"]), ([110], lang), q)
        self.assertIn("Stage 5 — Collect corrected certificates", self.ask(cases[0][0], self.ctx)["answer"])
        # one level / birth registration keep their own answers
        for q, exp in [("How can I correct my date of birth on my SSC certificate?", [76]), ("PSC certificate e jonmo tarikh vul", [74]),
                       ("My SSC date of birth doesn't match my birth registration", [104]), ("My father's name is wrong on all my certificates", [38])]:
            self.assertEqual(self._who(q)[:2], ("edu_faq", exp), q)

    def test_q106_full_forms_only_what_was_asked(self):
        all4 = ["SSC", "HSC", "JSC", "PSC"]
        for q, exp, lang in [
                ("What is the full form of SSC?", ["SSC"], "en"), ("HSC er full meaning ki?", ["HSC"], "bn"),
                ("JSC-এর পূর্ণরূপ কী?", ["JSC"], "bn"), ("PSC er full form ki?", ["PSC"], "bn"),
                ("What are the full forms of SSC and HSC?", ["SSC", "HSC"], "en"), ("SSC JSC er full meaning ki?", ["SSC", "JSC"], "bn"),
                ("SSC, HSC, JSC and PSC er full form ki?", all4, "bn"), ("বাংলাদেশের SSC এবং HSC-এর পূর্ণরূপ কী?", ["SSC", "HSC"], "bn"),
                ("What is SSC?", ["SSC"], "en"), ("SSC and HSC full forms?", ["SSC", "HSC"], "en"), ("SSC HSC er full form ki?", ["SSC", "HSC"], "bn"),
                ("What do HSC and SSC stand for?", ["HSC", "SSC"], "en"), ("এসএসসির পূর্ণরূপ কী?", ["SSC"], "bn")]:
            r = self.ask(q, self.ctx)
            a = r["answer"]
            got = sorted((x for x in all4 if f"{x} stands for" in a or f"{x}-এর পূর্ণরূপ" in a), key=a.index)
            self.assertEqual((r.get("edu_faq", {}).get("faq_ids"), got, r["answer_language"]), ([106], exp, lang), q)
        self.assertEqual(self.ask("What is the full form of SSC?", self.ctx)["answer"],
                         "SSC stands for Secondary School Certificate (মাধ্যমিক স্কুল সার্টিফিকেট).")
        # other SSC questions and the other services' own full-form questions keep their answers
        for q, who in [("How can I correct my SSC certificate without correcting my JSC first?", ("edu_faq", [80])),
                       ("What is the original SSC certificate?", ("edu_faq", [16])), ("What is the full form of NID?", ("nid_faq", [101])),
                       ("GD er full meaning ki", ("gd_faq", [121]))]:
            self.assertEqual(self._who(q)[:2], who, q)

    def test_all_questions_list_still_works(self):
        r = self.ask("Education all questions", self.ctx)
        self.assertEqual(r.get("edu_faq"), {"kind": "all_questions"})


if __name__ == "__main__":
    unittest.main()
