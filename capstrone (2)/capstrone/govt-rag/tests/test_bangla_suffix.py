# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from app.retrieval.query_understanding import analyze_query


class TestBanglaSuffixes(unittest.TestCase):
    def test_possessive_suffix_still_matches_service(self):
        self.assertEqual(analyze_query("ই-পাসপোর্টের ফি কত?").likely_services, ["epassport"])
        self.assertEqual(analyze_query("৪৮ পৃষ্ঠার ই-পাসপোর্টের ফি কত?").likely_services, ["epassport"])
        self.assertEqual(analyze_query("ড্রাইভিং লাইসেন্সের ফি কত?").likely_services, ["driving_license"])
        self.assertEqual(analyze_query("জমির খাজনার দাখিলা কিভাবে পাব?").likely_services, ["land_development_tax"])

    def test_english_short_keyword_still_needs_word_boundary(self):
        self.assertNotIn("ereturn", analyze_query("Getting a new NID card, what is the process?").likely_services)
        self.assertNotIn("ereturn", analyze_query("What is the setting to change my NID address?").likely_services)

    def test_unrelated_bangla_question_matches_nothing(self):
        self.assertEqual(analyze_query("আজকের আবহাওয়া কেমন?").likely_services, [])


if __name__ == "__main__":
    unittest.main()