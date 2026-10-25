from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/review_same_path_conflicts.py"
SPEC = importlib.util.spec_from_file_location("same_path_conflict_review", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


AUDIT_FILES = (
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
CONFLICTS = (
    "MEMORY.md",
    "memory_summary.md",
    "raw_memories.md",
    "rollout_summaries/one.md",
    "rollout_summaries/two.md",
    "rollout_summaries/three.md",
    "rollout_summaries/four.md",
)


class SamePathConflictReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-same-path-review.")
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.portable = self.project / "portable-runtime/.codex/memories"
        self.live = self.project / "live-memory"
        self.current = self.project / "Asset package ZIP/Current"
        self.portable.mkdir(parents=True)
        self.live.mkdir()
        self.current.mkdir(parents=True)
        (self.current / "current-marker.txt").write_text("unchanged\n", encoding="utf-8")
        self.remediation = self.project / "00_RUNTIME_GOVERNANCE/remediation/fde-live-current-20260807"
        self.remediation.mkdir(parents=True)
        self.queue_path = self.project / "00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json"
        self.queue_path.parent.mkdir(parents=True)
        self.catalog = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        self.registry = self.catalog.with_name("internal-capability-registry.json")
        self.catalog.parent.mkdir(parents=True)
        self.plan_path = self.remediation / "A1-DURABLE-MEMORY-SUCCESSOR-PLAN-REV156-37-READONLY.json"
        self.frozen_path = self.remediation / "A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV156.json"
        self.output = self.remediation / "A1-SAME-PATH-CONFLICT-REVIEW-REV156-37.json"
        self.primary_audit = self.project / "00_RUNTIME_GOVERNANCE/audits/primary"
        self.post_audit = self.project / "00_RUNTIME_GOVERNANCE/audits/post"
        self.primary_lineage = self.write_audit(self.primary_audit, "audit-primary")
        self.post_lineage = self.write_audit(self.post_audit, "audit-post")
        self.write_json(self.registry, {"schema_version": MODULE.REGISTRY_SCHEMA})
        registry_hash = self.hash_file(self.registry)
        self.write_json(
            self.catalog,
            {
                "schema_version": MODULE.CATALOG_SCHEMA,
                "capability_registry": {
                    "path": "contracts/internal-capability-registry.json",
                    "sha256": "sha256:" + registry_hash,
                },
            },
        )
        self.catalog_hash = self.hash_file(self.catalog)
        self.frozen_path.write_text("{}\n", encoding="utf-8")
        self.frozen_path.chmod(0o600)
        self.frozen_hash = self.hash_file(self.frozen_path)
        self.records = self.make_records()
        self.queue = {
            "schema_version": MODULE.QUEUE_SCHEMA,
            "queue_id": "queue-fixture",
            "revision": 156,
            "state": "PARTIAL",
            "current_stage": "CLOSEOUT",
            "catalog_sha256": self.catalog_hash,
            "plan_digest": "a" * 64,
            "catalog_path": str(self.catalog),
            "audit_directory": str(self.primary_audit),
            "post_audit_directory": str(self.post_audit),
            "audit_lineage": self.primary_lineage,
            "post_audit_lineage": self.post_lineage,
            "finding_snapshot_sha256": self.primary_lineage["artifact_hashes"]["FINDINGS.jsonl"],
        }
        self.write_json(self.queue_path, self.queue, mode=0o600)
        self.write_plan()

    def tearDown(self) -> None:
        self.temp.cleanup()

    @staticmethod
    def hash_file(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def canonical(value: object) -> bytes:
        return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")

    def write_json(self, path: Path, value: object, mode: int = 0o644) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.canonical(value))
        path.chmod(mode)

    def write_audit(self, root: Path, audit_id: str) -> dict:
        root.mkdir(parents=True)
        hashes: dict[str, str] = {}
        for name in AUDIT_FILES:
            path = root / name
            path.write_text(f"audit-artifact:{audit_id}:{name}\n", encoding="utf-8")
            hashes[name] = self.hash_file(path)
        return {
            "audit_id": audit_id,
            "artifact_set_sha256": hashlib.sha256(self.canonical(hashes)).hexdigest(),
            "artifact_hashes": hashes,
        }

    @staticmethod
    def metadata(authority: str, freshness: str = "current") -> str:
        return (
            "<!-- PAISHU_META updated_at=2026-08-07T09:30+08:00 "
            "last_verified_at=2026-08-07T09:30+08:00 "
            f"authority_scope={authority} freshness_status={freshness} supersedes=none -->\n"
        )

    def write_memory(self, root: Path, relative: str, body: str, mode: int = 0o600) -> dict:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        path.chmod(mode)
        return {
            "presence": "present",
            "sha256": "sha256:" + self.hash_file(path),
            "mode": format(stat.S_IMODE(path.stat().st_mode), "04o"),
            "size": path.stat().st_size,
        }

    def make_records(self) -> list[dict]:
        rows: list[dict] = []
        for index, relative in enumerate(CONFLICTS):
            portable = self.write_memory(self.portable, relative, "portable-body\n" + self.metadata("portable"))
            live = self.write_memory(self.live, relative, "live-body\n" + self.metadata("live-intake"))
            rows.append(
                {
                    "relative_path": relative,
                    "kind": "same_path_conflict",
                    "portable": portable,
                    "live": live,
                    "protected": False,
                    "protected_reason": None,
                    "authority": {
                        "portable": "canonical_portable",
                        "live": "live_execution_mirror",
                        "effective": "canonical_portable_conflict_unadjudicated",
                    },
                    "freshness": {"status": "blocked_review", "reason": "metadata_not_inspected"},
                    "supersession": {"status": "blocked_review", "reason": "metadata_not_inspected"},
                    "union_first_disposition": "preserve_both_variants_pending_manual_review",
                    "action_disposition": "metadata_only_review",
                }
            )
        rows.extend({"kind": "portable_only", "ordinal": index} for index in range(30))
        return rows

    def source_plan(self) -> dict:
        return {
            "schema_version": MODULE.SOURCE_PLAN_SCHEMA,
            "operation": "PLAN",
            "route_contract": "CEO_SCOPE_V1",
            "scope": "GLOBAL_CONTROL_PLANE",
            "phase": "PLAN",
            "plan_id": "memory-successor-fixture",
            "generated_at": "2026-08-07T09:30:00+00:00",
            "queue_binding": {
                "queue_id": self.queue["queue_id"],
                "queue_path": str(self.queue_path),
                "queue_revision": self.queue["revision"],
                "queue_sha256": self.hash_file(self.queue_path),
                "queue_state": "PARTIAL",
                "queue_current_stage": "CLOSEOUT",
                "catalog_sha256": self.catalog_hash,
                "plan_digest": self.queue["plan_digest"],
            },
            "audit_lineages": {"primary": self.primary_lineage, "post": self.post_lineage},
            "finding_ids": {"primary": [], "post": [], "all": []},
            "original_frozen_plan": {"path": str(self.frozen_path), "sha256": self.frozen_hash},
            "memory_snapshot": {
                "portable_root": str(self.portable),
                "live_root": str(self.live),
                "portable_count": 7,
                "live_count": 7,
                "portable_digest": "sha256:" + "1" * 64,
                "live_digest": "sha256:" + "2" * 64,
                "difference_count": 37,
                "class_totals": {"portable_only": 30, "live_only": 0, "same_path_conflict": 7},
                "protected_count": 0,
            },
            "records": self.records,
            "authorization": {
                "mutation_authority": False,
                "direct_queue_mutation": False,
                "runtime_memory_mutation": False,
                "live_sync_authorized": False,
                "current_rebuild_authorized": False,
                "deletion_allowed": False,
                "provider_action_authorized": False,
            },
            "self_sha256": "",
        }

    def write_plan(self) -> None:
        plan = self.source_plan()
        plan["self_sha256"] = MODULE.self_sha256(plan)
        self.write_json(self.plan_path, plan, mode=0o600)
        self.plan = plan
        self.expected = MODULE.ExpectedBinding(
            queue_id=self.queue["queue_id"],
            queue_revision=self.queue["revision"],
            queue_sha256=self.hash_file(self.queue_path),
            catalog_sha256=self.catalog_hash,
            plan_digest=self.queue["plan_digest"],
            plan_file_sha256=self.hash_file(self.plan_path),
            plan_self_sha256=plan["self_sha256"],
            original_plan_sha256=self.frozen_hash,
        )
        self.paths = MODULE.ReviewPaths(
            project_root=self.project,
            queue=self.queue_path,
            plan=self.plan_path,
            catalog=self.catalog,
            registry=self.registry,
            output=self.output,
        )

    def rewrite_plan(self, plan: dict) -> None:
        plan["self_sha256"] = MODULE.self_sha256(plan)
        self.write_json(self.plan_path, plan, mode=0o600)
        self.plan = plan
        self.expected = replace(
            self.expected,
            plan_file_sha256=self.hash_file(self.plan_path),
            plan_self_sha256=plan["self_sha256"],
        )

    def rebind_side(self, plan: dict, relative: str, side: str) -> None:
        row = next(item for item in plan["records"] if item.get("relative_path") == relative)
        root = self.portable if side == "portable" else self.live
        path = root / relative
        row[side] = {
            "presence": "present",
            "sha256": "sha256:" + self.hash_file(path),
            "mode": format(stat.S_IMODE(path.stat().st_mode), "04o"),
            "size": path.stat().st_size,
        }

    def state_hashes(self) -> dict[str, str]:
        def tree_hash(root: Path) -> str:
            rows = []
            for path in sorted(item for item in root.rglob("*") if item.is_file()):
                rows.append((str(path.relative_to(root)), self.hash_file(path), stat.S_IMODE(path.stat().st_mode)))
            return hashlib.sha256(repr(rows).encode("utf-8")).hexdigest()

        return {
            "queue": self.hash_file(self.queue_path),
            "plan": self.hash_file(self.plan_path),
            "catalog": self.hash_file(self.catalog),
            "frozen": self.hash_file(self.frozen_path),
            "portable": tree_hash(self.portable),
            "live": tree_hash(self.live),
            "current": tree_hash(self.current),
            "primary_audit": tree_hash(self.primary_audit),
            "post_audit": tree_hash(self.post_audit),
        }

    def test_success_is_exclusive_a1_and_does_not_mutate_bound_state(self) -> None:
        before = self.state_hashes()
        artifact = MODULE.create(self.paths, self.expected)
        self.assertEqual(artifact["schema_version"], MODULE.SCHEMA)
        self.assertEqual(len(artifact["review_records"]), 7)
        self.assertEqual(len({row["relative_path"] for row in artifact["review_records"]}), 7)
        self.assertTrue(all(row["action_class"] == "A1" for row in artifact["review_records"]))
        self.assertTrue(all(row["review_status"] == "metadata_review_required" for row in artifact["review_records"]))
        self.assertTrue(all(value is False for value in artifact["authorization"].values()))
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)
        self.assertEqual(MODULE.validate_file(self.output), artifact)
        self.assertEqual(self.state_hashes(), before)
        with self.assertRaisesRegex(MODULE.ReviewError, "overwrite"):
            MODULE.create(self.paths, self.expected)

    def test_queue_plan_audit_catalog_and_digest_drift_fail_closed(self) -> None:
        cases = ("queue", "plan", "audit", "catalog", "digest")
        for case in cases:
            with self.subTest(case=case):
                self.tearDown()
                self.setUp()
                if case == "queue":
                    self.queue_path.write_bytes(self.queue_path.read_bytes() + b"\n")
                elif case == "plan":
                    self.plan_path.write_bytes(self.plan_path.read_bytes() + b"\n")
                elif case == "audit":
                    (self.primary_audit / "FINDINGS.jsonl").write_text("audit-drift\n", encoding="utf-8")
                elif case == "catalog":
                    self.catalog.write_bytes(self.catalog.read_bytes() + b"\n")
                else:
                    plan = copy.deepcopy(self.plan)
                    plan["queue_binding"]["plan_digest"] = "b" * 64
                    self.rewrite_plan(plan)
                with self.assertRaises(MODULE.ReviewError):
                    MODULE.create(self.paths, self.expected)
                self.assertFalse(self.output.exists())

    def test_exact_seven_conflict_coverage_is_required(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["records"][0]["kind"] = "portable_only"
        self.rewrite_plan(plan)
        with self.assertRaisesRegex(MODULE.ReviewError, "coverage"):
            MODULE.create(self.paths, self.expected)
        self.assertFalse(self.output.exists())

    def test_protected_conflict_never_opens_a_memory_body(self) -> None:
        plan = copy.deepcopy(self.plan)
        protected = plan["records"][0]
        protected["protected"] = True
        protected["protected_reason"] = "fixture-protected"
        protected["union_first_disposition"] = "no_action_out_of_scope"
        protected["action_disposition"] = "no_action_out_of_scope"
        self.rewrite_plan(plan)
        original = MODULE.hash_regular_file

        def reject_protected(path: Path, label: str):
            if path == self.portable / CONFLICTS[0] or path == self.live / CONFLICTS[0]:
                raise AssertionError("protected memory body was opened")
            return original(path, label)

        with mock.patch.object(MODULE, "hash_regular_file", side_effect=reject_protected):
            artifact = MODULE.create(self.paths, self.expected)
        row = artifact["review_records"][0]
        self.assertTrue(row["protected"])
        self.assertEqual(row["action_disposition"], "no_action_out_of_scope")
        self.assertEqual(row["side_evidence"]["portable"]["metadata"], {"status": "not_read_protected"})
        self.assertEqual(row["side_evidence"]["live"]["metadata"], {"status": "not_read_protected"})

    def test_missing_or_malformed_metadata_is_blocked_review(self) -> None:
        for state in ("missing", "malformed"):
            with self.subTest(state=state):
                self.tearDown()
                self.setUp()
                target = self.live / CONFLICTS[0]
                if state == "missing":
                    target.write_text("body-without-metadata\n", encoding="utf-8")
                else:
                    target.write_text("<!-- PAISHU_META freshness_status=current freshness_status=stale -->\n", encoding="utf-8")
                target.chmod(0o600)
                plan = copy.deepcopy(self.plan)
                self.rebind_side(plan, CONFLICTS[0], "live")
                self.rewrite_plan(plan)
                artifact = MODULE.create(self.paths, self.expected)
                row = artifact["review_records"][0]
                self.assertEqual(row["review_status"], "blocked_review")
                self.assertEqual(row["action_disposition"], "metadata_only_review")
                self.assertFalse(row["mutation_authority"])

    def test_artifact_self_hash_validation_rejects_tampering(self) -> None:
        artifact = MODULE.create(self.paths, self.expected)
        artifact["self_sha256"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(MODULE.ReviewError, "self hash"):
            MODULE.validate_artifact_data(artifact)


if __name__ == "__main__":
    unittest.main()
