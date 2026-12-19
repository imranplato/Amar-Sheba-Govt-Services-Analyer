# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.retrieval.hybrid import reciprocal_rank_fusion


class TestRRF(unittest.TestCase):
    def test_agreement_boosts_rank(self):
        bm25 = ["a", "b", "c", "d"]
        vector = ["b", "a", "d", "c"]
        fused = reciprocal_rank_fusion([bm25, vector])
        top_two = {fused[0][0], fused[1][0]}
        # 'a' and 'b' both rank in the top 2 of both lists -- should
        # dominate the fused top 2 over 'c'/'d' which are always lower.
        self.assertEqual(top_two, {"a", "b"})

    def test_doc_only_in_one_list_still_included(self):
        bm25 = ["x", "y"]
        vector = ["z"]
        fused = reciprocal_rank_fusion([bm25, vector])
        fused_ids = [f[0] for f in fused]
        self.assertIn("z", fused_ids)

    def test_empty_lists(self):
        self.assertEqual(reciprocal_rank_fusion([[], []]), [])

    def test_single_list_preserves_order(self):
        fused = reciprocal_rank_fusion([["a", "b", "c"]])
        self.assertEqual([f[0] for f in fused], ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main()
