#!/usr/bin/env python3
"""Regression tests for proposal-only post-delivery closeout."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path


THIS_FILE = Path(__file__).resolve()
if "integration-staging" in THIS_FILE.parts:
    ROOT = THIS_FILE.parents[6]
    CANDIDATE_CLEAN_SCRIPT = THIS_FILE.parents[2] / "staging/scripts/clean_after_delivery.py"
else:
    ROOT = THIS_FILE.parents[1]
    CANDIDATE_CLEAN_SCRIPT = ROOT / "scripts/clean_after_delivery.py"
MEMORY_SCRIPT = ROOT / "scripts/post_delivery_memory_update.py"
CLEAN_SCRIPT = ROOT / "scripts/clean_after_delivery.py"
CLOSEOUT_SCRIPT = ROOT / "scripts/post_delivery_closeout.sh"
SPEC = importlib.util.spec_from_file_location("post_delivery_memory_update", MEMORY_SCRIPT)
assert SPEC and SPEC.loader
MEMORY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MEMORY)
CANDIDATE_SPEC = importlib.util.spec_from_file_location("candidate_clean_after_delivery", CANDIDATE_CLEAN_SCRIPT)
assert CANDIDATE_SPEC and CANDIDATE_SPEC.loader
CANDIDATE_CLEAN = importlib.util.module_from_spec(CANDIDATE_SPEC)
CANDIDATE_SPEC.loader.exec_module(CANDIDATE_CLEAN)


class PostDeliveryCloseoutContractTests(unittest.TestCase):
    def test_memory_note_is_proposal_only_and_exclusive(self) -> None:
        args = Namespace(
            title="test",
            summary="summary",
            deliverable=["artifact"],
            validation=["tests pass"],
            memory="durable note",
        )
        note = MEMORY.build_note(args, "20260721-000000-000000")
        self.assertIn("Mutation Authority: `false`", note)
        self.assertIn("Portable Promotion: pending", note)
        self.assertIn("Live Mirror: pending", note)
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory) / "memory_staging/post-delivery"
            path = MEMORY.write_note(root, "proposal.md", note)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                MEMORY.write_note(root, "proposal.md", note)

    def test_cleanup_and_closeout_have_no_mutation_switch(self) -> None:
        clean = CLEAN_SCRIPT.read_text(encoding="utf-8")
        closeout = CLOSEOUT_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn(".unlink(", clean)
        self.assertNotIn("rmtree(", clean)
        self.assertNotIn("--apply", clean)
        self.assertNotIn("--sync-live-memory", closeout)
        self.assertNotIn("--sync-portable-memory", closeout)
        self.assertNotIn("--apply-clean", closeout)
        self.assertIn("cleanup_owner=paishu-cleaner-agent", clean)


class CleanerReleaseReportGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    @staticmethod
    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def item(self, priority: str, path: Path, *, item_id: str = "item-1", reason: str = "fixture") -> dict:
        return {
            "id": item_id,
            "path": str(path),
            "priority": priority,
            "reason": reason,
            "fingerprint": {"sha256": f"fingerprint-{item_id}"},
        }

    def report(self, items: list[dict]) -> dict:
        paths = sorted(item["path"] for item in items)
        manifest = CANDIDATE_CLEAN.canonical_json_sha256(paths)
        p0 = [item for item in items if item["priority"] == "P0"]
        return {
            "schema": "paishu-cleaner/scan-report-v2",
            "mode": "SCAN",
            "status": "complete",
            "scan_tier": "S1_FAST",
            "session_id": "session-fixture",
            "batch_id": "batch-fixture",
            "run_id": "run-fixture",
            "mutation_authority": False,
            "priority_is_authority": False,
            "cleanup_writes_performed": False,
            "writes_performed": False,
            "scan_errors": [],
            "items": items,
            "scope_binding": {
                "kind": "exact_candidate_manifest",
                "scope_expansion": False,
                "source_command": "python3 scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk",
                "candidate_count": len(items),
                "candidate_manifest_sha256": manifest,
                "exact_paths": paths,
            },
            "p0_plan": {
                "schema": "paishu-cleaner/p0-plan-v2",
                "plan_sha256": "plan-fixture",
                "fixed_targets": p0,
            },
        }

    def write_json(self, name: str, payload: dict) -> Path:
        path = self.root / name
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path

    def validate(self, report: dict, receipt: dict | None = None) -> dict:
        report_path = self.write_json("report.json", report)
        receipt_path = self.write_json("receipt.json", receipt) if receipt is not None else None
        return CANDIDATE_CLEAN.validate_release_report(
            report_path,
            self.sha(report_path),
            receipt_path,
            self.sha(receipt_path) if receipt_path else None,
        )

    def assert_code(self, expected: str, report: dict, receipt: dict | None = None) -> None:
        with self.assertRaisesRegex(CANDIDATE_CLEAN.ReleaseReportError, expected):
            self.validate(report, receipt)

    def test_valid_exact_report_and_zero_actionable_pass(self) -> None:
        result = self.validate(self.report([]))
        self.assertTrue(result["ok"])
        self.assertEqual(result["actionable_count"], 0)
        self.assertFalse(result["cleanup_authority"])
        self.assertFalse(result["mutation_performed"])

    def test_report_missing(self) -> None:
        with self.assertRaisesRegex(CANDIDATE_CLEAN.ReleaseReportError, "CLEANER_REPORT_MISSING"):
            CANDIDATE_CLEAN.validate_release_report(self.root / "missing.json", "0" * 64)

    def test_report_hash_drift(self) -> None:
        report_path = self.write_json("report.json", self.report([]))
        with self.assertRaisesRegex(CANDIDATE_CLEAN.ReleaseReportError, "CLEANER_REPORT_HASH_DRIFT"):
            CANDIDATE_CLEAN.validate_release_report(report_path, "0" * 64)

    def test_candidate_manifest_drift(self) -> None:
        report = self.report([])
        report["scope_binding"]["candidate_manifest_sha256"] = "0" * 64
        self.assert_code("CLEANER_REPORT_MANIFEST_DRIFT", report)

    def test_p0_without_receipt_blocks(self) -> None:
        self.assert_code("P0_RECEIPT_REQUIRED", self.report([self.item("P0", self.root / "gone")]))

    def test_p3_always_blocks(self) -> None:
        self.assert_code("CLEANER_REPORT_P3_BLOCK", self.report([self.item("P3", self.root / "cache")]))

    def test_p4_parent_overlap_is_deduplicated_but_parent_p3_still_blocks(self) -> None:
        parent = self.root / "__pycache__"
        child = parent / "a.pyc"
        report = self.report([
            self.item("P3", parent, item_id="parent"),
            self.item(
                "P4",
                child,
                item_id="child",
                reason=f"nested bytecode candidate is already represented by the exact parent build/cache candidate {parent}; preserve",
            ),
        ])
        self.assertEqual(CANDIDATE_CLEAN.p4_parent_path(report["items"][1], {str(parent)}), str(parent))
        self.assert_code("CLEANER_REPORT_P3_BLOCK", report)

    def test_p4_without_parent_proof_blocks(self) -> None:
        self.assert_code(
            "CLEANER_REPORT_P4_WITHOUT_PARENT_PROOF",
            self.report([self.item("P4", self.root / "protected.pyc")]),
        )

    def test_unknown_priority_blocks(self) -> None:
        self.assert_code("CLEANER_REPORT_PRIORITY_UNKNOWN", self.report([self.item("PX", self.root / "x")]))

    def test_stale_receipt_blocks(self) -> None:
        target = self.root / "still-present"
        target.write_text("fixture", encoding="utf-8")
        report = self.report([self.item("P0", target)])
        report_path = self.write_json("pre-report.json", report)
        receipt = {
            "schema": "paishu-cleaner/p0-apply-receipt-v1",
            "status": "SUCCEEDED",
            "mutation_performed": True,
            "report_path": str(report_path.resolve()),
            "report_sha256": self.sha(report_path),
            "candidate_manifest_sha256": report["scope_binding"]["candidate_manifest_sha256"],
            "p0_plan_sha256": "plan-fixture",
            "run_id": "run-fixture",
            "batch_id": "batch-fixture",
            "deleted": [{"id": "item-1", "path": str(target), "fingerprint_sha256": "fingerprint-item-1"}],
        }
        receipt_path = self.write_json("receipt.json", receipt)
        with self.assertRaisesRegex(CANDIDATE_CLEAN.ReleaseReportError, "P0_RECEIPT_STALE_TARGET_PRESENT"):
            CANDIDATE_CLEAN.validate_release_report(report_path, self.sha(report_path), receipt_path, self.sha(receipt_path))

    def test_valid_p0_receipt_allows_resolved_item(self) -> None:
        target = self.root / "absent"
        report = self.report([self.item("P0", target)])
        report_path = self.write_json("pre-report.json", report)
        receipt = {
            "schema": "paishu-cleaner/p0-apply-receipt-v1",
            "status": "SUCCEEDED",
            "mutation_performed": True,
            "report_path": str(report_path.resolve()),
            "report_sha256": self.sha(report_path),
            "candidate_manifest_sha256": report["scope_binding"]["candidate_manifest_sha256"],
            "p0_plan_sha256": "plan-fixture",
            "run_id": "run-fixture",
            "batch_id": "batch-fixture",
            "deleted": [{"id": "item-1", "path": str(target), "fingerprint_sha256": "fingerprint-item-1"}],
        }
        receipt_path = self.write_json("receipt.json", receipt)
        result = CANDIDATE_CLEAN.validate_release_report(
            report_path, self.sha(report_path), receipt_path, self.sha(receipt_path)
        )
        self.assertTrue(result["p0_receipt_verified"])
        self.assertEqual(result["actionable_count"], 0)

    def test_no_cleanup_authority_or_mutation_surface(self) -> None:
        source = CANDIDATE_CLEAN_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn(".unlink(", source)
        self.assertNotIn("rmtree(", source)
        self.assertNotIn('add_argument("--apply"', source)
        self.assertIn("--validate-package-excluded-ds-store", source)
        self.assertIn('"cleanup_authority": False', (ROOT / "scripts/package_excluded_ds_store_gate.py").read_text(encoding="utf-8"))
        result = self.validate(self.report([]))
        self.assertFalse(result["cleanup_authority"])
        self.assertFalse(result["mutation_performed"])


if __name__ == "__main__":
    unittest.main()
