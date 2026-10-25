from __future__ import annotations

import hashlib
import json
import stat
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class Exact7CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads((ROOT / "EXACT7-CANDIDATE-MANIFEST.json").read_text())

    def test_exact_target_cardinality_and_unique_paths(self) -> None:
        rows = self.manifest["targets"]
        self.assertEqual(7, len(rows))
        self.assertEqual(7, len({row["relative_path"] for row in rows}))

    def test_candidates_match_manifest_hash_and_mode(self) -> None:
        for row in self.manifest["targets"]:
            path = Path(row["candidate_path"])
            self.assertTrue(path.is_file())
            self.assertFalse(path.is_symlink())
            self.assertEqual(row["candidate_post_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(int(row["mode"], 8), stat.S_IMODE(path.stat().st_mode))
            path.read_text(encoding="utf-8")

    def test_evidence_is_private_and_non_authoritative(self) -> None:
        for name in (
            "EXACT7-CONTENT-AWARE-INVENTORY.json",
            "EXACT7-MERGE-LEDGER.json",
            "EXACT7-CANDIDATE-MANIFEST.json",
            "EXACT7-HASH-ONLY-DIFF.json",
            "EXACT7-CANDIDATE-TEST-RECEIPT.json",
            "EXACT7-A1-PORTABLE-PROMOTION-PROPOSAL.json",
            "EXACT7-A2B-READINESS.json",
        ):
            path = ROOT / name
            self.assertEqual(0o600, stat.S_IMODE(path.stat().st_mode))
            data = json.loads(path.read_text())
            self.assertFalse(data.get("mutation_authority", False))

    def test_a2b_remains_unapproved(self) -> None:
        data = json.loads((ROOT / "EXACT7-A2B-READINESS.json").read_text())
        self.assertFalse(data["ready_for_authorization"])
        self.assertFalse(data["authorization_generated"])
        self.assertEqual(0, data["expected_final_difference_count"])


if __name__ == "__main__":
    unittest.main()
