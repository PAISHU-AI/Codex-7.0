#!/usr/bin/env python3
"""Frozen regression tests for exact multi-target A3 phase-slice execution."""

from __future__ import annotations

import datetime as dt
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

import a3_exact_executor as executor


def stamp(value: dt.datetime) -> str:
    return value.isoformat()


class Fixture:
    def __init__(
        self,
        *,
        include_create: bool = True,
        finding: str = "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT",
        prepare_preclaim: bool = True,
    ) -> None:
        self.now = dt.datetime.now(dt.timezone.utc)
        self.temporary = tempfile.TemporaryDirectory()
        self.project = Path(self.temporary.name).resolve() / "project"
        self.bundle = (
            self.project
            / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
        )
        self.queue_root = self.project / "00_RUNTIME_GOVERNANCE/queues"
        self.candidate = self.bundle / "candidate"
        self.project.mkdir()
        self.bundle.mkdir(parents=True)
        self.queue_root.mkdir(parents=True)
        self.candidate.mkdir()
        self.engine = (
            self.project
            / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
        )
        self.engine.parent.mkdir(parents=True)
        self.engine.write_text("# test queue engine\n", encoding="utf-8")
        os.chmod(self.engine, 0o600)
        self.executor_path = self.bundle / "a3_exact_executor.py"
        self.executor_path.write_bytes(Path(executor.__file__).read_bytes())
        os.chmod(self.executor_path, 0o600)
        self.queue_path = self.queue_root / "queue.json"
        self.manifest_path = self.bundle / "manifest.json"
        self.approval_path = self.bundle / "approval.json"
        self.preclaim_path = self.bundle / "preclaim.json"
        self.authorization_path = self.bundle / "authorization.json"
        self.layout = executor.Layout(
            project_root=self.project,
            bundle_root=self.bundle,
            queue_root=self.queue_root,
            engine_path=self.engine,
            executor_path=self.executor_path,
        )
        self.finding = finding
        self.task_id = "REMEDIATE-SLICE-test-multi-target"
        self.slice_id = "slice-frozen-multi-target"
        self._create_targets(include_create)
        self._write_manifest()
        self._write_ready_queue_and_approval()
        if prepare_preclaim:
            self._write_preclaim()
        self.claimed = False

    def close(self) -> None:
        self.temporary.cleanup()

    def write_json(self, path: Path, value: dict[str, object]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(executor.canonical_json(value))
        os.chmod(path, 0o600)

    def queue_loader(self, _layout: executor.Layout, path: Path) -> dict[str, object]:
        return json.loads(path.read_bytes())

    def _create_targets(self, include_create: bool) -> None:
        self.rows: list[dict[str, object]] = []
        existing_relative = "portable-runtime/existing.txt"
        existing = self.project / existing_relative
        existing.parent.mkdir(parents=True, exist_ok=True)
        existing.write_bytes(b"before-existing\n")
        os.chmod(existing, 0o644)
        candidate_existing = self.candidate / existing_relative
        candidate_existing.parent.mkdir(parents=True)
        candidate_existing.write_bytes(b"after-existing\n")
        os.chmod(candidate_existing, 0o644)
        self.rows.append(
            {
                "finding_id": self.finding,
                "relative_target": existing_relative,
                "target_realpath": str(existing),
                "pre_sha256": executor.sha256_bytes(existing.read_bytes()),
                "candidate_sha256": executor.sha256_bytes(candidate_existing.read_bytes()),
                "action_class": "A3",
            }
        )
        if include_create:
            created_relative = "portable-runtime/new.txt"
            created = self.project / created_relative
            candidate_created = self.candidate / created_relative
            candidate_created.write_bytes(b"created-target\n")
            os.chmod(candidate_created, 0o644)
            self.rows.append(
                {
                    "finding_id": self.finding,
                    "relative_target": created_relative,
                    "target_realpath": str(created),
                    "pre_sha256": "missing",
                    "candidate_sha256": executor.sha256_bytes(candidate_created.read_bytes()),
                    "action_class": "A3",
                }
            )

    def _write_manifest(self) -> None:
        self.manifest = {
            "schema_version": executor.MANIFEST_SCHEMA,
            "queue_id": "queue-frozen-multi-target",
            "run_id": "run-frozen-multi-target",
            "audit_id": "audit-frozen-multi-target",
            "artifact_set_sha256": "a" * 64,
            "finding_snapshot_sha256": "b" * 64,
            "candidate_root": str(self.candidate),
            "target_count": len(self.rows),
            "targets": self.rows,
            "mutation_authority": False,
            "portable_apply_performed": False,
            "live_sync_performed": False,
            "current_rebuild_performed": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        self.write_json(self.manifest_path, self.manifest)

    def _binding(self) -> dict[str, object]:
        targets = [str(row["target_realpath"]) for row in self.rows]
        return {
            "schema_version": "paishu-ceo-agent/phase-slice-binding-v1",
            "queue_id": "queue-frozen-multi-target",
            "parent_finding_id": self.finding,
            "slice_id": self.slice_id,
            "phase": "A3",
            "audit_id": "audit-frozen-multi-target",
            "artifact_set_sha256": "a" * 64,
            "finding_snapshot_sha256": "b" * 64,
            "idempotency_key": "c" * 64,
            "parent_binding_digest": "d" * 64,
            "slice_plan_digest": "e" * 64,
            "slice_prehash_digest": "f" * 64,
            "target_realpaths": targets,
            "current_pre_hashes": {
                str(row["target_realpath"]): str(row["pre_sha256"])
                for row in self.rows
            },
        }

    def _write_ready_queue_and_approval(self) -> None:
        self.binding = self._binding()
        self.queue = {
            "schema_version": executor.QUEUE_SCHEMA,
            "approval_contract_version": 2,
            "target_mode": "REMEDIATE",
            "current_stage": "REMEDIATE",
            "state": "RUNNING",
            "queue_id": "queue-frozen-multi-target",
            "run_id": "run-frozen-multi-target",
            "catalog_sha256": "1" * 64,
            "plan_digest": "2" * 64,
            "target_bindings_digest": "3" * 64,
            "phase_slice_bindings_digest": "4" * 64,
            "revision": 10,
            "cancel_requested": False,
            "events": [],
            "tasks": {
                self.task_id: {
                    "status": "READY",
                    "lease": None,
                    "definition": {
                        "id": self.task_id,
                        "kind": "finding-remediation-slice",
                        "action_class": "A3",
                        "stage": "REMEDIATE",
                        "handler": None,
                        "phase_slice_binding": self.binding,
                    },
                    "approval": None,
                }
            },
        }
        self.approval = {
            "schema_version": executor.APPROVAL_SCHEMA,
            "task_id": self.task_id,
            "decision": "approved",
            "approver": "user",
            "rationale": "Frozen exact G02/G12 multi-target approval.",
            "queue_id": self.queue["queue_id"],
            "catalog_sha256": self.queue["catalog_sha256"],
            "target_mode": "REMEDIATE",
            "binding_revision": 10,
            "plan_digest": self.queue["plan_digest"],
            "target_bindings_digest": self.queue["target_bindings_digest"],
            "issued_at": stamp(self.now - dt.timedelta(minutes=4)),
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "engine_sha256": executor.sha256_bytes(self.engine.read_bytes()),
            "phase_slice_bindings_digest": self.queue["phase_slice_bindings_digest"],
            **{
                name: self.binding[name]
                for name in (
                    "audit_id",
                    "artifact_set_sha256",
                    "finding_snapshot_sha256",
                    "idempotency_key",
                    "parent_finding_id",
                    "slice_id",
                    "phase",
                    "parent_binding_digest",
                    "slice_plan_digest",
                    "slice_prehash_digest",
                    "target_realpaths",
                    "current_pre_hashes",
                )
            },
        }
        self.queue["tasks"][self.task_id]["approval"] = self.approval
        self.write_json(self.queue_path, self.queue)
        self.write_json(self.approval_path, self.approval)

    def _modes_from_workspace(self) -> dict[str, dict[str, int | None]]:
        modes: dict[str, dict[str, int | None]] = {}
        for row in self.rows:
            target = Path(str(row["target_realpath"]))
            candidate = self.candidate / str(row["relative_target"])
            pre_mode = None if row["pre_sha256"] == "missing" else stat.S_IMODE(target.stat().st_mode)
            modes[str(row["target_realpath"])] = {
                "pre_mode": pre_mode,
                "candidate_mode": stat.S_IMODE(candidate.stat().st_mode),
            }
        return modes

    def _write_preclaim(self) -> None:
        self.preclaim = executor.preclaim_payload(
            layout=self.layout,
            queue_path=self.queue_path,
            manifest_path=self.manifest_path,
            approval_path=self.approval_path,
            creator="host",
            rationale="Frozen zero-write exact A3 preclaim.",
            ttl_seconds=540,
            queue_loader=self.queue_loader,
            now=self.now - dt.timedelta(minutes=3),
        )
        self.target_modes = self.preclaim["target_modes"]
        self.write_json(self.preclaim_path, self.preclaim)

    def _claim_and_authorize(self) -> None:
        self.preclaim_queue_sha = executor.sha256_bytes(self.queue_path.read_bytes())
        self.queue["revision"] = 11
        self.queue["tasks"][self.task_id]["status"] = "RUNNING"
        self.queue["tasks"][self.task_id]["lease"] = {
            "worker": "host",
            "token": "frozen-test-lease",
            "claimed_at": stamp(self.now - dt.timedelta(minutes=1)),
            "expires_at": stamp(self.now + dt.timedelta(minutes=5)),
        }
        self.queue["events"] = [{"event": "TASK_CLAIMED", "task_id": self.task_id}]
        self.write_json(self.queue_path, self.queue)
        self.authorization = executor.authorization_payload(
            layout=self.layout,
            queue_path=self.queue_path,
            manifest_path=self.manifest_path,
            approval_path=self.approval_path,
            preclaim_path=self.preclaim_path,
            authorizer="host",
            rationale="Independent host platform permission is present.",
            ttl_seconds=240,
            queue_loader=self.queue_loader,
            now=self.now - dt.timedelta(seconds=50),
        )
        self.write_json(self.authorization_path, self.authorization)

    def zero_write_preclaim(self) -> executor.PreclaimPlan:
        return executor.validate_preclaim(
            layout=self.layout,
            queue_path=self.queue_path,
            manifest_path=self.manifest_path,
            approval_path=self.approval_path,
            preclaim_path=self.preclaim_path,
            queue_loader=self.queue_loader,
            now=self.now,
        )

    def plan(self, *, allow_applied: bool = False) -> executor.ExecutionPlan:
        if not self.claimed:
            self._claim_and_authorize()
            self.claimed = True
        return executor.validate_execution(
            layout=self.layout,
            queue_path=self.queue_path,
            manifest_path=self.manifest_path,
            approval_path=self.approval_path,
            preclaim_path=self.preclaim_path,
            authorization_path=self.authorization_path,
            queue_loader=self.queue_loader,
            now=self.now,
            allow_applied=allow_applied,
        )


class ExactMultiTargetExecutorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Fixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def test_zero_write_preclaim_validates_every_bound_target(self) -> None:
        plan = self.fixture.zero_write_preclaim()
        self.assertEqual(plan.target_count, 2)
        self.assertFalse((self.fixture.project / "portable-runtime/new.txt").exists())
        self.assertEqual(
            (self.fixture.project / "portable-runtime/existing.txt").read_bytes(),
            b"before-existing\n",
        )

    def test_apply_emits_atomic_target_receipts_and_batch_receipt(self) -> None:
        plan = self.fixture.plan()
        journal = self.fixture.bundle / "journals/batch"
        receipt = self.fixture.bundle / "receipts/batch.json"
        value = executor.apply_execution(
            plan,
            journal=journal,
            receipt=receipt,
            queue_loader=self.fixture.queue_loader,
        )
        self.assertEqual(value["schema_version"], executor.RECEIPT_SCHEMA)
        self.assertEqual(value["target_count"], 2)
        self.assertFalse(journal.exists())
        self.assertEqual(
            (self.fixture.project / "portable-runtime/existing.txt").read_bytes(),
            b"after-existing\n",
        )
        self.assertEqual(
            (self.fixture.project / "portable-runtime/new.txt").read_bytes(),
            b"created-target\n",
        )
        self.assertEqual(stat.S_IMODE(receipt.stat().st_mode), 0o600)
        for ref in value["target_receipts"]:
            self.assertTrue(Path(ref["receipt_path"]).is_file())
            self.assertEqual(stat.S_IMODE(Path(ref["receipt_path"]).stat().st_mode), 0o600)
        result = executor.result_from_receipt(
            plan, receipt, queue_loader=self.fixture.queue_loader
        )
        self.assertEqual(result["outcome"], "SUCCEEDED")

    def test_failure_after_existing_publish_compensates_to_prestates(self) -> None:
        self.fixture.close()
        self.fixture = Fixture(include_create=False)
        plan = self.fixture.plan()
        journal = self.fixture.bundle / "journals/compensate"
        receipt = self.fixture.bundle / "receipts/compensate.json"

        def fail_after_first_publish(checkpoint: str) -> None:
            if checkpoint == "after_publish:0":
                raise executor.ExecutorError("TEST_FAIL_AFTER_PUBLISH")

        with self.assertRaisesRegex(executor.ExecutorError, "TEST_FAIL_AFTER_PUBLISH"):
            executor.apply_execution(
                plan,
                journal=journal,
                receipt=receipt,
                queue_loader=self.fixture.queue_loader,
                checkpoint_hook=fail_after_first_publish,
            )
        self.assertFalse(journal.exists())
        self.assertFalse(receipt.exists())
        self.assertEqual(
            (self.fixture.project / "portable-runtime/existing.txt").read_bytes(),
            b"before-existing\n",
        )

    def test_create_target_after_publish_requires_manual_recovery_not_unlink(self) -> None:
        plan = self.fixture.plan()
        journal = self.fixture.bundle / "journals/create-hold"
        receipt = self.fixture.bundle / "receipts/create-hold.json"

        def fail_after_create(checkpoint: str) -> None:
            if checkpoint == "after_publish:1":
                raise executor.ExecutorError("TEST_FAIL_AFTER_CREATE")

        with self.assertRaisesRegex(executor.ExecutorError, "CREATE_TARGET_RECOVERY_REQUIRED"):
            executor.apply_execution(
                plan,
                journal=journal,
                receipt=receipt,
                queue_loader=self.fixture.queue_loader,
                checkpoint_hook=fail_after_create,
            )
        self.assertTrue(journal.is_dir())
        self.assertTrue((self.fixture.project / "portable-runtime/new.txt").is_file())
        self.assertEqual(
            (self.fixture.project / "portable-runtime/new.txt").read_bytes(),
            b"created-target\n",
        )

    def test_prehash_drift_fails_before_any_target_write(self) -> None:
        self.fixture.close()
        self.fixture = Fixture()
        (self.fixture.project / "portable-runtime/existing.txt").write_bytes(b"drift\n")
        with self.assertRaisesRegex(executor.ExecutorError, "TARGET_PREHASH_DRIFT"):
            self.fixture.zero_write_preclaim()
        self.assertFalse((self.fixture.project / "portable-runtime/new.txt").exists())

    def test_g09_requires_current_approval_before_preclaim(self) -> None:
        self.fixture.close()
        self.fixture = Fixture(
            finding="G09-PROJECT-EVIDENCE-HASH-DRIFT", prepare_preclaim=False
        )
        self.fixture._write_preclaim()
        self.assertEqual(self.fixture.zero_write_preclaim().target_count, 2)
        self.fixture.approval["decision"] = "rejected"
        self.fixture.write_json(self.fixture.approval_path, self.fixture.approval)
        with self.assertRaisesRegex(executor.ExecutorError, "APPROVAL_DECISION_INVALID"):
            self.fixture._write_preclaim()

    def test_portable_memory_scope_is_limited_to_exact_g08_finding(self) -> None:
        relative = "portable-runtime/.codex/memories/MEMORY.md"
        self.assertFalse(
            executor._forbidden_target(
                relative, "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"
            )
        )
        self.assertTrue(
            executor._forbidden_target(
                relative, "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT"
            )
        )
        self.assertTrue(
            executor._forbidden_target(
                "portable-runtime/existing.txt",
                "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED",
            )
        )
        self.assertEqual(
            executor._candidate_relative(
                "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED", relative
            ),
            "MEMORY.md",
        )

    def test_target_mode_tamper_fails_before_claim(self) -> None:
        self.fixture.preclaim["target_modes"][self.fixture.rows[0]["target_realpath"]]["candidate_mode"] = 0o600
        self.fixture.write_json(self.fixture.preclaim_path, self.fixture.preclaim)
        with self.assertRaisesRegex(executor.ExecutorError, "PRECLAIM_BINDING_MISMATCH"):
            self.fixture.zero_write_preclaim()

    def test_secret_scanner_rejects_key_shape_without_matching_governance_identifiers(self) -> None:
        executor._reject_sensitive_content(b"risk.cleaner-high-risk-review-contract")
        with self.assertRaisesRegex(executor.ExecutorError, "TARGET_SENSITIVE_CONTENT"):
            executor._reject_sensitive_content(b"sk-proj-" + b"a" * 24)


if __name__ == "__main__":
    unittest.main(verbosity=2)
