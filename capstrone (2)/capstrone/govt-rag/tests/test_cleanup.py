# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.generation.cleanup import clean_answer


class TestCleanAnswer(unittest.TestCase):
    def test_label_with_only_a_citation_is_removed(self):
        text = "**Steps:**\n1. Register. [E1]\n\nFee: [E2]\nDocuments: [E3]\nNote: [E4]"
        out = clean_answer(text)
        self.assertNotIn("Fee:", out)
        self.assertNotIn("Documents:", out)
        self.assertNotIn("Note:", out)
        self.assertIn("1. Register. [E1]", out)

    def test_label_with_real_content_is_kept(self):
        text = "**Fee:** BDT 518 for one category. [E1]"
        self.assertEqual(clean_answer(text), text)

    def test_label_with_content_on_following_lines_is_kept(self):
        text = "**Documents:**\n* NID copy [E1]\n* Photo [E1]"
        self.assertEqual(clean_answer(text), text)

    def test_main_steps_label_is_never_removed(self):
        text = "**Steps:**\n1. Do it. [E1]"
        self.assertEqual(clean_answer(text), text)

    def test_extra_steps_blocks_are_removed(self):
        text = ("**Steps:**\n1. Register. [E1]\n2. Pay. [E2]\n\n"
                "Steps for 'Form 1' step:\n\n1. Click Agree. [E2]\n2. Click Next. [E2]\n\n"
                "Steps for applying:\n1. Log in. [E5]\n\n"
                "**Note:** Keep documents ready. [E3]")
        out = clean_answer(text)
        self.assertNotIn("Steps for", out)
        self.assertNotIn("Click Agree", out)
        self.assertNotIn("Log in", out)
        self.assertIn("2. Pay. [E2]", out)
        self.assertIn("Keep documents ready. [E3]", out)

    def test_evidence_used_tail_is_removed(self):
        text = "**Answer:** BDT 518. [E1]\n\nEvidence used:\n[E1] BRTA notice"
        self.assertEqual(clean_answer(text), "**Answer:** BDT 518. [E1]")

    def test_bangla_empty_label_is_removed(self):
        text = "**ধাপসমূহ:**\n১. নিবন্ধন করুন। [E1]\n**ফি:** [E2]"
        out = clean_answer(text)
        self.assertNotIn("ফি:", out)
        self.assertIn("নিবন্ধন করুন", out)

    def test_never_strips_every_citation(self):
        text = "Fee: [E2]"
        self.assertEqual(clean_answer(text), "Fee: [E2]")

    def test_empty_input(self):
        self.assertEqual(clean_answer(""), "")


if __name__ == "__main__":
    unittest.main()