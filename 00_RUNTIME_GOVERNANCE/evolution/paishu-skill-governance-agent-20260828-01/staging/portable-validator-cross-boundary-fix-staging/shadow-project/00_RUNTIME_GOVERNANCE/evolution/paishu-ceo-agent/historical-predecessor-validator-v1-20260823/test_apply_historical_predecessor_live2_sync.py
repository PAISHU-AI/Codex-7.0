from __future__ import annotations

import hashlib
import importlib.util
import json
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().with_name("apply_historical_predecessor_live2_sync.py")
SPEC = importlib.util.spec_from_file_location("live2_apply", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class Live2ApplyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.portable = self.project / "portable"
        self.live = self.root / "live"
        self.current = self.project / "current"
        for root in (self.portable, self.live, self.current):
            root.mkdir(parents=True)
        self.relative_test = "tests/test_historical_predecessor_validator.py"
        self.relative_engine = "scripts/task_queue.py"
        for relative, content, mode in (
            (self.relative_test, b"new test\n", 0o644),
            (self.relative_engine, b"new engine\n", 0o600),
        ):
            path = self.portable / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            path.chmod(mode)
        old_engine = self.live / self.relative_engine
        old_engine.parent.mkdir(parents=True)
        (self.live / "tests").mkdir()
        old_engine.write_bytes(b"old engine\n")
        old_engine.chmod(0o600)
        (self.live / "protected.txt").write_text("protected\n", encoding="utf-8")
        (self.portable / "protected.txt").write_text("portable protected\n", encoding="utf-8")
        (self.current / "package.bin").write_bytes(b"current")
        self.queue = self.project / "queue.json"
        self.runtime = self.project / "runtime-version.json"
        self.finding = self.project / "FINDINGS.jsonl"
        self.real14 = self.project / "real14.json"
        for path, data in (
            (self.queue, b"queue"), (self.runtime, b"runtime"),
            (self.finding, b"finding"), (self.real14, b"{}"),
        ):
            path.write_bytes(data)
        self.source_proposal = self.project / "source-proposal.json"
        self.source_proposal.write_text("{}\n", encoding="utf-8")
        self.proposal = self.project / "proposal.json"
        self.authorization = self.project / "authorization.json"
        self.receipt = self.project / "receipt.json"
        self.patches = (
            mock.patch.object(MODULE, "PROJECT", self.project),
            mock.patch.object(MODULE, "PORTABLE", self.portable),
            mock.patch.object(MODULE, "LIVE", self.live),
            mock.patch.object(MODULE, "CURRENT", self.current),
            mock.patch.object(MODULE, "REAL14", {"real14.json"}),
        )
        for patch in self.patches:
            patch.start()
        self.write_proposal()

    def tearDown(self) -> None:
        for patch in reversed(self.patches):
            patch.stop()
        self.temp.cleanup()

    @staticmethod
    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def write_proposal(self) -> dict:
        rows = []
        for relative in (self.relative_test, self.relative_engine):
            source = self.portable / relative
            target = self.live / relative
            missing = not target.exists() and not target.is_symlink()
            rows.append({
                "relative_target": relative,
                "portable_source": str(source),
                "portable_sha256": self.sha(source),
                "portable_mode": stat.S_IMODE(source.stat().st_mode),
                "live_target": str(target),
                "live_pre_sha256": "missing" if missing else self.sha(target),
                "live_pre_mode": None if missing else stat.S_IMODE(target.stat().st_mode),
                "apply_semantics": "no-overwrite-create" if missing else "atomic-replace-with-preimage",
            })
        target_view = [
            {"live_target": row["live_target"], "live_pre_sha256": row["live_pre_sha256"]}
            for row in rows
        ]
        proposal = {
            "schema_version": MODULE.PROPOSAL_SCHEMA,
            "mutation_authority": False,
            "source_proposal": {
                "path": str(self.source_proposal),
                "sha256": self.sha(self.source_proposal),
            },
            "apply_entry": {"path": str(SCRIPT), "sha256": self.sha(SCRIPT)},
            "targets": rows,
            "dependency_order": [self.relative_test, self.relative_engine],
            "protected_state": {
                "queue": [str(self.queue), self.sha(self.queue)],
                "runtime_version": [str(self.runtime), self.sha(self.runtime)],
                "finding_snapshot": [str(self.finding), self.sha(self.finding)],
                "real14_manifest_digest": MODULE.real14_digest(),
                "current_tree_digest": MODULE.tree_digest(self.current),
                "other_live_boundary_digest": MODULE.other_live_digest(),
            },
        }
        target_digest = hashlib.sha256(MODULE.canonical(target_view)).hexdigest()
        apply_digest = hashlib.sha256(MODULE.canonical(rows)).hexdigest()
        closure = {
            "source_proposal_sha256": proposal["source_proposal"]["sha256"],
            "apply_entry_sha256": proposal["apply_entry"]["sha256"],
            "queue_sha256": proposal["protected_state"]["queue"][1],
            "runtime_version_sha256": proposal["protected_state"]["runtime_version"][1],
            "finding_snapshot_sha256": proposal["protected_state"]["finding_snapshot"][1],
            "real14_manifest_digest": proposal["protected_state"]["real14_manifest_digest"],
            "current_tree_digest": proposal["protected_state"]["current_tree_digest"],
            "other_live_boundary_digest": proposal["protected_state"]["other_live_boundary_digest"],
        }
        closure_digest = hashlib.sha256(MODULE.canonical(closure)).hexdigest()
        plan = {
            "target_set_digest": target_digest,
            "apply_digest": apply_digest,
            "closure_digest": closure_digest,
            "dependency_order": proposal["dependency_order"],
            "rollback": "restore1-remove1",
            "home_platform_permission_required": True,
            "authorized": False,
        }
        proposal["digests"] = {
            "target_set_digest": target_digest,
            "apply_digest": apply_digest,
            "closure_digest": closure_digest,
            "plan_digest": hashlib.sha256(MODULE.canonical(plan)).hexdigest(),
        }
        self.proposal.write_text(json.dumps(proposal, indent=2) + "\n", encoding="utf-8")
        return proposal

    def write_authorization(self, proposal: dict, *, mode: int = 0o600) -> None:
        value = {
            "schema_version": MODULE.AUTH_SCHEMA,
            "approved": True,
            "action_class": "A2",
            "proposal_sha256": self.sha(self.proposal),
            "apply_entry_sha256": proposal["apply_entry"]["sha256"],
            "target_set_digest": proposal["digests"]["target_set_digest"],
            "apply_digest": proposal["digests"]["apply_digest"],
            "closure_digest": proposal["digests"]["closure_digest"],
            "plan_digest": proposal["digests"]["plan_digest"],
            "home_platform_permission_independent": True,
            "live_only": True,
            "receipt_realpath": str(self.receipt),
        }
        self.authorization.write_text(json.dumps(value) + "\n", encoding="utf-8")
        self.authorization.chmod(mode)

    def test_preflight_and_dry_run_are_zero_write(self) -> None:
        proposal, _ = MODULE.strict_json(self.proposal)
        before = MODULE.inventory(self.live)
        self.assertEqual(len(MODULE.preflight(proposal)), 2)
        self.assertEqual(MODULE.inventory(self.live), before)
        self.assertFalse(self.receipt.exists())

    def test_apply_success_on_temp_mirror(self) -> None:
        proposal = json.loads(self.proposal.read_text())
        self.write_authorization(proposal)
        receipt = MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.assertTrue(receipt["posthash_parity"])
        self.assertEqual(self.sha(self.live / self.relative_test), self.sha(self.portable / self.relative_test))
        self.assertEqual(self.sha(self.live / self.relative_engine), self.sha(self.portable / self.relative_engine))
        self.assertEqual(stat.S_IMODE(self.receipt.stat().st_mode), 0o600)

    def test_authorization_mode_and_digest_drift_fail(self) -> None:
        proposal = json.loads(self.proposal.read_text())
        before = MODULE.inventory(self.live)
        self.write_authorization(proposal, mode=0o644)
        with self.assertRaises(MODULE.Live2Error):
            MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.write_authorization(proposal)
        value = json.loads(self.authorization.read_text())
        value["plan_digest"] = "0" * 64
        self.authorization.write_text(json.dumps(value), encoding="utf-8")
        self.authorization.chmod(0o600)
        with self.assertRaises(MODULE.Live2Error):
            MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.assertEqual(MODULE.inventory(self.live), before)

    def test_path_symlink_other_boundary_and_proposal_drift_fail(self) -> None:
        before = MODULE.inventory(self.live)
        proposal = json.loads(self.proposal.read_text())
        proposal["targets"][0]["live_target"] = str(self.root / "outside")
        self.proposal.write_text(json.dumps(proposal), encoding="utf-8")
        with self.assertRaises(MODULE.Live2Error):
            MODULE.preflight(proposal)
        proposal = self.write_proposal()
        (self.live / "other.txt").write_text("drift", encoding="utf-8")
        with self.assertRaises(MODULE.Live2Error):
            MODULE.preflight(proposal)
        (self.live / "other.txt").unlink()
        engine = self.live / self.relative_engine
        engine.unlink()
        engine.symlink_to(self.portable / self.relative_engine)
        with self.assertRaises(MODULE.Live2Error):
            MODULE.preflight(proposal)
        self.assertNotEqual(MODULE.inventory(self.live), before)

    def test_replace_failure_compensates_create(self) -> None:
        proposal = json.loads(self.proposal.read_text())
        self.write_authorization(proposal)
        before = (self.live / self.relative_engine).read_bytes()
        with mock.patch.object(MODULE, "publish_replace", side_effect=OSError("replace")):
            with self.assertRaises(OSError):
                MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.assertEqual((self.live / self.relative_engine).read_bytes(), before)
        self.assertFalse((self.live / self.relative_test).exists())

    def test_post_replace_failure_restores_and_removes_create(self) -> None:
        proposal = json.loads(self.proposal.read_text())
        self.write_authorization(proposal)
        before = (self.live / self.relative_engine).read_bytes()
        original = MODULE.publish_replace
        calls = {"count": 0}

        def fail_after(target, data, mode):
            calls["count"] += 1
            result = original(target, data, mode)
            if calls["count"] == 1:
                raise OSError("after replace")
            return result

        with mock.patch.object(MODULE, "publish_replace", side_effect=fail_after):
            with self.assertRaises(OSError):
                MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.assertEqual((self.live / self.relative_engine).read_bytes(), before)
        self.assertFalse((self.live / self.relative_test).exists())

    def test_create_failure_leaves_no_target(self) -> None:
        proposal = json.loads(self.proposal.read_text())
        self.write_authorization(proposal)
        with mock.patch.object(MODULE, "publish_create", side_effect=OSError("create")):
            with self.assertRaises(OSError):
                MODULE.apply(self.proposal, self.authorization, self.receipt)
        self.assertFalse((self.live / self.relative_test).exists())


if __name__ == "__main__":
    unittest.main()
