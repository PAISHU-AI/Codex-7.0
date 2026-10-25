#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_a2a_exact2_live_memory.py")
SPEC = importlib.util.spec_from_file_location("a2a_exact2", SOURCE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class A2AExact2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.portable = self.root / "portable"
        self.live = self.root / "live"
        self.audit = self.root / "audit"
        for path in (self.portable / "rollout_summaries", self.live / "rollout_summaries", self.audit):
            path.mkdir(parents=True)
        self.entries = []
        for index, payload in enumerate((b"one\n", b"two\n"), start=1):
            relative = f"rollout_summaries/test-{index}.md"
            source = self.portable / relative
            source.write_bytes(payload)
            source.chmod(0o644)
            self.entries.append({"operation":"no_overwrite_create","relative_path":relative,"source_path":str(source),"source_sha256":MODULE.sha256_file(source),"target_path":str(self.live/relative),"target_pre_sha256":None,"target_prestate":"absent","mode":"0644"})
        self.old = {key:getattr(MODULE,key) for key in ("PORTABLE_ROOT","LIVE_ROOT","AUDIT_DIR","LOCK")}
        MODULE.PORTABLE_ROOT=self.portable; MODULE.LIVE_ROOT=self.live; MODULE.AUDIT_DIR=self.audit; MODULE.LOCK=self.audit/".lock"

    def tearDown(self) -> None:
        for key,value in self.old.items(): setattr(MODULE,key,value)
        self.temp.cleanup()

    def authorization(self) -> Path:
        path=self.audit/"auth.json"
        path.write_text(json.dumps(MODULE.expected_authorization(MODULE.sha256_file(SOURCE))),encoding="utf-8")
        path.chmod(0o600)
        return path

    def test_success_creates_two_and_receipt(self) -> None:
        receipt=self.audit/"receipt.json"
        result=MODULE.apply_transaction(self.entries,self.authorization(),receipt)
        self.assertTrue(result["ok"]); self.assertEqual(result["created_count"],2)
        self.assertEqual(receipt.stat().st_mode & 0o777,0o600)

    def test_existing_target_fails_without_other_write(self) -> None:
        Path(self.entries[1]["target_path"]).write_bytes(b"sentinel")
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_entries(self.entries)
        self.assertFalse(Path(self.entries[0]["target_path"]).exists())

    def test_failure_rolls_back(self) -> None:
        with self.assertRaisesRegex(MODULE.TransactionError,"rolled_back"):
            MODULE.apply_transaction(self.entries,self.authorization(),self.audit/"receipt.json",fail_after=1)
        self.assertFalse(Path(self.entries[0]["target_path"]).exists())


if __name__ == "__main__": unittest.main()
