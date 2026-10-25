from __future__ import annotations

import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


HERE = Path(__file__).resolve().parent
ENTRY = HERE / "apply_finding_generator_live3_catchup.py"
SPEC = importlib.util.spec_from_file_location("finding_generator_live3_entry", ENTRY)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class FindingGeneratorLive3EntryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.portable = self.root / "portable"
        self.live = self.root / "live"
        for relative, _, _ in MODULE.TARGETS:
            source = self.portable / relative
            target = self.live / relative
            source.parent.mkdir(parents=True, exist_ok=True)
            target.parent.mkdir(parents=True, exist_ok=True)
            real_source = MODULE.PORTABLE / relative
            real_target = MODULE.LIVE / relative
            source.write_bytes(real_source.read_bytes())
            target.write_bytes(real_target.read_bytes())
            source.chmod(0o644)
            target.chmod(0o644)
        self.protected_file = self.root / "protected.json"
        self.protected_file.write_text("{}\n", encoding="utf-8")
        self.protected_tree = self.root / "protected-tree"
        self.protected_tree.mkdir()
        (self.protected_tree / "record.txt").write_text("stable\n", encoding="utf-8")
        self.proposal_path = self.root / "proposal.json"
        self.authorization_path = self.root / "authorization.json"
        self.receipt_path = self.root / "receipt.json"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def payloads(self):
        with mock.patch.object(MODULE, "PORTABLE", self.portable), mock.patch.object(MODULE, "LIVE", self.live):
            bindings = []
            for relative, prehash, posthash in MODULE.TARGETS:
                self.assertEqual(MODULE.digest(self.portable / relative), posthash)
                self.assertEqual(MODULE.digest(self.live / relative), prehash)
                bindings.append({
                    "source": str(self.portable / relative),
                    "target": str(self.live / relative),
                    "pre_sha256": prehash,
                    "post_sha256": posthash,
                    "mode": "0644",
                })
            other_live = MODULE.tree_digest(
                self.live,
                {self.live / relative for relative, _, _ in MODULE.TARGETS},
            )
        digests = {
            "target_set_sha256": "1" * 64,
            "apply_sha256": "2" * 64,
            "closure_sha256": "3" * 64,
            "plan_sha256": "4" * 64,
        }
        proposal = {
            "entry": {"sha256": MODULE.digest(ENTRY)},
            "digests": digests,
            "current_live_evidence": {"other_live_tree_sha256": other_live},
        }
        self.proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
        authorization = {
            "schema_version": MODULE.AUTH_SCHEMA,
            "decision": "approved",
            "proposal_path": str(self.proposal_path),
            "proposal_sha256": MODULE.digest(self.proposal_path),
            "entry_sha256": MODULE.digest(ENTRY),
            **digests,
            "target_bindings": bindings,
            "other_live_tree_sha256": other_live,
            "protected_bindings": [
                {"kind": "file", "path": str(self.protected_file), "sha256": MODULE.digest(self.protected_file)},
                {"kind": "tree", "path": str(self.protected_tree), "sha256": MODULE.tree_digest(self.protected_tree)},
            ],
            "receipt_path": str(self.receipt_path),
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        self.authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        self.authorization_path.chmod(0o600)
        return proposal, authorization

    def invoke_preflight(self):
        with mock.patch.object(MODULE, "PORTABLE", self.portable), mock.patch.object(MODULE, "LIVE", self.live):
            return MODULE.preflight(self.authorization_path, self.receipt_path)

    def test_preflight_and_apply_three_exact_targets(self) -> None:
        self.payloads()
        self.invoke_preflight()
        with mock.patch.object(MODULE, "PORTABLE", self.portable), mock.patch.object(MODULE, "LIVE", self.live):
            receipt = MODULE.apply(self.authorization_path, self.receipt_path)
        self.assertEqual(receipt["target_count"], 3)
        self.assertEqual(stat.S_IMODE(self.receipt_path.stat().st_mode), 0o600)
        for relative, _, posthash in MODULE.TARGETS:
            self.assertEqual(MODULE.digest(self.live / relative), posthash)

    def test_rejects_authorization_mode_and_proposal_drift(self) -> None:
        self.payloads()
        self.authorization_path.chmod(0o644)
        with self.assertRaises(MODULE.ApplyError):
            self.invoke_preflight()
        self.authorization_path.chmod(0o600)
        self.proposal_path.write_text("{}\n", encoding="utf-8")
        with self.assertRaises(MODULE.ApplyError):
            self.invoke_preflight()

    def test_rejects_target_prehash_symlink_and_other_live_drift(self) -> None:
        for case in ("prehash", "symlink", "other-live"):
            with self.subTest(case=case):
                self.tearDown()
                self.setUp()
                self.payloads()
                relative = MODULE.TARGETS[0][0]
                target = self.live / relative
                if case == "prehash":
                    target.write_text("drift\n", encoding="utf-8")
                elif case == "symlink":
                    target.unlink()
                    target.symlink_to(self.live / MODULE.TARGETS[1][0])
                else:
                    extra = self.live / "extra.txt"
                    extra.write_text("drift\n", encoding="utf-8")
                with self.assertRaises(MODULE.ApplyError):
                    self.invoke_preflight()

    def test_rejects_protected_binding_drift(self) -> None:
        self.payloads()
        self.protected_file.write_text("drift\n", encoding="utf-8")
        with self.assertRaises(MODULE.ApplyError):
            self.invoke_preflight()

    def test_apply_failure_restores_all_preimages(self) -> None:
        self.payloads()
        before = {relative: (self.live / relative).read_bytes() for relative, _, _ in MODULE.TARGETS}
        original_atomic = MODULE.atomic_bytes
        failed = {"value": False}

        def fail_once(path, content, mode):
            if path == self.live / MODULE.TARGETS[1][0] and not failed["value"]:
                failed["value"] = True
                raise OSError("injected replace failure")
            return original_atomic(path, content, mode)

        with mock.patch.object(MODULE, "PORTABLE", self.portable), mock.patch.object(MODULE, "LIVE", self.live), mock.patch.object(MODULE, "atomic_bytes", side_effect=fail_once):
            with self.assertRaises(OSError):
                MODULE.apply(self.authorization_path, self.receipt_path)
        for relative, _, _ in MODULE.TARGETS:
            self.assertEqual((self.live / relative).read_bytes(), before[relative])


if __name__ == "__main__":
    unittest.main()
