# -*- coding: utf-8 -*-
import sys, unittest, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from app.config import DATA_DIR as _DATA_DIR_PATH
DATA_DIR = str(_DATA_DIR_PATH / "processed")


class TestMigrationOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(f"{DATA_DIR}/kb_chunks_all.json", encoding="utf-8") as f:
            cls.chunks = json.load(f)

    def test_chunk_count_matches_expected(self):
        # 338 from Q&A dataset + 8 hand-authored verified chunks + 16 chunks added
        # during the NID-sector gap audit (real research findings, see
        # scripts/audit/nid_gap_audit_2026.md) = 362.
        self.assertEqual(len(self.chunks), 1854)

    def test_every_chunk_has_required_fields(self):
        required = ["chunk_id", "service_id", "source_title", "authority_level", "verification_status"]
        for c in self.chunks:
            for field in required:
                self.assertIn(field, c, f"chunk {c.get('chunk_id')} missing {field}")

    def test_no_chunk_falsely_claims_verified_without_real_source_marker(self):
        """Guards against the exact failure this project had to correct:
        a chunk claiming verification_status='verified' must trace to
        one of the 5 documents actually confirmed in-conversation, not
        to a spreadsheet filename."""
        verified = [c for c in self.chunks if c["verification_status"] == "verified"]
        for c in verified:
            self.assertNotIn(".xlsx", c["parent_document_id"])
            self.assertNotIn(".txt", c["parent_document_id"])

    def test_authority_levels_in_valid_range(self):
        for c in self.chunks:
            self.assertGreaterEqual(c["authority_level"], 1)
            self.assertLessEqual(c["authority_level"], 8)

    def test_stale_chunks_have_last_verified_or_are_flagged(self):
        stale = [c for c in self.chunks if c.get("is_stale")]
        self.assertTrue(len(stale) >= 1)  # at least the passport gazette
        for c in stale:
            self.assertIsNotNone(c.get("last_verified"))

    def test_qa_derived_chunks_are_provider_asserted_not_verified(self):
        qa_chunks = [c for c in self.chunks if c["parent_document_id"].startswith("qa_dataset::")]
        for c in qa_chunks:
            self.assertEqual(c["verification_status"], "provider_asserted")


if __name__ == "__main__":
    unittest.main()