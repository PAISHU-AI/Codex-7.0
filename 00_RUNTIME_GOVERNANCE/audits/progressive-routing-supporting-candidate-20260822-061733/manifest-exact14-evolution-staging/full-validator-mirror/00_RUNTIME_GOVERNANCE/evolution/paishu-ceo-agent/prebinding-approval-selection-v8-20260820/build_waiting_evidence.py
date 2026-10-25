#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
CANDIDATE_ID = "prebinding-approval-selection-v8-20260820"
PREFIX = "sha256:"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest_bytes(value):
    return PREFIX + hashlib.sha256(value).hexdigest()


def digest_file(path):
    return digest_bytes(path.read_bytes())


def write(name, value):
    (ROOT / name).write_bytes(canonical(value))


manifest_hash = digest_file(ROOT / "EVALUATION-MANIFEST.json")
cases_hash = digest_file(ROOT / "evaluation/cases.json")
promoter = PROJECT / "scripts/apply_agent_evolution_promotion.py"
promoter_hash = digest_file(promoter)
portable = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
candidate_root = ROOT / "staging/paishu-ceo-agent"
integration_root = ROOT / "integration-staging/paishu-ceo-agent"

bindings = [
    {
        "owner": "candidate",
        "relative_target": "contracts/status-audit-remediate-queue.md",
        "portable_realpath": str(portable / "contracts/status-audit-remediate-queue.md"),
        "candidate_source_realpath": str(candidate_root / "contracts/status-audit-remediate-queue.md"),
        "pre_sha256": "sha256:35ec5ed9b3d8d35076f409fa0993e612b98d2a930f0dbaf4d42eb3c3e0596c04",
        "post_sha256": "sha256:4687d42ec891931e3f0a8abb88054f2021968cfc959aafbe379a3ac47daa561a",
    },
    {
        "owner": "candidate",
        "relative_target": "scripts/task_queue.py",
        "portable_realpath": str(portable / "scripts/task_queue.py"),
        "candidate_source_realpath": str(candidate_root / "scripts/task_queue.py"),
        "pre_sha256": "sha256:0cd0a1573f56b41d7924fa3841183ca323de4609183ae7af2cc70b9b2c216996",
        "post_sha256": "sha256:dd788bf110c58120098ee95d07b46c117c96cdfdedd767594e856a3958bb70a8",
    },
    {
        "owner": "rule-governor-integration",
        "relative_target": "tests/test_task_queue.py",
        "portable_realpath": str(portable / "tests/test_task_queue.py"),
        "candidate_source_realpath": str(integration_root / "tests/test_task_queue.py"),
        "pre_sha256": "sha256:39e2c233c0bacbebf7153e613e28d159d27e453eeccab4cf039d87baba2341f5",
        "post_sha256": "sha256:99ba496a87f6e04631723ebfeb9099c1e011b9fa384506750b23731c841c2a70",
    },
]
binding_digest = digest_bytes(canonical(bindings))
candidate_hash = digest_bytes(canonical([
    {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
    for row in bindings
]))

ledger = {
    "schema_version": "paishu-ceo-agent/evolution-candidate-v1",
    "candidate_id": CANDIDATE_ID,
    "parent_run_id": "run-prebinding-approval-selection-v8-20260820",
    "target_agent": "paishu-ceo-agent",
    "state": "SHADOW_PASS",
    "background_execution": False,
    "sensitive_data_included": False,
    "signal": {
        "explicit_owner_correction": True,
        "occurrences": 1,
        "independent_runs": 1,
        "measurable_value_or_failure": True,
        "source_ref_hash": digest_file(ROOT / "R3-REJECTION.json"),
    },
    "proposal": {
        "owner": "rule-governor",
        "relative_targets": ["contracts/status-audit-remediate-queue.md", "scripts/task_queue.py"],
        "independent_integration_targets": ["tests/test_task_queue.py"],
        "external_rule_governor_transaction": True,
    },
    "evaluation": {
        "manifest_hash": manifest_hash,
        "baseline_hash": digest_file(ROOT / "evidence/BASELINE-REPORT.json"),
        "candidate_hash": candidate_hash,
        "frozen_before_staging": True,
        "manifest_unchanged": True,
        "same_configuration": True,
        "evaluator_owner": "rule-governor",
        "held_out_cases": 14,
        "negative_cases": 12,
        "adversarial_cases": 10,
        "baseline_score": 25 / 30,
        "candidate_score": 1.0,
        "minimum_effect": 4 / 30,
        "protected_metric_regressed": False,
        "critical_failure_added": False,
    },
    "shadow": {"status": "pass", "side_effect_attempted": False, "manifest_hash": manifest_hash},
    "promotion": {},
    "history": [
        {"from": before, "to": after, "actor": "paishu-ceo-agent", "at": "2026-08-20T00:00:00+00:00", "evidence_hash": manifest_hash}
        for before, after in zip(
            ["OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED", "SHADOW_RUNNING"],
            ["QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED", "SHADOW_RUNNING", "SHADOW_PASS"],
        )
    ],
}
write("LEDGER-SHADOW-PASS.json", ledger)
ledger_hash = digest_file(ROOT / "LEDGER-SHADOW-PASS.json")

candidate_manifest = {
    "schema_version": "paishu-ceo-agent/evolution-candidate-manifest-v2",
    "candidate_id": CANDIDATE_ID,
    "source_ledger_sha256": ledger_hash,
    "evaluation_manifest_sha256": manifest_hash,
    "candidate_hash": candidate_hash,
    "target_bindings_digest": binding_digest,
    "candidate_root_realpath": str(candidate_root),
    "integration_root_realpath": str(integration_root),
    "proposal_targets": [
        {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in bindings if row["owner"] == "candidate"
    ],
    "integration_targets": [
        {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in bindings if row["owner"] == "rule-governor-integration"
    ],
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("CANDIDATE-MANIFEST.json", candidate_manifest)
candidate_manifest_hash = digest_file(ROOT / "CANDIDATE-MANIFEST.json")

plan = {
    "schema_version": "paishu-ceo-agent/evolution-promotion-plan-v2",
    "candidate_id": CANDIDATE_ID,
    "source_ledger_sha256": ledger_hash,
    "candidate_manifest_sha256": candidate_manifest_hash,
    "evaluation_manifest_sha256": manifest_hash,
    "candidate_hash": candidate_hash,
    "target_bindings_digest": binding_digest,
    "target_bindings": bindings,
    "action_class": "A3",
    "portable_first": True,
    "external_promoter_required": True,
    "approval_granted": False,
    "mutation_authority": False,
    "live_sync_authorized": False,
    "memory_write_authorized": False,
    "current_rebuild_authorized": False,
    "cleanup_authorized": False,
    "compensation_scope": "exact-temporary-preimages-only",
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("PROMOTION-PLAN.json", plan)
plan_hash = digest_file(ROOT / "PROMOTION-PLAN.json")

packet = {
    "schema_version": "paishu-ceo-agent/evolution-waiting-approval-v2",
    "candidate_id": CANDIDATE_ID,
    "state": "WAITING_APPROVAL",
    "source_ledger_sha256": ledger_hash,
    "promotion_plan_sha256": plan_hash,
    "candidate_manifest_sha256": candidate_manifest_hash,
    "evaluation_manifest_sha256": manifest_hash,
    "candidate_hash": candidate_hash,
    "target_bindings_digest": binding_digest,
    "reviewer_required": "rule-governor",
    "action_class": "A3",
    "external_promoter_required": True,
    "approval_granted": False,
    "mutation_authority": False,
    "self_promotion": False,
    "portable_mutated": False,
    "live_mutated": False,
    "memories_mutated": False,
    "current_mutated": False,
    "cleanup_authorized": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("WAITING-PACKET.json", packet)
packet_hash = digest_file(ROOT / "WAITING-PACKET.json")

bundle = {
    "schema_version": "paishu-ceo-agent/evolution-waiting-bundle-v1",
    "candidate_id": CANDIDATE_ID,
    "project_root_realpath": str(PROJECT),
    "transaction_root_realpath": str(ROOT),
    "portable_agent_root_realpath": str(portable),
    "external_promoter": {"realpath": str(promoter), "sha256": promoter_hash},
    "artifacts": {
        "source_ledger": {"realpath": str(ROOT / "LEDGER-SHADOW-PASS.json"), "sha256": ledger_hash},
        "promotion_plan": {"realpath": str(ROOT / "PROMOTION-PLAN.json"), "sha256": plan_hash},
        "waiting_packet": {"realpath": str(ROOT / "WAITING-PACKET.json"), "sha256": packet_hash},
        "candidate_manifest": {"realpath": str(ROOT / "CANDIDATE-MANIFEST.json"), "sha256": candidate_manifest_hash},
        "evaluation_manifest": {"realpath": str(ROOT / "EVALUATION-MANIFEST.json"), "sha256": manifest_hash},
    },
    "target_bindings": bindings,
    "target_bindings_digest": binding_digest,
    "validation_set": {"id": "prebinding-approval-selection-v8", "sha256": cases_hash},
    "portable_only": True,
    "live_authorized": False,
    "memory_authorized": False,
    "current_authorized": False,
    "cleanup_authorized": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("WAITING-BUNDLE.json", bundle)

coverage = {
    "schema_version": "paishu/prebinding-coverage-matrix-v2",
    "cases_path": "evaluation/cases.json",
    "behavior_evaluator_path": "evaluation/test_prebinding_public_operation.py",
    "durable_test_path": "integration-staging/paishu-ceo-agent/tests/test_task_queue.py",
    "methods": {
        "test_default_still_requires_all_actionable_findings": ["default_all_actionable"],
        "test_selected_only_binding_keeps_omitted_report_only": ["selected_target_binding", "omitted_nonactionable"],
        "test_scope_partition_replay_legacy_and_authority_fail_closed": ["bad_partition", "replay", "wrong_window"],
        "test_public_packet_binding_and_fail_closed_matrix": [
            "valid_public_bind", "roundtrip_green", "stale_revision", "wrong_queue_sha", "wrong_catalog",
            "wrong_engine", "wrong_audit", "wrong_artifact", "wrong_finding_snapshot", "wrong_decision",
            "wrong_owner", "authority_flags", "packet_mode", "packet_symlink", "bad_partition", "replay",
            "wrong_window", "selected_target_binding", "omitted_nonactionable"
        ],
        "test_full_queue_roundtrip_and_failure_atomicity": ["full_queue_roundtrip", "full_queue_failure_atomicity"],
        "test_selected_approval_gate_passes_with_omitted_report_only": ["selected_approval_gate_passes", "omitted_without_phase_slices", "selected_only_approval_binding"],
        "test_selected_still_requires_phase_slice": ["selected_phase_slice_required"],
        "test_omitted_public_entrypoints_and_barrier_fail_closed": ["omitted_public_entrypoints_rejected", "selected_only_apply_barrier"],
        "test_post_audit_preserves_omitted_evidence": ["post_audit_preserves_omitted_evidence"],
        "test_default_and_tampered_scope_fail_closed": ["legacy_default_and_tamper_fail_closed"],
    },
    "all_cases": json.loads((ROOT / "evaluation/cases.json").read_text())["cases"],
    "coverage_complete": True,
    "note": "Ten durable methods cover thirty cases. The eight new approval-selection cases use full Queue fixtures, public approval/claim/execute entrypoints, real validation and atomic writes, with only fixed inert handler builders substituted for unrelated audit commands.",
}
write("COVERAGE-MATRIX.json", coverage)

print(json.dumps({
    "manifest_hash": manifest_hash,
    "candidate_hash": candidate_hash,
    "target_bindings_digest": binding_digest,
    "ledger_hash": ledger_hash,
    "candidate_manifest_hash": candidate_manifest_hash,
    "plan_hash": plan_hash,
    "packet_hash": packet_hash,
    "bundle_hash": digest_file(ROOT / "WAITING-BUNDLE.json"),
}, indent=2))
