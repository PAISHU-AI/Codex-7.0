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


class CleanupEngineTests(unittest.TestCase):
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

    def test_priority_rules_and_markdown_sections(self) -> None:
        self.fixture.file(".DS_Store", b"junk")
        old_backup = self.fixture.file("notes.txt.bak", b"backup")
        old_log = self.fixture.file("service.log", b"log")
        self.old(old_backup)
        self.old(old_log)
        self.fixture.file("scratch.tmp", b"temp")
        self.fixture.file("editor.swp", b"swap")
        self.fixture.file("report-v1.txt", b"old-version")
        self.fixture.file("report-v2.txt", b"new-version")

        report, markdown = self.scan()
        self.assertEqual(self.by_name(report, ".DS_Store")[0]["priority"], "P0")
        self.assertEqual(self.by_name(report, "notes.txt.bak")[0]["priority"], "P2")
        self.assertEqual(self.by_name(report, "service.log")[0]["priority"], "P2")
        self.assertEqual(self.by_name(report, "scratch.tmp")[0]["priority"], "P4")
        self.assertEqual(self.by_name(report, "editor.swp")[0]["priority"], "P4")
        self.assertEqual(self.by_name(report, "report-v1.txt")[0]["priority"], "P3")
        self.assertEqual(report["schema"], "paishu-cleaner/scan-report-v2")
        self.assertFalse(report["priority_is_authority"])
        self.assertFalse(report["mutation_authority"])
        self.assertIn("## P0", markdown)
        self.assertIn("## P1", markdown)
        self.assertIn("## P2", markdown)
        self.assertIn("## P3", markdown)
        self.assertIn("## P4", markdown)
        self.assertIn("不是 A0-A4", markdown)
        self.assertIn("预计", markdown)
        self.assertNotIn("实际已释放", markdown)
        self.assertIn(
            "| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |",
            markdown,
        )
        self.assertLess(markdown.index("## P1"), markdown.index("### P1 分组合并/移动预览"))
        self.assertLess(markdown.index("### P1 分组合并/移动预览"), markdown.index("## P2"))
        self.assertNotIn("would-quarantine", markdown)

    def test_protected_paths_and_env_example_are_never_targets(self) -> None:
        self.fixture.file(".env", b"SECRET=1")
        self.fixture.file(".env.production", b"SECRET=2")
        self.fixture.file(".env.example", b"EXAMPLE=1")
        self.fixture.file("config.json", b"{}")
        self.fixture.file("private.pem", b"key")
        self.fixture.file("assets/photo.png", b"image")
        self.fixture.file("font.ttf", b"font")
        self.fixture.file("weights.onnx", b"model")
        self.fixture.file(".git/objects/junk.tmp", b"git")
        self.fixture.file("keep/.paishu-keep", b"")
        self.fixture.file("keep/.DS_Store", b"held")

        report, _ = self.scan()
        paths = {item["path"]: item for item in report["items"]}
        env_example = str(self.fixture.root / ".env.example")
        self.assertIn(env_example, paths)
        self.assertEqual(paths[env_example]["priority"], "P4")
        all_reported = "\n".join(paths)
        self.assertNotIn(str(self.fixture.root / ".env.production"), all_reported)
        self.assertNotIn(str(self.fixture.root / "private.pem"), all_reported)
        self.assertNotIn(str(self.fixture.root / "assets/photo.png"), all_reported)
        self.assertNotIn(str(self.fixture.root / "keep/.DS_Store"), all_reported)
        self.assertTrue(
            all(
                not item["action_allowed"]
                for item in report["items"]
                if item["priority"] in {"P1", "P2", "P3", "P4"}
            )
        )

    def test_git_file_worktree_metadata_is_excluded(self) -> None:
        git_file = self.fixture.file(".git", b"gitdir: /outside/worktree\n")
        self.fixture.file("ordinary.txt", b"ordinary")
        report, _ = self.scan()
        reported_paths = {item["path"] for item in report["items"]}
        duplicate_paths = {
            path for group in report["duplicate_groups"] for path in group["paths"]
        }
        self.assertNotIn(str(git_file), reported_paths)
        self.assertNotIn(str(git_file), duplicate_paths)
        self.assertGreaterEqual(report["summary"]["excluded_counts"].get("git_metadata", 0), 1)

    def test_recovery_transaction_directories_are_p4_holds_without_descent(self) -> None:
        recovery_dirs = [
            self.fixture.directory(".paishu-cleaner-txn-deadbeef"),
            self.fixture.directory(".paishu-cleaner-output-txn-deadbeef"),
        ]
        hidden_children = [
            self.fixture.file(f"{directory.name}/.DS_Store", b"must-not-scan")
            for directory in recovery_dirs
        ]
        report, _ = self.scan()
        for directory in recovery_dirs:
            item = next(row for row in report["items"] if row["path"] == str(directory))
            self.assertEqual(item["priority"], "P4")
            self.assertEqual(item["category"], "recovery_transaction_hold")
        reported_paths = {row["path"] for row in report["items"]}
        for child in hidden_children:
            self.assertNotIn(str(child), reported_paths)
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.scan_roots(
                [str(recovery_dirs[0])],
                open_checker=closed_checker,
            )

    def test_fd_reader_rejects_intermediate_symlink(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-outside-") as outside_tmp:
            outside = Path(outside_tmp).resolve()
            secret = outside / "secret.bin"
            secret.write_bytes(b"outside-secret")
            link = self.fixture.root / "linked-parent"
            link.symlink_to(outside, target_is_directory=True)
            with self.assertRaises((OSError, self.engine.CleanupSafetyError)):
                self.engine._read_bytes_nofollow(
                    str(link / "secret.bin"),
                    max_bytes=1024,
                )
            self.assertEqual(secret.read_bytes(), b"outside-secret")

    def test_fd_reader_fails_closed_on_intermediate_ancestor_rebind(self) -> None:
        level = self.fixture.directory("level")
        original_file = self.fixture.file("level/data.bin", b"approved")
        held = self.fixture.root / "level-held"
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-outside-") as outside_tmp:
            outside = Path(outside_tmp).resolve()
            (outside / "data.bin").write_bytes(b"replacement")
            swapped = False

            def rebind_before_component_open(_absolute, component):
                nonlocal swapped
                if component == "level" and not swapped:
                    swapped = True
                    os.rename(level, held)
                    level.symlink_to(outside, target_is_directory=True)

            with mock.patch.object(
                self.engine,
                "_BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK",
                new=rebind_before_component_open,
            ):
                with self.assertRaises((OSError, self.engine.CleanupSafetyError)):
                    self.engine._read_bytes_nofollow(
                        str(level / "data.bin"),
                        max_bytes=1024,
                    )
            self.assertTrue(swapped)
            self.assertEqual((held / original_file.name).read_bytes(), b"approved")
            self.assertEqual((outside / "data.bin").read_bytes(), b"replacement")

    def test_fd_reader_detects_final_name_rebind_after_open(self) -> None:
        target = self.fixture.file("data.bin", b"approved-content")
        held = self.fixture.root / "data-held.bin"
        original_read = self.engine.os.read
        swapped = False

        def rebind_after_first_read(descriptor, amount):
            nonlocal swapped
            chunk = original_read(descriptor, amount)
            if chunk and not swapped:
                swapped = True
                os.rename(target, held)
                target.write_bytes(b"replacement-content")
            return chunk

        with mock.patch.object(
            self.engine.os,
            "read",
            side_effect=rebind_after_first_read,
        ):
            with self.assertRaises(self.engine.CleanupSafetyError):
                self.engine._read_bytes_nofollow(str(target), max_bytes=1024)
        self.assertTrue(swapped)
        self.assertEqual(target.read_bytes(), b"replacement-content")
        self.assertEqual(held.read_bytes(), b"approved-content")

    def test_fd_reader_detects_ancestor_rebind_after_open(self) -> None:
        level = self.fixture.directory("stable-parent")
        self.fixture.file("stable-parent/data.bin", b"approved-content")
        held = self.fixture.root / "stable-parent-held"
        original_read = self.engine.os.read
        swapped = False
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-outside-") as outside_tmp:
            outside = Path(outside_tmp).resolve()
            (outside / "data.bin").write_bytes(b"replacement-content")

            def rebind_ancestor_after_first_read(descriptor, amount):
                nonlocal swapped
                chunk = original_read(descriptor, amount)
                if chunk and not swapped:
                    swapped = True
                    os.rename(level, held)
                    level.symlink_to(outside, target_is_directory=True)
                return chunk

            with mock.patch.object(
                self.engine.os,
                "read",
                side_effect=rebind_ancestor_after_first_read,
            ):
                with self.assertRaises(self.engine.CleanupSafetyError):
                    self.engine._read_bytes_nofollow(
                        str(level / "data.bin"),
                        max_bytes=1024,
                    )
            self.assertTrue(swapped)
            self.assertEqual((held / "data.bin").read_bytes(), b"approved-content")
            self.assertEqual((outside / "data.bin").read_bytes(), b"replacement-content")

    def test_auth_state_and_compound_backups_are_never_hashed(self) -> None:
        protected = {
            self.fixture.file(".netrc", b"machine example password secret"),
            self.fixture.file(".netrc.bak", b"machine example password old-secret"),
            self.fixture.file(".npmrc", b"//registry/:_authToken=secret"),
            self.fixture.file("cookies.sqlite", b"cookie-secret"),
            self.fixture.file(".git", b"gitdir: /outside/worktree\n"),
            self.fixture.file("auth-state/session.bin", b"session-secret"),
        }
        self.fixture.file("ordinary-a.bin", b"ordinary duplicate")
        self.fixture.file("ordinary-b.bin", b"ordinary duplicate")
        original_hash = self.engine._sha256_file
        hashed: list[str] = []

        def guarded_hash(path: str):
            normalized = str(Path(path))
            if normalized in {str(item) for item in protected}:
                raise AssertionError(f"protected content was hashed: {normalized}")
            hashed.append(normalized)
            return original_hash(path)

        with mock.patch.object(self.engine, "_sha256_file", side_effect=guarded_hash):
            report, _ = self.scan(scan_tier="S2_DEEP")
        report_text = json.dumps(report, ensure_ascii=False)
        for path in protected:
            self.assertNotIn(str(path), hashed)
            self.assertNotIn(str(path), report_text)
        self.assertIn(str(self.fixture.root / "ordinary-a.bin"), hashed)

    def test_symlink_is_skipped_and_outside_file_is_untouched(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-outside-") as outside_tmp:
            outside = Path(outside_tmp).resolve() / "outside.txt"
            outside.write_text("keep", encoding="utf-8")
            link = self.fixture.root / "link.tmp"
            link.symlink_to(outside)
            report, _ = self.scan()
            item = self.by_name(report, "link.tmp")[0]
            self.assertEqual(item["priority"], "P4")
            self.assertEqual(item["category"], "symlink_skipped")
            self.assertEqual(outside.read_text(encoding="utf-8"), "keep")

    def test_build_cache_stays_p3_without_bounded_reference_audit(self) -> None:
        self.fixture.file("node_modules/pkg/index.js", b"module")
        self.fixture.file("dist/bundle.js", b"bundle")
        self.fixture.file(".gitignore", b"dist/\n")
        self.fixture.file("package.json", b'{"scripts":{"build":"node build.js"}}')

        report, _ = self.scan()
        node_modules = self.by_name(report, "node_modules")[0]
        dist = self.by_name(report, "dist")[0]
        self.assertEqual(node_modules["priority"], "P3")
        self.assertFalse(node_modules["regenerable_evidence"]["reproducible"])
        self.assertEqual(dist["priority"], "P3")
        self.assertTrue(dist["regenerable_evidence"]["reproducible"])
        self.assertTrue(dist["gitignore_evidence"]["ignored"])
        self.assertEqual(dist["reference_check"]["status"], "unknown")
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])

    def test_duplicate_groups_are_review_only_and_hardlinks_reclaim_zero(self) -> None:
        self.fixture.file("dup-a.txt", b"same-content")
        self.fixture.file("dup-b.txt", b"same-content")
        first = self.fixture.file("hard-a.bin", b"hard-content")
        os.link(first, self.fixture.root / "hard-b.bin")

        report, _ = self.scan(scan_tier="S2_DEEP")
        duplicate = [group for group in report["duplicate_groups"] if not group["hardlink_only"]]
        hardlink = [group for group in report["duplicate_groups"] if group["hardlink_only"]]
        self.assertTrue(duplicate)
        self.assertTrue(hardlink)
        self.assertEqual(duplicate[0]["priority"], "P1")
        self.assertFalse(duplicate[0]["automatic_delete"])
        self.assertEqual(hardlink[0]["priority"], "P4")
        self.assertEqual(hardlink[0]["estimated_reclaimable_bytes"], 0)

    def test_s1_fast_is_default_and_defers_expensive_evidence(self) -> None:
        self.fixture.file("dist/bundle.js", b"bundle")
        self.fixture.file("same-a.bin", b"same-content")
        self.fixture.file("same-b.bin", b"same-content")

        with mock.patch.object(
            self.engine,
            "_sha256_file",
            side_effect=AssertionError("S1 must not full-hash ordinary files or directories"),
        ), mock.patch.object(
            self.engine,
            "_quick_file_fingerprint",
            side_effect=AssertionError("S1 must not quick-hash duplicate candidates"),
        ):
            report, markdown = self.scan()

        self.assertEqual(report["scan_tier"], "S1_FAST")
        self.assertFalse(report["settings"]["duplicate_scan_enabled"])
        self.assertFalse(report["settings"]["reference_audit_enabled"])
        self.assertEqual(report["duplicate_groups"], [])
        self.assertEqual(report["summary"]["duplicate_scan_deferred_count"], 2)
        dist = self.by_name(report, "dist")[0]
        self.assertFalse(dist["measurement_complete"])
        self.assertTrue(dist["deep_scan_required"])
        self.assertTrue(report["summary"]["deep_scan_recommended"])
        self.assertIn("S1_FAST", markdown)

    def test_s1_budget_exhaustion_is_partial_and_clears_p0(self) -> None:
        self.fixture.file(".DS_Store", b"junk")
        self.fixture.file("z-ordinary.bin", b"ordinary")
        report, _ = self.scan(max_entries=1)

        self.assertTrue(report["summary"]["scan_incomplete"])
        self.assertEqual(report["summary"]["budget"]["status"], "partial")
        self.assertEqual(
            report["summary"]["budget"]["reason"],
            "entry_budget_exhausted",
        )
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        self.assertEqual(self.by_name(report, ".DS_Store")[0]["priority"], "P3")
        with self.assertRaises(self.engine.ReportValidationError):
            self.engine._validate_report(report)

    def test_scan_budget_zero_is_rejected_instead_of_using_default(self) -> None:
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.scan(max_entries=0)
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.scan(time_budget_seconds=0)

    def test_s2_is_one_root_per_bound_batch(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-second-root-") as second:
            with self.assertRaises(self.engine.CleanupSafetyError):
                self.engine.scan_roots(
                    [str(self.fixture.root), str(Path(second).resolve())],
                    scan_tier="S2_DEEP",
                    open_checker=closed_checker,
                )

    def test_s2_binds_session_batch_zone_and_builds_reference_index(self) -> None:
        self.fixture.file("dist/bundle.js", b"bundle")
        self.fixture.file(".gitignore", b"dist/\n")
        self.fixture.file("package.json", b'{"scripts":{"build":"node build.js"}}')
        source = self.fixture.file("src/app.py", b'OUTPUT_DIR = "dist"\n')

        report, markdown = self.scan(
            scan_tier="S2_DEEP",
            session_id="session-test-0001",
            batch_id="batch-test-0001",
        )
        dist = self.by_name(report, "dist")[0]
        self.assertEqual(report["scan_tier"], "S2_DEEP")
        self.assertEqual(report["session_id"], "session-test-0001")
        self.assertEqual(report["batch_id"], "batch-test-0001")
        self.assertEqual(len(report["zones"]), 1)
        self.assertEqual(report["p0_plan"]["schema"], "paishu-cleaner/p0-plan-v2")
        self.assertEqual(report["p0_plan"]["zone_ids"], [report["zones"][0]["zone_id"]])
        self.assertEqual(report["reference_audit"]["status"], "complete")
        self.assertEqual(dist["reference_check"]["status"], "referenced")
        self.assertIn(str(source), dist["reference_check"]["referenced_by"])
        self.assertIn("batch-test-0001", markdown)
        self.engine._validate_report(report)

        tampered = copy.deepcopy(report)
        tampered["batch_id"] = "batch-test-9999"
        with self.assertRaises(self.engine.ReportValidationError):
            self.engine._validate_report(tampered)

    def test_s2_quick_fingerprint_filters_same_size_nonduplicates(self) -> None:
        self.fixture.file("same-size-a.bin", b"aaaa")
        self.fixture.file("same-size-b.bin", b"bbbb")
        full_hashes: list[str] = []
        original = self.engine._sha256_file

        def record_full_hash(path: str):
            full_hashes.append(path)
            return original(path)

        with mock.patch.object(
            self.engine,
            "_sha256_file",
            side_effect=record_full_hash,
        ):
            report, _ = self.scan(scan_tier="S2_DEEP")
        self.assertEqual(report["duplicate_groups"], [])
        self.assertEqual(full_hashes, [])

    def test_s2_reference_candidate_budget_defers_overflow_fail_closed(self) -> None:
        self.fixture.file("report-v1.txt", b"old")
        self.fixture.file("report-v2.txt", b"new")
        self.fixture.file("notes.txt.bak", b"backup")
        self.fixture.file("src/app.py", b"print('safe')\n")

        with mock.patch.object(self.engine, "REFERENCE_AUDIT_MAX_CANDIDATES", 1):
            report, _ = self.scan(scan_tier="S2_DEEP")

        audit = report["reference_audit"]
        self.assertEqual(audit["status"], "partial")
        self.assertEqual(audit["candidate_limit"], 1)
        self.assertGreaterEqual(audit["candidate_items_deferred"], 1)
        deferred = [
            item
            for item in report["items"]
            if item.get("reference_check", {}).get("method")
            == "s2_candidate_budget_deferred"
        ]
        self.assertTrue(deferred)
        self.assertTrue(all(item["priority"] != "P0" for item in deferred))
        self.assertTrue(all(item["deep_scan_required"] for item in deferred))

    def test_apply_p0_requires_exact_token_and_skips_drift(self) -> None:
        stable = self.fixture.file("Thumbs.db", b"stable")
        drifted = self.fixture.file(".DS_Store", b"before")
        report, _ = self.scan()
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.apply_p0(
                report,
                confirm_token="wrong",
                apply=True,
                open_checker=closed_checker,
            )
        drifted.write_bytes(b"after-drift")
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertFalse(stable.exists())
        self.assertTrue(drifted.exists())
        self.assertTrue(any(row["reason"] == "fingerprint_drift" for row in receipt["skipped"]))
        self.assertTrue(
            any(
                row["reason"] == "same_directory_quarantine_verified_then_unlinked"
                for row in receipt["deleted"]
            )
        )
        self.assertEqual(receipt["status"], "partial")
        self.assertTrue(receipt["writes_performed"])
        self.assertFalse(receipt["plan_expanded"])
        self.assertGreater(receipt["actual_released_allocated_bytes"], 0)

    def test_candidate_no_authority_is_zero_mutation(self) -> None:
        target = self.fixture.file(".DS_Store", b"authority-gated")
        report, _ = self.scan()
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=False,
            open_checker=closed_checker,
        )
        self.assertEqual(target.read_bytes(), b"authority-gated")
        self.assertEqual(receipt["status"], "blocked")
        self.assertEqual(receipt["skipped"][0]["reason"], "mutation_authority_required")
        self.assertFalse(receipt["writes_performed"])

    def test_candidate_fixture_only_apply_quarantines_verifies_and_unlinks(self) -> None:
        target = self.fixture.file(".DS_Store", b"fixture-delete")
        report, _ = self.scan()
        frozen_inode = os.lstat(target).st_ino
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertFalse(target.exists())
        self.assertEqual(receipt["status"], "complete")
        self.assertTrue(receipt["writes_performed"])
        self.assertEqual(receipt["run_id"], report["run_id"])
        self.assertEqual(receipt["plan_sha256"], report["p0_plan"]["plan_sha256"])
        self.assertEqual(receipt["deleted"][0]["deleted_inodes"][0]["inode"], frozen_inode)
        self.assertEqual(list(self.fixture.root.glob(".paishu-cleaner-txn-*")), [])

    def test_candidate_fingerprint_drift_after_rename_restores_original(self) -> None:
        target = self.fixture.file(".DS_Store", b"frozen-content")
        report, _ = self.scan()
        real_rename = self.engine.os.rename
        calls = 0

        def mutate_after_quarantine(src, dst, *args, **kwargs):
            nonlocal calls
            calls += 1
            result = real_rename(src, dst, *args, **kwargs)
            if calls == 1:
                (self.fixture.root / str(dst)).write_bytes(b"changed-after-rename")
            return result

        with mock.patch.object(self.engine.os, "rename", side_effect=mutate_after_quarantine):
            receipt = self.engine.apply_p0(
                report,
                confirm_token=report["p0_plan"]["confirm_token"],
                apply=True,
                mutation_authority=True,
                open_checker=closed_checker,
            )
        self.assertTrue(target.exists())
        self.assertIn("moved_inode_or_fingerprint_mismatch:restored", receipt["skipped"][0]["reason"])
        self.assertEqual(list(self.fixture.root.glob(".paishu-cleaner-txn-*")), [])

    def test_candidate_inode_drift_preserves_isolated_replacement(self) -> None:
        target = self.fixture.file(".DS_Store", b"frozen-content")
        report, _ = self.scan()
        real_rename = self.engine.os.rename
        calls = 0

        def replace_quarantine_inode(src, dst, *args, **kwargs):
            nonlocal calls
            calls += 1
            result = real_rename(src, dst, *args, **kwargs)
            if calls == 1:
                moved = self.fixture.root / str(dst)
                moved.unlink()
                moved.write_bytes(b"replacement-inode")
            return result

        with mock.patch.object(self.engine.os, "rename", side_effect=replace_quarantine_inode):
            receipt = self.engine.apply_p0(
                report,
                confirm_token=report["p0_plan"]["confirm_token"],
                apply=True,
                mutation_authority=True,
                open_checker=closed_checker,
            )
        self.assertFalse(target.exists())
        holds = list(self.fixture.root.glob(".paishu-cleaner-txn-*"))
        self.assertEqual(len(holds), 1)
        self.assertEqual(holds[0].read_bytes(), b"replacement-inode")
        self.assertIn("isolated_identity_mismatch", receipt["skipped"][0]["reason"])

    def test_candidate_restore_conflict_preserves_isolated_original(self) -> None:
        target = self.fixture.file(".DS_Store", b"frozen-content")
        report, _ = self.scan()
        real_rename = self.engine.os.rename
        calls = 0

        def recreate_original_name(src, dst, *args, **kwargs):
            nonlocal calls
            calls += 1
            result = real_rename(src, dst, *args, **kwargs)
            if calls == 1:
                target.write_bytes(b"new-name-occupant")
            return result

        with mock.patch.object(self.engine.os, "rename", side_effect=recreate_original_name):
            receipt = self.engine.apply_p0(
                report,
                confirm_token=report["p0_plan"]["confirm_token"],
                apply=True,
                mutation_authority=True,
                open_checker=closed_checker,
            )
        self.assertEqual(target.read_bytes(), b"new-name-occupant")
        holds = list(self.fixture.root.glob(".paishu-cleaner-txn-*"))
        self.assertEqual(len(holds), 1)
        self.assertEqual(holds[0].read_bytes(), b"frozen-content")
        self.assertIn("restore_conflict", receipt["skipped"][0]["reason"])

    def test_candidate_open_descriptor_is_rejected(self) -> None:
        target = self.fixture.file(".DS_Store", b"open")
        report, _ = self.scan()
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=lambda _path: {"status": "open", "method": "fixture"},
        )
        self.assertTrue(target.exists())
        self.assertEqual(receipt["skipped"][0]["reason"], "open_state:open")
        self.assertFalse(receipt["writes_performed"])

    def test_candidate_link_count_is_rejected(self) -> None:
        target = self.fixture.file(".DS_Store", b"hardlinked")
        report, _ = self.scan()
        sibling = self.fixture.root / "linked-copy"
        os.link(target, sibling)
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertTrue(target.exists())
        self.assertTrue(sibling.exists())
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(receipt["writes_performed"])

    def test_candidate_missing_target_is_idempotent(self) -> None:
        target = self.fixture.file(".DS_Store", b"already-gone")
        report, _ = self.scan()
        target.unlink()
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertEqual(receipt["status"], "complete")
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["skipped"][0]["reason"], "missing")

    def test_candidate_partial_failure_receipt_is_exact(self) -> None:
        deleted = self.fixture.file(".DS_Store", b"delete-me")
        blocked = self.fixture.file("Thumbs.db", b"before")
        report, _ = self.scan()
        blocked.write_bytes(b"drift")
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertFalse(deleted.exists())
        self.assertTrue(blocked.exists())
        self.assertEqual(receipt["status"], "partial")
        self.assertEqual(len(receipt["deleted"]), 1)
        self.assertEqual(len(receipt["skipped"]), 1)
        self.assertFalse(receipt["plan_expanded"])

    def test_candidate_receipt_binding_rejects_wrong_token(self) -> None:
        target = self.fixture.file(".DS_Store", b"bound")
        report, _ = self.scan()
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.apply_p0(
                report,
                confirm_token="DELETE-P0:wrong:sha256:wrong",
                apply=True,
                mutation_authority=True,
                open_checker=closed_checker,
            )
        self.assertTrue(target.exists())

    def test_candidate_path_drift_rejects_replacement(self) -> None:
        target = self.fixture.file(".DS_Store", b"frozen")
        report, _ = self.scan()
        target.unlink()
        target.write_bytes(b"replacement")
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertEqual(target.read_bytes(), b"replacement")
        self.assertEqual(receipt["status"], "blocked")
        self.assertIn(receipt["skipped"][0]["reason"], {"fingerprint_drift", "unsafe_tree:multiple_hardlinks_in_target"})

    @unittest.skipUnless(REAL_REPORT.is_file(), "project Cleaner report is unavailable in this runtime")
    def test_candidate_exact_11_real_targets_are_read_only_bound_evidence(self) -> None:
        raw_before = REAL_REPORT.read_bytes()
        report = json.loads(raw_before)
        p0 = [row for row in report["items"] if row.get("priority") == "P0"]
        self.assertEqual(len(p0), 11)
        self.assertEqual(len(report["p0_plan"]["fixed_targets"]), 11)
        self.assertEqual(
            {row["id"] for row in p0},
            {row["id"] for row in report["p0_plan"]["fixed_targets"]},
        )
        for row in p0:
            self.assertEqual(row["type"], "file")
            self.assertEqual(Path(row["path"]).name, ".DS_Store")
        self.assertEqual(REAL_REPORT.read_bytes(), raw_before)

    @unittest.skipUnless(
        REAL_REPORT.is_file() and P0_RECEIPT.is_file(),
        "project Cleaner report or P0 receipt is unavailable in this runtime",
    )
    def test_candidate_no_real_cleanup_targets_change_during_evidence_check(self) -> None:
        report = json.loads(REAL_REPORT.read_text(encoding="utf-8"))
        targets = [Path(row["path"]) for row in report["items"] if row.get("priority") == "P0"]
        receipt = json.loads(P0_RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(len(targets), 11)
        self.assertEqual(receipt["status"], "SUCCEEDED")
        self.assertTrue(receipt["mutation_performed"])
        self.assertEqual(receipt["delete_count"], 11)
        self.assertEqual({row["path"] for row in receipt["deleted"]}, {str(path) for path in targets})
        deleted_identities = {
            (inode["device"], inode["inode"])
            for row in receipt["engine_receipt"]["deleted"]
            for inode in row["deleted_inodes"]
        }
        for path in targets:
            if path.exists() and not path.is_symlink():
                current = os.lstat(path)
                self.assertNotIn((current.st_dev, current.st_ino), deleted_identities)

    def test_apply_p0_skips_new_symlink_without_touching_target(self) -> None:
        planned = self.fixture.file(".DS_Store", b"before")
        report, _ = self.scan()
        with tempfile.TemporaryDirectory(prefix="paishu-cleaner-outside-") as outside_tmp:
            outside = Path(outside_tmp).resolve() / "outside.txt"
            outside.write_text("preserve", encoding="utf-8")
            planned.unlink()
            planned.symlink_to(outside)
            receipt = self.engine.apply_p0(
                report,
                confirm_token=report["p0_plan"]["confirm_token"],
                apply=True,
                mutation_authority=True,
                open_checker=closed_checker,
            )
            self.assertEqual(outside.read_text(encoding="utf-8"), "preserve")
            self.assertTrue(planned.is_symlink())
            self.assertEqual(receipt["deleted"], [])
            self.assertEqual(receipt["skipped"][0]["reason"], "symlink")

    def test_apply_p0_skips_missing_and_open_targets(self) -> None:
        missing = self.fixture.file(".DS_Store", b"missing")
        opened = self.fixture.file("Thumbs.db", b"open")
        report, _ = self.scan()
        missing.unlink()

        def apply_checker(path: str):
            return {
                "status": "open" if path == str(opened) else "closed",
                "method": "unit_test",
            }

        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=apply_checker,
        )
        reasons = {row["reason"] for row in receipt["skipped"]}
        self.assertIn("missing", reasons)
        self.assertIn("open_state:open", reasons)
        self.assertTrue(opened.exists())

    def test_internal_mutation_surface_commits_only_exact_fixture_inode(self) -> None:
        target = self.fixture.file(".DS_Store", b"approved-object")
        report, _ = self.scan()
        context = self.engine._validate_roots([str(self.fixture.root)])[0]
        plan_target = report["p0_plan"]["fixed_targets"][0]
        item = next(row for row in report["items"] if row["id"] == plan_target["id"])
        check = self.engine._preflight_target(
            plan_target,
            item,
            context,
            (),
            closed_checker,
        )
        frozen_inode = os.lstat(target).st_ino
        outcome = self.engine._delete_manifest(str(target), check["manifest"], context)
        self.assertFalse(target.exists())
        self.assertEqual(outcome["status"], "deleted")
        self.assertTrue(outcome["writes_performed"])
        self.assertEqual(outcome["deleted_inodes"][0]["inode"], frozen_inode)
        self.assertEqual(outcome["partial_child_deletions"], [])
        self.assertEqual(outcome["transaction_state"], "committed")

    def test_apply_p0_never_mutates_ordinary_approved_target(self) -> None:
        target = self.fixture.file(".DS_Store", b"approved-object")
        report, _ = self.scan()
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            open_checker=closed_checker,
        )
        self.assertEqual(target.read_bytes(), b"approved-object")
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["deleted"], [])
        self.assertEqual(receipt["skipped"][0]["reason"], "mutation_authority_required")
        self.assertEqual(receipt["actual_released_allocated_bytes"], 0)

    def test_apply_p0_never_mutates_directory_rebind(self) -> None:
        original = self.fixture.directory("__MACOSX")
        self.fixture.file("__MACOSX/._approved", b"approved-tree")
        report, _ = self.scan(scan_tier="S2_DEEP")
        previous = self.fixture.root / "approved-tree-moved"
        os.rename(original, previous)
        replacement = self.fixture.directory("__MACOSX")
        sentinel = self.fixture.file("__MACOSX/replacement.bin", b"replacement-tree")

        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            mutation_authority=True,
            open_checker=closed_checker,
        )
        self.assertTrue(previous.exists())
        self.assertTrue(replacement.exists())
        self.assertEqual(sentinel.read_bytes(), b"replacement-tree")
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["deleted"], [])
        self.assertEqual(receipt["skipped"][0]["reason"], "fingerprint_drift")

    def test_apply_p0_blocks_approved_system_junk_tree(self) -> None:
        junk_tree = self.fixture.directory("__MACOSX")
        self.fixture.file("__MACOSX/._metadata", b"finder metadata")
        self.fixture.file("__MACOSX/nested/._more", b"more metadata")
        report, _ = self.scan(scan_tier="S2_DEEP")
        self.assertEqual(self.by_name(report, "__MACOSX")[0]["priority"], "P0")
        receipt = self.engine.apply_p0(
            report,
            confirm_token=report["p0_plan"]["confirm_token"],
            apply=True,
            open_checker=closed_checker,
        )
        self.assertTrue(junk_tree.exists())
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["actual_released_allocated_bytes"], 0)
        self.assertEqual(list(self.fixture.root.glob(".paishu-cleaner-txn-*")), [])

    def test_reproducible_directory_has_no_p0_apply_path(self) -> None:
        dist = self.fixture.directory("dist")
        self.fixture.file("dist/a.js", b"a")
        self.fixture.file("dist/nested/b.js", b"b")
        self.fixture.file(".gitignore", b"dist/\n")
        self.fixture.file("package.json", b'{"scripts":{"build":"node build.js"}}')
        report, _ = self.scan()
        self.assertEqual(self.by_name(report, "dist")[0]["priority"], "P3")
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        self.assertTrue(dist.exists())

    def test_p1_preview_is_shell_quoted_comment_and_does_not_move(self) -> None:
        first = self.fixture.file("duplicate-a.txt", b"same")
        second = self.fixture.file("duplicate-b.txt", b"same")
        report, _ = self.scan(scan_tier="S2_DEEP")
        group = next(item for item in report["items"] if item["priority"] == "P1")
        self.assertEqual(group["type"], "duplicate_group")
        preview = self.engine.preview_p1(report)
        self.assertIn("CLEANUP_PENDING", preview)
        self.assertIn("grouped-consolidation-preview", preview)
        self.assertIn(shlex.quote(str(first)), preview)
        self.assertIn(shlex.quote(str(second)), preview)
        self.assertTrue(all(line.startswith("#") for line in preview.splitlines()))
        self.assertNotIn("\nmv ", preview)
        self.assertNotIn("\nrm ", preview)
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())

    def test_backup_and_version_name_variants_are_conservative(self) -> None:
        backup_names = ["document-copy.txt", "资料副本.txt", "draft (1).txt"]
        version_names = ["spec-v1.txt", "产品旧版.txt", "module-deprecated.txt", "草稿废弃.txt"]
        for name in backup_names + version_names:
            path = self.fixture.file(name, name.encode("utf-8"))
            self.old(path)
        report, _ = self.scan()
        for name in backup_names:
            self.assertEqual(self.by_name(report, name)[0]["priority"], "P2")
        for name in version_names:
            self.assertEqual(self.by_name(report, name)[0]["priority"], "P3")

    def test_p3_and_p4_have_no_apply_path(self) -> None:
        residue = self.fixture.file("scratch.tmp", b"temp")
        self.fixture.file("release-v1.txt", b"old")
        self.fixture.file("release-v2.txt", b"new")
        report, _ = self.scan()
        self.assertEqual(self.by_name(report, "scratch.tmp")[0]["priority"], "P4")
        self.assertEqual(self.by_name(report, "release-v1.txt")[0]["priority"], "P3")
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.apply_p0(
                report,
                confirm_token=report["p0_plan"]["confirm_token"],
                apply=True,
                open_checker=closed_checker,
            )
        self.assertTrue(residue.exists())

    def test_broad_roots_are_rejected(self) -> None:
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.scan_roots(["/"], open_checker=closed_checker)
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine.scan_roots([str(Path.home())], open_checker=closed_checker)

    def test_protected_directory_or_ancestor_cannot_be_a_scan_root(self) -> None:
        for relative in (
            ".git/objects",
            "secrets/nested",
            "config/nested",
            "assets/nested",
            "auth-state/nested",
        ):
            protected_root = self.fixture.directory(relative)
            with self.subTest(relative=relative):
                with self.assertRaises(self.engine.CleanupSafetyError):
                    self.engine.scan_roots(
                        [str(protected_root)],
                        open_checker=closed_checker,
                    )

    def test_report_round_trip_and_tamper_detection(self) -> None:
        self.fixture.file(".DS_Store", b"junk")
        report, _ = self.scan()
        report_path = self.fixture.root / "report.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        loaded = self.engine._load_report(str(report_path))
        self.engine._validate_report(loaded)
        loaded["p0_plan"]["fixed_targets"][0]["path"] += "-tampered"
        with self.assertRaises(self.engine.ReportValidationError):
            self.engine._validate_report(loaded)

    def test_v2_ids_are_priority_independent_and_migration_is_bound(self) -> None:
        self.fixture.file("release-v1.txt", b"old")
        self.fixture.file("release-v2.txt", b"new")
        report, _ = self.scan()
        item = self.by_name(report, "release-v1.txt")[0]
        self.assertEqual(item["id_schema"], "paishu-cleaner/item-id-v2")
        self.assertEqual(
            item["id"],
            self.engine._stable_item_id(item["category"], item["path"]),
        )
        self.assertIn(
            {"legacy_v1_id": item["legacy_v1_id"], "v2_id": item["id"]},
            report["schema_migration"]["id_migrations"],
        )
        tampered = copy.deepcopy(report)
        tampered["schema_migration"]["id_migrations"] = []
        with self.assertRaises(self.engine.ReportValidationError):
            self.engine._validate_report(tampered)

    def test_legacy_v1_id_migration_is_byte_exact_for_all_old_formulas(self) -> None:
        protected = self.fixture.file(".env.example", b"EXAMPLE=1")
        report, _ = self.scan()
        protected_item = self.by_name(report, ".env.example")[0]
        expected_protected = hashlib.sha256(
            f"P3\0protected_env_example\0{protected}".encode("utf-8")
        ).hexdigest()[:24]
        self.assertEqual(protected_item["legacy_v1_id"], expected_protected)

        path = str(self.fixture.root / "mapping-without-sha")
        expected_none = hashlib.sha256(
            f"P3\0build_or_cache\0{path}\0None".encode("utf-8")
        ).hexdigest()[:24]
        self.assertEqual(
            self.engine._legacy_v1_item_id(
                "P3", "build_or_cache", path, {}.get("sha256")
            ),
            expected_none,
        )
        self.assertEqual(
            self.engine._legacy_priority_for_v2("P1", category="build_or_cache"),
            "P3",
        )

    def test_legacy_v1_is_read_only_and_cannot_authorize_p0(self) -> None:
        self.fixture.file(".DS_Store", b"junk")
        report, _ = self.scan()
        legacy = copy.deepcopy(report)
        legacy["schema"] = "paishu-cleaner/scan-report-v1"
        for field in (
            "priority_schema",
            "priority_is_authority",
            "mutation_authority",
            "high_risk_channel",
            "schema_migration",
        ):
            legacy.pop(field, None)
        self.engine._validate_report(legacy, allow_legacy_readonly=True)
        self.assertIn("# no P1 items", self.engine.preview_p1(legacy))
        with self.assertRaisesRegex(
            self.engine.ReportValidationError,
            "legacy scan-report-v1 is read-only",
        ):
            self.engine.apply_p0(
                legacy,
                confirm_token=legacy["p0_plan"]["confirm_token"],
                apply=True,
                open_checker=closed_checker,
            )

    @unittest.skipUnless(
        hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"),
        "FIFO/O_NONBLOCK is unavailable on this platform",
    )
    def test_final_file_open_fails_closed_without_blocking_on_writerless_fifo(self) -> None:
        fifo = self.fixture.root / "report-race-target"
        os.mkfifo(fifo)
        probe = """
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("paishu_cleaner_fifo_probe", sys.argv[1])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
try:
    module._read_bytes_nofollow(sys.argv[2], max_bytes=1024)
except module.CleanupSafetyError:
    raise SystemExit(0)
raise SystemExit(9)
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", probe, str(SCRIPT), str(fifo)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=3,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_scan_errors_fail_closed_and_empty_p0_plan(self) -> None:
        self.fixture.file(".DS_Store", b"junk")
        blocked = self.fixture.directory("blocked")
        self.fixture.file("blocked/file.txt", b"data")
        original_scandir = self.engine.os.scandir

        def guarded(path):
            if os.path.abspath(os.fspath(path)) == str(blocked):
                raise PermissionError("denied")
            return original_scandir(path)

        with mock.patch.object(self.engine.os, "scandir", side_effect=guarded):
            report, _ = self.scan()
        self.assertTrue(report["summary"]["scan_incomplete"])
        self.assertTrue(report["scan_errors"])
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        self.assertEqual(self.by_name(report, ".DS_Store")[0]["priority"], "P3")
        with self.assertRaises(self.engine.ReportValidationError):
            self.engine._validate_report(report)

    def test_fingerprint_hash_error_globally_clears_p0(self) -> None:
        failing = self.fixture.file(".DS_Store", b"bad")
        self.fixture.file("Thumbs.db", b"otherwise-valid-target")
        original_hash = self.engine._sha256_file

        def guarded_hash(path: str):
            if os.path.abspath(path) == str(failing):
                raise PermissionError("hash denied")
            return original_hash(path)

        with mock.patch.object(self.engine, "_sha256_file", side_effect=guarded_hash):
            report, _ = self.scan()
        self.assertTrue(report["summary"]["scan_incomplete"])
        self.assertTrue(
            any("content_hash_failed:PermissionError" in row["error"] for row in report["scan_errors"])
        )
        self.assertEqual(report["p0_plan"]["fixed_targets"], [])
        self.assertEqual(self.by_name(report, "Thumbs.db")[0]["priority"], "P3")

    def test_directory_abnormal_size_uses_complete_tree_totals(self) -> None:
        self.fixture.file("dist/nested/payload.bin", b"x" * 257)
        report, _ = self.scan(
            abnormal_size_bytes=128,
            scan_tier="S2_DEEP",
        )
        dist = self.by_name(report, "dist")[0]
        self.assertGreaterEqual(dist["size_bytes"], 257)
        self.assertGreaterEqual(dist["allocated_bytes"], 257)
        self.assertTrue(dist["abnormal_size"]["is_abnormal"])
        self.assertTrue(dist["abnormal_size"]["measurement_complete"])
        self.assertEqual(
            dist["abnormal_size"]["basis"],
            "complete_tree_logical_or_allocated_bytes",
        )

    def test_existing_output_and_receipt_are_never_overwritten(self) -> None:
        existing = self.fixture.file("existing.json", b"original")
        with self.assertRaises(self.engine.CleanupSafetyError):
            self.engine._write_output(str(existing), "replacement")
        self.assertEqual(existing.read_bytes(), b"original")

        target = self.fixture.file(".DS_Store", b"junk")
        report, _ = self.scan()
        report_path = self.fixture.root / "apply-report.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        receipt_path = self.fixture.file("receipt.json", b"preserve")
        apply_result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "apply-p0",
                "--report",
                str(report_path),
                "--apply",
                "--confirm-token",
                report["p0_plan"]["confirm_token"],
                "--receipt",
                str(receipt_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(apply_result.returncode, 2)
        self.assertTrue(target.exists())
        self.assertEqual(receipt_path.read_bytes(), b"preserve")

    def test_cli_apply_p0_writes_only_a_blocked_zero_mutation_receipt(self) -> None:
        target = self.fixture.file(".DS_Store", b"must-remain")
        report, _ = self.scan()
        report_path = self.fixture.root / "blocked-apply-report.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        receipt_path = self.fixture.root / "blocked-receipt.json"
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "apply-p0",
                "--report",
                str(report_path),
                "--apply",
                "--confirm-token",
                report["p0_plan"]["confirm_token"],
                "--receipt",
                str(receipt_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["actual_released_allocated_bytes"], 0)
        self.assertEqual(target.read_bytes(), b"must-remain")

    def test_failed_output_write_does_not_unlink_concurrent_replacement(self) -> None:
        output = self.fixture.root / "new-output.json"
        moved = self.fixture.root / "reserved-inode.moved"
        reservation = self.engine._reserve_output(str(output))

        def replace_then_fail(_descriptor):
            os.replace(output, moved)
            output.write_text("concurrent replacement", encoding="utf-8")
            raise OSError("simulated fsync failure")

        with mock.patch.object(self.engine.os, "fsync", side_effect=replace_then_fail):
            with self.assertRaises(self.engine.OutputReservationError) as caught:
                self.engine._write_reserved_output(reservation, "planned output")
        self.assertEqual(output.read_text(encoding="utf-8"), "concurrent replacement")
        self.assertFalse(caught.exception.recovery["path_touched"])
        self.assertEqual(caught.exception.recovery["status"], "name_binding_changed")
        self.assertIsNone(caught.exception.recovery["recovery_path"])
        self.assertTrue(moved.exists())

    def test_failed_output_write_preserves_bound_file_and_recovery_path(self) -> None:
        output = self.fixture.root / "partial-output.json"
        reservation = self.engine._reserve_output(str(output))
        with mock.patch.object(
            self.engine.os,
            "fsync",
            side_effect=OSError("simulated fsync failure"),
        ):
            with self.assertRaises(self.engine.OutputReservationError) as caught:
                self.engine._write_reserved_output(reservation, "partial but preserved")
        self.assertEqual(output.read_text(encoding="utf-8"), "partial but preserved")
        self.assertEqual(
            caught.exception.recovery["status"],
            "reserved_inode_still_named",
        )
        self.assertEqual(caught.exception.recovery["recovery_path"], str(output))
        self.assertFalse(caught.exception.recovery["cleanup_performed"])

    def test_output_ancestor_rebind_blocks_write_and_reports_no_false_recovery_path(self) -> None:
        self.fixture.directory("report-parent/nested")
        output = self.fixture.root / "report-parent" / "nested" / "result.json"
        reservation = self.engine._reserve_output(str(output))
        retained_descriptors = (
            reservation.descriptor,
            *reservation.parent.directory_descriptors,
        )

        held_parent = self.fixture.root / "report-parent-held"
        os.rename(self.fixture.root / "report-parent", held_parent)
        self.fixture.directory("report-parent/nested")
        replacement = self.fixture.file(
            "report-parent/nested/result.json",
            b"concurrent replacement must remain",
        )

        with self.assertRaises(self.engine.OutputReservationError) as caught:
            self.engine._write_reserved_output(reservation, "unauthorized write")

        for descriptor in retained_descriptors:
            with self.assertRaises(OSError):
                os.fstat(descriptor)

        held_output = held_parent / "nested" / "result.json"
        self.assertEqual(held_output.read_bytes(), b"")
        self.assertEqual(replacement.read_bytes(), b"concurrent replacement must remain")
        recovery = caught.exception.recovery
        self.assertEqual(recovery["status"], "parent_ancestor_binding_changed")
        self.assertEqual(
            recovery["binding_status"],
            "parent_ancestor_binding_changed",
        )
        self.assertFalse(recovery["parent_chain_bound"])
        self.assertTrue(recovery["name_still_bound_in_open_parent"])
        self.assertFalse(recovery["requested_path_reliable"])
        self.assertIsNone(recovery["recovery_path"])
        self.assertFalse(recovery["path_touched"])

    def test_cli_scan_and_preview_are_non_destructive(self) -> None:
        old_version = self.fixture.file("artifact-v1.txt", b"old")
        self.fixture.file("artifact-v2.txt", b"new")
        report_path = self.fixture.root / "scan-report.json"
        markdown_path = self.fixture.root / "scan-report.md"
        scan = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "scan",
                "--root",
                str(self.fixture.root),
                "--json-report",
                str(report_path),
                "--markdown-report",
                str(markdown_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(scan.returncode, 0, scan.stderr)
        scan_summary = json.loads(scan.stdout)
        self.assertFalse(scan_summary["cleanup_writes_performed"])
        self.assertEqual(
            scan_summary["report_files_created"],
            [str(report_path), str(markdown_path)],
        )
        self.assertFalse(scan_summary["writes_performed"])
        persisted_report = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertFalse(persisted_report["cleanup_writes_performed"])
        preview = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "preview-p1", "--report", str(report_path)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("# no P1 items", preview.stdout)
        self.assertTrue(old_version.exists())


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
