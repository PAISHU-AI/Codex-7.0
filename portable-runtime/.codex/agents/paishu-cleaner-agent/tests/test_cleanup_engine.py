from __future__ import annotations

import datetime as dt
import copy
import hashlib
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path


TEST_FILE = Path(__file__).resolve()
DIRECT_AGENT_ROOT = TEST_FILE.parents[1]
if (DIRECT_AGENT_ROOT / "scripts" / "cleanup_engine.py").is_file():
    CANDIDATE_ROOT = None
    AGENT_ROOT = DIRECT_AGENT_ROOT
    if "portable-runtime" in AGENT_ROOT.parts:
        PROJECT_ROOT = AGENT_ROOT.parents[3]
    else:
        configured_project = os.environ.get("PAISHU_PROJECT_ROOT_UNDER_TEST")
        PROJECT_ROOT = Path(configured_project).resolve() if configured_project else None
    GOVERNANCE_ROOT = (
        PROJECT_ROOT / "00_RUNTIME_GOVERNANCE"
        if PROJECT_ROOT is not None
        else AGENT_ROOT / "_project_evidence_unavailable"
    )
else:
    CANDIDATE_ROOT = TEST_FILE.parents[3]
    AGENT_ROOT = CANDIDATE_ROOT / "staging" / "paishu-cleaner-agent"
    GOVERNANCE_ROOT = CANDIDATE_ROOT.parents[2]
SCRIPT = AGENT_ROOT / "scripts" / "cleanup_engine.py"
REAL_REPORT = (
    GOVERNANCE_ROOT
    / "cleanup"
    / "current-release-residue-s1-20260821"
    / "SCAN-REPORT-V3.json"
)
P0_RECEIPT = (
    GOVERNANCE_ROOT
    / "cleanup"
    / "current-release-p0-apply-20260821"
    / "P0-RECEIPT.json"
)


def load_module():
    spec = importlib.util.spec_from_file_location("paishu_cleanup_engine", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def closed_checker(_path: str):
    return {"status": "closed", "method": "unit_test"}


class Fixture:
    def __init__(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="paishu-cleaner-test-")
        self.root = Path(self._temporary.name).resolve()

    def close(self) -> None:
        self._temporary.cleanup()

    def file(self, relative: str, content: bytes = b"x") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def directory(self, relative: str) -> Path:
        path = self.root / relative
        path.mkdir(parents=True, exist_ok=True)
        return path


TEST_DIR = str(Path(__file__).resolve().parent)
if TEST_DIR not in sys.path:
    sys.path.insert(0, TEST_DIR)
from _cleanup_engine_cases_1 import CleanupEngineCases1
from _cleanup_engine_cases_2 import CleanupEngineCases2

class CleanupEngineTests(CleanupEngineCases1, CleanupEngineCases2, unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = load_module()

    def setUp(self) -> None:
        self.fixture = Fixture()
        self.addCleanup(self.fixture.close)
        self.now = dt.datetime(2026, 7, 19, 8, 0, tzinfo=dt.timezone.utc)

    def old(self, path: Path, days: int = 45) -> None:
        timestamp = (self.now - dt.timedelta(days=days)).timestamp()
        os.utime(path, (timestamp, timestamp), follow_symlinks=False)

    def scan(self, **kwargs):
        return self.engine.scan_roots(
            [str(self.fixture.root)],
            open_checker=closed_checker,
            now=self.now,
            run_id="test-run-0001",
            **kwargs,
        )

    def by_name(self, report, name: str):
        return [item for item in report["items"] if Path(item["path"]).name == name]


























































class ApprovedPycacheApplyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = load_module()

    def setUp(self) -> None:
        self.fixture = Fixture()
        self.addCleanup(self.fixture.close)

    def closed(self, _path: str):
        return {"status": "closed", "method": "unit_test"}

    def make_case(self, names=("a.cpython-314.pyc",), directory="pkg/__pycache__"):
        cache = self.fixture.directory(directory)
        files = [self.fixture.file(f"{directory}/{name}", f"bytecode-{name}".encode()) for name in names]
        report, _ = self.engine.scan_roots(
            [str(self.fixture.root)],
            open_checker=self.closed,
            run_id="pycache-run-0001",
            session_id="pycache-session-0001",
            batch_id="pycache-batch-0001",
        )
        plan = self.engine.freeze_approved_pycache_plan(
            report,
            approved_roots=[str(self.fixture.root)],
            file_paths=sorted(str(path) for path in files),
            directory_paths=[str(cache)],
            open_checker=self.closed,
        )
        approval, permission = self.documents(plan)
        return report, plan, approval, permission, files, cache

    def make_ten_target_case(self):
        layout = {
            "one/__pycache__": ("a.cpython-314.pyc", "b.cpython-314.pyc"),
            "two/__pycache__": ("c.cpython-314.pyc", "d.cpython-314.pyc"),
            "three/__pycache__": ("e.cpython-314.pyc",),
            "four/__pycache__": ("f.cpython-314.pyc",),
        }
        directories = [self.fixture.directory(directory) for directory in layout]
        files = [
            self.fixture.file(f"{directory}/{name}", f"bytecode-{name}".encode())
            for directory, names in layout.items()
            for name in names
        ]
        report, _ = self.engine.scan_roots(
            [str(self.fixture.root)],
            open_checker=self.closed,
            run_id="pycache-run-ten-targets",
            session_id="pycache-session-ten-targets",
            batch_id="pycache-batch-ten-targets",
        )
        plan = self.engine.freeze_approved_pycache_plan(
            report,
            approved_roots=[str(self.fixture.root)],
            file_paths=sorted(str(path) for path in files),
            directory_paths=sorted(str(path) for path in directories),
            open_checker=self.closed,
        )
        approval, permission = self.documents(plan)
        return report, plan, approval, permission, files, directories

    def assert_ten_targets_present(self, files, directories):
        self.assertEqual(sum(path.exists() for path in files), 6)
        self.assertEqual(sum(path.exists() for path in directories), 4)

    def documents(self, plan):
        roots = [row["path"] for row in plan["approved_roots"]]
        common = {
            "approved": True,
            "run_id": plan["run_id"],
            "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"],
            "target_order": copy.deepcopy(plan["target_order"]),
            "approved_roots": roots,
        }
        return (
            {"schema": self.engine.PYCACHE_APPROVAL_SCHEMA, **common},
            {"schema": self.engine.PYCACHE_PERMISSION_SCHEMA, **common},
        )

    def rebind(self, plan):
        plan["plan_sha256"] = self.engine._pycache_plan_digest(plan)
        return self.documents(plan)

    def apply(self, report, plan, approval, permission, **kwargs):
        return self.engine.apply_approved_pycache_v1(
            report, plan, approval, permission, open_checker=self.closed, **kwargs
        )

    def test_positive_exact_files_then_empty_directory(self):
        report, plan, approval, permission, files, cache = self.make_case(
            names=("a.cpython-314.pyc", "b.cpython-314.pyc")
        )
        receipt = self.apply(report, plan, approval, permission)
        self.assertEqual(receipt["status"], "complete")
        self.assertEqual(receipt["completed_targets"], plan["target_order"])
        self.assertTrue(receipt["writes_performed"])
        self.assertFalse(cache.exists())
        self.assertTrue(all(not path.exists() for path in files))

    def test_wrong_inode_hash_mode_size_and_device_all_block_before_write(self):
        fields = {
            "inode": lambda value: value + 1,
            "content_sha256": lambda _value: "0" * 64,
            "mode": lambda value: value ^ 0o100,
            "size": lambda value: value + 1,
            "device": lambda value: value + 1,
        }
        for field, mutate in fields.items():
            with self.subTest(field=field):
                report, plan, _, _, files, cache = self.make_case()
                plan[field if False else "files"][0][field] = mutate(plan["files"][0][field])
                approval, permission = self.rebind(plan)
                with self.assertRaises(self.engine.CleanupSafetyError):
                    self.apply(report, plan, approval, permission)
                self.assertTrue(files[0].exists())
                self.assertTrue(cache.exists())

    def test_symlink_file_and_directory_are_rejected(self):
        target = self.fixture.file("real/a.pyc", b"x")
        cache = self.fixture.directory("pkg/__pycache__")
        link_file = cache / "a.pyc"
        link_file.symlink_to(target)
        report, _ = self.engine.scan_roots([str(self.fixture.root)], open_checker=self.closed)
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)],
                file_paths=[str(link_file)], directory_paths=[str(cache)], open_checker=self.closed,
            )
        cache.unlink() if cache.is_symlink() else None
        real_cache = self.fixture.directory("real-cache")
        symlink_cache = self.fixture.root / "other" / "__pycache__"
        symlink_cache.parent.mkdir()
        symlink_cache.symlink_to(real_cache, target_is_directory=True)
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)], file_paths=[str(target)],
                directory_paths=[str(symlink_cache)], open_checker=self.closed,
            )

    def test_hardlink_extra_file_and_nonempty_directory_are_rejected(self):
        cache = self.fixture.directory("pkg/__pycache__")
        original = self.fixture.file("pkg/__pycache__/a.pyc", b"x")
        os.link(original, self.fixture.root / "a-hard.pyc")
        report, _ = self.engine.scan_roots([str(self.fixture.root)], open_checker=self.closed)
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)], file_paths=[str(original)],
                directory_paths=[str(cache)], open_checker=self.closed,
            )
        os.unlink(self.fixture.root / "a-hard.pyc")
        self.fixture.file("pkg/__pycache__/extra.txt", b"not-approved")
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "extra entry"):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)], file_paths=[str(original)],
                directory_paths=[str(cache)], open_checker=self.closed,
            )

    def test_open_handle_state_blocks_freeze_and_apply(self):
        report, plan, approval, permission, files, cache = self.make_case()
        def opened(path):
            return {"status": "open" if path == str(files[0]) else "closed", "method": "unit_test"}
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "open"):
            self.engine.apply_approved_pycache_v1(
                report, plan, approval, permission, open_checker=opened
            )
        self.assertTrue(files[0].exists())
        self.assertTrue(cache.exists())

    def test_phase_a_real_lsof_does_not_observe_phase_b_self_held_descriptors(self):
        if self.engine.shutil.which("lsof") is None:
            self.skipTest("lsof unavailable")
        report, plan, approval, permission, files, directories = self.make_ten_target_case()
        opened_count = 0
        original_open = self.engine._open_regular_path_nofollow

        def record_open(path):
            nonlocal opened_count
            opened_count += 1
            return original_open(path)

        def real_checker(path):
            self.assertEqual(
                opened_count,
                0,
                f"open checker ran after this apply retained target descriptors: {path}",
            )
            return self.engine._default_open_checker(path)

        with mock.patch.object(self.engine, "_open_regular_path_nofollow", side_effect=record_open):
            receipt = self.engine.apply_approved_pycache_v1(
                report, plan, approval, permission, open_checker=real_checker
            )
        self.assertEqual(receipt["status"], "complete")
        self.assertEqual(opened_count, 6)
        self.assertTrue(all(not path.exists() for path in files + directories))

    def _start_external_holder(self, path, *, directory=False):
        source = (
            "import os,sys,time; os.chdir(sys.argv[1]); "
            "print('READY', flush=True); time.sleep(30)"
            if directory
            else "import sys,time; h=open(sys.argv[1],'rb'); "
            "print('READY', flush=True); time.sleep(30)"
        )
        process = subprocess.Popen(
            [sys.executable, "-c", source, str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        def cleanup_process():
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()
        self.addCleanup(cleanup_process)
        self.assertEqual(process.stdout.readline().strip(), "READY")
        return process

    def test_real_external_file_and_directory_holders_each_block_all_ten(self):
        if self.engine.shutil.which("lsof") is None:
            self.skipTest("lsof unavailable")
        for holder_kind in ("file", "directory"):
            with self.subTest(holder_kind=holder_kind):
                report, plan, approval, permission, files, directories = self.make_ten_target_case()
                target = files[0] if holder_kind == "file" else directories[0]
                holder = self._start_external_holder(target, directory=holder_kind == "directory")
                with self.assertRaisesRegex(self.engine.CleanupSafetyError, "open"):
                    self.engine.apply_approved_pycache_v1(
                        report, plan, approval, permission
                    )
                self.assert_ten_targets_present(files, directories)
                holder.terminate()
                holder.wait(timeout=5)

    def test_mixed_current_process_and_external_holders_still_block_all_ten(self):
        if self.engine.shutil.which("lsof") is None:
            self.skipTest("lsof unavailable")
        report, plan, approval, permission, files, directories = self.make_ten_target_case()
        holder = self._start_external_holder(files[1])
        with files[0].open("rb"):
            with self.assertRaisesRegex(self.engine.CleanupSafetyError, "open"):
                self.engine.apply_approved_pycache_v1(
                    report, plan, approval, permission
                )
        self.assert_ten_targets_present(files, directories)
        holder.terminate()
        holder.wait(timeout=5)

    def test_lsof_unavailable_timeout_and_indeterminate_block_all_ten(self):
        cases = {
            "unavailable": (
                mock.patch.object(self.engine.shutil, "which", return_value=None),
                None,
            ),
            "timeout": (
                mock.patch.object(self.engine.shutil, "which", return_value="/usr/sbin/lsof"),
                mock.patch.object(
                    self.engine.subprocess,
                    "run",
                    side_effect=subprocess.TimeoutExpired(["lsof"], 5),
                ),
            ),
            "indeterminate": (
                mock.patch.object(self.engine.shutil, "which", return_value="/usr/sbin/lsof"),
                mock.patch.object(
                    self.engine.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess(["lsof"], 2, "", "ambiguous"),
                ),
            ),
        }
        for label, (which_patch, run_patch) in cases.items():
            with self.subTest(label=label):
                report, plan, approval, permission, files, directories = self.make_ten_target_case()
                with which_patch:
                    if run_patch is None:
                        context = mock.patch.object(self.engine.subprocess, "run", wraps=self.engine.subprocess.run)
                    else:
                        context = run_patch
                    with context:
                        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "open"):
                            self.engine.apply_approved_pycache_v1(
                                report, plan, approval, permission
                            )
                self.assert_ten_targets_present(files, directories)

    def test_extra_entry_and_fingerprint_drift_each_block_all_ten_before_delete(self):
        for failure_kind in ("extra_entry", "fingerprint_drift"):
            with self.subTest(failure_kind=failure_kind):
                report, plan, approval, permission, files, directories = self.make_ten_target_case()
                if failure_kind == "extra_entry":
                    extra = directories[0] / "not-approved.txt"
                    extra.write_bytes(b"extra")
                else:
                    files[-1].write_bytes(b"drifted-content")
                with self.assertRaises(self.engine.CleanupSafetyError):
                    self.apply(report, plan, approval, permission)
                self.assert_ten_targets_present(files, directories)
                if failure_kind == "extra_entry":
                    extra.unlink()

    def test_protection_marker_added_after_plan_blocks_apply(self):
        report, plan, approval, permission, files, cache = self.make_case()
        (cache.parent / ".paishu-keep").write_bytes(b"")
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "became protected"):
            self.apply(report, plan, approval, permission)
        self.assertTrue(files[0].exists())
        self.assertTrue(cache.exists())

    def test_outside_root_and_unapproved_root_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix="outside-pycache-") as other:
            outside_cache = Path(other) / "__pycache__"
            outside_cache.mkdir()
            outside_file = outside_cache / "a.pyc"
            outside_file.write_bytes(b"x")
            report, _ = self.engine.scan_roots([str(self.fixture.root)], open_checker=self.closed)
            with self.assertRaises(self.engine.CleanupSafetyError):
                self.engine.freeze_approved_pycache_plan(
                    report, approved_roots=[str(self.fixture.root)], file_paths=[str(outside_file)],
                    directory_paths=[str(outside_cache)], open_checker=self.closed,
                )
            with self.assertRaisesRegex(self.engine.CleanupSafetyError, "unapproved root"):
                self.engine.freeze_approved_pycache_plan(
                    report, approved_roots=[str(Path(other).resolve())], file_paths=[str(outside_file)],
                    directory_paths=[str(outside_cache)], open_checker=self.closed,
                )

    def test_wrong_extension_directory_name_and_duplicate_target_are_rejected(self):
        report, _ = self.engine.scan_roots([str(self.fixture.root)], open_checker=self.closed)
        wrong_dir = self.fixture.directory("pkg/cache")
        wrong_file = self.fixture.file("pkg/cache/a.txt", b"x")
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)], file_paths=[str(wrong_file)],
                directory_paths=[str(wrong_dir)], open_checker=self.closed,
            )
        cache = self.fixture.directory("pkg2/__pycache__")
        pyc = self.fixture.file("pkg2/__pycache__/a.pyc", b"x")
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "duplicate"):
            self.engine.freeze_approved_pycache_plan(
                report, approved_roots=[str(self.fixture.root)], file_paths=[str(pyc), str(pyc)],
                directory_paths=[str(cache)], open_checker=self.closed,
            )

    def test_approval_plan_and_target_order_drift_are_rejected(self):
        report, plan, approval, permission, files, cache = self.make_case()
        approval["plan_sha256"] = "f" * 64
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "approval binding drift"):
            self.apply(report, plan, approval, permission)
        approval, permission = self.documents(plan)
        permission["target_order"] = list(reversed(permission["target_order"]))
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "permission binding drift"):
            self.apply(report, plan, approval, permission)
        plan["target_order"] = list(reversed(plan["target_order"]))
        approval, permission = self.rebind(plan)
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "target order drift"):
            self.apply(report, plan, approval, permission)
        self.assertTrue(files[0].exists())
        self.assertTrue(cache.exists())

    def test_partial_failure_receipt_recovery_and_idempotence(self):
        report, plan, approval, permission, files, cache = self.make_case(
            names=("a.cpython-314.pyc", "b.cpython-314.pyc")
        )
        def fail_second(_path, index):
            if index == 1:
                raise RuntimeError("held-out crash")
        first = self.apply(
            report, plan, approval, permission, failure_injector=fail_second
        )
        self.assertEqual(first["status"], "partial_failure")
        self.assertEqual(first["completed_targets"], [plan["target_order"][0]])
        self.assertTrue(cache.exists())
        self.assertEqual(sum(path.exists() for path in files), 1)
        resumed = self.apply(
            report, plan, approval, permission, prior_receipt=first
        )
        self.assertEqual(resumed["status"], "complete")
        self.assertFalse(cache.exists())
        repeated = self.apply(
            report, plan, approval, permission, prior_receipt=resumed
        )
        self.assertEqual(repeated["status"], "already_applied")
        self.assertFalse(repeated["writes_performed"])

    def test_missing_without_prior_receipt_is_not_idempotence_authority(self):
        report, plan, approval, permission, files, cache = self.make_case()
        files[0].unlink()
        with self.assertRaisesRegex(self.engine.CleanupSafetyError, "missing without"):
            self.apply(report, plan, approval, permission)
        self.assertTrue(cache.exists())


if __name__ == "__main__":
    unittest.main()
