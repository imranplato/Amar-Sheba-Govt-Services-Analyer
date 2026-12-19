# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from app.retrieval.query_understanding import analyze_query
from app.pipeline import build_context, run


class _Boom:
    """Raises if called -- proves a test never falls through to the LLM path."""
    def generate(self, *a, **k):
        raise RuntimeError("LLM was called; expected the fast direct-answer path")


class TestIntentRaceFix(unittest.TestCase):
    """v5 fix: a question can match multiple INTENT_KEYWORDS groups at once
    (nearly every process question also matches "overview" via a "how" word).
    Taking the first dict-order match silently always picked "overview",
    hiding every more specific intent behind a generic process answer."""

    def test_specific_intent_wins_over_overview_when_both_match(self):
        # "how do I get a NEW card" (overview: কীভাবে) + "if LOST" (reissue: হারিয়ে)
        self.assertEqual(analyze_query("NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড পাব?").intent, "reissue")

    def test_pure_overview_question_still_gets_overview(self):
        self.assertEqual(analyze_query("এনআইডি করতে কীভাবে আবেদন করব?").intent, "overview")

    def test_documents_intent_still_detected_when_alone(self):
        self.assertEqual(analyze_query("NID করতে কি কি কাগজ লাগে?").intent, "documents")


class TestReissueRouting(unittest.TestCase):
    """v5b fix: lost/damaged-card questions matched only the bare "nid" keyword
    (service=nid_registration), but the replacement-process content lives under
    nid_correction. Uses the same override pattern as the correction-intent fix
    rather than adding bare words like "lost" to nid_correction's own keyword
    list, which would also wrongly match unrelated questions (a lost PHONE)."""

    def test_lost_card_routes_to_correction_service(self):
        for q in ["NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড পাব?",
                  "এনআইডি কার্ড ক্ষতিগ্রস্ত হলে কী করব?"]:
            self.assertEqual(analyze_query(q).likely_services, ["nid_correction"], msg=q)

    def test_unrelated_lost_item_is_not_pulled_into_nid_correction(self):
        # A lost mobile phone (online_gd) must not also match nid_correction
        # just because "reissue" intent words overlap with "lost".
        a = analyze_query("মোবাইল হারিয়ে গেলে জিডি কিভাবে করব?")
        self.assertNotIn("nid_correction", a.likely_services)


class TestNewGapRecordsSurfaceCorrectly(unittest.TestCase):
    """End-to-end: each newly-added record actually gets shown for its own
    question, via the real (non-LLM) pipeline, with the stub retriever."""

    @classmethod
    def setUpClass(cls):
        cls.ctx = build_context(use_settings=False)
        cls.ctx.generator = _Boom()

    def _first_heading(self, question):
        r = run(question, self.ctx)
        heads = [l for l in (r["answer"] or "").split("\n") if l.startswith("**") and l.endswith("]")]
        return heads[0] if heads else "(none)"

    def test_father_name_correction_shows_specific_record(self):
        self.assertIn("বাবার নাম", self._first_heading("NID-তে বাবার নাম পরিবর্তনের জন্য কী প্রমাণপত্র লাগে?"))

    def test_mother_name_correction_shows_specific_record(self):
        self.assertIn("মায়ের নাম", self._first_heading("NID-তে মায়ের নাম সংশোধনের নিয়ম কী?"))

    def test_own_name_correction_shows_own_name_record_not_father(self):
        heading = self._first_heading("NID-এর নাম পরিবর্তন করতে কী কী কাগজ লাগে?")
        self.assertIn("নিজের নাম", heading)
        self.assertNotIn("বাবার", heading)

    def test_age_eligibility_shows_the_new_record(self):
        self.assertIn("বয়স", self._first_heading("NID করার জন্য কত বছর বয়স হতে হয়?"))

    def test_new_registration_fee_shows_the_free_record(self):
        heading = self._first_heading("নতুন NID করতে কত টাকা লাগে?")
        self.assertIn("টাকা লাগে", heading)  # the new "is it free" record's own heading

    def test_correction_fee_overview_shows_a_fee_record(self):
        r = run("NID তথ্য সংশোধন করতে কত টাকা লাগে?", self.ctx)
        self.assertIn("ফি", r["answer"] or "")

    def test_rejected_application_shows_the_new_record(self):
        self.assertIn("বাতিল", self._first_heading("NID সংশোধনের আবেদন বাতিল হলে কী করব?"))

    def test_lost_card_shows_the_new_reissue_record(self):
        self.assertIn("হারিয়ে", self._first_heading("NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড পাব?"))

    def test_forgot_password_shows_the_new_record(self):
        self.assertIn("পাসওয়ার্ড", self._first_heading("NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব?"))

    def test_status_check_shows_the_new_record(self):
        self.assertIn("অবস্থা", self._first_heading("NID সংশোধনের আবেদনের অবস্থা কীভাবে জানব?"))

    def test_english_father_name_question_also_works(self):
        heading = self._first_heading("What documents are needed to correct my father's name on the NID?")
        self.assertIn("father", heading.lower())


class TestNoChunkFalselyVerified(unittest.TestCase):
    """Every chunk added in the NID gap audit must be needs_review, never
    verified -- none of the sourcing could be independently confirmed against
    a live primary .gov.bd page (nidw.gov.bd blocks automated fetching)."""

    def test_all_gap_chunks_are_needs_review(self):
        import json
        from app.config import DATA_DIR
        chunks = json.load(open(DATA_DIR / "processed" / "kb_chunks_all.json", encoding="utf-8"))
        gap_chunks = [c for c in chunks if c["chunk_id"].startswith("gap_")]
        self.assertGreaterEqual(len(gap_chunks), 16)
        for c in gap_chunks:
            self.assertEqual(c["verification_status"], "needs_review", msg=c["chunk_id"])
            self.assertIsNotNone(c.get("source_url"), msg=c["chunk_id"])


if __name__ == "__main__":
    unittest.main()