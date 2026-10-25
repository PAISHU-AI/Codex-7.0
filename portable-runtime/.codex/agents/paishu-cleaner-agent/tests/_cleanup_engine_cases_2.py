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




class CleanupEngineCases2:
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

