# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.generation.confidence import needs_verification_caveat, apply_verification_caveat


def make_chunk(**overrides):
    # topic="fees" by default: every test in this file is about a fee
    # statement ("The fee is 518 taka"), which is exactly the
    # high-volatility category the v2 scoped caveat (see
    # app/generation/confidence.py::HIGH_VOLATILITY_TOPICS) is meant to
    # cover. The caveat is no longer blanket-applied to every non-
    # verified chunk regardless of topic (that fired on ~98% of answers
    # and trained users to ignore it) -- see the technical audit,
    # Section 9.
    base = {"chunk_id": "c1", "verification_status": "provider_asserted", "source_url": None, "topic": "fees"}
    base.update(overrides)
    return base


class FakeDecision:
    pass


class TestVerificationCaveat(unittest.TestCase):
    """
    Regression tests for the explicit product decision: any answer
    grounded in a chunk without a real, independently-verifiable
    source must tell the USER (in the answer text itself) that the
    figure may be outdated and should be checked against an official
    source -- enforced deterministically in code, not left to the
    LLM's discretion via the system prompt alone.
    """

    def test_provider_asserted_triggers_caveat(self):
        chunk = make_chunk(verification_status="provider_asserted")
        self.assertTrue(needs_verification_caveat([(chunk, FakeDecision())]))

    def test_unverified_triggers_caveat(self):
        chunk = make_chunk(verification_status="unverified")
        self.assertTrue(needs_verification_caveat([(chunk, FakeDecision())]))

    def test_verified_but_missing_url_still_triggers_caveat(self):
        """A chunk can be human-confirmed 'verified' in status but still
        lack a source_url (e.g. the 2010 Gazette chunk has no URL on
        file) -- the caveat must still fire, since the USER has no link
        to check it against."""
        chunk = make_chunk(verification_status="verified", source_url=None)
        self.assertTrue(needs_verification_caveat([(chunk, FakeDecision())]))

    def test_verified_with_url_does_not_trigger_caveat(self):
        chunk = make_chunk(verification_status="verified", source_url="https://nbr.gov.bd/real-page")
        self.assertFalse(needs_verification_caveat([(chunk, FakeDecision())]))

    def test_mixed_evidence_any_unverified_triggers_caveat(self):
        """If an answer draws on multiple chunks and even ONE lacks
        verification, the whole answer gets the caveat -- no averaging
        away the weakest link."""
        verified = make_chunk(chunk_id="a", verification_status="verified", source_url="https://x.gov.bd")
        unverified = make_chunk(chunk_id="b", verification_status="provider_asserted")
        self.assertTrue(needs_verification_caveat([(verified, FakeDecision()), (unverified, FakeDecision())]))

    def test_caveat_actually_appended_to_answer_text(self):
        chunk = make_chunk(verification_status="provider_asserted")
        answer = "The fee is 518 taka."
        result = apply_verification_caveat(answer, [(chunk, FakeDecision())], language="en")
        self.assertIn("could not be independently verified", result)
        self.assertTrue(result.startswith(answer))

    def test_caveat_not_appended_when_not_needed(self):
        chunk = make_chunk(verification_status="verified", source_url="https://x.gov.bd")
        answer = "The fee is 518 taka."
        result = apply_verification_caveat(answer, [(chunk, FakeDecision())], language="en")
        self.assertEqual(result, answer)

    def test_bengali_caveat_language(self):
        chunk = make_chunk(verification_status="provider_asserted")
        result = apply_verification_caveat("ফি ৫১৮ টাকা।", [(chunk, FakeDecision())], language="bn")
        self.assertIn("যাচাই করা যায়নি", result)

    def test_low_volatility_topic_does_not_trigger_caveat_even_if_unverified(self):
        """The actual point of the v2 scoping fix: an unverified UI
        walkthrough step (e.g. 'click Next on the profile screen') is
        not the kind of fact that causes real harm if slightly wrong,
        and firing the caveat on it anyway is what made the original
        version fire on ~98% of all answers and train users to ignore
        the warning entirely. High-volatility topics (fees, eligibility,
        documents, processing_time) still always trigger it -- see the
        other tests in this file."""
        chunk = make_chunk(verification_status="provider_asserted", topic="screen_walkthrough")
        self.assertFalse(needs_verification_caveat([(chunk, FakeDecision())]))

    def test_empty_answer_stays_empty(self):
        chunk = make_chunk(verification_status="provider_asserted")
        self.assertIsNone(apply_verification_caveat(None, [(chunk, FakeDecision())], language="en"))
        self.assertEqual(apply_verification_caveat("", [(chunk, FakeDecision())], language="en"), "")


if __name__ == "__main__":
    unittest.main()
