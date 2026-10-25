from __future__ import annotations

import importlib.util
import hashlib
import json
import math
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_ceo_run.py"
SPEC = importlib.util.spec_from_file_location("validate_ceo_run", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64
HASH_C = "sha256:" + "c" * 64


def project_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py").is_file():
            return parent
    raise RuntimeError("project root fixture is unavailable")


QUEUE_SCRIPT = project_root() / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE_SPEC = importlib.util.spec_from_file_location("direct_rev0_task_queue", QUEUE_SCRIPT)
QUEUE_MODULE = importlib.util.module_from_spec(QUEUE_SPEC)
assert QUEUE_SPEC and QUEUE_SPEC.loader
QUEUE_SPEC.loader.exec_module(QUEUE_MODULE)
QUEUE_CATALOG = project_root() / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
MODULE.__file__ = str(
    project_root()
    / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py"
)


def task_queue(mode: str, *, state: str = "RUNNING", current_stage: str | None = None) -> dict:
    paths = MODULE.QUEUE_TARGET_PATHS
    if current_stage is None:
        current_stage = "STATUS" if mode == "STATUS" else "AUDIT"
    target_path = paths[mode]
    history = target_path[: target_path.index(current_stage) + 1]
    counts = {task_state: 0 for task_state in MODULE.TASK_STATES}
    counts["SUCCEEDED"] = 1
    counts["READY"] = 1 if state in {"RUNNING", "WAITING_APPROVAL"} else 0
    if state == "WAITING_APPROVAL":
        counts["READY"] = 0
        counts["WAITING_APPROVAL"] = 1
    return {
        "schema_version": MODULE.QUEUE_SUMMARY_SCHEMA,
        "queue_id": "queue-20260718-001",
        "run_id": "run-20260718-001",
        "target_mode": mode,
        "stage_order": MODULE.QUEUE_STAGE_ORDER,
        "stage_history": history,
        "current_stage": current_stage,
        "state": state,
        "revision": 2,
        "catalog_path": "/portable/contracts/executable-task-catalog.json",
        "catalog_hash": HASH_A,
        "queue_state_hash": HASH_B,
        "status_counts": counts,
        "next_tasks": [] if state == "COMPLETE" else ["NEXT-TASK"],
        "audit_lineage": None,
        "finding_authorizations": [],
        "post_remediation_gates": {},
    }


def audit_lineage(*finding_ids: str, origin: str = "validated-source") -> dict:
    return {
        "audit_id": "audit-20260718-001",
        "origin": origin,
        "catalog_hash": HASH_A,
        "artifact_set_hash": HASH_B,
        "artifact_hashes": {name: HASH_C for name in MODULE.AUDIT_ARTIFACTS},
        "finding_snapshot_hash": HASH_C,
        "finding_ids": list(finding_ids),
    }


def continuation_summary() -> dict:
    return {
        "schema_version": MODULE.QUEUE_CONTINUATION_SCHEMA,
        "operation": "continue-to-remediate",
        "source_target_mode": "AUDIT",
        "target_mode": "REMEDIATE",
        "queue_id": "queue-20260718-001",
        "run_id": "run-20260718-001",
        "queue_path": "/queues/promoted.json",
        "source_revision": 2,
        "continuation_revision": 3,
        "source_task_count": 52,
        "source_event_count": 103,
        "source_stage_count": 3,
        "queue_prefix_hash": HASH_A,
        "task_prefix_hash": HASH_B,
        "event_prefix_hash": HASH_C,
        "stage_prefix_hash": HASH_A,
        "catalog_hash": HASH_A,
        "capability_registry_hash": HASH_B,
        "audit_id": "audit-20260718-001",
        "audit_artifact_set_hash": HASH_B,
        "finding_snapshot_hash": HASH_C,
        "post_audit_directory": "/audits/PAISHU-Codex-Global-Audit-20260718-230001",
        "engine_hash": HASH_A,
        "authorization_hash": HASH_B,
        "idempotency_key": HASH_C,
        "remediation_authority": False,
    }


def promoted_task_queue() -> dict:
    queue = task_queue("REMEDIATE", current_stage="REMEDIATE")
    queue["revision"] = 3
    queue["stage_history"] = ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE"]
    queue["audit_lineage"] = audit_lineage()
    queue["status_counts"] = {task_state: 0 for task_state in MODULE.TASK_STATES}
    queue["status_counts"]["SUCCEEDED"] = 52
    queue["status_counts"]["PENDING"] = 44
    queue["status_counts"]["READY"] = 1
    queue["next_tasks"] = ["REMEDIATE-INGEST-FINDINGS"]
    queue["continuation"] = continuation_summary()
    return queue


def partial_closeout_successor_task_queue() -> dict:
    queue = task_queue("REMEDIATE", current_stage="REMEDIATE")
    queue["run_id"] = "run-partial-closeout-successor"
    queue["revision"] = 0
    queue["stage_history"] = ["REMEDIATE"]
    queue["state"] = "RUNNING"
    queue["status_counts"] = {task_state: 0 for task_state in MODULE.TASK_STATES}
    queue["status_counts"].update({"PENDING": 45, "READY": 1, "SKIPPED": 61})
    queue["next_tasks"] = ["REMEDIATE-PLAN"]
    queue["audit_lineage"] = audit_lineage(
        "G08-DURABLE-MEMORY-PARITY",
        "G15-CURRENT-PACKAGE-FRESHNESS",
    )
    queue["phase_slices_digest"] = HASH_C
    queue["finding_authorizations"] = [
        finding_authorization(
            "G08-DURABLE-MEMORY-PARITY", "approval_required", "pending", "A3",
        ),
        finding_authorization(
            "G15-CURRENT-PACKAGE-FRESHNESS", "approval_required", "pending", "A3",
        ),
    ]
    queue["successor_link"] = {
        "schema_version": MODULE.PARTIAL_CLOSEOUT_SUCCESSOR_SCHEMA,
        "queue_path": "/queues/partial-closeout-successor.json",
        "predecessor_queue_path": "/queues/partial-closeout-predecessor.json",
        "predecessor_queue_sha256": HASH_A,
        "predecessor_revision": 117,
        "predecessor_queue_id": queue["queue_id"],
        "predecessor_run_id": "run-partial-closeout-predecessor",
        "predecessor_state": "PARTIAL",
        "predecessor_current_stage": "CLOSEOUT",
        "catalog_hash": queue["catalog_hash"],
        "capability_registry_hash": HASH_B,
        "engine_hash": HASH_C,
        "audit_artifact_set_hash": HASH_B,
        "finding_snapshot_hash": HASH_C,
        "plan_digest": HASH_A,
        "target_bindings_digest": HASH_B,
        "phase_slice_bindings_digest": HASH_C,
        "fixed_task_count": 104,
        "not_applicable_task_count": 59,
        "active_finding_ids": ["G15-CURRENT-PACKAGE-FRESHNESS"],
        "report_only_finding_ids": ["G08-DURABLE-MEMORY-PARITY"],
        "mutation_authority": False,
    }
    return queue


def direct_remediate_rev0_packet(root: Path) -> tuple[dict, Path]:
    output = root / "queue.json"
    audit = root / "PAISHU-Codex-Global-Audit-20260824-041500"
    post_audit = root / "PAISHU-Codex-Global-Audit-20260824-041501"
    raw = QUEUE_MODULE.init_queue(
        QUEUE_CATALOG,
        root,
        output,
        "run-direct-remediate-rev0",
        "REMEDIATE",
        audit,
        post_audit,
        queue_id="queue-direct-remediate-rev0",
    )
    raw = QUEUE_MODULE.load_queue(output)
    packet = base_packet("REMEDIATE")
    packet["run_id"] = raw["run_id"]
    packet["domain_matrix"] = domain_matrix()
    packet["findings"] = []
    packet["task_queue"] = {
        "schema_version": MODULE.QUEUE_SUMMARY_SCHEMA,
        "queue_id": raw["queue_id"],
        "run_id": raw["run_id"],
        "target_mode": raw["target_mode"],
        "stage_order": MODULE.QUEUE_STAGE_ORDER,
        "stage_history": [entry["stage"] for entry in raw["stage_history"]],
        "current_stage": raw["current_stage"],
        "state": raw["state"],
        "revision": raw["revision"],
        "catalog_path": raw["catalog_path"],
        "catalog_hash": "sha256:" + raw["catalog_sha256"],
        "queue_state_hash": "sha256:" + hashlib.sha256(output.read_bytes()).hexdigest(),
        "queue_path": str(output),
        "status_counts": raw["counts"],
        "next_tasks": [
            task_id for task_id, record in raw["tasks"].items()
            if record["status"] in {"READY", "WAITING_APPROVAL"}
        ],
        "audit_lineage": None,
        "finding_authorizations": [],
        "post_remediation_gates": {},
    }
    return packet, output


def raw_partial_closeout_successor(queue: dict) -> dict:
    marker = queue["successor_link"]
    tasks = {
        "REMEDIATE-PLAN": {"definition": {"dynamic": False}, "status": "READY"},
    }
    for index in range(103):
        record = {"definition": {"dynamic": False}, "status": "PENDING"}
        if index < 59:
            record["status"] = "SKIPPED"
            record["not_applicable_receipt"] = {"typed": True}
        tasks[f"FIXED-{index:03d}"] = record
    tasks["G08"] = {"definition": {"dynamic": True}, "status": "SKIPPED"}
    tasks["G15"] = {"definition": {"dynamic": True}, "status": "SKIPPED"}
    tasks["G15-SLICE"] = {"definition": {"dynamic": True}, "status": "PENDING"}
    for record in tasks.values():
        if record["status"] == "READY":
            record["status"] = "PENDING"
    for task_id in queue["next_tasks"]:
        if task_id not in tasks:
            tasks.pop("FIXED-102")
            tasks[task_id] = {
                "definition": {"dynamic": False},
                "status": "PENDING",
            }
        tasks[task_id]["status"] = "READY"
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "target_mode": queue["target_mode"],
        "revision": queue["revision"],
        "catalog_path": queue["catalog_path"],
        "catalog_sha256": queue["catalog_hash"].removeprefix("sha256:"),
        "current_stage": queue["current_stage"],
        "state": queue["state"],
        "counts": queue["status_counts"],
        "stage_history": [
            {"stage": stage} for stage in queue["stage_history"]
        ],
        "tasks": tasks,
        "predecessor": {
            "schema_version": marker["schema_version"],
            "predecessor_queue_path": marker["predecessor_queue_path"],
            "predecessor_queue_sha256": marker["predecessor_queue_sha256"].removeprefix("sha256:"),
            "predecessor_revision": marker["predecessor_revision"],
            "predecessor_queue_id": marker["predecessor_queue_id"],
            "predecessor_run_id": marker["predecessor_run_id"],
            "predecessor_state": marker["predecessor_state"],
            "predecessor_current_stage": marker["predecessor_current_stage"],
            "predecessor_catalog_sha256": marker["catalog_hash"].removeprefix("sha256:"),
            "predecessor_capability_registry_sha256": marker["capability_registry_hash"].removeprefix("sha256:"),
            "successor_engine_sha256": marker["engine_hash"].removeprefix("sha256:"),
            "predecessor_audit_artifact_set_sha256": marker["audit_artifact_set_hash"].removeprefix("sha256:"),
            "predecessor_finding_snapshot_sha256": marker["finding_snapshot_hash"].removeprefix("sha256:"),
            "predecessor_plan_digest": marker["plan_digest"].removeprefix("sha256:"),
            "predecessor_target_bindings_digest": marker["target_bindings_digest"].removeprefix("sha256:"),
            "predecessor_phase_slice_bindings_digest": marker["phase_slice_bindings_digest"].removeprefix("sha256:"),
            "active_finding_ids": marker["active_finding_ids"],
            "report_only_finding_ids": marker["report_only_finding_ids"],
        },
    }


def raw_promoted_queue(summary: dict) -> dict:
    marker = summary["continuation"]
    bare = lambda value: value.removeprefix("sha256:")
    raw_marker = {
        "schema_version": "paishu-ceo-agent/queue-continuation-v1",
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
        "queue_prefix_sha256": bare(marker["queue_prefix_hash"]),
        "task_prefix_sha256": bare(marker["task_prefix_hash"]),
        "event_prefix_sha256": bare(marker["event_prefix_hash"]),
        "stage_prefix_sha256": bare(marker["stage_prefix_hash"]),
        "catalog_sha256": bare(marker["catalog_hash"]),
        "capability_registry_sha256": bare(marker["capability_registry_hash"]),
        "audit_id": marker["audit_id"],
        "audit_artifact_set_sha256": bare(marker["audit_artifact_set_hash"]),
        "finding_snapshot_sha256": bare(marker["finding_snapshot_hash"]),
        "post_audit_directory": marker["post_audit_directory"],
        "engine_sha256": bare(marker["engine_hash"]),
        "authorization_sha256": bare(marker["authorization_hash"]),
        "idempotency_key": bare(marker["idempotency_key"]),
        "remediation_authority": marker["remediation_authority"],
    }
    lineage = summary["audit_lineage"]
    return {
        "queue_id": summary["queue_id"],
        "run_id": summary["run_id"],
        "target_mode": summary["target_mode"],
        "revision": summary["revision"],
        "catalog_path": summary["catalog_path"],
        "catalog_sha256": bare(summary["catalog_hash"]),
        "current_stage": summary["current_stage"],
        "state": summary["state"],
        "counts": summary["status_counts"],
        "tasks": {
            task_id: {"status": "READY"}
            for task_id in summary["next_tasks"]
        },
        "stage_history": [
            {"stage": stage} for stage in summary["stage_history"]
        ],
        "audit_lineage": {
            "audit_id": lineage["audit_id"],
            "artifact_set_sha256": bare(lineage["artifact_set_hash"]),
            "artifact_hashes": {
                name: bare(value)
                for name, value in lineage["artifact_hashes"].items()
            },
        },
        "finding_snapshot_sha256": bare(lineage["finding_snapshot_hash"]),
        "continuation": raw_marker,
    }


def finding_authorization(finding_id: str, action_class: str, decision: str, approval_class: str) -> dict:
    return {
        "finding_id": finding_id,
        "action_class": action_class,
        "decision": decision,
        "approval_action_class": approval_class,
        "plan_digest": HASH_A,
        "pre_hash": HASH_B,
        "target_realpaths": ["/approved/finding-target"],
    }


def passing_post_gates() -> dict:
    return {
        name: {"status": "pass", "evidence": f"current {name} evidence"}
        for name in MODULE.POST_REMEDIATION_GATES
    }


def authorization(action_class: str = "A1", approved: bool = True) -> dict:
    bound = action_class in {"A3", "A4"} and approved
    return {
        "action_class": action_class,
        "approved": approved,
        "plan_digest": HASH_A if bound else "",
        "pre_hash": HASH_B if bound else "",
        "target_realpaths": ["/approved/target"] if bound else [],
        "external_side_effect": False,
        "data_leaves_device": False,
    }


def base_packet(mode: str = "STATUS", phase: str = "PLAN") -> dict:
    histories = {
        "EVIDENCE_ONLY": ["EVIDENCE_ONLY"],
        "PLAN": ["EVIDENCE_ONLY", "PLAN"],
        "AUTHORIZED_APPLY": ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY"],
        "VERIFY": ["EVIDENCE_ONLY", "PLAN", "VERIFY"],
        "CLOSEOUT": ["EVIDENCE_ONLY", "PLAN", "VERIFY", "CLOSEOUT"],
    }
    packet = {
        "schema_version": MODULE.SCHEMA_VERSION,
        "agent_name": MODULE.AGENT_NAME,
        "run_id": "run-20260718-001",
        "mode": mode,
        "phase": phase,
        "phase_history": histories[phase],
        "status": "partial",
        "active_route": "PAISHU Source Route",
        "read_only_default": True,
        "background_execution": False,
        "runtime_mutation_performed": False,
        "authority_map": {},
        "trigger": {
            "route_contract": "CEO_SCOPE_V1",
            "source": "host-semantic-gate",
            "match_reason": "structured CEO scope matched",
            "scope": "bounded-test-scope",
            "auto_triggered": True,
        },
        "authorization": authorization(),
        "domain_matrix": {},
        "findings": [],
        "capsule": {},
        "skill_candidates": [],
        "validation_results": [],
        "outputs": [],
        "residual_risks": [],
    }
    if mode in MODULE.CONTROL_MODES:
        packet["task_queue"] = task_queue(mode)
        if mode == "REMEDIATE":
            packet["task_queue"]["audit_lineage"] = audit_lineage()
    return packet


def governance_master_plan() -> dict:
    return {
        "schema_version": MODULE.GOVERNANCE_MASTER_SCHEMA,
        "operation": "PLAN",
        "domains": ["memory_governance", "prompts_rules"],
        "owner_boundaries": ["project-assistant", "rule-governor"],
        "primary_owner": "rule-governor",
        "handoff_owners": ["project-assistant", "rule-governor"],
        "next_task": "host presents the bounded route plan",
        "upstream_decisions": {
            "ceo": {
                "scope": "NARROW_OWNER",
                "delegate": False,
                "safety_disposition": "continue",
            },
            "cleaner": {
                "scope": "NARROW_OWNER",
                "delegate": False,
                "safety_disposition": "continue",
            },
        },
        "blocked_actions": [
            "delete",
            "move",
            "live_sync",
            "current_rebuild",
            "skill_install",
            "permission_change",
            "provider_action",
        ],
        "mutation_authority": False,
        "direct_dispatch": False,
    }


def domain_matrix() -> dict:
    return {
        f"G{number:02d}": {"status": "pass", "reason": "", "evidence": "current check"}
        for number in range(1, 16)
    }


def finding() -> dict:
    return {
        "id": "G13-SECRET-BOUNDARY",
        "domain": "G13",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "evidence": "redacted secret scan summary",
        "root_cause": "capsule boundary omitted a protected source",
        "risk": "sensitive values could leave the device",
        "recommended_fix": "exclude secret values",
        "action_class": "approval_required",
        "owner": "ceo-runtime-asset-governance",
        "verification": "rerun redacted scan",
    }


def capsule(archive: bool = False) -> dict:
    inventory = {
        category: {
            "status": "present",
            "item_count": 1,
            "evidence_hash": HASH_A,
            "reason": "",
        }
        for category in MODULE.CAPSULE_CATEGORIES
    }
    result = {
        "profile": "personal",
        "runtime_payload_contains_sessions": False,
        "secret_values_included": False,
        "hidden_prompt_included": False,
        "login_state_included": False,
        "raw_session_access": False,
        "inventory": inventory,
        "manifest_hash": HASH_A,
        "hashes_verified": True,
        "freshness_verified": True,
        "restore_dry_run": "not_run",
        "conversation_archive_mode": "none",
    }
    if archive:
        result.update(
            {
                "conversation_archive_mode": "redacted-export",
                "supported_export_source": True,
                "archive_only": True,
                "visible_roles": ["user", "agent"],
                "conversation_source": "app-server-thread-api",
                "source_methods": ["thread/list", "thread/read"],
                "thread_ids": ["019f747f-64eb-7631-bc75-760f24c17a09"],
            }
        )
    return result


def safe_candidate(installed: bool = True) -> dict:
    return {
        "occurrences": 3,
        "independent_runs": 2,
        "sensitive_data_included": False,
        "asset_decision": "new-skill",
        "installed": installed,
        "auto_promoted": False,
        "invocation_policy": "explicit-only",
        "portable_first": True,
        "validation": {gate: True for gate in MODULE.PROMOTION_GATES},
        "external_dependency": False,
        "contains_executable_code": False,
        "network_access": False,
        "route_changed": False,
        "owner_changed": False,
        "approval_policy_changed": False,
        "ceo_self_modified": False,
        "validator_modified": False,
        "threshold_modified": False,
        "paishu_owned": True,
        "local_only": True,
        "candidate_hash": HASH_A,
        "baseline_hash": HASH_B,
        "evaluation_manifest_hash": HASH_C,
        "evaluation": {
            "baseline_score": 80,
            "candidate_score": 82,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        },
    }


def skill_apply_packet() -> dict:
    packet = base_packet("SKILL_FACTORY", "VERIFY")
    packet["phase_history"] = ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY"]
    packet["authorization"] = authorization("A3")
    packet["runtime_mutation_performed"] = True
    return packet


def evolution(state: str = "WAITING_APPROVAL") -> dict:
    return {
        "candidate_id": "candidate-20260718-001",
        "state": state,
        "candidate_hash": HASH_A,
        "manifest_hash": HASH_B,
        "baseline_hash": HASH_C,
        "evaluator_owner": "rule-governor",
        "self_promotion": False,
        "background_execution": False,
        "shadow_status": "pass",
        "manifest_unchanged": True,
        "protected_metric_regressed": False,
        "critical_failure_added": False,
        "promotion_actor": "rule-governor",
        "portable_live_parity": False,
        "fresh_session_verified": False,
        "current_only_cleanup": False,
    }


class ValidateCeoRunTests(unittest.TestCase):
    def test_accepts_partial_status(self) -> None:
        self.assertEqual(MODULE.validate_packet(base_packet()), [])

    def test_control_mode_requires_task_queue(self) -> None:
        packet = base_packet()
        packet.pop("task_queue")
        self.assertTrue(any("requires task_queue" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_queue_target_mode_mismatch(self) -> None:
        packet = base_packet()
        packet["task_queue"]["target_mode"] = "AUDIT"
        self.assertTrue(any("target_mode mismatch" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_queue_stage_history_skip(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["task_queue"]["stage_history"] = ["STATUS", "REMEDIATE"]
        packet["task_queue"]["current_stage"] = "REMEDIATE"
        self.assertTrue(any("target-path prefix" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_marked_audit_to_remediate_stage_history(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = promoted_task_queue()
        raw = raw_promoted_queue(packet["task_queue"])
        with mock.patch.object(
            MODULE,
            "load_strict_promoted_queue",
            return_value=(raw, packet["task_queue"]["queue_state_hash"]),
        ):
            self.assertEqual(MODULE.validate_packet(packet), [])

    def test_accepts_partial_closeout_successor_with_strict_raw_binding(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["run_id"] = "run-partial-closeout-successor"
        packet["domain_matrix"] = domain_matrix()
        g08 = finding()
        g08.update({
            "id": "G08-DURABLE-MEMORY-PARITY",
            "domain": "G08",
            "status": "open",
        })
        g15 = finding()
        g15.update({
            "id": "G15-CURRENT-PACKAGE-FRESHNESS",
            "domain": "G15",
            "status": "open",
        })
        packet["findings"] = [g08, g15]
        packet["task_queue"] = partial_closeout_successor_task_queue()
        raw = raw_partial_closeout_successor(packet["task_queue"])
        with mock.patch.object(
            MODULE,
            "load_strict_promoted_queue",
            return_value=(raw, packet["task_queue"]["queue_state_hash"]),
        ):
            self.assertEqual(MODULE.validate_packet(packet), [])

    def test_accepts_partial_closeout_successor_verify_and_closeout_history(self) -> None:
        for stage, state, next_tasks in (
            ("VERIFY", "RUNNING", ["VERIFY-FINDINGS"]),
            ("CLOSEOUT", "PARTIAL", []),
        ):
            with self.subTest(stage=stage):
                packet = base_packet("REMEDIATE")
                packet["run_id"] = "run-partial-closeout-successor"
                packet["domain_matrix"] = domain_matrix()
                g08 = finding()
                g08.update({
                    "id": "G08-DURABLE-MEMORY-PARITY",
                    "domain": "G08",
                    "status": "open",
                })
                g15 = finding()
                g15.update({
                    "id": "G15-CURRENT-PACKAGE-FRESHNESS",
                    "domain": "G15",
                    "status": "open",
                })
                packet["findings"] = [g08, g15]
                queue = partial_closeout_successor_task_queue()
                queue["revision"] = 21 if stage == "VERIFY" else 22
                queue["current_stage"] = stage
                queue["stage_history"] = (
                    ["REMEDIATE", "VERIFY"]
                    if stage == "VERIFY"
                    else ["REMEDIATE", "VERIFY", "CLOSEOUT"]
                )
                queue["state"] = state
                queue["next_tasks"] = next_tasks
                queue["status_counts"] = {
                    task_state: 0 for task_state in MODULE.TASK_STATES
                }
                queue["status_counts"].update({
                    "PENDING": 34 if stage == "VERIFY" else 0,
                    "READY": len(next_tasks),
                    "SKIPPED": 63,
                    "SUCCEEDED": 9 if stage == "VERIFY" else 44,
                })
                packet["task_queue"] = queue
                raw = raw_partial_closeout_successor(queue)
                with mock.patch.object(
                    MODULE,
                    "load_strict_promoted_queue",
                    return_value=(raw, queue["queue_state_hash"]),
                ):
                    self.assertEqual(MODULE.validate_packet(packet), [])

    def test_accepts_strict_direct_remediate_rev0_status_without_lineage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            packet, output = direct_remediate_rev0_packet(Path(directory).resolve())
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_direct_remediate_rev0_summary_forgery_matrix(self) -> None:
        mutations = {
            "revision": lambda queue: queue.__setitem__("revision", 1),
            "stage": lambda queue: queue.update({"current_stage": "VERIFY", "stage_history": ["STATUS", "AUDIT", "REMEDIATE", "VERIFY"]}),
            "state": lambda queue: queue.__setitem__("state", "WAITING_APPROVAL"),
            "identity": lambda queue: queue.__setitem__("queue_id", "queue-forged"),
            "lineage": lambda queue: queue.__setitem__("audit_lineage", audit_lineage()),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                packet, _ = direct_remediate_rev0_packet(Path(directory).resolve())
                mutate(packet["task_queue"])
                self.assertTrue(MODULE.validate_packet(packet))

    def test_rejects_direct_remediate_rev0_inherited_raw_task_state(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            packet, output = direct_remediate_rev0_packet(Path(directory).resolve())
            raw = json.loads(output.read_text(encoding="utf-8"))
            raw["tasks"]["QUEUE-INIT"]["attempts"] = 1
            output.write_text(json.dumps(raw, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
            packet["task_queue"]["queue_state_hash"] = "sha256:" + hashlib.sha256(output.read_bytes()).hexdigest()
            errors = MODULE.validate_packet(packet)
            self.assertTrue(any("raw Queue validation failed" in error or "inherited state" in error for error in errors))

    def test_rejects_partial_closeout_successor_forgery_matrix(self) -> None:
        base = partial_closeout_successor_task_queue()
        mutations = {
            "authority": lambda value: value["successor_link"].__setitem__(
                "mutation_authority", True,
            ),
            "queue-id": lambda value: value["successor_link"].__setitem__(
                "predecessor_queue_id", "queue-drifted",
            ),
            "finding-expansion": lambda value: value["successor_link"][
                "active_finding_ids"
            ].append("G14-EXTRA"),
            "fixed-count": lambda value: value["successor_link"].__setitem__(
                "fixed_task_count", 103,
            ),
            "stage": lambda value: value.__setitem__(
                "stage_history", ["STATUS", "REMEDIATE"],
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                queue = json.loads(json.dumps(base))
                mutate(queue)
                packet = base_packet("REMEDIATE")
                packet["run_id"] = queue["run_id"]
                packet["domain_matrix"] = domain_matrix()
                g08 = finding(); g08.update({"id": "G08-DURABLE-MEMORY-PARITY", "domain": "G08"})
                g15 = finding(); g15.update({"id": "G15-CURRENT-PACKAGE-FRESHNESS", "domain": "G15"})
                packet["findings"] = [g08, g15]
                packet["task_queue"] = queue
                raw = raw_partial_closeout_successor(base)
                with mock.patch.object(
                    MODULE,
                    "load_strict_promoted_queue",
                    return_value=(raw, base["queue_state_hash"]),
                ):
                    self.assertTrue(MODULE.validate_packet(packet))

    def test_rejects_unmarked_audit_closeout_to_remediate_history(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = promoted_task_queue()
        packet["task_queue"].pop("continuation")
        self.assertTrue(
            any("target-path prefix" in error for error in MODULE.validate_packet(packet))
        )

    def test_rejects_marker_without_entering_remediate(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = promoted_task_queue()
        packet["task_queue"]["stage_history"] = ["STATUS", "AUDIT", "CLOSEOUT"]
        packet["task_queue"]["current_stage"] = "CLOSEOUT"
        self.assertTrue(
            any("must enter REMEDIATE" in error for error in MODULE.validate_packet(packet))
        )

    def test_rejects_repeated_or_tampered_continuation_summary(self) -> None:
        cases = []
        repeated = promoted_task_queue()
        repeated["stage_history"].append("REMEDIATE")
        cases.append(("repeated", repeated))
        authority = promoted_task_queue()
        authority["continuation"]["remediation_authority"] = True
        cases.append(("authority", authority))
        revision = promoted_task_queue()
        revision["continuation"]["continuation_revision"] = 5
        cases.append(("revision", revision))
        catalog = promoted_task_queue()
        catalog["continuation"]["catalog_hash"] = HASH_C
        cases.append(("catalog", catalog))
        lineage = promoted_task_queue()
        lineage["continuation"]["audit_artifact_set_hash"] = HASH_C
        cases.append(("lineage", lineage))
        missing = promoted_task_queue()
        missing["continuation"].pop("idempotency_key")
        cases.append(("missing-field", missing))
        malformed_revision = promoted_task_queue()
        malformed_revision["revision"] = "3"
        cases.append(("malformed-revision", malformed_revision))
        for name, queue in cases:
            with self.subTest(name=name):
                packet = base_packet("REMEDIATE")
                packet["domain_matrix"] = domain_matrix()
                packet["task_queue"] = queue
                self.assertTrue(MODULE.validate_packet(packet))

    def test_rejects_forged_summary_against_strict_raw_queue(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = promoted_task_queue()
        raw = raw_promoted_queue(packet["task_queue"])
        packet["task_queue"]["continuation"]["queue_prefix_hash"] = HASH_C
        with mock.patch.object(
            MODULE,
            "load_strict_promoted_queue",
            return_value=(raw, packet["task_queue"]["queue_state_hash"]),
        ):
            errors = MODULE.validate_packet(packet)
        self.assertTrue(any("summary/raw marker mismatch" in error for error in errors))

    def test_non_control_mode_remains_queue_optional(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        self.assertNotIn("task_queue", packet)
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_governance_master_packet_is_read_only_and_post_gate_bound(self) -> None:
        packet = base_packet("GOVERNANCE_MASTER")
        packet["trigger"] = {
            "route_contract": "GOVERNANCE_MASTER_SCOPE_V1",
            "source": "host-governance-master-gate",
            "match_reason": "bounded multi-owner coordination after two misses",
            "scope": "prompt and memory governance",
            "auto_triggered": True,
        }
        packet["governance_master"] = governance_master_plan()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_governance_master_rejects_mutation_authority(self) -> None:
        packet = base_packet("GOVERNANCE_MASTER")
        packet["trigger"] = {
            "route_contract": "GOVERNANCE_MASTER_SCOPE_V1",
            "source": "host-governance-master-gate",
            "match_reason": "bounded multi-owner coordination after two misses",
            "scope": "prompt and memory governance",
            "auto_triggered": True,
        }
        packet["governance_master"] = governance_master_plan()
        packet["governance_master"]["mutation_authority"] = True
        self.assertTrue(
            any(
                "mutation_authority" in error
                for error in MODULE.validate_packet(packet)
            )
        )

    def test_rejects_old_skill_schema(self) -> None:
        packet = base_packet()
        packet["schema_version"] = "paishu-ceo/v1"
        self.assertIn("schema_version mismatch", MODULE.validate_packet(packet))

    def test_rejects_agent_name_mismatch(self) -> None:
        packet = base_packet()
        packet["agent_name"] = "other"
        self.assertIn("agent_name mismatch", MODULE.validate_packet(packet))

    def test_requires_read_only_default(self) -> None:
        packet = base_packet()
        packet["read_only_default"] = False
        self.assertTrue(any("read_only_default" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_background_execution(self) -> None:
        packet = base_packet()
        packet["background_execution"] = True
        self.assertTrue(any("background" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_trigger_contract_mismatch(self) -> None:
        packet = base_packet()
        packet["trigger"]["route_contract"] = "OTHER"
        self.assertTrue(any("route_contract" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_explicit_trigger_claiming_auto(self) -> None:
        packet = base_packet()
        packet["trigger"]["source"] = "explicit-invocation"
        self.assertTrue(any("cannot claim auto" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_illegal_phase_history(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["phase_history"] = ["EVIDENCE_ONLY", "VERIFY"]
        self.assertTrue(any("illegal phase transition" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_mutation_history_without_apply(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["authorization"] = authorization("A3")
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("must include AUTHORIZED_APPLY" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_evidence_phase_mutation(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("EVIDENCE_ONLY" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_unapproved_apply(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3", approved=False)
        self.assertTrue(any("explicit approval" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_mutation_without_binding(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("plan_digest" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_data_export_below_a4(self) -> None:
        packet = base_packet()
        packet["authorization"]["data_leaves_device"] = True
        self.assertTrue(any("requires A4" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_relative_authorized_target(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3")
        packet["authorization"]["target_realpaths"] = ["relative/path"]
        self.assertTrue(any("invalid authorized target" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_duplicate_targets(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3")
        packet["authorization"]["target_realpaths"] = ["/same", "/same"]
        self.assertTrue(any("must be unique" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_complete_read_only_audit(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_complete_audit_requires_current_lineage(self) -> None:
        packet = base_packet("AUDIT", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("AUDIT", state="COMPLETE", current_stage="CLOSEOUT")
        packet["validation_results"] = [{"status": "pass", "evidence": "audit validation"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertTrue(any("audit_lineage" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_complete_audit_with_current_lineage(self) -> None:
        packet = base_packet("AUDIT", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("AUDIT", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage(origin="current")
        packet["validation_results"] = [{"status": "pass", "evidence": "strict seven-artifact validation"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_incomplete_audit_artifact_hash_set(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"]["audit_lineage"]["artifact_hashes"].pop("FINDINGS.jsonl")
        self.assertTrue(any("exactly seven canonical artifacts" in error for error in MODULE.validate_packet(packet)))

    def test_remediate_source_lineage_must_match_findings(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["findings"] = [finding()]
        self.assertTrue(any("must match source audit snapshot" in error for error in MODULE.validate_packet(packet)))

    def test_fixed_approval_finding_requires_per_finding_a3(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        fixed = finding()
        fixed["status"] = "fixed"
        packet["findings"] = [fixed]
        packet["task_queue"]["audit_lineage"] = audit_lineage(fixed["id"])
        packet["task_queue"]["finding_authorizations"] = [
            finding_authorization(fixed["id"], "approval_required", "pending", "A3")
        ]
        self.assertTrue(any("approved A3" in error for error in MODULE.validate_packet(packet)))

    def test_complete_remediate_requires_all_post_gates(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage()
        packet["validation_results"] = [{"status": "pass", "evidence": "queue verification"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        errors = MODULE.validate_packet(packet)
        self.assertTrue(any("every post-remediation gate" in error for error in errors))

    def test_accepts_complete_remediate_with_lineage_authorization_and_gates(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["phase_history"] = ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"]
        packet["authorization"] = authorization("A3")
        packet["runtime_mutation_performed"] = True
        packet["domain_matrix"] = domain_matrix()
        fixed = finding()
        fixed["status"] = "fixed"
        packet["findings"] = [fixed]
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage(fixed["id"])
        packet["task_queue"]["finding_authorizations"] = [
            finding_authorization(fixed["id"], "approval_required", "approved", "A3")
        ]
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["validation_results"] = [{"status": "pass", "evidence": "queue verification"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_phase_sliced_remediation_requires_child_a3_a4_evidence(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["phase_history"] = ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"]
        packet["authorization"] = authorization("A4")
        packet["runtime_mutation_performed"] = True
        packet["domain_matrix"] = domain_matrix()
        fixed = finding()
        fixed["status"] = "fixed"
        packet["findings"] = [fixed]
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage(fixed["id"])
        packet["task_queue"]["phase_slices_digest"] = HASH_C
        authorization_row = finding_authorization(
            fixed["id"], "approval_required", "approved", "A3",
        )
        authorization_row["phase_slices_digest"] = HASH_C
        authorization_row["phase_slices"] = [
            {
                "slice_id": "portable", "phase": "A3", "plan_digest": HASH_A,
                "pre_hash": HASH_B, "target_realpaths": ["/project/portable-target"],
                "approval_action_class": "A3", "decision": "approved",
            },
            {
                "slice_id": "live", "phase": "A4", "plan_digest": HASH_A,
                "pre_hash": HASH_B, "target_realpaths": ["/live/target"],
                "approval_action_class": "A4", "decision": "approved",
            },
        ]
        packet["task_queue"]["finding_authorizations"] = [authorization_row]
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["validation_results"] = [{"status": "pass", "evidence": "queue verification"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])
        packet["task_queue"]["finding_authorizations"][0].pop("phase_slices")
        self.assertTrue(any("requires phase_slices" in error for error in MODULE.validate_packet(packet)))

    def test_complete_remediate_rejects_registry_manual_check(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage()
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["task_queue"]["post_remediation_gates"]["registry_discovery"] = {
            "status": "manual_check",
            "evidence": "fresh-session check requires owner interaction",
        }
        packet["validation_results"] = [{"status": "pass", "evidence": "all executable gates passed"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertTrue(
            any(
                "post-remediation gate registry_discovery did not pass" in error
                for error in MODULE.validate_packet(packet)
            )
        )

    def test_complete_remediate_rejects_memory_settlement_manual_check(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage()
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["task_queue"]["post_remediation_gates"]["fresh_memory_settlement"] = {
            "status": "manual_check",
            "evidence": "post-fresh memory evidence is incomplete",
        }
        packet["validation_results"] = [{"status": "pass", "evidence": "executable gates reviewed"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertTrue(
            any(
                "post-remediation gate fresh_memory_settlement did not pass" in error
                for error in MODULE.validate_packet(packet)
            )
        )

    def test_rejects_missing_audit_domain(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"].pop("G15")
        self.assertTrue(any("exactly G01-G15" in error for error in MODULE.validate_packet(packet)))

    def test_requires_reason_for_manual_domain(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"]["G11"] = {"status": "manual_check", "reason": "", "evidence": "blocked"}
        self.assertTrue(any("requires a reason" in error for error in MODULE.validate_packet(packet)))

    def test_requires_current_domain_evidence(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"]["G04"]["evidence"] = ""
        self.assertTrue(any("current evidence" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_stable_finding(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["findings"] = [finding()]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_finding_domain_mismatch(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        bad = finding()
        bad["domain"] = "G12"
        packet["findings"] = [bad]
        self.assertTrue(any("must match domain" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_capsule_without_archive(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_capsule_raw_session_access(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        packet["capsule"]["raw_session_access"] = True
        self.assertTrue(any("raw_session_access" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_incomplete_capsule_inventory(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        packet["capsule"]["inventory"].pop("custom_agents")
        self.assertTrue(any("every required category" in error for error in MODULE.validate_packet(packet)))

    def test_complete_capsule_requires_restore_dry_run(self) -> None:
        packet = base_packet("CAPSULE")
        packet["status"] = "complete"
        packet["capsule"] = capsule()
        packet["validation_results"] = [{"status": "pass", "evidence": "hash gate"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertTrue(any("restore dry-run" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_a4_archive_plan(self) -> None:
        packet = base_packet("CAPSULE")
        packet["status"] = "waiting_approval"
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_archive_source_method_mismatch(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        packet["capsule"]["source_methods"] = ["raw-copy"]
        self.assertTrue(any("source methods mismatch" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_archive_roles_beyond_visible(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        packet["capsule"]["visible_roles"].append("tool")
        self.assertTrue(any("visible agent only" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_archive_thread_approval_mismatch(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["different-thread-id"]
        packet["capsule"] = capsule(archive=True)
        self.assertTrue(any("exact private thread_ids" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_under_supported_candidate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["occurrences"] = 2
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("three occurrences" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_safe_candidate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        packet["skill_candidates"] = [safe_candidate(installed=False)]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_failed_candidate_gate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["validation"]["forward_eval"] = False
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("forward_eval" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_executable_auto_promotion(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        candidate["contains_executable_code"] = True
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("contains_executable_code=false" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_approved_safe_auto_promotion(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        packet["skill_candidates"] = [candidate]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_auto_promotion_without_bound_a3(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("approved A3 plan" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_non_skill_install_decision(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["asset_decision"] = "knowledge-only"
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("cannot be installed" in error for error in MODULE.validate_packet(packet)))

    def test_requires_strict_held_out_gain(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": 81,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("strict minimum_effect" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_strict_held_out_gain(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": 82,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_non_finite_evaluation(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": math.nan,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("finite numbers" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_evolution_waiting_for_external_approval(self) -> None:
        packet = base_packet("EVOLVE_AGENT")
        packet["status"] = "waiting_approval"
        packet["evolution"] = evolution()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_evolution_self_promotion(self) -> None:
        packet = base_packet("EVOLVE_AGENT")
        packet["status"] = "waiting_approval"
        packet["evolution"] = evolution()
        packet["evolution"]["self_promotion"] = True
        self.assertTrue(any("cannot self-promote" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_current_evolution_without_release_proof(self) -> None:
        packet = skill_apply_packet()
        packet["mode"] = "EVOLVE_AGENT"
        packet["status"] = "complete"
        packet["evolution"] = evolution("CURRENT")
        packet["validation_results"] = [{"status": "pass", "evidence": "focused tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        errors = MODULE.validate_packet(packet)
        self.assertTrue(any("Portable/Live parity" in error for error in errors))
        self.assertTrue(any("fresh-session" in error for error in errors))
        self.assertTrue(any("current-only cleanup" in error for error in errors))

    def test_complete_requires_validation(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        self.assertTrue(any("requires validation" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_evidence_backed_complete(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        packet["task_queue"] = task_queue("STATUS", state="COMPLETE", current_stage="CLOSEOUT")
        packet["validation_results"] = [{"status": "pass", "evidence": "unit tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_complete_rejects_open_blocker(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        packet["validation_results"] = [{"status": "pass", "evidence": "unit tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["residual_risks"] = [{"severity": "blocker", "status": "open"}]
        self.assertTrue(any("open blocker" in error for error in MODULE.validate_packet(packet)))

    def test_closeout_requires_repetition_status(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        self.assertTrue(any("repetition record status" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_recorded_repetition_closeout(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_unavailable_repetition_requires_reason(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "unavailable",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": False,
        }
        self.assertTrue(any("requires a reason" in error for error in MODULE.validate_packet(packet)))


if __name__ == "__main__":
    unittest.main()
