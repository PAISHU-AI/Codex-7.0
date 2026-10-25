from __future__ import annotations

import importlib.util
import json
import os
import shutil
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
VALIDATOR_SCRIPT = AGENT / "scripts/validate_ceo_run.py"
VALIDATOR_SPEC = importlib.util.spec_from_file_location(
    "validate_ceo_run_e2e", VALIDATOR_SCRIPT,
)
VALIDATOR = importlib.util.module_from_spec(VALIDATOR_SPEC)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
VALIDATOR_SPEC.loader.exec_module(VALIDATOR)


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
        "runtime_mutation": finding,
    }
    if finding:
        result["verification_evidence"] = [f"EV-VERIFY-{task_id}"]
    return result


class UnifiedQueueE2E(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"; self.project.mkdir()
        self.portable_memories = self.project / "portable-runtime/.codex/memories"
        self.live_codex = self.root / "live-codex"
        self.live_memories = self.live_codex / "memories"
        self.portable_memories.mkdir(parents=True)
        self.live_memories.mkdir(parents=True)
        (self.portable_memories / "common.md").write_text("same\n", encoding="utf-8")
        (self.live_memories / "common.md").write_text("same\n", encoding="utf-8")
        self.environment_patch = mock.patch.dict(
            os.environ, {"CODEX_HOME": str(self.live_codex)}
        )
        self.environment_patch.start()
        self.install_preflight_fixture_files()
        self.queue_path = self.root / "queue.json"
        self.audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210000"
        self.post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210001"
        self.runner_patch = mock.patch.object(
            QUEUE.subprocess,
            "run",
            return_value=mock.Mock(returncode=0, stdout=b"", stderr=b""),
        )
        self.runner_patch.start()
        QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-e2e", "REMEDIATE", self.audit, self.post_audit)

    def install_preflight_fixture_files(self) -> None:
        relatives = {
            "scripts/validate_paishu_ceo_agent.py",
            "scripts/audit_runtime_version_contract.py",
            "scripts/audit_portable_runtime.py",
            "scripts/audit_role_activation_contract.py",
            "scripts/audit_skill_lifecycle.py",
            "scripts/audit_project_memory_evidence.py",
            "scripts/audit_skill_execution_tiers.py",
            "scripts/audit_skill_frontmatter_yaml.py",
            "scripts/generate_skill_source_review.py",
            "scripts/audit_commercial_pack_content.py",
            "scripts/restore_on_new_mac.sh",
            "scripts/verify_restored_runtime.sh",
            "scripts/audit_asset_pack_freshness.py",
            "scripts/generate_runtime_governance_manifests.py",
            "scripts/verify_colleague_pack_checksum.sh",
            "scripts/final_release_check.sh",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs",
            "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        }
        for relative in relatives:
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# inert preflight fixture\n", encoding="utf-8")
        (self.project / "00_RUNTIME_GOVERNANCE").mkdir()

    def tearDown(self) -> None:
        self.runner_patch.stop()
        self.environment_patch.stop()
        self.temp.cleanup()

    def complete(self, task_id: str) -> dict:
        queue = QUEUE.load_queue(self.queue_path)
        record = queue["tasks"][task_id]
        if record["status"] == "WAITING_APPROVAL":
            decision = "not_applicable" if record["definition"].get("required") is False else "approved"
            queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id, decision), queue["revision"])
            if queue["tasks"][task_id]["status"] in QUEUE.TERMINAL:
                return queue
            return self.complete(task_id)
        if queue["tasks"][task_id]["definition"]["kind"] == "command":
            if queue["tasks"][task_id]["definition"].get("handler") == "validate-post-audit-artifacts":
                self.write_artifact_set(self.post_audit, "audit-post-20260718-210001", [])
            return QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        QUEUE.claim_task(self.queue_path, task_id, "e2e-worker", 60, queue["revision"])
        queue = QUEUE.load_queue(self.queue_path)
        value = packet(task_id, finding=isinstance(QUEUE.remediation_binding(record["definition"]), dict))
        if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
            snapshot = QUEUE.snapshot_fresh_memory_roots(
                self.portable_memories.resolve(), self.live_memories.resolve()
            )
            value["memory_settlement"] = {
                "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
                "agent_runtime_mutation": False,
                "host_side_effect_observed": False,
                "before": dict(snapshot),
                "after": dict(snapshot),
                "settlement_status": "parity",
                "successor_required": False,
                "durable_memory_union_authorized": False,
                "audit_evidence_refs": [
                    "e2e:memory-before",
                    "e2e:memory-after",
                ],
            }
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            value["runtime_mutation"] = True
        if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
            value["iteration_route"] = "reject"
        if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
            value["outcome"] = "SKIPPED"
        if task_id == "REMEDIATE-TARGET-BINDINGS":
            rows = [json.loads(line) for line in (self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines() if line]
            bindings = []
            for row in rows:
                if row["status"] == "fixed" or row["action_class"] not in {"auto_fix_safe", "approval_required"}:
                    continue
                binding = {
                    "finding_id": row["id"], "target_realpaths": row["target_realpaths"],
                    "current_pre_hashes": row["current_pre_hashes"],
                    "compensation_scope": row["compensation_scope"],
                }
                bindings.append(binding)
            value["finding_bindings"] = bindings
        path = self.root / "result.json"; dump(path, value)
        queue = QUEUE.complete_task(self.queue_path, task_id, path, queue["revision"])
        if task_id == "REMEDIATE-TARGET-BINDINGS":
            return self.bind_default_phase_slices(queue)
        return queue

    def prepare_no_finding_verify_queue(self) -> dict:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        return self.advance_until("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")

    def legacy_settlement_packet(self) -> dict:
        digest = "sha256:" + "a" * 64
        snapshot = {
            "portable_digest": digest,
            "live_digest": digest,
            "difference_count": 0,
        }
        value = packet("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")
        value["memory_settlement"] = {
            "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": False,
            "before": dict(snapshot),
            "after": dict(snapshot),
            "settlement_status": "parity",
            "successor_required": False,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["history:before", "history:after"],
        }
        return value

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

    def bind_phase_slices(self, queue: dict, finding_id: str, slices: list[dict]) -> dict:
        parent = queue["tasks"][f"REMEDIATE-FINDING-{finding_id}"]["definition"]["finding_binding"]
        request = {
            "schema_version": QUEUE.PHASE_SLICE_REQUEST_SCHEMA,
            "queue_id": queue["queue_id"],
            "parent_finding_id": finding_id,
            "parent_binding_digest": QUEUE.parent_finding_binding_digest(parent),
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "binding_revision": queue["revision"],
            "engine_sha256": QUEUE.engine_sha256(),
            "creator": "test-owner",
            "rationale": "Synthetic immutable phase-slice partition.",
            "issued_at": QUEUE.now(),
            "remediation_authority": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "slices": slices,
        }
        path = self.root / f"phase-slices-{finding_id}.json"
        dump(path, request)
        path.chmod(0o600)
        return QUEUE.bind_phase_slices(self.queue_path, path, queue["revision"])[0]

    def bind_default_phase_slices(self, queue: dict) -> dict:
        for task_id, record in list(queue["tasks"].items()):
            binding = record["definition"].get("finding_binding")
            if not isinstance(binding, dict) or binding.get("finding_action") != "approval_required":
                continue
            queue = self.bind_phase_slices(queue, binding["finding_id"], [{
                "phase": "A3", "target_realpaths": binding["target_realpaths"],
            }])
        return queue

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
        binding = QUEUE.remediation_binding(record["definition"])
        phase_binding = record["definition"].get("phase_slice_binding")
        if isinstance(phase_binding, dict):
            for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
                value[field] = phase_binding[field]
        elif isinstance(binding, dict):
            for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
                value[field] = binding[field]
        if queue.get("approval_contract_version") == QUEUE.APPROVAL_CONTRACT_CURRENT and queue.get("target_mode") == "REMEDIATE":
            value["engine_sha256"] = QUEUE.engine_sha256()
            value["phase_slice_bindings_digest"] = queue["phase_slice_bindings_digest"]
        if isinstance(phase_binding, dict):
            for field in ("parent_finding_id", "slice_id", "phase", "parent_binding_digest", "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes"):
                value[field] = phase_binding[field]
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            targets = [str((self.project / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
            value["target_realpaths"] = targets
            value["current_pre_hashes"] = {target: QUEUE.sha256_path(Path(target)) for target in targets}
        path = self.root / f"approval-{task_id}.json"; dump(path, value); return path

    def test_new_v1_settlement_complete_is_persistent_zero_write(self) -> None:
        queue = self.prepare_no_finding_verify_queue()
        task_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
        self.assertEqual(queue["tasks"][task_id]["status"], "READY")
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "e2e-worker", 60, queue["revision"]
        )
        result_path = self.root / "legacy-settlement.json"
        dump(result_path, self.legacy_settlement_packet())
        before_bytes = self.queue_path.read_bytes()
        before_revision = claimed["revision"]
        before_record = claimed["tasks"][task_id]
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.complete_task(
                self.queue_path, task_id, result_path, before_revision
            )
        self.assertEqual(self.queue_path.read_bytes(), before_bytes)
        unchanged = QUEUE.load_queue(self.queue_path)
        self.assertEqual(unchanged["revision"], before_revision)
        self.assertEqual(unchanged["tasks"][task_id], before_record)
        self.assertEqual(unchanged["tasks"][task_id]["status"], "RUNNING")

    def test_current_claim_with_v1_settlement_is_persistent_zero_write(self) -> None:
        self.prepare_no_finding_verify_queue()
        settlement_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
        build_id = "VERIFY-BUILD-CURRENT-PACKAGE"
        self.complete(settlement_id)
        queue = self.advance_until(build_id)
        self.assertEqual(queue["tasks"][build_id]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(
            self.queue_path,
            build_id,
            self.approval(queue, build_id),
            queue["revision"],
        )
        self.assertEqual(queue["tasks"][build_id]["status"], "READY")
        queue["tasks"][settlement_id]["result"] = self.legacy_settlement_packet()
        QUEUE.validate_queue_data(queue, path=self.queue_path)
        dump(self.queue_path, queue)
        queue = QUEUE.load_queue(self.queue_path)
        before_bytes = self.queue_path.read_bytes()
        before_revision = queue["revision"]
        before_record = dict(queue["tasks"][build_id])
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.claim_task(
                self.queue_path, build_id, "e2e-worker", 60, before_revision
            )
        self.assertEqual(self.queue_path.read_bytes(), before_bytes)
        unchanged = QUEUE.load_queue(self.queue_path)
        self.assertEqual(unchanged["revision"], before_revision)
        self.assertEqual(unchanged["tasks"][build_id], before_record)
        self.assertEqual(unchanged["tasks"][build_id]["attempts"], 0)
        self.assertIsNone(unchanged["tasks"][build_id]["lease"])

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
        required_slice = next(item for item in queue["phase_slice_bindings"] if item["parent_finding_id"] == "G02-NEEDS-APPROVAL")
        auto = "REMEDIATE-FINDING-G01-AUTO-FIX"; required = QUEUE.phase_slice_task_id("G02-NEEDS-APPROVAL", required_slice["slice_id"]); manual = "REMEDIATE-FINDING-G03-MANUAL"; accepted = "REMEDIATE-FINDING-G04-ACCEPTED"
        self.assertEqual(queue["tasks"]["REMEDIATE-FINDING-G02-NEEDS-APPROVAL"]["status"], "SKIPPED")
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

    def test_phase_slices_partition_mixed_a3_a4_targets_and_rebind_approval(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([
            self.finding("G02-MIXED-PHASE", "approval_required"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.complete("REMEDIATE-PLAN")

        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", "e2e-worker", 60,
            queue["revision"],
        )
        row = json.loads((self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines()[0])
        portable = row["target_realpaths"][0]
        live = (self.root / "simulated-live-target.txt").resolve()
        live.write_text("simulated live target\n", encoding="utf-8")
        all_targets = [portable, str(live)]
        all_hashes = {
            portable: row["current_pre_hashes"][portable],
            str(live): QUEUE.sha256_file(live),
        }
        target_result = packet("REMEDIATE-TARGET-BINDINGS")
        target_result["finding_bindings"] = [{
            "finding_id": row["id"], "target_realpaths": all_targets,
            "current_pre_hashes": all_hashes,
            "compensation_scope": row["compensation_scope"],
        }]
        result_path = self.root / "mixed-phase-bindings.json"
        dump(result_path, target_result)
        queue = QUEUE.complete_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", result_path,
            QUEUE.load_queue(self.queue_path)["revision"],
        )
        queue = self.bind_phase_slices(queue, row["id"], [
            {"phase": "A3", "target_realpaths": [portable]},
            {"phase": "A4", "target_realpaths": [str(live)]},
        ])
        parent = "REMEDIATE-FINDING-G02-MIXED-PHASE"
        phase_slices = {item["phase"]: item for item in queue["phase_slice_bindings"] if item["parent_finding_id"] == "G02-MIXED-PHASE"}
        a3_task = QUEUE.phase_slice_task_id("G02-MIXED-PHASE", phase_slices["A3"]["slice_id"])
        a4_task = QUEUE.phase_slice_task_id("G02-MIXED-PHASE", phase_slices["A4"]["slice_id"])
        self.assertEqual(queue["tasks"][parent]["status"], "SKIPPED")
        self.assertEqual(set(queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]), {a3_task, a4_task})
        self.assertIsNotNone(queue["phase_slices_digest"])

        stale_gate = self.approval(queue, "REMEDIATE-APPROVAL-GATE")
        stale_value = json.loads(stale_gate.read_text(encoding="utf-8"))
        stale_value.pop("phase_slice_bindings_digest")
        dump(stale_gate, stale_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "approval fields mismatch"):
            QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", stale_gate, queue["revision"])

        fresh_gate = self.approval(queue, "REMEDIATE-APPROVAL-GATE")
        queue = QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", fresh_gate, queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"][a3_task]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][a4_task]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][a3_task]["definition"]["action_class"], "A3")
        self.assertEqual(queue["tasks"][a4_task]["definition"]["action_class"], "A4")

        tampered = self.approval(queue, a3_task)
        tampered_value = json.loads(tampered.read_text(encoding="utf-8"))
        tampered_value["target_realpaths"] = [str(live)]
        tampered_value["current_pre_hashes"] = {str(live): all_hashes[str(live)]}
        dump(tampered, tampered_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "phase slice target or digest mismatch"):
            QUEUE.approve_task(self.queue_path, a3_task, tampered, queue["revision"])

        queue = QUEUE.approve_task(self.queue_path, a3_task, self.approval(queue, a3_task), queue["revision"])
        self.assertEqual(queue["tasks"][a3_task]["status"], "READY")
        self.assertEqual(queue["tasks"][a4_task]["status"], "WAITING_APPROVAL")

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
        phase_slice = next(item for item in QUEUE.load_queue(self.queue_path)["phase_slice_bindings"] if item["parent_finding_id"] == "G02-LEASE-APPROVAL")
        task_id = QUEUE.phase_slice_task_id("G02-LEASE-APPROVAL", phase_slice["slice_id"])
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

    def test_cloned_complete_audit_continues_same_queue_id_through_closeout(self) -> None:
        source_queue = self.root / "audit-source.json"
        clone_queue = self.root / "audit-clone.json"
        source_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-230000"
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-230001"
        self.queue_path = source_queue
        self.audit = source_audit
        self.post_audit = post_audit
        QUEUE.init_queue(
            CATALOG,
            self.project,
            source_queue,
            "run-continuation-e2e",
            "AUDIT",
            source_audit,
        )
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([
            self.finding("G02-CONTINUED-APPROVAL", "approval_required"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(source_queue)
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            self.assertTrue(ready, f"AUDIT closeout stalled: {available}")
            self.complete(ready[0])
            queue = QUEUE.load_queue(source_queue)
        self.assertEqual(len(queue["tasks"]), 52)
        self.assertEqual(len(queue["events"]), 103)
        source_bytes = source_queue.read_bytes()
        source_queue_id = queue["queue_id"]

        shutil.copyfile(source_queue, clone_queue)
        clone_queue.chmod(0o600)
        self.queue_path = clone_queue
        clone = QUEUE.load_queue(clone_queue)
        bindings = QUEUE.continuation_authorization_bindings(
            clone, post_audit, clone_queue,
        )
        authorization = {
            "schema_version": QUEUE.CONTINUATION_AUTH_SCHEMA,
            "operation": QUEUE.CONTINUATION_OPERATION,
            "decision": "approved",
            "approver": "e2e-rule-governor",
            "rationale": "Synthetic same-ledger continuation approval.",
            **bindings,
            "remediation_authority": False,
            "plan_digest": None,
            "target_bindings_digest": None,
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = self.root / "continuation-authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        queue = QUEUE.continue_to_remediate(
            clone_queue, post_audit, authorization_path, clone["revision"]
        )
        self.assertEqual(queue["queue_id"], source_queue_id)
        self.assertEqual(queue["run_id"], "run-continuation-e2e")
        self.assertEqual(len(queue["tasks"]), 98)
        self.assertEqual(len(queue["events"]), 104)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE"],
        )
        self.assertFalse(post_audit.exists())
        self.assertEqual(source_queue.read_bytes(), source_bytes)

        raw, raw_hash = VALIDATOR.load_strict_promoted_queue(str(clone_queue))
        marker = raw["continuation"]
        prefixed = lambda value: "sha256:" + value
        summary = {
            "queue_id": raw["queue_id"],
            "run_id": raw["run_id"],
            "target_mode": raw["target_mode"],
            "revision": raw["revision"],
            "catalog_path": raw["catalog_path"],
            "catalog_hash": prefixed(raw["catalog_sha256"]),
            "queue_state_hash": raw_hash,
            "current_stage": raw["current_stage"],
            "state": raw["state"],
            "status_counts": raw["counts"],
            "next_tasks": [
                task_id for task_id, record in raw["tasks"].items()
                if record["status"] in {"READY", "WAITING_APPROVAL"}
            ],
            "stage_history": [entry["stage"] for entry in raw["stage_history"]],
            "audit_lineage": {
                "audit_id": raw["audit_lineage"]["audit_id"],
                "origin": "validated-source",
                "catalog_hash": prefixed(raw["catalog_sha256"]),
                "artifact_set_hash": prefixed(
                    raw["audit_lineage"]["artifact_set_sha256"]
                ),
                "artifact_hashes": {
                    name: prefixed(value)
                    for name, value in raw["audit_lineage"]["artifact_hashes"].items()
                },
                "finding_snapshot_hash": prefixed(raw["finding_snapshot_sha256"]),
                "finding_ids": ["G02-CONTINUED-APPROVAL"],
            },
            "continuation": {
                "schema_version": VALIDATOR.QUEUE_CONTINUATION_SCHEMA,
                "operation": marker["operation"],
                "source_target_mode": marker["source_target_mode"],
                "target_mode": marker["target_mode"],
                "queue_id": marker["queue_id"],
                "run_id": marker["run_id"],
                "queue_path": marker["queue_path"],
                "source_revision": marker["source_revision"],
                "continuation_revision": marker["continuation_revision"],
                "source_task_count": marker["source_task_count"],
                "source_event_count": marker["source_event_count"],
                "source_stage_count": marker["source_stage_count"],
                "queue_prefix_hash": prefixed(marker["queue_prefix_sha256"]),
                "task_prefix_hash": prefixed(marker["task_prefix_sha256"]),
                "event_prefix_hash": prefixed(marker["event_prefix_sha256"]),
                "stage_prefix_hash": prefixed(marker["stage_prefix_sha256"]),
                "catalog_hash": prefixed(marker["catalog_sha256"]),
                "capability_registry_hash": prefixed(
                    marker["capability_registry_sha256"]
                ),
                "audit_id": marker["audit_id"],
                "audit_artifact_set_hash": prefixed(
                    marker["audit_artifact_set_sha256"]
                ),
                "finding_snapshot_hash": prefixed(
                    marker["finding_snapshot_sha256"]
                ),
                "post_audit_directory": marker["post_audit_directory"],
                "engine_hash": prefixed(marker["engine_sha256"]),
                "authorization_hash": prefixed(marker["authorization_sha256"]),
                "idempotency_key": prefixed(marker["idempotency_key"]),
                "remediation_authority": marker["remediation_authority"],
            },
        }
        continuation_errors: list[str] = []
        VALIDATOR.validate_queue_continuation_summary(summary, continuation_errors)
        self.assertEqual(continuation_errors, [])

        queue = QUEUE.enqueue_findings(
            clone_queue, findings_path, queue["revision"]
        )
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            waiting = [
                item["task_id"] for item in available
                if item["status"] == "WAITING_APPROVAL"
            ]
            self.assertTrue(ready or waiting, f"continued queue stalled: {available}")
            self.complete((ready or waiting)[0])
            queue = QUEUE.load_queue(clone_queue)
        self.assertEqual(queue["queue_id"], source_queue_id)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
        )
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")
        self.assertTrue(QUEUE.validate_queue_data(queue, path=clone_queue)["ok"])
        self.assertEqual(source_queue.read_bytes(), source_bytes)


if __name__ == "__main__":
    unittest.main()
