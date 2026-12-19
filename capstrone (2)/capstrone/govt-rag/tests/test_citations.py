# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.generation.citations import build_citations, validate_citations, Citation


class FakeDecision:
    pass


class TestCitations(unittest.TestCase):
    def setUp(self):
        chunk1 = {"chunk_id": "c1", "source_title": "Source One", "source_url": None,
                  "published_date": None, "authority_level": 4}
        chunk2 = {"chunk_id": "c2", "source_title": "Source Two", "source_url": None,
                  "published_date": None, "authority_level": 6}
        self.citations = build_citations([(chunk1, FakeDecision()), (chunk2, FakeDecision())])

    def test_valid_citations_pass(self):
        answer = "The fee is 500 taka [E1]. The process takes 5 days [E2]."
        result = validate_citations(answer, self.citations)
        self.assertTrue(result["ok"])
        self.assertEqual(result["fabricated_markers"], [])

    def test_fabricated_citation_caught(self):
        """This is the core safety property: an LLM claiming [E5] when
        only [E1] and [E2] were ever retrieved must be caught, not
        silently shown to the user as if E5 were real evidence."""
        answer = "According to the official notice [E5], the fee is 10000 taka."
        result = validate_citations(answer, self.citations)
        self.assertFalse(result["ok"])
        self.assertIn("[E5]", result["fabricated_markers"])

    def test_unused_evidence_reported_not_fatal(self):
        answer = "The fee is 500 taka [E1]."
        result = validate_citations(answer, self.citations)
        self.assertTrue(result["ok"])
        self.assertIn("[E2]", result["unused_evidence"])

    def test_no_citations_at_all_now_fails_validation(self):
        """v2 fix: a substantive answer with zero [E#] markers used to
        pass validation (only fabricated markers were checked), so an
        answer could quietly drop all attribution and still reach the
        user un-flagged. It must now fail, and be treated as
        unattributed rather than silently 'not fabricated, so fine'."""
        answer = "The fee is 500 taka."
        result = validate_citations(answer, self.citations)
        self.assertFalse(result["ok"])
        self.assertEqual(result["fabricated_markers"], [])  # still not fabricated
        self.assertFalse(result["has_any_citation"])


if __name__ == "__main__":
    unittest.main()
