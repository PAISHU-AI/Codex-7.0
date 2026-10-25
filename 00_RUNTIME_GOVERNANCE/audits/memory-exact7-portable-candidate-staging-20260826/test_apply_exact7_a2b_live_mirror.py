#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_exact7_a2b_live_mirror.py")
SPEC = importlib.util.spec_from_file_location("exact7_a2b", SOURCE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Exact7A2BTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name); self.portable=self.root/"portable"; self.live=self.root/"live"; self.staging=self.root/"staging"
        for path in (self.portable,self.live,self.staging): path.mkdir(parents=True)
        self.entries=[]
        for index in (1,2):
            rel=f"item-{index}.md"; source=self.portable/rel; target=self.live/rel
            source.write_bytes(f"merged-{index}\n".encode()); target.write_bytes(f"old-{index}\n".encode()); source.chmod(0o600); target.chmod(0o644)
            self.entries.append({"operation":"preimage_bound_replace","relative_path":rel,"source_portable_path":str(source),"source_sha256":MODULE.sha256_file(source),"source_mode":"0600","target_live_path":str(target),"target_pre_sha256":MODULE.sha256_file(target),"target_pre_mode":"0644"})
        self.old={k:getattr(MODULE,k) for k in ("PORTABLE_ROOT","LIVE_ROOT","STAGING","LOCK")}; MODULE.PORTABLE_ROOT=self.portable; MODULE.LIVE_ROOT=self.live; MODULE.STAGING=self.staging; MODULE.LOCK=self.staging/".lock"

    def tearDown(self) -> None:
        for key,value in self.old.items(): setattr(MODULE,key,value)
        self.temp.cleanup()

    def authorization(self) -> Path:
        path=self.staging/"auth.json"; path.write_text(json.dumps(MODULE.expected_authorization(MODULE.sha256_file(SOURCE))),encoding="utf-8"); path.chmod(0o600); return path

    def test_success_replaces_and_applies_source_mode(self) -> None:
        receipt=self.staging/"receipt.json"; result=MODULE.apply_transaction(self.entries,self.authorization(),receipt)
        self.assertTrue(result["ok"]); self.assertEqual(result["replaced_count"],2); self.assertEqual(receipt.stat().st_mode & 0o777,0o600)
        for row in self.entries: self.assertEqual(MODULE.sha256_file(Path(row["target_live_path"])),row["source_sha256"]); self.assertEqual(Path(row["target_live_path"]).stat().st_mode & 0o777,0o600)

    def test_prehash_drift_fails_before_write(self) -> None:
        Path(self.entries[1]["target_live_path"]).write_bytes(b"drift"); before=Path(self.entries[0]["target_live_path"]).read_bytes()
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_targets(self.entries)
        self.assertEqual(Path(self.entries[0]["target_live_path"]).read_bytes(),before)

    def test_failure_restores_bytes_and_original_modes(self) -> None:
        before={row["relative_path"]:(Path(row["target_live_path"]).read_bytes(),Path(row["target_live_path"]).stat().st_mode & 0o777) for row in self.entries}
        with self.assertRaisesRegex(MODULE.TransactionError,"rolled_back"):
            MODULE.apply_transaction(self.entries,self.authorization(),self.staging/"receipt.json",fail_after=1)
        for row in self.entries:
            payload,mode=before[row["relative_path"]]; target=Path(row["target_live_path"]); self.assertEqual(target.read_bytes(),payload); self.assertEqual(target.stat().st_mode & 0o777,mode)


if __name__ == "__main__": unittest.main()
