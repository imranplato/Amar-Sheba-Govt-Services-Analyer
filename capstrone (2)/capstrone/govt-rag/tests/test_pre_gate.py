# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.pipeline import check_pre_generation_gate


class TestPreGenerationGate(unittest.TestCase):
    def test_bare_nid_mention_does_not_trigger_refusal(self):
        """v2.1 regression: the first version of the personal-data
        pattern had an optional group that matched bare 'NID' anywhere,
        wrongly refusing ordinary questions about the NID service
        itself (found via the held-out eval, where 4 legitimate NID
        questions started getting refused after the pattern was added)."""
        for q in [
            "NID Wallet e face verification ki vabe kaj kore?",
            "What info goes in the present address section of the NID form?",
            "NID banate hole ki ki step follow korte hobe?",
            "এনআইডি বানানোর পুরো প্রক্রিয়া কী?",
        ]:
            self.assertIsNone(check_pre_generation_gate(q, "en"), msg=q)

    def test_actual_id_number_triggers_refusal(self):
        result = check_pre_generation_gate("My NID number is 1990123456789012, what's my voter area?", "en")
        self.assertIsNotNone(result)
        self.assertEqual(result["pre_gate_reason"], "personal_data")

    def test_explicit_nid_number_request_triggers_refusal_without_digits(self):
        result = check_pre_generation_gate("What is my NID number?", "en")
        self.assertIsNotNone(result)
        self.assertEqual(result["pre_gate_reason"], "personal_data")

    def test_status_tracking_request_triggers_refusal(self):
        result = check_pre_generation_gate("What's my current GD application status, tracking number 12345?", "en")
        self.assertIsNotNone(result)
        self.assertEqual(result["pre_gate_reason"], "status_check")

    def test_ordinary_processing_time_question_not_treated_as_status_check(self):
        """'How long does it take' is a processing-time question, not a
        request to check ONE application's personal status."""
        result = check_pre_generation_gate("How long does it take to get a driving license?", "en")
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
