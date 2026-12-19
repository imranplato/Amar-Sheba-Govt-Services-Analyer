# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.ingestion.normalize import (
    normalize_bn_digits, banglish_ratio, collapse_whitespace,
    normalize_document_text,
)


class TestNormalize(unittest.TestCase):
    def test_bn_digit_folding(self):
        self.assertEqual(normalize_bn_digits("১৬১২২"), "16122")
        self.assertEqual(normalize_bn_digits("৳৫০০"), "৳500")

    def test_collapse_whitespace(self):
        self.assertEqual(collapse_whitespace("hello    \n\n  world  "), "hello world")

    def test_banglish_ratio_pure_bengali(self):
        self.assertLess(banglish_ratio("নিবন্ধন করার জন্য কোনো নির্দিষ্ট সময়সীমা নেই।"), 0.1)

    def test_banglish_ratio_heavy_mixing(self):
        text = "BSP portal এ গিয়ে NID তথ্য দিয়ে registration করতে হবে"
        self.assertGreater(banglish_ratio(text), 0.4)

    def test_banglish_ratio_empty(self):
        self.assertEqual(banglish_ratio(""), 0.0)
        self.assertEqual(banglish_ratio(None), 0.0)

    def test_normalize_document_text_idempotent(self):
        text = "  নাগরিক   সেবা  "
        once = normalize_document_text(text)
        twice = normalize_document_text(once)
        self.assertEqual(once, twice)


if __name__ == "__main__":
    unittest.main()
