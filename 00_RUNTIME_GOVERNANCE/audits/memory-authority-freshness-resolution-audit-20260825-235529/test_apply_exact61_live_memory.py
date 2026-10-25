#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_exact61_live_memory.py")
SPEC = importlib.util.spec_from_file_location("exact61", SOURCE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Exact61TransactionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.portable = self.root / "portable"
        self.live = self.root / "live"
        self.audit = self.root / "audit"
        for root in (self.portable / "rollout_summaries", self.live / "rollout_summaries", self.audit):
            root.mkdir(parents=True)
        self.entries = []
        for index, payload in enumerate((b"alpha\n", b"beta\n"), start=1):
            relative = f"rollout_summaries/item-{index}.md"
            source = self.portable / relative
            source.write_bytes(payload)
            source.chmod(0o644)
            self.entries.append({
                "operation": "no_overwrite_create",
                "relative_path": relative,
                "source_path": str(source),
                "target_path": str(self.live / relative),
                "source_sha256": MODULE.sha256_file(source),
                "source_mode": "0644",
                "source_size": len(payload),
                "target_prestate": "absent",
            })
        self.originals = {name: getattr(MODULE, name) for name in ("PORTABLE_ROOT", "LIVE_ROOT", "AUDIT_DIR", "LOCK")}
        MODULE.PORTABLE_ROOT = self.portable
        MODULE.LIVE_ROOT = self.live
        MODULE.AUDIT_DIR = self.audit
        MODULE.LOCK = self.audit / ".lock"

    def tearDown(self) -> None:
        for name, value in self.originals.items():
            setattr(MODULE, name, value)
        self.temp.cleanup()

    def authorization(self) -> Path:
        path = self.audit / "authorization.json"
        value = MODULE.expected_authorization(MODULE.sha256_file(SOURCE))
        path.write_text(json.dumps(value), encoding="utf-8")
        path.chmod(0o600)
        return path

    def test_success_creates_exact_targets_and_private_receipt(self) -> None:
        receipt = self.audit / "receipt.json"
        result = MODULE.apply_transaction(self.entries, self.authorization(), receipt)
        self.assertTrue(result["ok"])
        self.assertEqual(result["created_count"], 2)
        self.assertEqual(receipt.stat().st_mode & 0o777, 0o600)
        for entry in self.entries:
            self.assertEqual(MODULE.sha256_file(Path(entry["target_path"])), entry["source_sha256"])

    def test_existing_target_fails_before_any_create(self) -> None:
        Path(self.entries[1]["target_path"]).write_bytes(b"sentinel")
        with self.assertRaises(MODULE.TransactionError):
            MODULE.validate_targets(self.entries)
        self.assertFalse(Path(self.entries[0]["target_path"]).exists())
        self.assertEqual(Path(self.entries[1]["target_path"]).read_bytes(), b"sentinel")

    def test_injected_failure_rolls_back_created_files(self) -> None:
        with self.assertRaisesRegex(MODULE.TransactionError, "rolled_back"):
            MODULE.apply_transaction(self.entries, self.authorization(), self.audit / "receipt.json", fail_after=1)
        self.assertFalse(Path(self.entries[0]["target_path"]).exists())
        self.assertFalse((self.audit / "receipt.json").exists())

    def test_authorization_drift_rejected(self) -> None:
        path = self.authorization()
        value = json.loads(path.read_text())
        value["target_count"] = 62
        path.write_text(json.dumps(value), encoding="utf-8")
        path.chmod(0o600)
        with self.assertRaises(MODULE.TransactionError):
            MODULE.validate_authorization(path)


if __name__ == "__main__":
    unittest.main()
