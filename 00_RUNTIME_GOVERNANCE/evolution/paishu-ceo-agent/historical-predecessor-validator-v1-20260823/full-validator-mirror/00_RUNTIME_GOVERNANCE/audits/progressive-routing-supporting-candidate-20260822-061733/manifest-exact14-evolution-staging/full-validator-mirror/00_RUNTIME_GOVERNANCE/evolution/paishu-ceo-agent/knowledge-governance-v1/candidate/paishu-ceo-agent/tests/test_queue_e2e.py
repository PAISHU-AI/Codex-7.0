from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("task_queue_e2e", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def packet(task_id: str, *, finding: bool = False) -> dict:
    result = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Synthetic E2E evidence packet.",
        "evidence_refs": [f"EV-{task_id}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": task_id.startswith("REMEDIATE-FINDING-"),
    }
    if finding:
        result["verification_evidence"] = [f"EV-VERIFY-{task_id}"]
    return result


class UnifiedQueueE2E(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "project"; self.project.mkdir()
        self.queue_path = self.root / "queue.json"
        self.audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210000"
        self.post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210001"
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        self.handler_patch = mock.patch.dict(QUEUE.HANDLER_BUILDERS, {name: builder for name in QUEUE.HANDLER_BUILDERS})
        self.handler_patch.start()
        QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-e2e", "REMEDIATE", self.audit, self.post_audit)

    def tearDown(self) -> None:
        self.handler_patch.stop()
        self.temp.cleanup()

    def complete(self, task_id: str) -> dict:
        queue = QUEUE.load_queue(self.queue_path)
        record = queue["tasks"][task_id]
        if record["status"] == "WAITING_APPROVAL":
            decision = "not_applicable" if record["definition"].get("required") is False else "approved"
            queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id, decision), queue["revision"])
            if queue["tasks"][task_id]["status"] == "SKIPPED":
                return queue
            return self.complete(task_id)
        if queue["tasks"][task_id]["definition"]["kind"] == "command":
            if queue["tasks"][task_id]["definition"].get("handler") == "validate-post-audit-artifacts":
                self.write_artifact_set(self.post_audit, "audit-post-20260718-210001", [])
            return QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        QUEUE.claim_task(self.queue_path, task_id, "e2e-worker", 60, queue["revision"])
        queue = QUEUE.load_queue(self.queue_path)
        value = packet(task_id, finding=task_id.startswith("REMEDIATE-FINDING-"))
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            value["runtime_mutation"] = True
        if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
            value["iteration_route"] = "reject"
        if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
            value["outcome"] = "SKIPPED"
        if task_id == "REMEDIATE-TARGET-BINDINGS":
            rows = [json.loads(line) for line in (self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines() if line]
            value["finding_bindings"] = [
                {"finding_id": row["id"], "target_realpaths": row["target_realpaths"], "current_pre_hashes": row["current_pre_hashes"], "compensation_scope": row["compensation_scope"]}
                for row in rows if row["status"] != "fixed" and row["action_class"] in {"auto_fix_safe", "approval_required"}
            ]
        path = self.root / "result.json"; dump(path, value)
        return QUEUE.complete_task(self.queue_path, task_id, path, queue["revision"])

    def advance_until(self, stop: str) -> dict:
        while True:
            queue = QUEUE.load_queue(self.queue_path)
            if queue["tasks"][stop]["status"] in {"READY", "WAITING_APPROVAL", "SUCCEEDED"}:
                return queue
            ready = [item["task_id"] for item in QUEUE.next_tasks(queue) if item["status"] == "READY"]
            self.assertTrue(ready, f"queue stalled before {stop}: {QUEUE.next_tasks(queue)}")
            self.complete(ready[0])

    def write_artifact_set(self, directory: Path, audit_id: str, findings: list[dict]) -> Path:
        directory.mkdir()
        for name in QUEUE.EXPECTED_AUDIT_FILES:
            path = directory / name
            if name == "G01-G15-STATUS.json":
                dump(path, {"audit_id": audit_id})
            elif name == "FINDINGS.jsonl":
                path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in findings), encoding="utf-8")
            elif name.endswith(".json"):
                dump(path, {})
            else:
                path.write_text("redacted synthetic artifact\n", encoding="utf-8")
        return directory / "FINDINGS.jsonl"

    def write_audit(self, findings: list[dict]) -> Path:
        return self.write_artifact_set(self.audit, "audit-20260718-210000", findings)

    def finding(self, finding_id: str, action: str, status: str = "open") -> dict:
        value = {
            "id": finding_id, "domain": finding_id[:3], "severity": "high", "status": status,
            "scope": "global-runtime", "evidence": ["EV-SYNTHETIC"], "risk": "Synthetic risk.",
            "root_cause": "Synthetic root cause.", "recommended_fix": "Apply bound fix.",
            "action_class": action, "owner": "runtime-owner", "verification": "Run focused gate.",
        }
        if action in {"auto_fix_safe", "approval_required"}:
            target = (self.project / f"{finding_id.lower()}.txt").resolve()
            target.write_text("current target\n", encoding="utf-8")
            value["target_realpaths"] = [str(target)]
            value["current_pre_hashes"] = {str(target): QUEUE.sha256_file(target)}
            value["compensation_scope"] = "Restore the prior target bytes if verification fails."
        return value

    def approval(self, queue: dict, task_id: str, decision: str = "approved") -> Path:
        record = queue["tasks"][task_id]
        value = {
            "schema_version": QUEUE.APPROVAL_SCHEMA, "task_id": task_id, "decision": decision,
            "approver": "test-owner", "rationale": "Synthetic scoped approval.",
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "target_mode": queue["target_mode"], "binding_revision": queue["revision"],
            "plan_digest": queue.get("plan_digest"), "issued_at": QUEUE.now(),
            "target_bindings_digest": queue.get("target_bindings_digest"),
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        binding = record["definition"].get("finding_binding")
        if binding:
            for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
                value[field] = binding[field]
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            targets = [str((self.project / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
            value["target_realpaths"] = targets
            value["current_pre_hashes"] = {target: QUEUE.sha256_path(Path(target)) for target in targets}
        path = self.root / f"approval-{task_id}.json"; dump(path, value); return path

    def test_full_status_audit_remediate_verify_closeout_with_finding_lifecycle(self) -> None:
        queue = self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        self.assertTrue(all(queue["tasks"][task]["status"] == "SUCCEEDED" for task in ("STATUS-NEXT-TASK", "AUDIT-SYNTHESIZE", "AUDIT-GENERATE-ARTIFACTS")))
        findings_path = self.write_audit([
            self.finding("G01-AUTO-FIX", "auto_fix_safe"),
            self.finding("G02-NEEDS-APPROVAL", "approval_required"),
            self.finding("G03-MANUAL", "manual_only", "manual_check"),
            self.finding("G04-ACCEPTED", "accepted_risk", "accepted_risk"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.assertEqual(len([item for item in queue["tasks"] if item.startswith("REMEDIATE-FINDING-")]), 4)
        # Reingestion is idempotent and never creates duplicate tasks.
        queue = QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.assertEqual(len([item for item in queue["tasks"] if item.startswith("REMEDIATE-FINDING-")]), 4)
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", self.approval(queue, "REMEDIATE-APPROVAL-GATE"), queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        auto = "REMEDIATE-FINDING-G01-AUTO-FIX"; required = "REMEDIATE-FINDING-G02-NEEDS-APPROVAL"; manual = "REMEDIATE-FINDING-G03-MANUAL"; accepted = "REMEDIATE-FINDING-G04-ACCEPTED"
        self.assertEqual(queue["tasks"][auto]["status"], "READY")
        self.assertEqual(queue["tasks"][required]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][manual]["status"], "MANUAL_CHECK")
        self.assertEqual(queue["tasks"][accepted]["status"], "WAITING_APPROVAL")
        self.complete(auto)
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, required, self.approval(queue, required), queue["revision"])
        self.complete(required)
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, accepted, self.approval(queue, accepted, "accepted_risk"), queue["revision"])
        self.assertEqual(queue["tasks"][accepted]["status"], "SKIPPED")
        # Apply barrier, focused verification, post-audit, parity, restore,
        # package, checksum, release, final status, and closeout all execute in
        # the same lineage.
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            waiting = [item["task_id"] for item in available if item["status"] == "WAITING_APPROVAL"]
            self.assertTrue(ready or waiting, f"queue stalled: {available}")
            self.complete((ready or waiting)[0])
            queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["current_stage"], "CLOSEOUT")
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")
        self.assertEqual(queue["audit_lineage"]["audit_id"], "audit-20260718-210000")
        self.assertEqual([entry["stage"] for entry in queue["stage_history"]], ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"])
        self.assertTrue(QUEUE.validate_queue_data(queue, path=self.queue_path)["ok"])

    def test_no_findings_skips_mutation_stages_and_still_closes(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS"); findings = self.write_audit([]); self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        for task_id in ("REMEDIATE-PLAN", "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK", "REMEDIATE-APPLY-BARRIER"):
            self.assertEqual(queue["tasks"][task_id]["status"], "SKIPPED")
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue); ready = [item["task_id"] for item in available if item["status"] == "READY"]; waiting = [item["task_id"] for item in available if item["status"] == "WAITING_APPROVAL"]
            self.assertTrue(ready or waiting)
            self.complete((ready or waiting)[0]); queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")

    def test_a3_expired_lease_needs_reapproval_then_blocks_at_exhaustion(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS"); findings = self.write_audit([self.finding("G02-LEASE-APPROVAL", "approval_required")]); self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path); QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", self.approval(queue, "REMEDIATE-APPROVAL-GATE"), queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        task_id = "REMEDIATE-FINDING-G02-LEASE-APPROVAL"
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id), queue["revision"])
        queue = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, queue)
        queue = QUEUE.reconcile(self.queue_path, queue["revision"])
        self.assertEqual(queue["tasks"][task_id]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id), queue["revision"])
        queue = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, queue)
        queue = QUEUE.reconcile(self.queue_path, queue["revision"])
        self.assertEqual(queue["tasks"][task_id]["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
