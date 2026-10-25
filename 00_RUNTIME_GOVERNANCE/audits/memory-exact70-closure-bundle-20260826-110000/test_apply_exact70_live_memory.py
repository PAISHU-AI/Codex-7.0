from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_exact70_live_memory.py")
SPEC = importlib.util.spec_from_file_location("exact70", SOURCE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Exact70TransactionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.portable = self.root / "portable"
        self.live = self.root / "live"
        self.bundle = self.root / "bundle"
        for path in (self.portable / "rollout_summaries", self.live / "rollout_summaries", self.bundle):
            path.mkdir(parents=True)
        self.rows = []
        for index in range(63):
            relative = f"rollout_summaries/create-{index:02d}.md"
            source = self.portable / relative
            source.write_bytes(f"create-{index}\n".encode())
            source.chmod(0o644)
            self.rows.append({"operation": "no_overwrite_create", "relative_path": relative, "source_path": str(source), "source_sha256": MODULE.sha_file(source), "source_mode": "0644", "source_size": source.stat().st_size, "target_path": str(self.live / relative), "target_prestate": "absent"})
        for index in range(7):
            relative = f"replace-{index}.md"
            source, target = self.portable / relative, self.live / relative
            source.write_bytes(f"new-{index}\n".encode()); target.write_bytes(f"old-{index}\n".encode())
            source.chmod(0o600); target.chmod(0o644)
            self.rows.append({"operation": "preimage_bound_replace", "relative_path": relative, "source_path": str(source), "source_sha256": MODULE.sha_file(source), "source_mode": "0600", "source_size": source.stat().st_size, "target_path": str(target), "target_pre_sha256": MODULE.sha_file(target), "target_pre_mode": "0644", "target_pre_size": target.stat().st_size})
        closure = {"fixture": True}
        lineage = {"fixture": True}
        proposal = {
            "schema_version": MODULE.PROPOSAL_SCHEMA,
            "status": "waiting_independent_A2_consumption",
            "mutation_authority": False,
            "targets": self.rows,
            "target_digest": MODULE.sha_bytes(MODULE.canonical([r["target_path"] for r in self.rows])),
            "apply_digest": MODULE.sha_bytes(MODULE.canonical(self.rows)),
            "closure_contract": closure,
            "closure_digest": MODULE.sha_bytes(MODULE.canonical(closure)),
            "lineage": lineage,
        }
        proposal["plan_digest"] = MODULE.sha_bytes(MODULE.canonical({"target_digest": proposal["target_digest"], "apply_digest": proposal["apply_digest"], "closure_digest": proposal["closure_digest"], "lineage": lineage}))
        self.proposal = self.bundle / "proposal.json"
        self.proposal.write_text(json.dumps(proposal), encoding="utf-8"); self.proposal.chmod(0o600)
        self.old = {key: getattr(MODULE, key) for key in ("PORTABLE_ROOT", "LIVE_ROOT", "BUNDLE", "PROPOSAL", "LOCK")}
        MODULE.PORTABLE_ROOT = self.portable; MODULE.LIVE_ROOT = self.live; MODULE.BUNDLE = self.bundle; MODULE.PROPOSAL = self.proposal; MODULE.LOCK = self.bundle / ".lock"

    def tearDown(self) -> None:
        for key, value in self.old.items(): setattr(MODULE, key, value)
        self.temp.cleanup()

    def authorization(self) -> Path:
        proposal = json.loads(self.proposal.read_text())
        value = MODULE.expected_authorization(proposal, MODULE.sha_file(self.proposal), MODULE.sha_file(SOURCE), approved=True, mutation_authority=True)
        path = self.bundle / "auth.json"; path.write_text(json.dumps(value), encoding="utf-8"); path.chmod(0o600); return path

    def test_success_mixed_transaction_and_private_receipt(self) -> None:
        receipt = self.bundle / "receipt.json"
        result = MODULE.apply_transaction(self.rows, self.authorization(), receipt)
        self.assertTrue(result["ok"]); self.assertEqual((63, 7), (result["created_count"], result["replaced_count"])); self.assertEqual(0o600, receipt.stat().st_mode & 0o777)
        for row in self.rows: self.assertEqual(row["source_sha256"], MODULE.sha_file(Path(row["target_path"])))

    def test_existing_create_target_causes_zero_write(self) -> None:
        target = Path(self.rows[10]["target_path"]); target.write_bytes(b"sentinel")
        replace_target = Path(self.rows[-1]["target_path"]); before = replace_target.read_bytes()
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_targets(self.rows)
        self.assertFalse(Path(self.rows[0]["target_path"]).exists()); self.assertEqual(before, replace_target.read_bytes())

    def test_replace_prehash_drift_causes_zero_write(self) -> None:
        target = Path(self.rows[-1]["target_path"]); target.write_bytes(b"drift")
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_targets(self.rows)
        self.assertFalse(Path(self.rows[0]["target_path"]).exists())

    def test_mixed_failure_rolls_back_creates_and_replacements(self) -> None:
        before = {row["relative_path"]: (Path(row["target_path"]).read_bytes(), Path(row["target_path"]).stat().st_mode & 0o777) for row in self.rows if row["operation"] == "preimage_bound_replace"}
        with self.assertRaisesRegex(MODULE.TransactionError, "rolled_back"):
            MODULE.apply_transaction(self.rows, self.authorization(), self.bundle / "receipt.json", fail_after=65)
        self.assertTrue(all(not Path(row["target_path"]).exists() for row in self.rows if row["operation"] == "no_overwrite_create"))
        for row in self.rows[63:]:
            target = Path(row["target_path"]); payload, mode = before[row["relative_path"]]; self.assertEqual(payload, target.read_bytes()); self.assertEqual(mode, target.stat().st_mode & 0o777)

    def test_authorization_drift_rejected(self) -> None:
        path = self.authorization(); value = json.loads(path.read_text()); value["target_count"] = 69; path.write_text(json.dumps(value)); path.chmod(0o600)
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_authorization(path, json.loads(self.proposal.read_text()))


if __name__ == "__main__":
    unittest.main()
