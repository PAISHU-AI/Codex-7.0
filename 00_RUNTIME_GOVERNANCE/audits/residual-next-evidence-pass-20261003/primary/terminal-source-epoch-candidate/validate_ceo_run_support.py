#!/usr/bin/env python3
"""Shared validation primitives for PAISHU CEO run packets."""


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



__all__ = [name for name in globals() if not name.startswith("__")]
