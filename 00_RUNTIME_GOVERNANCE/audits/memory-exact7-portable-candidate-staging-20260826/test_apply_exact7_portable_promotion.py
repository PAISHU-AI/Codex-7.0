#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_exact7_portable_promotion.py")
SPEC = importlib.util.spec_from_file_location("exact7_a1", SOURCE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Exact7PortablePromotionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.portable = self.root / "portable"
        self.live = self.root / "live"
        self.staging = self.root / "staging"
        for path in (self.portable, self.live, self.staging / "candidate-memory"):
            path.mkdir(parents=True)
        self.entries=[]
        for index in (1,2):
            rel=f"item-{index}.md"; target=self.portable/rel; live=self.live/rel; candidate=self.staging/"candidate-memory"/rel
            target.write_bytes(f"portable-{index}\n".encode()); live.write_bytes(f"live-{index}\n".encode()); candidate.write_bytes(f"merged-{index}\n".encode())
            for path in (target,live,candidate): path.chmod(0o644)
            self.entries.append({"candidate_path":str(candidate),"candidate_post_sha256":MODULE.sha256_file(candidate),"live_current_sha256":MODULE.sha256_file(live),"live_source_path":str(live),"mode":"0644","operation":"preimage_bound_replace","portable_pre_sha256":MODULE.sha256_file(target),"portable_target_path":str(target),"relative_path":rel})
        self.old={k:getattr(MODULE,k) for k in ("PORTABLE_ROOT","LIVE_ROOT","STAGING","LOCK")}
        MODULE.PORTABLE_ROOT=self.portable; MODULE.LIVE_ROOT=self.live; MODULE.STAGING=self.staging; MODULE.LOCK=self.staging/".lock"

    def tearDown(self) -> None:
        for key,value in self.old.items(): setattr(MODULE,key,value)
        self.temp.cleanup()

    def authorization(self) -> Path:
        path=self.staging/"auth.json"; path.write_text(json.dumps(MODULE.expected_authorization(MODULE.sha256_file(SOURCE))),encoding="utf-8"); path.chmod(0o600); return path

    def test_success_replaces_exact_targets_and_writes_private_receipt(self) -> None:
        receipt=self.staging/"receipt.json"; result=MODULE.apply_transaction(self.entries,self.authorization(),receipt)
        self.assertTrue(result["ok"]); self.assertEqual(result["replaced_count"],2); self.assertEqual(receipt.stat().st_mode & 0o777,0o600)
        for entry in self.entries: self.assertEqual(MODULE.sha256_file(Path(entry["portable_target_path"])),entry["candidate_post_sha256"])

    def test_prehash_drift_fails_before_write(self) -> None:
        Path(self.entries[1]["portable_target_path"]).write_bytes(b"drift")
        original=Path(self.entries[0]["portable_target_path"]).read_bytes()
        with self.assertRaises(MODULE.TransactionError): MODULE.validate_targets(self.entries)
        self.assertEqual(Path(self.entries[0]["portable_target_path"]).read_bytes(),original)

    def test_failure_restores_all_preimages(self) -> None:
        before={e["relative_path"]:Path(e["portable_target_path"]).read_bytes() for e in self.entries}
        with self.assertRaisesRegex(MODULE.TransactionError,"rolled_back"):
            MODULE.apply_transaction(self.entries,self.authorization(),self.staging/"receipt.json",fail_after=1)
        for entry in self.entries: self.assertEqual(Path(entry["portable_target_path"]).read_bytes(),before[entry["relative_path"]])


if __name__ == "__main__": unittest.main()
