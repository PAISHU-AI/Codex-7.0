#!/usr/bin/env python3
"""Validate the host-observed smoke receipt and union-first review candidate."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


RECEIPT_SCHEMA = "paishu-governance/host-observed-multi-agent-smoke-receipt-v1"
UNION_SCHEMA = "paishu-governance/union-first-memory-review-candidate-v1"
PROPOSAL_SCHEMAS = {
    "paishu-governance/fresh-status-audit-successor-a1-proposal-v1",
    "paishu-governance/fresh-status-audit-successor-a1-proposal-v2",
}
SHA256 = re.compile(r"[0-9a-f]{64}")
AUDIT_DIR = re.compile(r"PAISHU-Codex-Global-Audit-\d{8}-\d{6}")
SUPERSEDED_PROPOSAL_SHA256 = "daa38e07e9745284bacf1ea1d5f5049f0cbf0acb48bad9e56e51aab351386f8c"


class CandidateError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CandidateError(message)


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    require(path.is_absolute() and path.is_file() and not path.is_symlink(), "input must be an absolute regular file")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "input must be an object")
    return value


def validate_receipt(path: Path, project_root: Path) -> dict[str, Any]:
    value = read_json(path)
    require(value.get("schema_version") == RECEIPT_SCHEMA, "receipt schema mismatch")
    evidence = value.get("evidence_basis", {})
    require(evidence.get("source") == "codex-collaboration-tool-results", "receipt evidence source mismatch")
    require(evidence.get("platform_native_event_export_available") is False, "receipt overclaims platform-native evidence")
    require(evidence.get("trust_boundary") == "host-observed-smoke-not-release-native-trace", "receipt trust boundary mismatch")
    require(value.get("route_handoff") == {
        "route_contract": "CEO_SCOPE_V1",
        "mode": "REMEDIATE",
        "match_reason": "cross_layer_runtime_governance_requires_ceo",
        "scope": "GLOBAL_CONTROL_PLANE",
    }, "receipt handoff drift")
    topology = value.get("topology", {})
    supports = topology.get("support_tasks")
    require(topology.get("root_task") == "/root", "receipt root task mismatch")
    require(topology.get("primary_task") == "/root/small_iteration_control_plane", "receipt primary task mismatch")
    require(isinstance(supports, list) and len(supports) == 3, "receipt support set mismatch")
    tasks = [row.get("task") for row in supports if isinstance(row, dict)]
    require(len(tasks) == len(set(tasks)) == 3, "receipt support tasks are invalid")
    require(all(task.startswith(topology["primary_task"] + "/") for task in tasks), "receipt support depth mismatch")
    require(sum(row.get("outcome") == "completed" and row.get("return_observed") is True for row in supports) == 1, "receipt successful support return mismatch")
    require(sum(row.get("outcome") == "interrupted" for row in supports) == 2, "receipt interrupted support count mismatch")
    require(topology.get("observed_peak_active_threads") == 4, "receipt peak thread count mismatch")
    require(topology.get("observed_max_depth") == 2, "receipt depth mismatch")
    event_types = {row.get("type") for row in value.get("events", []) if isinstance(row, dict)}
    required_events = {
        "primary_spawn_observed", "parallel_support_spawn_observed", "message_delivery_observed",
        "bounded_wait_timeout_observed", "support_return_observed", "controlled_interrupt_observed",
        "primary_interrupt_observed", "primary_followup_return_observed",
    }
    require(required_events.issubset(event_types), "receipt event coverage mismatch")
    assertions = value.get("assertions", {})
    for key in (
        "two_supports_concurrently_observed", "one_level_nested_fanout_observed", "message_delivery_observed",
        "bounded_wait_timeout_observed", "controlled_interrupt_observed", "successful_support_return_observed",
        "parent_interrupt_and_resume_observed",
    ):
        require(assertions.get(key) is True, f"receipt assertion failed: {key}")
    require(assertions.get("single_user_visible_final_owner") == "host_root", "receipt final owner mismatch")
    for key in (
        "mutation_authority_delegated", "platform_permission_delegated", "queue_write_observed_from_agents",
        "portable_write_observed_from_agents", "live_write_observed_from_agents", "current_write_observed_from_agents",
    ):
        require(assertions.get(key) is False, f"receipt negative assertion failed: {key}")
    require(value.get("mutation_authority") is False, "receipt unexpectedly authorizes mutation")
    limitations = set(value.get("unproven", []))
    require("platform-native event-log authenticity" in limitations, "receipt omits platform evidence limitation")
    for binding in value.get("runtime_bindings", []):
        relative = binding.get("project_relative_path")
        expected = binding.get("sha256")
        require(isinstance(relative, str) and not relative.startswith("/"), "receipt runtime binding path is invalid")
        require(SHA256.fullmatch(expected or "") is not None, "receipt runtime binding hash is invalid")
        target = (project_root / relative).resolve(strict=True)
        require(target.is_relative_to(project_root) and target.is_file() and not target.is_symlink(), "receipt runtime binding target is invalid")
        require(sha256_file(target) == expected, "receipt runtime binding drift")
    return value


def validate_union(path: Path, source_review: Path, rejected_plan: Path) -> dict[str, Any]:
    value = read_json(path)
    require(value.get("schema_version") == UNION_SCHEMA, "union review schema mismatch")
    body = dict(value)
    observed_self = body.pop("self_sha256", None)
    require(observed_self == hashlib.sha256(canonical(body)).hexdigest(), "union review self hash mismatch")
    require(value.get("source_review_sha256") == sha256_file(source_review), "union review source binding drift")
    rejected = value.get("rejected_legacy_plan", {})
    require(rejected.get("sha256") == sha256_file(rejected_plan), "union review rejected-plan binding drift")
    require(rejected.get("status") == "non_executable_candidate", "legacy plan was not rejected")
    summary = value.get("summary", {})
    require(summary.get("target_count") == 45, "union review target count mismatch")
    require(summary.get("class_totals") == {"portable_only": 30, "live_only": 11, "same_path_conflict": 4}, "union review class totals mismatch")
    require(summary.get("conflicts_blocked_from_overwrite") == 4, "union review conflict gate mismatch")
    records = value.get("records")
    require(isinstance(records, list) and len(records) == 45, "union review record set mismatch")
    require(len({row.get("target_id") for row in records if isinstance(row, dict)}) == 45, "union review target IDs mismatch")
    for row in records:
        require(isinstance(row, dict) and row.get("mutation_authority") is False, "union review record authorizes mutation")
        if row.get("difference_class") == "same_path_conflict":
            require(row.get("union_first_disposition") == "preserve_both_variants_pending_manual_merge", "conflict is not fail-closed")
            require(row.get("review_required") == "manual_merge", "conflict manual review is missing")
    authorization = value.get("authorization", {})
    require(isinstance(authorization, dict) and authorization and all(item is False for item in authorization.values()), "union review unexpectedly authorizes mutation")
    encoded = json.dumps(value, ensure_ascii=True).casefold()
    require("portable_to_live_overwrite" not in encoded and "atomic-copy-no-delete" not in encoded, "union review contains an executable overwrite")
    return value


def validate_proposal(
    path: Path,
    project_root: Path,
    receipt: Path,
    source_review: Path,
    union_review: Path,
) -> dict[str, Any]:
    value = read_json(path)
    schema = value.get("schema_version")
    require(schema in PROPOSAL_SCHEMAS, "successor proposal schema mismatch")
    if schema.endswith("-v2"):
        supersedes = value.get("supersedes")
        require(isinstance(supersedes, list) and len(supersedes) == 1, "v2 successor supersession binding mismatch")
        require(supersedes[0].get("proposal_sha256") == SUPERSEDED_PROPOSAL_SHA256, "v2 successor does not supersede the rejected proposal")
        require(supersedes[0].get("disposition") == "invalidated_before_write", "v2 successor supersession disposition mismatch")
    require(value.get("decision") == "waiting_exact_a1_confirmation", "successor proposal is not waiting for A1")
    require(value.get("user_action_class") == "A1", "successor proposal action class mismatch")
    require(value.get("operation") == "successor-from-complete-audit", "successor proposal operation mismatch")
    require(value.get("mutation_authority") is False, "successor proposal unexpectedly authorizes mutation")
    predecessor = value.get("predecessor", {})
    predecessor_path = (project_root / predecessor.get("project_relative_path", "")).resolve(strict=True)
    require(predecessor_path.is_relative_to(project_root) and predecessor_path.is_file() and not predecessor_path.is_symlink(), "successor predecessor path is invalid")
    require(sha256_file(predecessor_path) == predecessor.get("sha256"), "successor predecessor hash drift")
    predecessor_queue = read_json(predecessor_path)
    for field in ("queue_id", "revision", "state", "current_stage", "target_mode"):
        require(predecessor_queue.get(field) == predecessor.get(field), f"successor predecessor field drift: {field}")
    authority = value.get("authority_bindings", {})
    authority_paths = {
        "catalog_sha256": project_root / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json",
        "capability_registry_sha256": project_root / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json",
        "ceo_toml_sha256": project_root / "portable-runtime/.codex/agents/paishu-ceo-agent.toml",
    }
    if schema.endswith("-v2"):
        authority_paths["queue_engine_sha256"] = project_root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    for field, target in authority_paths.items():
        require(sha256_file(target) == authority.get(field), f"successor authority binding drift: {field}")
    evidence = value.get("fresh_evidence_bindings", {})
    require(evidence.get("host_observed_multi_agent_receipt_sha256") == sha256_file(receipt), "successor receipt binding drift")
    require(evidence.get("memory_source_review_sha256") == sha256_file(source_review), "successor source-review binding drift")
    require(evidence.get("union_first_review_sha256") == sha256_file(union_review), "successor union-review binding drift")
    snapshot = evidence.get("memory_snapshot", {})
    require(snapshot.get("difference_count") == 45, "successor memory snapshot count mismatch")
    require(snapshot.get("class_totals") == {"portable_only": 30, "live_only": 11, "same_path_conflict": 4}, "successor memory snapshot classes mismatch")
    successor = value.get("proposed_successor", {})
    require(successor.get("target_mode") == "AUDIT" and successor.get("post_audit_directory") is None, "successor target mode is not bounded AUDIT")
    for field in ("queue_output", "audit_directory"):
        target = Path(successor.get(field, ""))
        require(target.is_absolute() and not target.exists() and not target.is_symlink(), f"successor {field} precondition drift")
        require(target.parent.is_dir() and not target.parent.is_symlink(), f"successor {field} parent is invalid")
        require(target.resolve(strict=False).is_relative_to(project_root), f"successor {field} escapes project root")
    require(AUDIT_DIR.fullmatch(Path(successor["audit_directory"]).name) is not None, "successor audit_directory basename violates canonical AUDIT_DIR")
    exclusions = set(value.get("excluded", []))
    for required in (
        "REMEDIATE stage", "Portable memory write", "Live memory write", "Current rebuild or replacement",
        "deletion or cleanup", "Agent, route, thread-limit, or recursion-depth change",
    ):
        require(required in exclusions, f"successor exclusion missing: {required}")
    gates = value.get("gates", {})
    require(gates.get("exact_a1_confirmation_required") is True, "successor A1 gate missing")
    require(gates.get("a2_required_for_any_later_live_write") is True, "successor A2 gate missing")
    require(gates.get("expires_on_any_binding_or_snapshot_drift") is True, "successor drift expiry missing")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--union-review", type=Path, required=True)
    parser.add_argument("--source-review", type=Path, required=True)
    parser.add_argument("--rejected-plan", type=Path, required=True)
    parser.add_argument("--successor-proposal", type=Path, required=True)
    args = parser.parse_args()
    try:
        project_root = args.project_root.resolve(strict=True)
        receipt = args.receipt.resolve(strict=True)
        union = args.union_review.resolve(strict=True)
        source = args.source_review.resolve(strict=True)
        rejected = args.rejected_plan.resolve(strict=True)
        proposal = args.successor_proposal.resolve(strict=True)
        validate_receipt(receipt, project_root)
        validate_union(union, source, rejected)
        validate_proposal(proposal, project_root, receipt, source, union)
    except (OSError, ValueError, json.JSONDecodeError, CandidateError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps({
        "ok": True,
        "receipt_sha256": sha256_file(receipt),
        "union_review_sha256": sha256_file(union),
        "successor_proposal_sha256": sha256_file(proposal),
        "artifact_structure_validated": True,
        "platform_event_truth_validated": False,
        "mutation_authority": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
