#!/usr/bin/env python3
"""Focused regression tests for the REV156-44 union-first review boundary."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/review_union_first_plan_44.py"
SPEC = importlib.util.spec_from_file_location("union_first_review_44", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def side() -> dict[str, object]:
    return {"presence": "present", "sha256": "sha256:" + "a" * 64, "mode": "0600", "size": 11}


def source_record(index: int, kind: str, protected: bool) -> dict[str, object]:
    return {
        "relative_path": f"private/path-{index}.md",
        "kind": kind,
        "portable": side(),
        "live": side() if kind == "same_path_conflict" else {"presence": "missing", "sha256": None, "mode": None, "size": None},
        "protected": protected,
        "protected_reason": "path_token:skill" if protected else None,
        "authority": {"portable": "canonical_portable", "live": "live_execution_mirror", "effective": "canonical_portable_conflict_unadjudicated"},
        "freshness": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "supersession": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "union_first_disposition": MODULE.expected_disposition(kind, protected),
    }


def make_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    index = 0
    for kind, total in MODULE.EXPECTED["class_totals"].items():
        for _ in range(total):
            protected = index < MODULE.EXPECTED["protected_count"]
            source = source_record(index, kind, protected)
            current = {"portable": source["portable"], "live": source["live"]}
            rows.append(MODULE.redact_record(source, current))
            index += 1
    return rows


def snapshot(rows: list[dict[str, object]]) -> dict[str, object]:
    return {
        "source_plan": {
            "file_sha256": "sha256:" + "1" * 64,
            "self_sha256": "sha256:" + "2" * 64,
            "predecessor_file_sha256": "sha256:" + "3" * 64,
            "original_frozen_plan_sha256": "sha256:" + "4" * 64,
        },
        "queue": {"queue_id": "queue-test", "revision": 156, "sha256": "sha256:" + "5" * 64, "state": "PARTIAL", "stage": "CLOSEOUT", "catalog_sha256": "sha256:" + "6" * 64, "plan_digest": "sha256:" + "7" * 64},
        "audit_lineages": {"primary": {"audit_id": "audit-a", "artifact_set_sha256": "sha256:" + "8" * 64}, "post": {"audit_id": "audit-b", "artifact_set_sha256": "sha256:" + "9" * 64}},
        "finding_ids": {"primary": [], "post": [], "all": []},
        "snapshot": {"portable_count": 240, "live_count": 234, "portable_digest": "sha256:" + "b" * 64, "live_digest": "sha256:" + "c" * 64, "difference_count": 44, "class_totals": MODULE.EXPECTED["class_totals"], "protected_count": 8},
        "registry_sha256": "sha256:" + "d" * 64,
        "review_records": rows,
    }


class UnionFirstPlanReviewTests(unittest.TestCase):
    def test_records_are_path_redacted_and_metadata_free(self) -> None:
        source = source_record(1, "same_path_conflict", False)
        record = MODULE.redact_record(source, {"portable": source["portable"], "live": source["live"]})
        self.assertNotIn("relative_path", record)
        self.assertNotIn("private/path-1.md", str(record))
        self.assertEqual(record["metadata_extraction"], "not_performed")
        self.assertEqual(record["review_resolution"], "manual_conflict_review_required")

    def test_protected_record_is_no_action_without_path_leak(self) -> None:
        source = source_record(2, "portable_only", True)
        source["live"] = {"presence": "missing", "sha256": None, "mode": None, "size": None}
        record = MODULE.redact_record(source, {"portable": source["portable"], "live": source["live"]})
        self.assertEqual(record["review_resolution"], "no_action_out_of_scope")
        self.assertEqual(record["protected_reason"], "protected_path")
        self.assertNotIn("path-2", str(record))

    def test_artifact_is_self_hashed_and_all_authorizations_are_false(self) -> None:
        artifact = MODULE.build_artifact(snapshot(make_rows()), ["sha256:" + "e" * 64] * 3)
        self.assertEqual(artifact["authorization"], MODULE.AUTHORIZATION)
        self.assertEqual(MODULE.validate_artifact(artifact)["self_sha256"], artifact["self_sha256"])

    def test_self_hash_tampering_is_rejected(self) -> None:
        artifact = MODULE.build_artifact(snapshot(make_rows()), ["sha256:" + "e" * 64] * 3)
        artifact["next_safe_action"] = "tampered"
        with self.assertRaises(MODULE.ReviewError):
            MODULE.validate_artifact(artifact)

    def test_exclusive_write_never_overwrites(self) -> None:
        artifact = MODULE.build_artifact(snapshot(make_rows()), ["sha256:" + "e" * 64] * 3)
        original_output, original_remediation = MODULE.OUTPUT, MODULE.REMEDIATION
        try:
            with tempfile.TemporaryDirectory() as raw:
                directory = Path(raw)
                MODULE.REMEDIATION = directory
                MODULE.OUTPUT = directory / "A1-UNION-FIRST-REVIEW-REV156-44.json"
                MODULE.write_exclusive(MODULE.OUTPUT, artifact)
                before = MODULE.OUTPUT.read_bytes()
                with self.assertRaises(MODULE.ReviewError):
                    MODULE.write_exclusive(MODULE.OUTPUT, artifact)
                self.assertEqual(MODULE.OUTPUT.read_bytes(), before)
        finally:
            MODULE.OUTPUT, MODULE.REMEDIATION = original_output, original_remediation

    def test_artifact_rejects_raw_path_key(self) -> None:
        artifact = MODULE.build_artifact(snapshot(make_rows()), ["sha256:" + "e" * 64] * 3)
        artifact["review_records"][0]["relative_path"] = "must-not-appear"
        artifact["self_sha256"] = MODULE.self_sha256(artifact)
        with self.assertRaises(MODULE.ReviewError):
            MODULE.validate_artifact(artifact)


if __name__ == "__main__":
    unittest.main(verbosity=2)
