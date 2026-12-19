# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.generation.confidence import assess
from app.retrieval.policy import PolicyDecision
from app.retrieval.query_understanding import QueryAnalysis


def qa(services=None, ambiguous=True):
    return QueryAnalysis(raw_query="test", language="en", likely_services=services or [], is_ambiguous=ambiguous)


class TestConfidence(unittest.TestCase):
    def test_no_evidence_abstains(self):
        result = assess([], qa())
        self.assertTrue(result.should_abstain)
        self.assertEqual(result.confidence, 0.0)

    def test_low_bm25_relevance_forces_abstention_even_with_high_authority_chunk(self):
        """The exact bug found and fixed during pipeline testing: a
        high-authority-looking chunk must NOT grant confidence if
        retrieval itself found no real relevance to the query."""
        chunk = {"chunk_id": "c1"}
        decision = PolicyDecision(chunk_id="c1", usable=True, trust_score=79.0)
        result = assess([(chunk, decision)], qa(), retrieval_scores={"c1": 0.5})
        self.assertTrue(result.should_abstain)

    def test_good_relevance_and_trust_does_not_abstain(self):
        chunk = {"chunk_id": "c1"}
        decision = PolicyDecision(chunk_id="c1", usable=True, trust_score=79.0)
        result = assess([(chunk, decision)], qa(services=["epassport"], ambiguous=False), retrieval_scores={"c1": 20.0})
        self.assertFalse(result.should_abstain)
        self.assertGreater(result.confidence, 0.5)

    def test_all_unusable_abstains(self):
        chunk = {"chunk_id": "c1"}
        decision = PolicyDecision(chunk_id="c1", usable=False, trust_score=10.0)
        result = assess([(chunk, decision)], qa())
        self.assertTrue(result.should_abstain)

    def test_typical_provider_asserted_chunk_with_ambiguous_service_still_answers(self):
        """The real-world bug this project shipped with, found via the
        held-out evaluation: trust_score=23 is the TYPICAL score for
        this corpus (provider_asserted, authority_level~6 -- 0/338
        records are 'verified'), and is_ambiguous=True happens whenever
        service-keyword detection doesn't cleanly match ONE service.
        The old service_penalty=0.15 made confidence = 23/80 - 0.15 =
        0.1375, just under the 0.15 abstain line -- so a well-retrieved,
        genuinely relevant, ordinary answer was refused for no reason
        related to evidence quality."""
        chunk = {"chunk_id": "c1"}
        decision = PolicyDecision(chunk_id="c1", usable=True, trust_score=23.0)
        result = assess([(chunk, decision)], qa(services=[], ambiguous=True), retrieval_scores={"c1": 10.6})
        self.assertFalse(result.should_abstain)

    def test_conflict_does_not_abstain_but_caps_confidence(self):
        chunk = {"chunk_id": "c1"}
        decision = PolicyDecision(chunk_id="c1", usable=True, trust_score=79.0, conflict_group="amount_mismatch")
        result = assess([(chunk, decision)], qa(services=["driving_license"], ambiguous=False), retrieval_scores={"c1": 20.0})
        self.assertFalse(result.should_abstain)
        self.assertLessEqual(result.confidence, 0.4)


if __name__ == "__main__":
    unittest.main()
