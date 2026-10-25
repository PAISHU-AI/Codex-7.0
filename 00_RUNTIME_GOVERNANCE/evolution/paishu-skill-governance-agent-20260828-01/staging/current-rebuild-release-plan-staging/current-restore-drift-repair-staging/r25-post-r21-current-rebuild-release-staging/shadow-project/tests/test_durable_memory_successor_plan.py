#!/usr/bin/env python3
"""Regression coverage for the read-only durable-memory successor plan."""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_successor_plan.py"
SPEC = importlib.util.spec_from_file_location("durable_memory_successor_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def hash_literal(label: str) -> str:
    return MODULE.sha256_bytes(label.encode("utf-8")).removeprefix("sha256:")


class DurableMemorySuccessorPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-successor-plan-")
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.portable = self.project / "portable-runtime/.codex/memories"
        self.live = self.root / "live/.codex/memories"
        self.portable.mkdir(parents=True)
        self.live.mkdir(parents=True)
        self.output_dir = self.project / MODULE.OUTPUT_RELATIVE
        self.output_dir.mkdir(parents=True)
        self.queue_path = self.project / "00_RUNTIME_GOVERNANCE/queues/fixture.json"
        self.queue_path.parent.mkdir(parents=True)
        self.primary_dir = self.project / "00_RUNTIME_GOVERNANCE/audits/primary"
        self.post_dir = self.project / "00_RUNTIME_GOVERNANCE/audits/post"
        self.primary_dir.mkdir(parents=True)
        self.post_dir.mkdir(parents=True)
        self.frozen_path = self.output_dir / "A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV156.json"
        self.frozen_path.write_text('{"frozen":true}\n', encoding="utf-8")

        self.write(self.portable, "portable-only.md", "portable\n")
        self.write(self.portable, "conflict.md", "portable conflict\n")
        self.write(self.live, "conflict.md", "live conflict\n")
        self.write(self.live, "live-only.md", "live\n")
        self.write(self.portable, "skills/html-editable-delivery/SKILL.md", "protected source\n")
        self.inventory = MODULE.scan_memory_roots(self.portable, self.live)
        self.primary_lineage = self.make_audit(
            self.primary_dir,
            ["G08-DURABLE-MEMORY-LIVE-ONLY-20260807", "G14-RESTORE-NOT-READY-20260807"],
            "primary",
        )
        self.post_lineage = self.make_audit(
            self.post_dir,
            ["G01-LIVE-RUNTIME-PARITY-DRIFT", "G08-DURABLE-MEMORY-PARITY"],
            "post",
        )
        self.write_queue()
        self.binding = self.make_binding()

    def tearDown(self) -> None:
        self.temp.cleanup()

    @staticmethod
    def write(root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def make_audit(self, directory: Path, finding_ids: list[str], label: str) -> dict[str, object]:
        names = [
            "EVIDENCE-INDEX.jsonl",
            "FINDINGS.jsonl",
            "G01-G15-STATUS.json",
            "GLOBAL-AUDIT-REPORT.md",
            "INVENTORY-PARITY.json",
            "REMEDIATION-PLAN.md",
            "VALIDATION-SUMMARY.md",
        ]
        for name in names:
            path = directory / name
            if name == "FINDINGS.jsonl":
                path.write_text(
                    "".join(json.dumps({"finding_id": item}) + "\n" for item in finding_ids),
                    encoding="utf-8",
                )
            else:
                path.write_text(label + "-" + name + "\n", encoding="utf-8")
        return {
            "audit_id": "audit-" + label,
            "artifact_set_sha256": hash_literal("artifact-set-" + label),
            "artifact_hashes": {name: MODULE.raw_sha256_file(directory / name) for name in names},
        }

    def write_queue(self) -> None:
        queue = {
            "queue_id": "queue-fixture",
            "revision": 156,
            "state": "PARTIAL",
            "current_stage": "CLOSEOUT",
            "catalog_sha256": hash_literal("catalog"),
            "plan_digest": hash_literal("plan"),
            "audit_lineage": copy.deepcopy(self.primary_lineage),
            "post_audit_lineage": copy.deepcopy(self.post_lineage),
            "audit_directory": str(self.primary_dir),
            "post_audit_directory": str(self.post_dir),
            "finding_snapshot_sha256": self.primary_lineage["artifact_hashes"]["FINDINGS.jsonl"],
        }
        self.queue_path.write_bytes(MODULE.canonical_json(queue))

    def load_queue(self) -> dict[str, object]:
        return json.loads(self.queue_path.read_text(encoding="utf-8"))

    def save_queue(self, value: dict[str, object]) -> None:
        self.queue_path.write_bytes(MODULE.canonical_json(value))

    def make_binding(self) -> dict[str, object]:
        snapshot = {
            key: copy.deepcopy(self.inventory[key])
            for key in (
                "portable_root", "live_root", "portable_count", "live_count", "portable_digest", "live_digest",
                "difference_count", "class_totals", "protected_count",
            )
        }
        queue = self.load_queue()
        return {
            "schema_version": MODULE.BINDING_SCHEMA,
            "project_root": str(self.project),
            "queue_id": queue["queue_id"],
            "queue_path": str(self.queue_path),
            "queue_revision": queue["revision"],
            "queue_sha256": MODULE.raw_sha256_file(self.queue_path),
            "queue_state": queue["state"],
            "queue_current_stage": queue["current_stage"],
            "catalog_sha256": queue["catalog_sha256"],
            "queue_plan_digest": queue["plan_digest"],
            "primary_audit": {
                "audit_id": self.primary_lineage["audit_id"],
                "artifact_set_sha256": self.primary_lineage["artifact_set_sha256"],
            },
            "post_audit": {
                "audit_id": self.post_lineage["audit_id"],
                "artifact_set_sha256": self.post_lineage["artifact_set_sha256"],
            },
            "memory_snapshot": snapshot,
            "original_frozen_plan": {
                "path": str(self.frozen_path),
                "sha256": MODULE.raw_sha256_file(self.frozen_path),
            },
        }

    def output(self, suffix: str) -> Path:
        return self.output_dir / f"A1-DURABLE-MEMORY-SUCCESSOR-PLAN-{suffix}.json"

    def test_success_plan_is_self_hashed_and_preserves_original_frozen_plan(self) -> None:
        original_bytes = self.frozen_path.read_bytes()
        queue_bytes = self.queue_path.read_bytes()
        output = self.output("SUCCESS")
        plan, receipt = MODULE.build_successor_plan(self.queue_path, output, self.binding, self.inventory)
        self.assertEqual(plan["schema_version"], MODULE.SCHEMA)
        self.assertEqual(plan["memory_snapshot"]["difference_count"], 4)
        self.assertEqual(plan["memory_snapshot"]["protected_count"], 1)
        self.assertEqual(receipt["queue_sha256_before"], receipt["queue_sha256_after"])
        self.assertEqual(self.queue_path.read_bytes(), queue_bytes)
        self.assertEqual(self.frozen_path.read_bytes(), original_bytes)
        self.assertTrue(output.is_file())
        self.assertEqual(output.stat().st_mode & 0o777, 0o600)
        validated = MODULE.validate_plan_file(output, self.queue_path, self.binding, self.inventory)
        self.assertEqual(validated["self_sha256"], plan["self_sha256"])
        self.assertEqual(MODULE.scan_memory_roots(self.portable, self.live), self.inventory)

    def test_fail_closed_before_output_for_queue_hash_revision_catalog_audit_and_plan_digest_drift(self) -> None:
        scenarios = {
            "hash": lambda queue: queue.update({"state": "BLOCKED"}),
            "revision": lambda queue: queue.update({"revision": 157}),
            "catalog": lambda queue: queue.update({"catalog_sha256": hash_literal("catalog-drift")}),
            "audit": lambda queue: queue["audit_lineage"].update({"artifact_set_sha256": hash_literal("audit-drift")}),
            "plan-digest": lambda queue: queue.update({"plan_digest": hash_literal("plan-drift")}),
        }
        original = self.queue_path.read_bytes()
        for name, mutation in scenarios.items():
            with self.subTest(name=name):
                self.queue_path.write_bytes(original)
                queue = self.load_queue()
                mutation(queue)
                self.save_queue(queue)
                binding = copy.deepcopy(self.binding)
                if name != "hash":
                    binding["queue_sha256"] = MODULE.raw_sha256_file(self.queue_path)
                output = self.output("DRIFT-" + name)
                with self.assertRaises(MODULE.SuccessorPlanError):
                    MODULE.build_successor_plan(self.queue_path, output, binding, self.inventory)
                self.assertFalse(output.exists())
        self.queue_path.write_bytes(original)

    def test_memory_snapshot_drift_fails_before_output(self) -> None:
        inventory = copy.deepcopy(self.inventory)
        inventory["live_digest"] = MODULE.sha256_bytes(b"memory-drift")
        output = self.output("MEMORY-DRIFT")
        with self.assertRaisesRegex(MODULE.SuccessorPlanError, "memory snapshot drift"):
            MODULE.build_successor_plan(self.queue_path, output, self.binding, inventory)
        self.assertFalse(output.exists())

    def test_builder_does_not_read_protected_memory_body(self) -> None:
        with mock.patch.object(
            MODULE,
            "memory_content_sha256",
            side_effect=AssertionError("protected memory body must not be read by plan builder"),
        ):
            plan = MODULE.build_plan_document(self.queue_path, self.binding, self.inventory)
        protected = [row for row in plan["records"] if row["protected"]]
        self.assertEqual(len(protected), 1)
        self.assertEqual(protected[0]["action_disposition"], "no_action_out_of_scope")

    def test_protected_record_cannot_be_converted_to_action_even_with_new_self_hash(self) -> None:
        plan = MODULE.build_plan_document(self.queue_path, self.binding, self.inventory)
        protected = next(row for row in plan["records"] if row["protected"])
        protected["action_disposition"] = "metadata_only_review"
        protected["union_first_disposition"] = "preserve_portable_only_pending_metadata_review"
        plan["self_sha256"] = MODULE.self_sha256(plan)
        with self.assertRaisesRegex(MODULE.SuccessorPlanError, "protected record"):
            MODULE.validate_plan_document(plan, self.binding, self.inventory)

    def test_self_hash_and_original_plan_preservation_are_validated(self) -> None:
        plan = MODULE.build_plan_document(self.queue_path, self.binding, self.inventory)
        tampered = copy.deepcopy(plan)
        tampered["generated_at"] = "tampered"
        with self.assertRaisesRegex(MODULE.SuccessorPlanError, "self hash"):
            MODULE.validate_plan_document(tampered, self.binding, self.inventory)
        self.frozen_path.write_text('{"frozen":false}\n', encoding="utf-8")
        with self.assertRaisesRegex(MODULE.SuccessorPlanError, "original frozen plan preservation"):
            MODULE.build_plan_document(self.queue_path, self.binding, self.inventory)

    def test_existing_plan_never_overwrites_and_keeps_original_unchanged(self) -> None:
        output = self.output("EXCLUSIVE")
        original = self.frozen_path.read_bytes()
        MODULE.build_successor_plan(self.queue_path, output, self.binding, self.inventory)
        with self.assertRaisesRegex(MODULE.SuccessorPlanError, "output already exists"):
            MODULE.build_successor_plan(self.queue_path, output, self.binding, self.inventory)
        self.assertEqual(self.frozen_path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
