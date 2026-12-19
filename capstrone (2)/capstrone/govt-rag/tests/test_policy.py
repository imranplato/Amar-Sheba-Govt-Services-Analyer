# -*- coding: utf-8 -*-
import sys, unittest
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.retrieval.policy import score_chunk, apply_policy


def make_chunk(**overrides):
    base = {
        "chunk_id": "c1", "service_id": "epassport", "subtopic": "fees",
        "topic": "fees", "authority_level": 4, "verification_status": "provider_asserted",
        "is_stale": False, "superseded_by": None, "last_verified": None, "fees": [],
    }
    base.update(overrides)
    return base


class TestPolicy(unittest.TestCase):
    def test_superseded_high_authority_excluded_in_favor_of_current_lower_authority(self):
        """
        The exact real-world case from this project: the 2010 MRP
        Gazette (authority 1, but superseded) vs the 2020 e-Passport
        fee page (authority 7, unverified but not superseded).

        v2: a chunk with superseded_by set is EXCLUDED (usable=False),
        not merely down-weighted. The original version of this test
        only asserted the gazette stayed usable with a "stale" reason
        in its trust_score -- it never actually checked that a caller
        would prefer the current page over it, and in fact the real
        pipeline (app/api/main.py) re-sorted by trust_score and put the
        obsolete gazette FIRST (trust_score=79 vs 20) in the real demo
        run. That re-sort has since been removed (see app/pipeline.py);
        this test now guards the policy layer's own contribution:
        excluding the superseded chunk outright.
        """
        gazette = make_chunk(
            chunk_id="gazette_2010", authority_level=1,
            verification_status="verified", is_stale=True,
            superseded_by="epassport_2020", last_verified="2026-08-14",
        )
        current_page = make_chunk(
            chunk_id="epassport_2020", authority_level=7,
            verification_status="unverified", is_stale=False,
        )
        d_gazette = score_chunk(gazette)
        d_current = score_chunk(current_page)
        self.assertFalse(d_gazette.usable)
        self.assertTrue(any("supersed" in r.lower() for r in d_gazette.reasons))
        self.assertTrue(d_current.usable)

    def test_never_verified_is_not_treated_as_fresher_than_recently_verified(self):
        """A chunk with no last_verified date at all must not outscore
        one that WAS verified, just because it has never been checked."""
        never_verified = make_chunk(chunk_id="a", authority_level=6, verification_status="provider_asserted",
                                     last_verified=None)
        recently_verified = make_chunk(chunk_id="b", authority_level=6, verification_status="verified",
                                        last_verified="2026-08-01")
        d_never = score_chunk(never_verified)
        d_recent = score_chunk(recently_verified)
        self.assertGreater(d_recent.trust_score, d_never.trust_score)

    def test_conflicting_status_excluded(self):
        c = make_chunk(verification_status="conflicting")
        d = score_chunk(c)
        self.assertFalse(d.usable)

    def test_provider_asserted_fee_gets_hedge_flag(self):
        c = make_chunk(topic="fees", verification_status="provider_asserted")
        d = score_chunk(c)
        self.assertTrue(any("hedge" in r.lower() or "volatile" in r.lower() for r in d.reasons))

    def test_law_gazette_outranks_agency_manual_when_both_fresh(self):
        gazette = make_chunk(chunk_id="g", authority_level=1, verification_status="verified", is_stale=False)
        manual = make_chunk(chunk_id="m", authority_level=4, verification_status="verified", is_stale=False)
        d_g = score_chunk(gazette)
        d_m = score_chunk(manual)
        self.assertGreater(d_g.trust_score, d_m.trust_score)

    def test_fee_amount_conflict_detection(self):
        c1 = make_chunk(chunk_id="a", subtopic="learner_fee", fees=[{"item": "learner fee", "amount": 518}])
        c2 = make_chunk(chunk_id="b", subtopic="learner_fee", fees=[{"item": "learner fee", "amount": 600}])
        decisions = apply_policy([c1, c2])
        self.assertTrue(any(d.conflict_group for d in decisions))

    def test_no_conflict_when_amounts_agree(self):
        c1 = make_chunk(chunk_id="a", subtopic="learner_fee", fees=[{"item": "learner fee", "amount": 518}])
        c2 = make_chunk(chunk_id="b", subtopic="learner_fee", fees=[{"item": "learner fee", "amount": 518}])
        decisions = apply_policy([c1, c2])
        self.assertTrue(all(d.conflict_group is None for d in decisions))


if __name__ == "__main__":
    unittest.main()
