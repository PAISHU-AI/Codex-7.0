#!/usr/bin/env python3
"""Fail-closed validator for PAISHU CEO custom Agent run packets."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import types
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "paishu-ceo-agent/run-v2"
AGENT_NAME = "paishu-ceo-agent"
DOMAINS = [f"G{number:02d}" for number in range(1, 16)]
MODES = {
    "STATUS",
    "CAPSULE",
    "AUDIT",
    "REMEDIATE",
    "SKILL_FACTORY",
    "EVOLVE_AGENT",
    "GOVERNANCE_MASTER",
}
PHASES = {"EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"}
PHASE_TRANSITIONS = {
    "EVIDENCE_ONLY": {"PLAN", "CLOSEOUT"},
    "PLAN": {"AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"},
    "AUTHORIZED_APPLY": {"VERIFY"},
    "VERIFY": {"CLOSEOUT"},
}
RUN_STATUSES = {"complete", "partial", "waiting_approval", "manual_check", "blocked"}
DOMAIN_STATUSES = {
    "pass",
    "fail",
    "not_applicable",
    "manual_check",
    "unavailable",
    "out_of_scope",
}
ACTION_CLASSES = {"A0", "A1", "A2", "A3", "A4"}
FINDING_SEVERITIES = {"blocker", "high", "medium", "low"}
FINDING_STATUSES = {"open", "fixed", "manual_check", "accepted_risk"}
FINDING_SCOPES = {
    "project",
    "canonical-portable",
    "live-runtime",
    "global-runtime",
    "system",
    "plugin",
    "mcp",
    "app",
    "tool",
    "overlay",
    "package",
    "registry",
}
FINDING_ACTIONS = {"auto_fix_safe", "approval_required", "manual_only", "accepted_risk"}
FINDING_OWNERS = {
    "ceo-runtime-asset-governance",
    "ceo-evidence-readiness-audit",
    "ceo-skill-factory",
    "ceo-agent-evolution",
    "ceo-governance-master",
    "paishu-ceo-agent",
    "rule-governor",
    "security-owner",
    "runtime-owner",
    "project-owner",
    "manual-user-action",
}
ASSET_DECISIONS = {
    "extend-existing",
    "new-skill",
    "knowledge-only",
    "automation-only",
    "reject",
}
PROMOTION_GATES = {
    "quick_validate",
    "focused_tests",
    "forward_eval",
    "lifecycle_audit",
    "security_scan",
    "source_review",
    "execution_tier",
    "route_verification",
    "portable_audit",
    "portable_live_parity",
    "fresh_session_discovery",
}
VISIBLE_SOURCE_METHODS = {
    "app-server-thread-api": ["thread/list", "thread/read"],
    "codex-host-thread-api": ["list_threads", "read_thread"],
}
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
CAPSULE_CATEGORIES = {
    "runtime_paths",
    "prompts_rules",
    "roles_routing",
    "custom_agents",
    "codex_skills",
    "agent_skills",
    "preferences",
    "memories",
    "project_memory",
    "knowledge_evidence",
    "tools_reprovision",
    "automation",
    "dependencies",
    "evolution_state",
    "conversation_archive",
}
CAPSULE_CATEGORY_STATUSES = {"present", "absent", "not_applicable", "unavailable"}
EVOLUTION_STATES = {
    "OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
    "SHADOW_RUNNING", "SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING",
    "VERIFYING", "CURRENT", "REJECTED", "COMPENSATED", "BLOCKED",
}
CONTROL_MODES = {"STATUS", "AUDIT", "REMEDIATE"}
GOVERNANCE_MASTER_SCHEMA = "governance-master/route-plan-v1"
GOVERNANCE_MASTER_OPERATIONS = {
    "CLASSIFY",
    "ROUTE",
    "PLAN",
    "DASHBOARD",
    "HANDOFF_PACKET",
    "READINESS_CHECK",
}
GOVERNANCE_MASTER_DOMAINS = {
    "runtime_state",
    "skill_lifecycle",
    "custom_agents",
    "cleanup_governance",
    "memory_governance",
    "knowledge_governance",
    "package_migration",
    "prompts_rules",
    "provider_adapters",
    "security_permissions",
}
GOVERNANCE_MASTER_OWNERS = {
    "rule-governor",
    "runtime-agent-expert",
    "project-assistant",
    "security-expert",
    "automation-expert",
    "narrow-owner",
}
GOVERNANCE_MASTER_BLOCKED_ACTIONS = {
    "delete",
    "move",
    "live_sync",
    "current_rebuild",
    "skill_install",
    "permission_change",
    "provider_action",
}
QUEUE_SUMMARY_SCHEMA = "paishu-ceo-agent/control-plane-queue-summary-v1"
QUEUE_STAGE_ORDER = ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"]
QUEUE_TARGET_PATHS = {
    "STATUS": ["STATUS", "CLOSEOUT"],
    "AUDIT": ["STATUS", "AUDIT", "CLOSEOUT"],
    "REMEDIATE": QUEUE_STAGE_ORDER,
}
QUEUE_PROMOTED_PATH = ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT"]
QUEUE_CONTINUATION_SCHEMA = "paishu-ceo-agent/queue-continuation-summary-v1"
QUEUE_CONTINUATION_FIELDS = {
    "schema_version", "operation", "source_target_mode", "target_mode",
    "queue_id", "run_id", "queue_path",
    "source_revision", "continuation_revision", "source_task_count",
    "source_event_count", "source_stage_count", "queue_prefix_hash",
    "task_prefix_hash", "event_prefix_hash", "stage_prefix_hash",
    "catalog_hash", "capability_registry_hash", "audit_id",
    "audit_artifact_set_hash", "finding_snapshot_hash",
    "post_audit_directory", "engine_hash", "authorization_hash",
    "idempotency_key", "remediation_authority",
}
PARTIAL_CLOSEOUT_SUCCESSOR_SCHEMA = (
    "paishu-ceo-agent/partial-closeout-remediation-successor-link-v1"
)
PARTIAL_CLOSEOUT_SUCCESSOR_SUMMARY_FIELDS = {
    "schema_version", "queue_path", "predecessor_queue_path",
    "predecessor_queue_sha256", "predecessor_revision",
    "predecessor_queue_id", "predecessor_run_id", "predecessor_state",
    "predecessor_current_stage", "catalog_hash", "capability_registry_hash",
    "engine_hash", "audit_artifact_set_hash", "finding_snapshot_hash",
    "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
    "fixed_task_count", "not_applicable_task_count", "active_finding_ids",
    "report_only_finding_ids", "mutation_authority",
}
AUDIT_DIR_NAME = re.compile(r"PAISHU-Codex-Global-Audit-\d{8}-\d{6}")
QUEUE_STATES = {"RUNNING", "WAITING_APPROVAL", "PARTIAL", "BLOCKED", "COMPLETE", "CANCELLED"}
TASK_STATES = {
    "PENDING", "READY", "RUNNING", "WAITING_APPROVAL", "SUCCEEDED",
    "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED",
}
AUDIT_ARTIFACTS = {
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
}
FINDING_AUTH_DECISIONS = {"pending", "approved", "not_required", "manual_check", "accepted_risk"}
POST_REMEDIATION_GATES = {
    "focused_verification",
    "post_audit_g01_g15",
    "portable_live_parity",
    "registry_discovery",
    "fresh_memory_settlement",
    "restore_dry_run",
    "package_freshness",
    "checksum",
    "release",
}


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def integer_at_least(value: Any, minimum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def finite_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value == value
        and value not in {float("inf"), float("-inf")}
    )


def sha256_reference(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def absolute_clean_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\x00" in value:
        return False
    path = Path(value)
    return path.is_absolute() and ".." not in path.parts


def validate_audit_lineage(
    lineage: Any,
    catalog_hash: Any,
    *,
    expected_origin: str,
    errors: list[str],
) -> set[str]:
    require(isinstance(lineage, dict), "task_queue.audit_lineage must be an object", errors)
    if not isinstance(lineage, dict):
        return set()
    require(isinstance(lineage.get("audit_id"), str) and bool(lineage.get("audit_id")), "audit lineage requires audit_id", errors)
    require(lineage.get("origin") == expected_origin, f"audit lineage origin must be {expected_origin}", errors)
    require(lineage.get("catalog_hash") == catalog_hash, "audit lineage catalog hash mismatch", errors)
    require(sha256_reference(lineage.get("artifact_set_hash")), "audit lineage requires artifact_set_hash", errors)
    artifact_hashes = lineage.get("artifact_hashes")
    require(isinstance(artifact_hashes, dict), "audit lineage artifact_hashes must be an object", errors)
    if isinstance(artifact_hashes, dict):
        require(set(artifact_hashes) == AUDIT_ARTIFACTS, "audit lineage must bind exactly seven canonical artifacts", errors)
        for name, digest in artifact_hashes.items():
            require(sha256_reference(digest), f"audit lineage artifact hash is invalid: {name}", errors)
    require(sha256_reference(lineage.get("finding_snapshot_hash")), "audit lineage requires finding_snapshot_hash", errors)
    finding_ids = lineage.get("finding_ids")
    require(isinstance(finding_ids, list), "audit lineage finding_ids must be a list", errors)
    if not isinstance(finding_ids, list):
        return set()
    require(all(isinstance(value, str) and bool(value) for value in finding_ids), "audit lineage finding_ids must be non-empty strings", errors)
    require(len(finding_ids) == len(set(finding_ids)), "audit lineage finding_ids must be unique", errors)
    return {value for value in finding_ids if isinstance(value, str)}


def validate_finding_authorizations(packet: dict[str, Any], queue: dict[str, Any], errors: list[str]) -> None:
    rows = queue.get("finding_authorizations")
    require(isinstance(rows, list), "task_queue.finding_authorizations must be a list", errors)
    if not isinstance(rows, list):
        return
    phase_slices_digest = queue.get("phase_slices_digest")
    if phase_slices_digest is not None:
        require(
            sha256_reference(phase_slices_digest),
            "task_queue.phase_slices_digest must be SHA-256",
            errors,
        )
    findings = packet.get("findings") if isinstance(packet.get("findings"), list) else []
    by_id = {finding.get("id"): finding for finding in findings if isinstance(finding, dict)}
    row_by_id: dict[str, dict[str, Any]] = {}
    fixed_phase_actions: set[str] = set()
    for index, row in enumerate(rows):
        prefix = f"task_queue.finding_authorizations[{index}]"
        require(isinstance(row, dict), f"{prefix} must be an object", errors)
        if not isinstance(row, dict):
            continue
        finding_id = row.get("finding_id")
        require(finding_id in by_id, f"{prefix} references an unknown Finding ID", errors)
        require(finding_id not in row_by_id, f"{prefix} duplicates a Finding ID", errors)
        if isinstance(finding_id, str):
            row_by_id[finding_id] = row
        finding = by_id.get(finding_id, {})
        require(row.get("action_class") == finding.get("action_class"), f"{prefix} action class mismatch", errors)
        decision = row.get("decision")
        require(decision in FINDING_AUTH_DECISIONS, f"{prefix} decision is invalid", errors)
        if decision in {"approved", "not_required", "accepted_risk"}:
            require(sha256_reference(row.get("plan_digest")), f"{prefix} requires plan_digest", errors)
            require(sha256_reference(row.get("pre_hash")), f"{prefix} requires pre_hash", errors)
            targets = row.get("target_realpaths")
            require(isinstance(targets, list) and bool(targets), f"{prefix} requires target_realpaths", errors)
            if isinstance(targets, list):
                require(len(targets) == len(set(targets)), f"{prefix} target_realpaths must be unique", errors)
                for target in targets:
                    require(absolute_clean_path(target), f"{prefix} has invalid target realpath", errors)
        if finding.get("action_class") == "approval_required" and finding.get("status") == "fixed":
            require(decision == "approved" and row.get("approval_action_class") == "A3", f"{prefix} fixed approval_required Finding needs approved A3", errors)
            packet_authorization = packet.get("authorization", {})
            require(
                isinstance(packet_authorization, dict)
                and packet_authorization.get("action_class") in {"A3", "A4"}
                and packet_authorization.get("approved") is True,
                f"{prefix} fixed approval_required Finding needs packet-level approved A3",
                errors,
            )
            if phase_slices_digest is not None:
                require(
                    row.get("phase_slices_digest") == phase_slices_digest,
                    f"{prefix} phase slice digest mismatch",
                    errors,
                )
                slices = row.get("phase_slices")
                require(isinstance(slices, list) and bool(slices), f"{prefix} requires phase_slices", errors)
                seen_ids: set[str] = set()
                seen_targets: set[str] = set()
                if isinstance(slices, list):
                    for slice_index, slice_row in enumerate(slices):
                        slice_prefix = f"{prefix}.phase_slices[{slice_index}]"
                        require(isinstance(slice_row, dict), f"{slice_prefix} must be an object", errors)
                        if not isinstance(slice_row, dict):
                            continue
                        require(
                            set(slice_row) == {
                                "slice_id", "phase", "plan_digest", "pre_hash",
                                "target_realpaths", "approval_action_class", "decision",
                            },
                            f"{slice_prefix} fields mismatch",
                            errors,
                        )
                        slice_id = slice_row.get("slice_id")
                        phase = slice_row.get("phase")
                        require(isinstance(slice_id, str) and bool(slice_id), f"{slice_prefix} slice_id is invalid", errors)
                        require(slice_id not in seen_ids, f"{slice_prefix} duplicates slice_id", errors)
                        if isinstance(slice_id, str):
                            seen_ids.add(slice_id)
                        require(phase in {"A3", "A4"}, f"{slice_prefix} phase is invalid", errors)
                        require(slice_row.get("approval_action_class") == phase and slice_row.get("decision") == "approved", f"{slice_prefix} needs approved phase authority", errors)
                        require(sha256_reference(slice_row.get("plan_digest")), f"{slice_prefix} requires plan_digest", errors)
                        require(sha256_reference(slice_row.get("pre_hash")), f"{slice_prefix} requires pre_hash", errors)
                        targets = slice_row.get("target_realpaths")
                        require(isinstance(targets, list) and bool(targets), f"{slice_prefix} requires targets", errors)
                        if isinstance(targets, list):
                            require(len(targets) == len(set(targets)), f"{slice_prefix} targets must be unique", errors)
                            for target in targets:
                                require(absolute_clean_path(target), f"{slice_prefix} has invalid target realpath", errors)
                                require(target not in seen_targets, f"{slice_prefix} overlaps a prior phase target", errors)
                                if isinstance(target, str):
                                    seen_targets.add(target)
                        if phase in {"A3", "A4"}:
                            fixed_phase_actions.add(phase)
        if finding.get("action_class") == "auto_fix_safe" and finding.get("status") == "fixed":
            require(decision == "not_required" and row.get("approval_action_class") == "A2", f"{prefix} safe fixed Finding needs A2 not_required record", errors)
        if finding.get("action_class") == "manual_only":
            require(finding.get("status") == "manual_check" and decision == "manual_check", f"{prefix} manual-only Finding must remain manual_check", errors)
        if finding.get("action_class") == "accepted_risk":
            require(finding.get("status") == "accepted_risk" and decision == "accepted_risk" and row.get("approval_action_class") == "A3", f"{prefix} accepted risk needs bound A3 acceptance", errors)
            packet_authorization = packet.get("authorization", {})
            require(
                isinstance(packet_authorization, dict)
                and packet_authorization.get("action_class") == "A3"
                and packet_authorization.get("approved") is True,
                f"{prefix} accepted risk needs packet-level approved A3",
                errors,
            )
    require(set(row_by_id) == set(by_id), "REMEDIATE requires exactly one authorization row per Finding", errors)
    if fixed_phase_actions:
        packet_authorization = packet.get("authorization", {})
        expected_action = "A4" if "A4" in fixed_phase_actions else "A3"
        require(
            isinstance(packet_authorization, dict)
            and packet_authorization.get("action_class") == expected_action
            and packet_authorization.get("approved") is True,
            f"phase-sliced fixed Findings require packet-level approved {expected_action}",
            errors,
        )


def validate_post_remediation_gates(queue: dict[str, Any], errors: list[str]) -> None:
    gates = queue.get("post_remediation_gates")
    require(isinstance(gates, dict), "task_queue.post_remediation_gates must be an object", errors)
    if not isinstance(gates, dict):
        return
    require(set(gates) == POST_REMEDIATION_GATES, "complete REMEDIATE requires every post-remediation gate", errors)
    for name in sorted(POST_REMEDIATION_GATES.intersection(gates)):
        row = gates[name]
        require(isinstance(row, dict), f"post-remediation gate {name} must be an object", errors)
        if not isinstance(row, dict):
            continue
        require(row.get("status") == "pass", f"post-remediation gate {name} did not pass", errors)
        require(bool(row.get("evidence")), f"post-remediation gate {name} requires evidence", errors)


def load_strict_promoted_queue(path_value: Any) -> tuple[dict[str, Any], str]:
    """Load and validate the canonical raw ledger behind a promoted summary."""
    if not absolute_clean_path(path_value):
        raise ValueError("promoted continuation queue_path must be absolute and canonical")
    path = Path(path_value)
    module_path = Path(__file__).with_name("task_queue.py")
    module = types.ModuleType("_paishu_strict_task_queue")
    module.__file__ = str(module_path)
    source = module_path.read_text(encoding="utf-8")
    exec(compile(source, str(module_path), "exec"), module.__dict__)
    raw = module.read_private_json(path)
    module.validate_queue_data(raw, path=path)
    digest = "sha256:" + hashlib.sha256(module.canonical_json(raw)).hexdigest()
    return raw, digest


def _prefixed(value: Any) -> Any:
    return "sha256:" + value if isinstance(value, str) else value


def validate_direct_remediate_rev0_raw_binding(
    queue: dict[str, Any], errors: list[str],
) -> None:
    queue_path = queue.get("queue_path")
    require(
        absolute_clean_path(queue_path),
        "direct REMEDIATE rev0 summary requires canonical queue_path",
        errors,
    )
    if not absolute_clean_path(queue_path):
        return
    try:
        raw, raw_hash = load_strict_promoted_queue(queue_path)
    except Exception as exc:
        errors.append(f"direct REMEDIATE rev0 raw Queue validation failed: {exc}")
        return
    raw_next = [
        task_id for task_id, record in raw.get("tasks", {}).items()
        if record.get("status") in {"READY", "WAITING_APPROVAL"}
    ]
    comparisons = {
        "queue_id": raw.get("queue_id"),
        "run_id": raw.get("run_id"),
        "target_mode": raw.get("target_mode"),
        "revision": raw.get("revision"),
        "catalog_path": raw.get("catalog_path"),
        "catalog_hash": _prefixed(raw.get("catalog_sha256")),
        "queue_state_hash": raw_hash,
        "current_stage": raw.get("current_stage"),
        "state": raw.get("state"),
        "status_counts": raw.get("counts"),
        "next_tasks": raw_next,
        "stage_history": [entry.get("stage") for entry in raw.get("stage_history", [])],
    }
    for field, expected in comparisons.items():
        require(
            queue.get(field) == expected,
            f"direct REMEDIATE rev0 summary/raw Queue mismatch: {field}",
            errors,
        )
    tasks = raw.get("tasks")
    require(
        isinstance(tasks, dict) and bool(tasks),
        "direct REMEDIATE rev0 requires its catalog-derived fixed task ledger",
        errors,
    )
    if isinstance(tasks, dict):
        for task_id, record in tasks.items():
            require(
                isinstance(record, dict)
                and record.get("definition", {}).get("dynamic") is not True
                and record.get("attempts") == 0
                and record.get("approval") is None
                and record.get("result") is None
                and record.get("lease") is None
                and record.get("command_evidence") is None,
                f"direct REMEDIATE rev0 task carries inherited state: {task_id}",
                errors,
            )
    require(raw.get("predecessor") is None, "direct REMEDIATE rev0 cannot carry predecessor", errors)
    require(raw.get("continuation") is None, "direct REMEDIATE rev0 cannot carry continuation", errors)
    require(raw.get("audit_lineage") is None, "direct REMEDIATE rev0 cannot carry Audit lineage", errors)
    require(raw.get("post_audit_lineage") is None, "direct REMEDIATE rev0 cannot carry post-audit lineage", errors)
    require(raw.get("finding_snapshot_sha256") is None, "direct REMEDIATE rev0 cannot carry Finding snapshot", errors)
    require(raw.get("plan_digest") is None, "direct REMEDIATE rev0 cannot carry plan", errors)
    require(raw.get("target_bindings_digest") is None, "direct REMEDIATE rev0 cannot carry target bindings", errors)
    require(raw.get("phase_slice_bindings") == [], "direct REMEDIATE rev0 cannot carry phase slices", errors)
    require(raw.get("phase_slices_digest") is None, "direct REMEDIATE rev0 cannot carry phase digest", errors)
    require(raw.get("prebinding_finding_scope") is None, "direct REMEDIATE rev0 cannot carry Finding scope", errors)
    for field in ("audit_directory", "post_audit_directory"):
        value = raw.get(field)
        require(
            absolute_clean_path(value)
            and isinstance(value, str)
            and bool(AUDIT_DIR_NAME.fullmatch(Path(value).name)),
            f"direct REMEDIATE rev0 {field} is invalid",
            errors,
        )
        if isinstance(value, str) and absolute_clean_path(value):
            path = Path(value)
            require(
                not path.exists() and not path.is_symlink(),
                f"direct REMEDIATE rev0 {field} must remain absent",
                errors,
            )


def validate_promoted_raw_binding(
    queue: dict[str, Any], marker: dict[str, Any], errors: list[str],
) -> None:
    try:
        raw, raw_hash = load_strict_promoted_queue(marker.get("queue_path"))
    except Exception as exc:  # the validator must fail closed, never crash on evidence
        errors.append(f"promoted continuation raw Queue validation failed: {exc}")
        return

    raw_marker = raw.get("continuation")
    require(isinstance(raw_marker, dict), "raw Queue lacks a strict continuation marker", errors)
    if not isinstance(raw_marker, dict):
        return
    raw_next = [
        task_id for task_id, record in raw.get("tasks", {}).items()
        if record.get("status") in {"READY", "WAITING_APPROVAL"}
    ]
    raw_history = [entry.get("stage") for entry in raw.get("stage_history", [])]
    comparisons = {
        "queue_id": raw.get("queue_id"),
        "run_id": raw.get("run_id"),
        "target_mode": raw.get("target_mode"),
        "revision": raw.get("revision"),
        "catalog_path": raw.get("catalog_path"),
        "catalog_hash": _prefixed(raw.get("catalog_sha256")),
        "queue_state_hash": raw_hash,
        "current_stage": raw.get("current_stage"),
        "state": raw.get("state"),
        "status_counts": raw.get("counts"),
        "next_tasks": raw_next,
        "stage_history": raw_history,
    }
    for field, expected in comparisons.items():
        require(queue.get(field) == expected, f"promoted summary/raw Queue mismatch: {field}", errors)

    marker_comparisons = {
        "operation": raw_marker.get("operation"),
        "source_target_mode": raw_marker.get("source_target_mode"),
        "target_mode": raw_marker.get("target_mode"),
        "queue_id": raw_marker.get("queue_id"),
        "run_id": raw_marker.get("run_id"),
        "queue_path": raw_marker.get("queue_path"),
        "source_revision": raw_marker.get("source_revision"),
        "continuation_revision": raw_marker.get("continuation_revision"),
        "source_task_count": raw_marker.get("source_task_count"),
        "source_event_count": raw_marker.get("source_event_count"),
        "source_stage_count": raw_marker.get("source_stage_count"),
        "queue_prefix_hash": _prefixed(raw_marker.get("queue_prefix_sha256")),
        "task_prefix_hash": _prefixed(raw_marker.get("task_prefix_sha256")),
        "event_prefix_hash": _prefixed(raw_marker.get("event_prefix_sha256")),
        "stage_prefix_hash": _prefixed(raw_marker.get("stage_prefix_sha256")),
        "catalog_hash": _prefixed(raw_marker.get("catalog_sha256")),
        "capability_registry_hash": _prefixed(raw_marker.get("capability_registry_sha256")),
        "audit_id": raw_marker.get("audit_id"),
        "audit_artifact_set_hash": _prefixed(raw_marker.get("audit_artifact_set_sha256")),
        "finding_snapshot_hash": _prefixed(raw_marker.get("finding_snapshot_sha256")),
        "post_audit_directory": raw_marker.get("post_audit_directory"),
        "engine_hash": _prefixed(raw_marker.get("engine_sha256")),
        "authorization_hash": _prefixed(raw_marker.get("authorization_sha256")),
        "idempotency_key": _prefixed(raw_marker.get("idempotency_key")),
        "remediation_authority": raw_marker.get("remediation_authority"),
    }
    for field, expected in marker_comparisons.items():
        require(marker.get(field) == expected, f"continuation summary/raw marker mismatch: {field}", errors)

    lineage = queue.get("audit_lineage")
    raw_lineage = raw.get("audit_lineage")
    if isinstance(lineage, dict) and isinstance(raw_lineage, dict):
        require(lineage.get("audit_id") == raw_lineage.get("audit_id"), "summary/raw Audit ID mismatch", errors)
        require(lineage.get("catalog_hash") == _prefixed(raw.get("catalog_sha256")), "summary/raw Audit catalog mismatch", errors)
        require(lineage.get("artifact_set_hash") == _prefixed(raw_lineage.get("artifact_set_sha256")), "summary/raw artifact set mismatch", errors)
        require(
            lineage.get("artifact_hashes")
            == {name: _prefixed(value) for name, value in raw_lineage.get("artifact_hashes", {}).items()},
            "summary/raw artifact hashes mismatch",
            errors,
        )
        require(lineage.get("finding_snapshot_hash") == _prefixed(raw.get("finding_snapshot_sha256")), "summary/raw Finding snapshot mismatch", errors)


def validate_partial_closeout_successor_summary(
    queue: dict[str, Any], errors: list[str],
) -> None:
    marker = queue.get("successor_link")
    require(isinstance(marker, dict), "partial-closeout successor requires successor_link summary", errors)
    if not isinstance(marker, dict):
        return
    require(
        set(marker) == PARTIAL_CLOSEOUT_SUCCESSOR_SUMMARY_FIELDS,
        "partial-closeout successor summary fields mismatch",
        errors,
    )
    require(
        marker.get("schema_version") == PARTIAL_CLOSEOUT_SUCCESSOR_SCHEMA,
        "partial-closeout successor summary schema mismatch",
        errors,
    )
    require(absolute_clean_path(marker.get("queue_path")), "partial-closeout successor queue_path must be absolute", errors)
    require(absolute_clean_path(marker.get("predecessor_queue_path")), "partial-closeout predecessor path must be absolute", errors)
    for field in (
        "predecessor_queue_sha256", "catalog_hash", "capability_registry_hash",
        "engine_hash", "audit_artifact_set_hash", "finding_snapshot_hash",
        "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
    ):
        require(sha256_reference(marker.get(field)), f"partial-closeout successor {field} must be SHA-256", errors)
    require(marker.get("predecessor_revision", -1) >= 1, "partial-closeout predecessor revision is invalid", errors)
    require(marker.get("predecessor_state") == "PARTIAL", "partial-closeout predecessor state mismatch", errors)
    require(marker.get("predecessor_current_stage") == "CLOSEOUT", "partial-closeout predecessor stage mismatch", errors)
    require(marker.get("fixed_task_count") == 104, "partial-closeout successor must bind 104 fixed tasks", errors)
    require(integer_at_least(marker.get("not_applicable_task_count"), 1), "partial-closeout not_applicable count is invalid", errors)
    require(
        marker.get("active_finding_ids") == ["G15-CURRENT-PACKAGE-FRESHNESS"],
        "partial-closeout active Finding scope mismatch",
        errors,
    )
    require(
        marker.get("report_only_finding_ids") == ["G08-DURABLE-MEMORY-PARITY"],
        "partial-closeout report-only Finding scope mismatch",
        errors,
    )
    require(marker.get("mutation_authority") is False, "partial-closeout successor cannot grant mutation authority", errors)
    try:
        raw, raw_hash = load_strict_promoted_queue(marker.get("queue_path"))
    except Exception as exc:
        errors.append(f"partial-closeout raw Queue validation failed: {exc}")
        return
    raw_link = raw.get("predecessor")
    require(isinstance(raw_link, dict), "partial-closeout raw Queue lacks predecessor link", errors)
    if not isinstance(raw_link, dict):
        return
    raw_next = [
        task_id for task_id, record in raw.get("tasks", {}).items()
        if record.get("status") in {"READY", "WAITING_APPROVAL"}
    ]
    comparisons = {
        "queue_id": raw.get("queue_id"),
        "run_id": raw.get("run_id"),
        "target_mode": raw.get("target_mode"),
        "revision": raw.get("revision"),
        "catalog_path": raw.get("catalog_path"),
        "catalog_hash": _prefixed(raw.get("catalog_sha256")),
        "queue_state_hash": raw_hash,
        "current_stage": raw.get("current_stage"),
        "state": raw.get("state"),
        "status_counts": raw.get("counts"),
        "next_tasks": raw_next,
        "stage_history": [entry.get("stage") for entry in raw.get("stage_history", [])],
    }
    for field, expected in comparisons.items():
        require(queue.get(field) == expected, f"partial-closeout summary/raw Queue mismatch: {field}", errors)
    marker_comparisons = {
        "schema_version": raw_link.get("schema_version"),
        "queue_path": str(Path(marker["queue_path"])),
        "predecessor_queue_path": raw_link.get("predecessor_queue_path"),
        "predecessor_queue_sha256": _prefixed(raw_link.get("predecessor_queue_sha256")),
        "predecessor_revision": raw_link.get("predecessor_revision"),
        "predecessor_queue_id": raw_link.get("predecessor_queue_id"),
        "predecessor_run_id": raw_link.get("predecessor_run_id"),
        "predecessor_state": raw_link.get("predecessor_state"),
        "predecessor_current_stage": raw_link.get("predecessor_current_stage"),
        "catalog_hash": _prefixed(raw_link.get("predecessor_catalog_sha256")),
        "capability_registry_hash": _prefixed(raw_link.get("predecessor_capability_registry_sha256")),
        "engine_hash": _prefixed(raw_link.get("successor_engine_sha256")),
        "audit_artifact_set_hash": _prefixed(raw_link.get("predecessor_audit_artifact_set_sha256")),
        "finding_snapshot_hash": _prefixed(raw_link.get("predecessor_finding_snapshot_sha256")),
        "plan_digest": _prefixed(raw_link.get("predecessor_plan_digest")),
        "target_bindings_digest": _prefixed(raw_link.get("predecessor_target_bindings_digest")),
        "phase_slice_bindings_digest": _prefixed(raw_link.get("predecessor_phase_slice_bindings_digest")),
        "fixed_task_count": sum(
            record.get("definition", {}).get("dynamic") is not True
            for record in raw.get("tasks", {}).values()
        ),
        "not_applicable_task_count": sum(
            isinstance(record.get("not_applicable_receipt"), dict)
            for record in raw.get("tasks", {}).values()
        ),
        "active_finding_ids": raw_link.get("active_finding_ids"),
        "report_only_finding_ids": raw_link.get("report_only_finding_ids"),
        "mutation_authority": False,
    }
    for field, expected in marker_comparisons.items():
        require(marker.get(field) == expected, f"partial-closeout successor raw binding mismatch: {field}", errors)


def validate_queue_continuation_summary(queue: dict[str, Any], errors: list[str]) -> None:
    marker = queue.get("continuation")
    require(isinstance(marker, dict), "promoted REMEDIATE history requires continuation summary", errors)
    if not isinstance(marker, dict):
        return
    require(set(marker) == QUEUE_CONTINUATION_FIELDS, "continuation summary fields mismatch", errors)
    require(marker.get("schema_version") == QUEUE_CONTINUATION_SCHEMA, "continuation summary schema mismatch", errors)
    require(marker.get("operation") == "continue-to-remediate", "continuation operation mismatch", errors)
    require(marker.get("source_target_mode") == "AUDIT", "continuation source mode must be AUDIT", errors)
    require(marker.get("target_mode") == "REMEDIATE", "continuation target mode must be REMEDIATE", errors)
    require(marker.get("queue_id") == queue.get("queue_id"), "continuation Queue ID mismatch", errors)
    require(marker.get("run_id") == queue.get("run_id"), "continuation Run ID mismatch", errors)
    require(absolute_clean_path(marker.get("queue_path")), "continuation queue_path must be absolute", errors)
    source_revision = marker.get("source_revision")
    continuation_revision = marker.get("continuation_revision")
    require(integer_at_least(source_revision, 0), "continuation source_revision is invalid", errors)
    require(integer_at_least(continuation_revision, 1), "continuation continuation_revision is invalid", errors)
    if (
        integer_at_least(source_revision, 0)
        and integer_at_least(continuation_revision, 1)
        and integer_at_least(queue.get("revision"), 0)
    ):
        require(continuation_revision == source_revision + 1, "continuation revision lineage is invalid", errors)
        require(queue.get("revision", -1) >= continuation_revision, "queue revision predates continuation", errors)
    require(integer_at_least(marker.get("source_task_count"), 1), "continuation source_task_count is invalid", errors)
    require(integer_at_least(marker.get("source_event_count"), 1), "continuation source_event_count is invalid", errors)
    require(marker.get("source_stage_count") == 3, "continuation source_stage_count must bind STATUS/AUDIT/CLOSEOUT", errors)
    for field in (
        "queue_prefix_hash", "task_prefix_hash", "event_prefix_hash",
        "stage_prefix_hash", "capability_registry_hash",
        "audit_artifact_set_hash", "finding_snapshot_hash", "engine_hash",
        "authorization_hash", "idempotency_key",
    ):
        require(sha256_reference(marker.get(field)), f"continuation {field} must be SHA-256", errors)
    require(marker.get("catalog_hash") == queue.get("catalog_hash"), "continuation catalog hash mismatch", errors)
    require(isinstance(marker.get("audit_id"), str) and bool(marker.get("audit_id")), "continuation audit_id is required", errors)
    post_audit = marker.get("post_audit_directory")
    require(
        absolute_clean_path(post_audit)
        and isinstance(post_audit, str)
        and bool(AUDIT_DIR_NAME.fullmatch(Path(post_audit).name)),
        "continuation post-audit directory must be a canonical audit path",
        errors,
    )
    require(marker.get("remediation_authority") is False, "continuation cannot grant remediation authority", errors)
    lineage = queue.get("audit_lineage")
    if isinstance(lineage, dict):
        require(marker.get("audit_id") == lineage.get("audit_id"), "continuation audit_id lineage mismatch", errors)
        require(marker.get("audit_artifact_set_hash") == lineage.get("artifact_set_hash"), "continuation artifact-set lineage mismatch", errors)
        require(marker.get("finding_snapshot_hash") == lineage.get("finding_snapshot_hash"), "continuation Finding snapshot mismatch", errors)
    if (
        integer_at_least(continuation_revision, 1)
        and queue.get("revision") == continuation_revision
        and queue.get("current_stage") == "REMEDIATE"
    ):
        require(queue.get("state") == "RUNNING", "newly continued Queue must be RUNNING", errors)
        require(
            queue.get("next_tasks") == ["REMEDIATE-INGEST-FINDINGS"],
            "newly continued Queue must expose only REMEDIATE-INGEST-FINDINGS",
            errors,
        )
    validate_promoted_raw_binding(queue, marker, errors)


def validate_control_plane_queue(packet: dict[str, Any], errors: list[str]) -> None:
    mode = packet.get("mode")
    queue = packet.get("task_queue")
    require(isinstance(queue, dict), f"{mode} requires task_queue summary", errors)
    if not isinstance(queue, dict):
        return
    require(queue.get("schema_version") == QUEUE_SUMMARY_SCHEMA, "task_queue schema_version mismatch", errors)
    require(isinstance(queue.get("queue_id"), str) and bool(queue.get("queue_id")), "task_queue queue_id is required", errors)
    require(queue.get("run_id") == packet.get("run_id"), "task_queue run_id mismatch", errors)
    require(queue.get("target_mode") == mode, "task_queue target_mode mismatch", errors)
    require(queue.get("stage_order") == QUEUE_STAGE_ORDER, "task_queue stage_order mismatch", errors)
    require(queue.get("state") in QUEUE_STATES, "task_queue state is invalid", errors)
    require(integer_at_least(queue.get("revision"), 0), "task_queue revision is invalid", errors)
    require(absolute_clean_path(queue.get("catalog_path")), "task_queue catalog_path must be absolute", errors)
    require(sha256_reference(queue.get("catalog_hash")), "task_queue catalog_hash must be SHA-256", errors)
    require(sha256_reference(queue.get("queue_state_hash")), "task_queue queue_state_hash must be SHA-256", errors)

    history = queue.get("stage_history")
    continuation = queue.get("continuation")
    successor_link = queue.get("successor_link")
    partial_closeout_successor = (
        mode == "REMEDIATE"
        and isinstance(successor_link, dict)
        and successor_link.get("schema_version")
        == PARTIAL_CLOSEOUT_SUCCESSOR_SCHEMA
    )
    direct_remediate_rev0_status = (
        mode == "REMEDIATE"
        and continuation is None
        and successor_link is None
        and queue.get("revision") == 0
        and queue.get("state") == "RUNNING"
        and queue.get("current_stage") == "STATUS"
        and queue.get("stage_history") == ["STATUS"]
        and queue.get("audit_lineage") is None
    )
    promoted = mode == "REMEDIATE" and continuation is not None
    target_path = (
        ["REMEDIATE", "VERIFY", "CLOSEOUT"]
        if partial_closeout_successor
        else QUEUE_PROMOTED_PATH if promoted
        else QUEUE_TARGET_PATHS.get(mode, [])
    )
    require(isinstance(history, list) and bool(history), "task_queue stage_history must be non-empty", errors)
    if isinstance(history, list) and history:
        require(history == target_path[: len(history)], "task_queue stage_history is not a target-path prefix", errors)
        require(history[-1] == queue.get("current_stage"), "task_queue current_stage mismatch", errors)
    require(queue.get("current_stage") in target_path, "task_queue current_stage is invalid for target", errors)
    if partial_closeout_successor:
        require(continuation is None, "partial-closeout successor cannot carry continuation", errors)
        validate_partial_closeout_successor_summary(queue, errors)
    elif promoted:
        validate_queue_continuation_summary(queue, errors)
        if isinstance(history, list):
            require(len(history) >= 4, "promoted REMEDIATE history must enter REMEDIATE", errors)
    else:
        require(continuation is None, "direct queue history cannot carry continuation summary", errors)
        require(successor_link is None, "ordinary queue cannot carry successor_link summary", errors)
        if direct_remediate_rev0_status:
            validate_direct_remediate_rev0_raw_binding(queue, errors)

    counts = queue.get("status_counts")
    require(isinstance(counts, dict), "task_queue status_counts must be an object", errors)
    if isinstance(counts, dict):
        require(set(counts) == TASK_STATES, "task_queue status_counts must cover every task state", errors)
        for state, count in counts.items():
            require(integer_at_least(count, 0), f"task_queue count is invalid: {state}", errors)
    next_tasks = queue.get("next_tasks")
    require(isinstance(next_tasks, list), "task_queue next_tasks must be a list", errors)
    if isinstance(next_tasks, list):
        require(all(isinstance(task_id, str) and bool(task_id) for task_id in next_tasks), "task_queue next_tasks contains an invalid ID", errors)
        require(len(next_tasks) == len(set(next_tasks)), "task_queue next_tasks must be unique", errors)
        if queue.get("state") in {"RUNNING", "WAITING_APPROVAL"}:
            require(bool(next_tasks), "active task_queue requires an exact next task", errors)
        if queue.get("state") == "COMPLETE":
            require(not next_tasks, "complete task_queue cannot have next tasks", errors)

    status_state = {
        "complete": {"COMPLETE"},
        "waiting_approval": {"WAITING_APPROVAL"},
        "blocked": {"BLOCKED"},
        "partial": {"RUNNING", "PARTIAL"},
        "manual_check": {"PARTIAL", "COMPLETE"},
    }
    require(queue.get("state") in status_state.get(packet.get("status"), set()), "task_queue state conflicts with run status", errors)

    lineage_ids: set[str] = set()
    if mode == "REMEDIATE":
        if direct_remediate_rev0_status:
            require(packet.get("findings") == [], "direct REMEDIATE rev0 cannot carry Findings", errors)
            require(queue.get("finding_authorizations") == [], "direct REMEDIATE rev0 cannot carry Finding authorizations", errors)
        else:
            lineage_ids = validate_audit_lineage(queue.get("audit_lineage"), queue.get("catalog_hash"), expected_origin="validated-source", errors=errors)
            packet_ids = {finding.get("id") for finding in packet.get("findings", []) if isinstance(finding, dict)}
            require(lineage_ids == packet_ids, "REMEDIATE Finding ledger must match source audit snapshot", errors)
            validate_finding_authorizations(packet, queue, errors)
    elif mode == "AUDIT" and queue.get("current_stage") == "CLOSEOUT":
        validate_audit_lineage(queue.get("audit_lineage"), queue.get("catalog_hash"), expected_origin="current", errors=errors)

    if packet.get("status") == "complete":
        require(queue.get("state") == "COMPLETE", "complete run requires COMPLETE task_queue", errors)
        require(queue.get("current_stage") == "CLOSEOUT", "complete run requires queue CLOSEOUT", errors)
        if isinstance(counts, dict):
            for state in {"PENDING", "READY", "RUNNING", "WAITING_APPROVAL", "FAILED", "BLOCKED", "CANCELLED"}:
                require(counts.get(state) == 0, f"complete task_queue retains {state} tasks", errors)
        if mode == "REMEDIATE":
            fixed_findings = [
                finding for finding in packet.get("findings", [])
                if isinstance(finding, dict) and finding.get("status") == "fixed"
            ]
            if fixed_findings:
                require(packet.get("runtime_mutation_performed") is True, "complete REMEDIATE with fixed Findings requires mutation evidence", errors)
            for finding in packet.get("findings", []):
                if isinstance(finding, dict):
                    require(finding.get("status") in {"fixed", "manual_check", "accepted_risk"}, "complete REMEDIATE retains a non-terminal Finding", errors)
            validate_post_remediation_gates(queue, errors)


def validate_trigger(packet: dict[str, Any], errors: list[str]) -> None:
    trigger = packet.get("trigger")
    require(isinstance(trigger, dict), "trigger must be an object", errors)
    if not isinstance(trigger, dict):
        return
    source = trigger.get("source")
    require(isinstance(trigger.get("match_reason"), str) and bool(trigger.get("match_reason")), "trigger match_reason is required", errors)
    require(isinstance(trigger.get("scope"), str) and bool(trigger.get("scope")), "trigger scope is required", errors)
    require(isinstance(trigger.get("auto_triggered"), bool), "trigger auto_triggered must be boolean", errors)
    if packet.get("mode") == "GOVERNANCE_MASTER":
        require(
            trigger.get("route_contract") == "GOVERNANCE_MASTER_SCOPE_V1",
            "GOVERNANCE_MASTER trigger route_contract mismatch",
            errors,
        )
        require(
            source == "host-governance-master-gate",
            "GOVERNANCE_MASTER trigger source is invalid",
            errors,
        )
        require(
            trigger.get("auto_triggered") is True,
            "GOVERNANCE_MASTER host gate must be auto_triggered",
            errors,
        )
        return
    require(trigger.get("route_contract") == "CEO_SCOPE_V1", "trigger route_contract mismatch", errors)
    require(source in {"host-semantic-gate", "explicit-invocation"}, "trigger source is invalid", errors)
    if source == "host-semantic-gate":
        require(trigger.get("auto_triggered") is True, "host semantic gate must be auto_triggered", errors)
    if source == "explicit-invocation":
        require(trigger.get("auto_triggered") is False, "explicit invocation cannot claim auto trigger", errors)


def validate_phase_history(packet: dict[str, Any], errors: list[str]) -> None:
    history = packet.get("phase_history")
    require(isinstance(history, list) and bool(history), "phase_history must be a non-empty list", errors)
    if not isinstance(history, list) or not history:
        return
    require(history[0] == "EVIDENCE_ONLY", "phase_history must start at EVIDENCE_ONLY", errors)
    require(history[-1] == packet.get("phase"), "phase_history must end at current phase", errors)
    require(len(set(history)) == len(history), "phase_history cannot repeat phases", errors)
    for phase in history:
        require(phase in PHASES, f"phase_history contains invalid phase: {phase}", errors)
    for source, destination in zip(history, history[1:]):
        require(destination in PHASE_TRANSITIONS.get(source, set()), f"illegal phase transition {source}->{destination}", errors)
    if packet.get("runtime_mutation_performed") is True:
        require("AUTHORIZED_APPLY" in history, "mutation history must include AUTHORIZED_APPLY", errors)


def validate_authorization(packet: dict[str, Any], errors: list[str]) -> None:
    authorization = packet.get("authorization")
    require(isinstance(authorization, dict), "authorization must be an object", errors)
    if not isinstance(authorization, dict):
        return

    action_class = authorization.get("action_class")
    approved = authorization.get("approved")
    require(action_class in ACTION_CLASSES, "authorization.action_class is invalid", errors)
    require(isinstance(approved, bool), "authorization.approved must be boolean", errors)
    require(
        isinstance(authorization.get("external_side_effect"), bool),
        "authorization.external_side_effect must be boolean",
        errors,
    )
    require(
        isinstance(authorization.get("data_leaves_device"), bool),
        "authorization.data_leaves_device must be boolean",
        errors,
    )

    targets = authorization.get("target_realpaths")
    require(isinstance(targets, list), "authorization.target_realpaths must be a list", errors)
    if isinstance(targets, list):
        require(
            len(set(targets)) == len(targets),
            "authorization.target_realpaths must be unique",
            errors,
        )
        for target in targets:
            require(absolute_clean_path(target), f"invalid authorized target: {target!r}", errors)

    mutating = packet.get("runtime_mutation_performed") is True
    apply_or_later = packet.get("phase") in {"AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"}
    needs_binding = mutating or (apply_or_later and action_class in {"A3", "A4"})
    if packet.get("phase") == "AUTHORIZED_APPLY":
        require(approved is True, "AUTHORIZED_APPLY requires explicit approval", errors)
    if mutating:
        require(
            packet.get("phase") != "EVIDENCE_ONLY",
            "runtime mutation is forbidden during EVIDENCE_ONLY",
            errors,
        )
        require(approved is True, "runtime mutation requires explicit approval", errors)
    if needs_binding:
        require(sha256_reference(authorization.get("plan_digest")), "approved apply requires SHA-256 plan_digest", errors)
        require(sha256_reference(authorization.get("pre_hash")), "approved apply requires SHA-256 pre_hash", errors)
        require(bool(targets), "approved apply requires exact target_realpaths", errors)
    if authorization.get("data_leaves_device") is True:
        require(action_class == "A4", "data leaving device requires A4", errors)
        require(approved is True, "data leaving device requires explicit approval", errors)


def validate_domain_matrix(packet: dict[str, Any], errors: list[str]) -> None:
    matrix = packet.get("domain_matrix")
    require(isinstance(matrix, dict), "domain_matrix must be an object", errors)
    if not isinstance(matrix, dict):
        return
    require(set(matrix) == set(DOMAINS), "domain_matrix must contain exactly G01-G15", errors)
    for domain in sorted(set(matrix).intersection(DOMAINS)):
        row = matrix[domain]
        require(isinstance(row, dict), f"{domain} row must be an object", errors)
        if not isinstance(row, dict):
            continue
        status = row.get("status")
        require(status in DOMAIN_STATUSES, f"{domain} status is invalid", errors)
        require(bool(row.get("evidence")), f"{domain} requires current evidence summary", errors)
        if status not in {"pass", "fail"}:
            require(bool(row.get("reason")), f"{domain} {status} requires a reason", errors)


def validate_findings(packet: dict[str, Any], errors: list[str]) -> None:
    findings = packet.get("findings")
    require(isinstance(findings, list), "findings must be a list", errors)
    if not isinstance(findings, list):
        return
    seen: set[str] = set()
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]"
        require(isinstance(finding, dict), f"{prefix} must be an object", errors)
        if not isinstance(finding, dict):
            continue
        finding_id = finding.get("id")
        domain = finding.get("domain")
        stable_id = isinstance(finding_id, str) and bool(
            re.fullmatch(r"G(?:0[1-9]|1[0-5])-[A-Za-z0-9][A-Za-z0-9._-]*", finding_id)
        )
        require(stable_id, f"{prefix}.id must be a stable G01-G15 finding id", errors)
        require(finding_id not in seen, f"{prefix}.id must be unique", errors)
        if isinstance(finding_id, str):
            seen.add(finding_id)
        require(domain in DOMAINS, f"{prefix}.domain is invalid", errors)
        if stable_id and domain in DOMAINS:
            require(finding_id.startswith(f"{domain}-"), f"{prefix}.id must match domain", errors)
        require(finding.get("severity") in FINDING_SEVERITIES, f"{prefix}.severity is invalid", errors)
        require(finding.get("status") in FINDING_STATUSES, f"{prefix}.status is invalid", errors)
        require(finding.get("scope") in FINDING_SCOPES, f"{prefix}.scope is invalid", errors)
        for field in ("evidence", "root_cause", "risk", "recommended_fix", "verification"):
            require(bool(finding.get(field)), f"{prefix}.{field} is required", errors)
        require(finding.get("action_class") in FINDING_ACTIONS, f"{prefix}.action_class is invalid", errors)
        require(finding.get("owner") in FINDING_OWNERS, f"{prefix}.owner is invalid", errors)


def validate_capsule(packet: dict[str, Any], errors: list[str]) -> None:
    capsule = packet.get("capsule")
    require(isinstance(capsule, dict), "CAPSULE mode requires capsule object", errors)
    if not isinstance(capsule, dict):
        return
    require(capsule.get("profile") == "personal", "owner capsule must use personal profile", errors)
    for field in (
        "runtime_payload_contains_sessions",
        "secret_values_included",
        "hidden_prompt_included",
        "login_state_included",
        "raw_session_access",
    ):
        require(capsule.get(field) is False, f"capsule.{field} must be false", errors)

    inventory = capsule.get("inventory")
    require(isinstance(inventory, dict), "capsule.inventory must be an object", errors)
    if isinstance(inventory, dict):
        require(set(inventory) == CAPSULE_CATEGORIES, "capsule inventory must contain every required category", errors)
        for category in sorted(CAPSULE_CATEGORIES.intersection(inventory)):
            row = inventory[category]
            require(isinstance(row, dict), f"capsule inventory {category} must be an object", errors)
            if not isinstance(row, dict):
                continue
            status = row.get("status")
            require(status in CAPSULE_CATEGORY_STATUSES, f"capsule inventory {category} status is invalid", errors)
            require(integer_at_least(row.get("item_count"), 0), f"capsule inventory {category} item_count is invalid", errors)
            require(sha256_reference(row.get("evidence_hash")), f"capsule inventory {category} needs SHA-256 evidence_hash", errors)
            if status in {"absent", "not_applicable", "unavailable"}:
                require(bool(row.get("reason")), f"capsule inventory {category} {status} requires a reason", errors)
    require(sha256_reference(capsule.get("manifest_hash")), "capsule manifest_hash must be SHA-256", errors)
    require(capsule.get("hashes_verified") is True, "capsule hashes must be verified", errors)
    require(capsule.get("freshness_verified") is True, "capsule freshness must be verified", errors)
    require(capsule.get("restore_dry_run") in {"pass", "not_run"}, "capsule restore_dry_run is invalid", errors)
    if packet.get("status") == "complete":
        require(capsule.get("restore_dry_run") == "pass", "complete capsule requires passing restore dry-run", errors)

    archive_mode = capsule.get("conversation_archive_mode")
    require(
        archive_mode in {"none", "redacted-export", "encrypted-owner-vault"},
        "conversation archive mode is invalid",
        errors,
    )
    if archive_mode == "none":
        return

    authorization = packet.get("authorization", {})
    require(
        isinstance(authorization, dict) and authorization.get("action_class") == "A4",
        "conversation archive requires A4 authorization class",
        errors,
    )
    require(capsule.get("supported_export_source") is True, "archive requires supported export source", errors)
    require(capsule.get("archive_only") is True, "conversation archive must be archive_only", errors)
    require(capsule.get("visible_roles") == ["user", "agent"], "archive roles must be user and visible agent only", errors)
    source = capsule.get("conversation_source")
    require(source in VISIBLE_SOURCE_METHODS, "unsupported conversation source", errors)
    if source in VISIBLE_SOURCE_METHODS:
        require(
            capsule.get("source_methods") == VISIBLE_SOURCE_METHODS[source],
            "conversation source methods mismatch",
            errors,
        )
    thread_ids = capsule.get("thread_ids")
    require(
        isinstance(thread_ids, list) and bool(thread_ids) and len(set(thread_ids)) == len(thread_ids),
        "conversation archive requires unique exact thread_ids",
        errors,
    )
    if isinstance(authorization, dict):
        require(
            authorization.get("private_thread_ids") == thread_ids,
            "A4 approval must bind the exact private thread_ids",
            errors,
        )
    if archive_mode == "encrypted-owner-vault":
        require(capsule.get("encrypted") is True, "owner vault must be encrypted", errors)
        require(capsule.get("key_inside_package") is False, "owner vault key must remain outside package", errors)


def validate_skill_factory(packet: dict[str, Any], errors: list[str]) -> None:
    candidates = packet.get("skill_candidates")
    require(isinstance(candidates, list), "SKILL_FACTORY requires skill_candidates list", errors)
    if not isinstance(candidates, list):
        return
    for index, candidate in enumerate(candidates):
        prefix = f"skill_candidates[{index}]"
        require(isinstance(candidate, dict), f"{prefix} must be an object", errors)
        if not isinstance(candidate, dict):
            continue
        require(integer_at_least(candidate.get("occurrences"), 3), f"{prefix} needs three occurrences", errors)
        require(integer_at_least(candidate.get("independent_runs"), 2), f"{prefix} needs two independent runs", errors)
        require(candidate.get("sensitive_data_included") is False, f"{prefix} must exclude sensitive data", errors)
        decision = candidate.get("asset_decision")
        require(decision in ASSET_DECISIONS, f"{prefix}.asset_decision is invalid", errors)

        if candidate.get("installed") is not True:
            continue
        require(decision in {"extend-existing", "new-skill"}, f"{prefix} decision cannot be installed", errors)
        for field in ("candidate_hash", "baseline_hash", "evaluation_manifest_hash"):
            require(sha256_reference(candidate.get(field)), f"{prefix}.{field} must be SHA-256", errors)
        gates = candidate.get("validation")
        require(isinstance(gates, dict), f"{prefix}.validation must be an object", errors)
        if isinstance(gates, dict):
            missing = sorted(PROMOTION_GATES.difference(gates))
            require(not missing, f"{prefix} missing promotion gates: {','.join(missing)}", errors)
            for gate in sorted(PROMOTION_GATES.intersection(gates)):
                require(gates.get(gate) is True, f"{prefix} gate failed: {gate}", errors)
        require(candidate.get("portable_first") is True, f"{prefix} must promote portable-first", errors)
        require(candidate.get("invocation_policy") == "explicit-only", f"{prefix} must be explicit-only", errors)
        authorization = packet.get("authorization", {})
        require(
            isinstance(authorization, dict)
            and authorization.get("action_class") == "A3"
            and authorization.get("approved") is True,
            f"{prefix} installation requires an approved A3 plan",
            errors,
        )
        require(
            packet.get("phase") in {"AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"}
            and packet.get("runtime_mutation_performed") is True,
            f"{prefix} installation requires an applied mutation phase",
            errors,
        )
        protected_false = {
            "external_dependency",
            "network_access",
            "route_changed",
            "owner_changed",
            "approval_policy_changed",
            "ceo_self_modified",
            "validator_modified",
            "threshold_modified",
        }
        if candidate.get("auto_promoted") is True:
            protected_false.add("contains_executable_code")
            require(candidate.get("paishu_owned") is True, f"{prefix} auto promotion must be PAISHU-owned", errors)
            require(candidate.get("local_only") is True, f"{prefix} auto promotion must be local-only", errors)
            for field in protected_false:
                require(candidate.get(field) is False, f"{prefix} auto promotion requires {field}=false", errors)
        evaluation = candidate.get("evaluation")
        require(isinstance(evaluation, dict), f"{prefix} requires frozen evaluation", errors)
        if isinstance(evaluation, dict):
            baseline = evaluation.get("baseline_score")
            score = evaluation.get("candidate_score")
            minimum = evaluation.get("minimum_effect")
            numeric = all(finite_number(value) for value in (baseline, score, minimum))
            require(numeric, f"{prefix} scores must be finite numbers", errors)
            if numeric:
                require(score - baseline > minimum, f"{prefix} must exceed strict minimum_effect", errors)
            require(evaluation.get("frozen_before_edit") is True, f"{prefix} evaluation must be frozen", errors)
            require(evaluation.get("manifest_unchanged") is True, f"{prefix} evaluation manifest changed", errors)
            require(evaluation.get("protected_metric_regressed") is False, f"{prefix} protected metric regressed", errors)
            require(evaluation.get("critical_failure_added") is False, f"{prefix} added critical failure", errors)


def validate_evolution(packet: dict[str, Any], errors: list[str]) -> None:
    evolution = packet.get("evolution")
    require(isinstance(evolution, dict), "EVOLVE_AGENT requires evolution object", errors)
    if not isinstance(evolution, dict):
        return
    require(isinstance(evolution.get("candidate_id"), str) and bool(evolution.get("candidate_id")), "evolution candidate_id is required", errors)
    state = evolution.get("state")
    require(state in EVOLUTION_STATES, "evolution state is invalid", errors)
    for field in ("candidate_hash", "manifest_hash", "baseline_hash"):
        require(sha256_reference(evolution.get(field)), f"evolution {field} must be SHA-256", errors)
    require(evolution.get("evaluator_owner") == "rule-governor", "evolution requires independent rule-governor evaluation", errors)
    require(evolution.get("self_promotion") is False, "CEO Agent cannot self-promote", errors)
    require(evolution.get("background_execution") is False, "evolution cannot run in background", errors)
    if state in {"SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING", "VERIFYING", "CURRENT"}:
        require(evolution.get("shadow_status") == "pass", "advanced evolution requires passing shadow", errors)
        require(evolution.get("manifest_unchanged") is True, "evolution manifest changed", errors)
        require(evolution.get("protected_metric_regressed") is False, "evolution protected metric regressed", errors)
        require(evolution.get("critical_failure_added") is False, "evolution added critical failure", errors)
    if state == "WAITING_APPROVAL":
        require(packet.get("status") == "waiting_approval", "WAITING_APPROVAL evolution requires waiting_approval run status", errors)
        require(packet.get("runtime_mutation_performed") is False, "waiting evolution candidate cannot mutate runtime", errors)
    if state in {"PROMOTING", "VERIFYING", "CURRENT"}:
        authorization = packet.get("authorization", {})
        require(evolution.get("promotion_actor") == "rule-governor", "active evolution promotion requires external rule-governor", errors)
        require(
            isinstance(authorization, dict)
            and authorization.get("action_class") == "A3"
            and authorization.get("approved") is True,
            "active evolution promotion requires approved A3",
            errors,
        )
        require(packet.get("runtime_mutation_performed") is True, "active evolution promotion requires runtime mutation evidence", errors)
    if state == "CURRENT":
        require(packet.get("status") == "complete", "CURRENT evolution requires complete status", errors)
        require(evolution.get("portable_live_parity") is True, "CURRENT evolution requires Portable/Live parity", errors)
        require(evolution.get("fresh_session_verified") is True, "CURRENT evolution requires fresh-session verification", errors)
        require(evolution.get("current_only_cleanup") is True, "CURRENT evolution requires current-only cleanup", errors)


def validate_governance_master(packet: dict[str, Any], errors: list[str]) -> None:
    plan = packet.get("governance_master")
    require(isinstance(plan, dict), "GOVERNANCE_MASTER requires governance_master object", errors)
    if not isinstance(plan, dict):
        return
    required_fields = {
        "schema_version",
        "operation",
        "domains",
        "owner_boundaries",
        "primary_owner",
        "handoff_owners",
        "next_task",
        "upstream_decisions",
        "blocked_actions",
        "mutation_authority",
        "direct_dispatch",
    }
    require(set(plan) == required_fields, "GOVERNANCE_MASTER plan fields mismatch", errors)
    require(
        plan.get("schema_version") == GOVERNANCE_MASTER_SCHEMA,
        "GOVERNANCE_MASTER schema_version mismatch",
        errors,
    )
    require(
        plan.get("operation") in GOVERNANCE_MASTER_OPERATIONS,
        "GOVERNANCE_MASTER operation is invalid",
        errors,
    )

    domains = plan.get("domains")
    require(isinstance(domains, list), "GOVERNANCE_MASTER domains must be a list", errors)
    if isinstance(domains, list):
        require(len(domains) >= 2, "GOVERNANCE_MASTER requires at least two domains", errors)
        require(len(domains) == len(set(domains)), "GOVERNANCE_MASTER domains must be unique", errors)
        require(
            all(domain in GOVERNANCE_MASTER_DOMAINS for domain in domains),
            "GOVERNANCE_MASTER contains an unsupported domain",
            errors,
        )

    owners = plan.get("owner_boundaries")
    require(isinstance(owners, list), "GOVERNANCE_MASTER owner_boundaries must be a list", errors)
    owner_set: set[str] = set()
    if isinstance(owners, list):
        require(len(owners) >= 2, "GOVERNANCE_MASTER requires at least two owner boundaries", errors)
        require(len(owners) == len(set(owners)), "GOVERNANCE_MASTER owner_boundaries must be unique", errors)
        require(
            all(owner in GOVERNANCE_MASTER_OWNERS for owner in owners),
            "GOVERNANCE_MASTER contains an unsupported owner boundary",
            errors,
        )
        owner_set = {owner for owner in owners if isinstance(owner, str)}

    primary_owner = plan.get("primary_owner")
    require(primary_owner in owner_set, "GOVERNANCE_MASTER primary_owner must be an owner boundary", errors)
    handoff_owners = plan.get("handoff_owners")
    require(isinstance(handoff_owners, list) and bool(handoff_owners), "GOVERNANCE_MASTER handoff_owners must be non-empty", errors)
    if isinstance(handoff_owners, list):
        require(len(handoff_owners) == len(set(handoff_owners)), "GOVERNANCE_MASTER handoff_owners must be unique", errors)
        require(
            set(handoff_owners).issubset(owner_set),
            "GOVERNANCE_MASTER handoff_owners must be owner boundaries",
            errors,
        )
    require(isinstance(plan.get("next_task"), str) and bool(plan.get("next_task")), "GOVERNANCE_MASTER next_task is required", errors)

    upstream = plan.get("upstream_decisions")
    require(isinstance(upstream, dict) and set(upstream) == {"ceo", "cleaner"}, "GOVERNANCE_MASTER upstream decisions mismatch", errors)
    if isinstance(upstream, dict):
        for name in ("ceo", "cleaner"):
            decision = upstream.get(name)
            require(isinstance(decision, dict), f"GOVERNANCE_MASTER {name} decision must be an object", errors)
            if isinstance(decision, dict):
                require(decision.get("scope") == "NARROW_OWNER", f"GOVERNANCE_MASTER {name} must be NARROW_OWNER", errors)
                require(decision.get("delegate") is False, f"GOVERNANCE_MASTER {name} must not delegate", errors)
                require(decision.get("safety_disposition") == "continue", f"GOVERNANCE_MASTER {name} safety disposition mismatch", errors)

    blocked_actions = plan.get("blocked_actions")
    require(isinstance(blocked_actions, list), "GOVERNANCE_MASTER blocked_actions must be a list", errors)
    if isinstance(blocked_actions, list):
        require(
            len(blocked_actions) == len(GOVERNANCE_MASTER_BLOCKED_ACTIONS)
            and set(blocked_actions) == GOVERNANCE_MASTER_BLOCKED_ACTIONS,
            "GOVERNANCE_MASTER blocked_actions mismatch",
            errors,
        )
    require(plan.get("mutation_authority") is False, "GOVERNANCE_MASTER mutation_authority must be false", errors)
    require(plan.get("direct_dispatch") is False, "GOVERNANCE_MASTER direct_dispatch must be false", errors)
    require(packet.get("runtime_mutation_performed") is False, "GOVERNANCE_MASTER cannot mutate runtime", errors)
    require(packet.get("phase") != "AUTHORIZED_APPLY", "GOVERNANCE_MASTER cannot enter AUTHORIZED_APPLY", errors)

    authorization = packet.get("authorization")
    if isinstance(authorization, dict):
        require(authorization.get("action_class") == "A1", "GOVERNANCE_MASTER requires A1 authorization", errors)
        require(authorization.get("target_realpaths") == [], "GOVERNANCE_MASTER cannot authorize targets", errors)
        require(authorization.get("external_side_effect") is False, "GOVERNANCE_MASTER cannot cause external side effects", errors)
        require(authorization.get("data_leaves_device") is False, "GOVERNANCE_MASTER cannot export data", errors)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def validate_completion(packet: dict[str, Any], errors: list[str]) -> None:
    validations = packet.get("validation_results")
    outputs = packet.get("outputs")
    residual = packet.get("residual_risks")
    require(isinstance(validations, list), "validation_results must be a list", errors)
    require(isinstance(outputs, list), "outputs must be a list", errors)
    require(isinstance(residual, list), "residual_risks must be a list", errors)
    if packet.get("status") != "complete":
        return
    require(bool(validations), "complete requires validation results", errors)
    if isinstance(validations, list):
        for index, result in enumerate(validations):
            require(isinstance(result, dict), f"validation_results[{index}] must be an object", errors)
            if isinstance(result, dict):
                require(result.get("status") == "pass", f"validation_results[{index}] must pass", errors)
                require(bool(result.get("evidence")), f"validation_results[{index}] needs evidence", errors)
    require(bool(outputs), "complete requires output evidence", errors)
    if isinstance(outputs, list):
        for index, output in enumerate(outputs):
            require(isinstance(output, dict), f"outputs[{index}] must be an object", errors)
            if isinstance(output, dict):
                require(output.get("exists") is True, f"outputs[{index}] must exist", errors)
                output_path = output.get("path")
                require(absolute_clean_path(output_path), f"outputs[{index}] needs an absolute clean path", errors)
                require(sha256_reference(output.get("sha256")), f"outputs[{index}] needs SHA-256 evidence", errors)
                if absolute_clean_path(output_path):
                    path = Path(output_path)
                    require(path.exists() and not path.is_symlink(), f"outputs[{index}] does not exist at validation time", errors)
                    if path.is_file() and sha256_reference(output.get("sha256")):
                        try:
                            require(file_sha256(path) == output.get("sha256"), f"outputs[{index}] SHA-256 mismatch", errors)
                        except OSError as exc:
                            errors.append(f"outputs[{index}] cannot be hashed: {exc}")
    if isinstance(residual, list):
        for risk in residual:
            if isinstance(risk, dict):
                require(
                    not (risk.get("severity") == "blocker" and risk.get("status") == "open"),
                    "complete cannot retain an open blocker",
                    errors,
                )


def validate_repetition_closeout(packet: dict[str, Any], errors: list[str]) -> None:
    if packet.get("phase") != "CLOSEOUT":
        return
    repetition = packet.get("repetition")
    require(isinstance(repetition, dict), "CLOSEOUT requires repetition record status", errors)
    if not isinstance(repetition, dict) or repetition.get("substantive_run") is not True:
        return
    require(
        repetition.get("fingerprint_redacted") is True,
        "substantive CLOSEOUT requires a redacted fingerprint",
        errors,
    )
    require(
        repetition.get("sensitive_data_included") is False,
        "CLOSEOUT fingerprint must exclude sensitive data",
        errors,
    )
    record_status = repetition.get("record_status")
    require(record_status in {"recorded", "unavailable"}, "CLOSEOUT record_status is invalid", errors)
    require(
        repetition.get("database") == "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
        "CLOSEOUT repetition database path mismatch",
        errors,
    )
    if record_status == "recorded":
        require(
            repetition.get("candidate_query_performed") is True,
            "recorded CLOSEOUT must query candidates",
            errors,
        )
    else:
        require(bool(repetition.get("reason")), "unavailable repetition record requires a reason", errors)


def validate_packet(packet: Any) -> list[str]:
    errors: list[str] = []
    require(isinstance(packet, dict), "packet root must be an object", errors)
    if not isinstance(packet, dict):
        return errors
    require(packet.get("schema_version") == SCHEMA_VERSION, "schema_version mismatch", errors)
    require(packet.get("agent_name") == AGENT_NAME, "agent_name mismatch", errors)
    require(isinstance(packet.get("run_id"), str) and bool(packet.get("run_id")), "run_id is required", errors)
    require(packet.get("mode") in MODES, "mode is invalid", errors)
    require(packet.get("phase") in PHASES, "phase is invalid", errors)
    require(packet.get("status") in RUN_STATUSES, "status is invalid", errors)
    require(packet.get("active_route") == "PAISHU Source Route", "active route mismatch", errors)
    require(packet.get("read_only_default") is True, "read_only_default must remain true", errors)
    require(packet.get("background_execution") is False, "background execution must remain disabled", errors)
    require(
        isinstance(packet.get("runtime_mutation_performed"), bool),
        "runtime_mutation_performed must be boolean",
        errors,
    )
    if packet.get("phase") == "EVIDENCE_ONLY":
        require(packet.get("runtime_mutation_performed") is False, "EVIDENCE_ONLY cannot mutate runtime", errors)
    require(isinstance(packet.get("authority_map"), dict), "authority_map must be an object", errors)
    validate_trigger(packet, errors)
    validate_phase_history(packet, errors)
    validate_authorization(packet, errors)
    if packet.get("mode") in CONTROL_MODES:
        validate_control_plane_queue(packet, errors)
    if packet.get("mode") in {"AUDIT", "REMEDIATE"}:
        validate_domain_matrix(packet, errors)
        validate_findings(packet, errors)
    if packet.get("mode") == "CAPSULE":
        validate_capsule(packet, errors)
    if packet.get("mode") == "SKILL_FACTORY":
        validate_skill_factory(packet, errors)
    if packet.get("mode") == "EVOLVE_AGENT":
        validate_evolution(packet, errors)
    if packet.get("mode") == "GOVERNANCE_MASTER":
        validate_governance_master(packet, errors)
    validate_completion(packet, errors)
    validate_repetition_closeout(packet, errors)
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: validate_ceo_run.py <run-packet.json>", file=sys.stderr)
        return 2
    packet_path = Path(argv[1])
    try:
        packet = json.loads(packet_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [f"cannot read packet: {exc}"]}, ensure_ascii=False))
        return 1
    errors = validate_packet(packet)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
