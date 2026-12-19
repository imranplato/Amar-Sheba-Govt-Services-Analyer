# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.indexing.keyword_index import BM25Index, tokenize


class TestBM25(unittest.TestCase):
    def setUp(self):
        self.docs = {
            "d1": "How to apply for a driving license at BRTA learner license fee",
            "d2": "NID correction requires a police GD copy and affidavit",
            "d3": "Passport application fee schedule for e-Passport 48 pages",
            "d4": "driving license smart card renewal fee BRTA",
        }
        self.index = BM25Index().fit(list(self.docs.keys()), list(self.docs.values()))

    def test_exact_topic_match_ranks_first(self):
        results = self.index.score("driving license fee", top_k=4)
        top_ids = [r[0] for r in results]
        self.assertIn(top_ids[0], ("d1", "d4"))

    def test_unrelated_query_scores_low_or_empty(self):
        results = self.index.score("banana recipe cooking", top_k=4)
        # no meaningful overlap -- either empty or very low top score
        if results:
            self.assertLess(results[0][1], 2.0)

    def test_stopwords_removed(self):
        tokens = tokenize("How do I get a passport")
        self.assertNotIn("how", tokens)
        self.assertNotIn("do", tokens)
        self.assertIn("passport", tokens)

    def test_bengali_digit_normalization_in_tokenizer(self):
        tokens_bn = tokenize("১৬১২২ নম্বরে কল করুন")
        tokens_en = tokenize("16122 নম্বরে কল করুন")
        self.assertEqual(tokens_bn[0], tokens_en[0])

    def test_empty_query_returns_empty(self):
        self.assertEqual(self.index.score("", top_k=5), [])


if __name__ == "__main__":
    unittest.main()
