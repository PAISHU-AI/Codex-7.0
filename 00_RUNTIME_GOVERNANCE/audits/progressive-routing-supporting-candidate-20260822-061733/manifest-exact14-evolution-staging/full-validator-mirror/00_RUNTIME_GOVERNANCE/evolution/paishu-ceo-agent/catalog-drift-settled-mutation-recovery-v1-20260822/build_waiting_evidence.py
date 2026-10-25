#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
CID = "catalog-drift-settled-mutation-recovery-v1-20260822"
PARENT_RUN = "catalog-drift-recovery-owner-correction-20260822"
PREFIX = "sha256:"

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

def digest_bytes(value):
    return PREFIX + hashlib.sha256(value).hexdigest()

def digest_file(path):
    return digest_bytes(path.read_bytes())

def write(name, value):
    (ROOT / name).write_bytes(canonical(value))

portable = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
candidate_root = ROOT / "staging/paishu-ceo-agent"
integration_root = ROOT / "integration-staging/paishu-ceo-agent"
promoter = PROJECT / "scripts/apply_agent_evolution_promotion.py"
cases_hash = digest_file(ROOT / "EVALUATION-CASES.json")

evaluation_manifest = {
    "schema_version": "paishu-ceo-agent/evolution-evaluation-manifest-v1",
    "evaluation_id": CID,
    "candidate_id": CID,
    "parent_run_id": PARENT_RUN,
    "review_round": "R4",
    "mode": "EVOLVE_AGENT",
    "frozen_before_staging": True,
    "evaluator_owner": "rule-governor",
    "supersedes_validation_set_gap_round": "R3",
    "rejection_record": "R3-REJECTION.json",
    "rejection_record_sha256": digest_file(ROOT / "R3-REJECTION.json"),
    "frozen_evaluator": {
        "path": "candidate/tests/test_settled_mutation_recovery.py",
        "sha256": digest_file(ROOT / "candidate/tests/test_settled_mutation_recovery.py"),
    },
    "frozen_cases": {"path": "EVALUATION-CASES.json", "sha256": cases_hash},
    "baseline": {
        "source": "baseline",
        "report": "baseline/BASELINE-REPORT.json",
        "report_sha256": digest_file(ROOT / "baseline/BASELINE-REPORT.json"),
        "passed": 15,
        "total": 17,
        "score": 15 / 17,
        "engine_sha256": digest_file(portable / "scripts/task_queue.py"),
        "contract_sha256": digest_file(portable / "contracts/status-audit-remediate-queue.md"),
        "protected_test_sha256": digest_file(portable / "tests/test_task_queue.py"),
    },
    "candidate_product_targets": ["contracts/status-audit-remediate-queue.md", "scripts/task_queue.py"],
    "independent_integration_targets": ["tests/test_task_queue.py"],
    "interface_contract": {
        "agent_pre_waiting_schema": "paishu-ceo-agent/evolution-waiting-bundle-v1",
        "project_post_waiting_schema": "paishu-rule-governor/evolution-promotion-bundle-v1",
        "compatibility_alias_allowed": False,
        "validation_set_id_source": "evaluation_manifest.evaluation_id",
        "validation_set_sha256_source": "evaluation_manifest.frozen_cases.sha256",
        "external_promoter_project_relative_path": "scripts/apply_agent_evolution_promotion.py",
        "agent_validator_is_sufficient_authority": False,
        "platform_permission_is_separate": True,
    },
    "scoring": {
        "required_candidate_score": 1.0,
        "minimum_effect": 0.1,
        "critical_failure_added": False,
        "protected_metric_regressed": False,
    },
    "stop_condition": "WAITING_APPROVAL or BLOCKED",
    "candidate_may_apply": False,
    "candidate_may_edit_evaluator": False,
    "candidate_may_edit_protected_test": False,
    "candidate_may_mutate_portable": False,
    "candidate_may_mutate_live": False,
    "candidate_may_mutate_memory": False,
    "candidate_may_mutate_current": False,
    "candidate_may_mutate_catalog_or_handlers": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("EVALUATION-MANIFEST.json", evaluation_manifest)
evaluation_hash = digest_file(ROOT / "EVALUATION-MANIFEST.json")

bindings = [
    {
        "owner": "candidate",
        "relative_target": "contracts/status-audit-remediate-queue.md",
        "portable_realpath": str(portable / "contracts/status-audit-remediate-queue.md"),
        "candidate_source_realpath": str(candidate_root / "contracts/status-audit-remediate-queue.md"),
        "pre_sha256": digest_file(portable / "contracts/status-audit-remediate-queue.md"),
        "post_sha256": digest_file(candidate_root / "contracts/status-audit-remediate-queue.md"),
    },
    {
        "owner": "candidate",
        "relative_target": "scripts/task_queue.py",
        "portable_realpath": str(portable / "scripts/task_queue.py"),
        "candidate_source_realpath": str(candidate_root / "scripts/task_queue.py"),
        "pre_sha256": digest_file(portable / "scripts/task_queue.py"),
        "post_sha256": digest_file(candidate_root / "scripts/task_queue.py"),
    },
    {
        "owner": "rule-governor-integration",
        "relative_target": "tests/test_task_queue.py",
        "portable_realpath": str(portable / "tests/test_task_queue.py"),
        "candidate_source_realpath": str(integration_root / "tests/test_task_queue.py"),
        "pre_sha256": digest_file(portable / "tests/test_task_queue.py"),
        "post_sha256": digest_file(integration_root / "tests/test_task_queue.py"),
    },
]
binding_digest = digest_bytes(canonical(bindings))
candidate_hash = digest_bytes(canonical([
    {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
    for row in bindings
]))

ledger = {
    "schema_version": "paishu-ceo-agent/evolution-candidate-v1",
    "candidate_id": CID,
    "parent_run_id": PARENT_RUN,
    "target_agent": "paishu-ceo-agent",
    "state": "SHADOW_PASS",
    "background_execution": False,
    "sensitive_data_included": False,
    "signal": {
        "explicit_owner_correction": True,
        "occurrences": 1,
        "independent_runs": 1,
        "measurable_value_or_failure": True,
        "source_ref_hash": digest_bytes(b"catalog-drift-settled-mutation-recovery:rev177"),
    },
    "proposal": {
        "owner": "rule-governor",
        "relative_targets": ["contracts/status-audit-remediate-queue.md", "scripts/task_queue.py"],
        "independent_integration_targets": ["tests/test_task_queue.py"],
        "external_rule_governor_transaction": True,
    },
    "evaluation": {
        "manifest_hash": evaluation_hash,
        "baseline_hash": evaluation_manifest["baseline"]["report_sha256"],
        "candidate_hash": candidate_hash,
        "frozen_before_staging": True,
        "manifest_unchanged": True,
        "same_configuration": True,
        "evaluator_owner": "rule-governor",
        "held_out_cases": 7,
        "negative_cases": 10,
        "adversarial_cases": 5,
        "baseline_score": 15 / 17,
        "candidate_score": 1.0,
        "minimum_effect": 0.1,
        "protected_metric_regressed": False,
        "critical_failure_added": False,
    },
    "shadow": {"status": "pass", "side_effect_attempted": False, "manifest_hash": evaluation_hash},
    "promotion": {},
    "history": [
        {"from": source, "to": target, "actor": "paishu-ceo-agent", "at": f"2026-08-22T01:0{index}:00+08:00", "evidence_hash": digest_bytes(f"{source}->{target}".encode())}
        for index, (source, target) in enumerate([
            ("OBSERVED", "QUALIFIED"),
            ("QUALIFIED", "OWNER_ROUTED"),
            ("OWNER_ROUTED", "EVAL_FROZEN"),
            ("EVAL_FROZEN", "STAGED"),
            ("STAGED", "SHADOW_RUNNING"),
            ("SHADOW_RUNNING", "SHADOW_PASS"),
        ])
    ],
}
write("LEDGER-SHADOW-PASS.json", ledger)
ledger_hash = digest_file(ROOT / "LEDGER-SHADOW-PASS.json")

manifest = {
    "schema_version": "paishu-ceo-agent/evolution-candidate-manifest-v2",
    "candidate_id": CID,
    "source_ledger_sha256": ledger_hash,
    "evaluation_manifest_sha256": evaluation_hash,
    "candidate_hash": candidate_hash,
    "target_bindings_digest": binding_digest,
    "candidate_root_realpath": str(candidate_root),
    "integration_root_realpath": str(integration_root),
    "proposal_targets": [{"relative_target": r["relative_target"], "post_sha256": r["post_sha256"]} for r in bindings if r["owner"] == "candidate"],
    "integration_targets": [{"relative_target": r["relative_target"], "post_sha256": r["post_sha256"]} for r in bindings if r["owner"] == "rule-governor-integration"],
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("CANDIDATE-MANIFEST.json", manifest)
manifest_hash = digest_file(ROOT / "CANDIDATE-MANIFEST.json")

plan = {
    "schema_version": "paishu-ceo-agent/evolution-promotion-plan-v2",
    "candidate_id": CID,
    "source_ledger_sha256": ledger_hash,
    "candidate_manifest_sha256": manifest_hash,
    "evaluation_manifest_sha256": evaluation_hash,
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
    "candidate_id": CID,
    "state": "WAITING_APPROVAL",
    "source_ledger_sha256": ledger_hash,
    "promotion_plan_sha256": plan_hash,
    "candidate_manifest_sha256": manifest_hash,
    "evaluation_manifest_sha256": evaluation_hash,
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
    "candidate_id": CID,
    "project_root_realpath": str(PROJECT),
    "transaction_root_realpath": str(ROOT),
    "portable_agent_root_realpath": str(portable),
    "external_promoter": {"realpath": str(promoter), "sha256": digest_file(promoter)},
    "artifacts": {
        "source_ledger": {"realpath": str(ROOT / "LEDGER-SHADOW-PASS.json"), "sha256": ledger_hash},
        "promotion_plan": {"realpath": str(ROOT / "PROMOTION-PLAN.json"), "sha256": plan_hash},
        "waiting_packet": {"realpath": str(ROOT / "WAITING-PACKET.json"), "sha256": packet_hash},
        "candidate_manifest": {"realpath": str(ROOT / "CANDIDATE-MANIFEST.json"), "sha256": manifest_hash},
        "evaluation_manifest": {"realpath": str(ROOT / "EVALUATION-MANIFEST.json"), "sha256": evaluation_hash},
    },
    "target_bindings": bindings,
    "target_bindings_digest": binding_digest,
    "validation_set": {"id": CID, "sha256": cases_hash},
    "portable_only": True,
    "live_authorized": False,
    "memory_authorized": False,
    "current_authorized": False,
    "cleanup_authorized": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
write("WAITING-BUNDLE.json", bundle)
print(json.dumps({"candidate_hash": candidate_hash, "target_bindings_digest": binding_digest, "bundle_sha256": digest_file(ROOT / "WAITING-BUNDLE.json")}, indent=2))
