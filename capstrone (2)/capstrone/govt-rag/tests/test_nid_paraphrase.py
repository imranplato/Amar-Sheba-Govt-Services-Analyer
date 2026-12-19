# -*- coding: utf-8 -*-
"""Paraphrase robustness tests: the same underlying intent, asked many different
ways (formal Bangla, casual Bangla, Banglish, English), must resolve to the same
service + correction_entity. These are analyze_query()-level (deterministic,
independent of retrieval quality) except where noted -- retrieval CANDIDATE
generation is a separate concern (see the module docstring in
app/generation/direct.py and the project's own notes on mock-retriever limits).
"""
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from app.retrieval.query_understanding import analyze_query
from app.pipeline import build_context, run


class _Boom:
    def generate(self, *a, **k):
        raise RuntimeError("LLM was called; expected the fast direct-answer path")


def _svc_entity(q):
    a = analyze_query(q)
    return a.likely_services, a.correction_entity


class TestFatherNameCorrectionParaphrases(unittest.TestCase):
    CASES = [
        "NID-তে বাবার নাম ভুল হলে কীভাবে সংশোধন করব?",
        "আমার NID-তে বাবার নাম ভুল আছে, এটা কীভাবে ঠিক করব?",
        "NID-তে বাবার নাম ভুল থাকলে কী করতে হবে?",
        "বাবার নাম NID থেকে কীভাবে ঠিক করব?",
        "NID-এর বাবার নাম ঠিক করার নিয়ম কী?",
        "NID er babar nam vul ase, kivabe thik korbo?",
        "Amar NID te babar nam vul, ki korte hobe?",
        "NID er babar nam correction korbo kivabe?",
        "How can I correct my father's name on NID?",
        "My father's name is wrong on my NID. What should I do?",
    ]

    def test_all_paraphrases_resolve_to_father_name_correction(self):
        for q in self.CASES:
            svc, entity = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)
            self.assertEqual(entity, "father_name", msg=q)


class TestMotherNameCorrectionParaphrases(unittest.TestCase):
    CASES = [
        "NID-তে মায়ের নাম ভুল হলে কীভাবে সংশোধন করব?",
        "আমার NID-তে মায়ের নাম ভুল আছে, এটা কীভাবে ঠিক করব?",
        "NID কার্ডে মায়ের নাম ঠিক করতে কীভাবে আবেদন করব?",
        "NID-তে মায়ের নামের ভুল কীভাবে ঠিক করা যায়?",
        "Amar NID te maayer nam vul, eta kivabe thik korbo?",
        "How do I fix my mother's name on NID?",
        "My mother's name is incorrect on my NID card.",
    ]

    def test_all_paraphrases_resolve_to_mother_name_correction(self):
        for q in self.CASES:
            svc, entity = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)
            self.assertEqual(entity, "mother_name", msg=q)


class TestOwnNameCorrectionParaphrases(unittest.TestCase):
    CASES = [
        "NID-এর নাম পরিবর্তন করতে কী কী কাগজ লাগে?",
        "নিজের নাম সংশোধন করব কীভাবে?",
        "My name is wrong on my NID card",
        "NID te amar naam vul, kivabe thik korbo?",
    ]

    def test_all_paraphrases_resolve_to_own_name_correction(self):
        for q in self.CASES:
            svc, entity = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)
            self.assertEqual(entity, "name", msg=q)


class TestDateOfBirthCorrectionParaphrases(unittest.TestCase):
    CASES = [
        "NID-তে জন্ম তারিখ ভুল আছে, ঠিক করব কিভাবে?",
        "জন্ম তারিখ সংশোধনের জন্য কী কী কাগজ লাগে?",
        "My date of birth is incorrect on NID",
        "How do I correct my DOB on my NID?",
    ]

    def test_all_paraphrases_resolve_to_dob_correction(self):
        for q in self.CASES:
            svc, entity = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)
            self.assertEqual(entity, "date_of_birth", msg=q)


class TestAddressCorrectionParaphrases(unittest.TestCase):
    CASES = [
        "NID-তে ঠিকানা ভুল, পরিবর্তন করব কীভাবে?",
        "ঠিকানা সংশোধনের জন্য কী কাগজ লাগে?",
        "My address is wrong on my NID, how do I fix it?",
    ]

    def test_all_paraphrases_resolve_to_address_correction(self):
        for q in self.CASES:
            svc, entity = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)
            self.assertEqual(entity, "address", msg=q)


class TestMixedInformationTypes(unittest.TestCase):
    """Same entity (father's name), different information type -- the system
    must distinguish documents vs fee vs procedure vs rejected-application."""

    def test_father_name_plus_documents(self):
        for q in ["বাবার নাম ঠিক করতে কী লাগে?", "বাবার নাম সংশোধনের জন্য কী কী কাগজ লাগে?",
                  "What documents do I need to correct my father's name on NID?"]:
            a = analyze_query(q)
            self.assertEqual(a.correction_entity, "father_name", msg=q)
            self.assertEqual(a.intent, "documents", msg=q)

    def test_father_name_plus_fee(self):
        for q in ["বাবার নাম ঠিক করতে কত টাকা লাগে?", "বাবার নাম correction করতে কত টাকা লাগে?"]:
            a = analyze_query(q)
            self.assertEqual(a.correction_entity, "father_name", msg=q)
            self.assertEqual(a.intent, "fees", msg=q)

    def test_father_name_plus_procedure(self):
        a = analyze_query("বাবার নাম কীভাবে ঠিক করব?")
        self.assertEqual(a.correction_entity, "father_name")
        self.assertEqual(a.intent, "overview")

    def test_father_name_plus_rejected_application(self):
        a = analyze_query("বাবার নাম সংশোধনের আবেদন বাতিল হলে কী করব?")
        self.assertEqual(a.correction_entity, "father_name")
        self.assertEqual(a.intent, "reissue")


class TestOtherNidCategories(unittest.TestCase):
    """Non-entity-specific NID categories: rejected application, lost card,
    password, registration, eligibility/age, registration documents."""

    def test_rejected_application_paraphrases(self):
        for q in ["NID সংশোধনের আবেদন বাতিল হলে কী করব?", "আমার সংশোধনের আবেদন প্রত্যাখ্যান হয়েছে, এখন কী করব?",
                  "What should I do if my NID correction application is rejected?"]:
            svc, _ = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)

    def test_lost_card_paraphrases(self):
        for q in ["NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড পাব?", "এনআইডি কার্ড ক্ষতিগ্রস্ত হলে কী করব?",
                  "How do I get a reissued NID card if it is lost?"]:
            svc, _ = _svc_entity(q)
            self.assertEqual(svc, ["nid_correction"], msg=q)

    def test_password_paraphrases(self):
        for q in ["NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব?", "What should I do if I forget my NID account password?"]:
            svc, _ = _svc_entity(q)
            self.assertEqual(svc, ["nid_registration"], msg=q)

    def test_eligibility_age_paraphrases(self):
        for q in ["NID করার জন্য কত বছর বয়স হতে হয়?", "What is the minimum age to apply for a new NID?",
                  "NID card e boyos koto hote hoy?"]:
            a = analyze_query(q)
            self.assertEqual(a.likely_services, ["nid_registration"], msg=q)
            self.assertEqual(a.intent, "eligibility", msg=q)

    def test_registration_documents_paraphrases(self):
        for q in ["NID করতে কি কি লাগে?", "নতুন এনআইডি করতে কি কি কাগজপত্র লাগে?",
                  "What documents are needed to apply for a new NID?"]:
            a = analyze_query(q)
            self.assertEqual(a.likely_services, ["nid_registration"], msg=q)
            self.assertEqual(a.intent, "documents", msg=q)


class TestEndToEndPipelineNoLLM(unittest.TestCase):
    """A smaller set, run through the REAL pipeline (retrieval + selection),
    not just analyze_query -- confirms the specific record is actually chosen,
    not merely that classification is correct. Uses the project's own retrieval
    stack (mock embedder in this sandbox); a chunk that never enters the
    retrieved candidate pool cannot be promoted by selection logic alone."""

    @classmethod
    def setUpClass(cls):
        cls.ctx = build_context(use_settings=False)
        cls.ctx.generator = _Boom()

    def _first_heading(self, q):
        r = run(q, self.ctx)
        heads = [l for l in (r["answer"] or "").split("\n") if l.startswith("**") and l.endswith("]")]
        return heads[0] if heads else "(none)"

    def test_father_name_paraphrases_end_to_end(self):
        for q in ["NID-তে বাবার নাম ভুল হলে কীভাবে সংশোধন করব?",
                  "আমার NID-তে বাবার নাম ভুল আছে, এটা কীভাবে ঠিক করব?",
                  "NID-তে বাবার নাম ভুল থাকলে কী করতে হবে?"]:
            self.assertIn("বাবার নাম", self._first_heading(q), msg=q)

    def test_mother_name_paraphrases_end_to_end(self):
        for q in ["NID কার্ডে মায়ের নাম ঠিক করতে কীভাবে আবেদন করব?",
                  "আমার NID-তে মায়ের নাম ভুল আছে, এটা কীভাবে ঠিক করব?"]:
            self.assertIn("মায়ের নাম", self._first_heading(q), msg=q)

    def test_father_name_documents_vs_fee_end_to_end(self):
        docs = self._first_heading("বাবার নাম ঠিক করতে কী লাগে?")
        fee = self._first_heading("বাবার নাম ঠিক করতে কত টাকা লাগে?")
        self.assertIn("কাগজ", docs)
        self.assertIn("ফি", fee)
        self.assertNotEqual(docs, fee)


if __name__ == "__main__":
    unittest.main()