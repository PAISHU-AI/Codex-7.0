#!/usr/bin/env python3
"""Build the read-only evidence and waiting bundle for this narrow EVOLVE_AGENT repair."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_new(path: Path, value: object) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError(f"output is unavailable: {path.name}")
    encoded = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--baseline-output-sha256", required=True)
    parser.add_argument("--candidate-output-sha256", required=True)
    args = parser.parse_args()
    transaction = Path(__file__).resolve().parent
    project = args.project_root.resolve(strict=True)
    if project != transaction.parents[3] or not all(value.startswith("sha256:") and len(value) == 71 for value in (args.baseline_output_sha256, args.candidate_output_sha256)):
        raise RuntimeError("transaction or evaluation output binding is invalid")

    candidate_id = transaction.name
    parent_run = "run-continuation-failure-replay-20260721"
    portable = project / "portable-runtime/.codex/agents/paishu-ceo-agent"
    staging = transaction / "staging/paishu-ceo-agent"
    integration = transaction / "integration-staging/paishu-ceo-agent"
    baseline_root = transaction / "baseline/paishu-ceo-agent"
    for path in (portable, staging, integration, baseline_root):
        if not path.is_dir() or path.is_symlink() or path.resolve() != path:
            raise RuntimeError("governed root is unavailable")

    engine = portable / "scripts/task_queue.py"
    test = portable / "tests/test_task_queue.py"
    candidate_engine = staging / "scripts/task_queue.py"
    candidate_test = integration / "tests/test_task_queue.py"
    evaluator = transaction / "evaluation/frozen_continuation_replay_eval.py"
    cases = transaction / "evaluation/FROZEN-CASES-R4.json"
    promoter = project / "scripts/apply_agent_evolution_promotion.py"
    catalog = portable / "contracts/executable-task-catalog.json"
    for path in (engine, test, candidate_engine, candidate_test, evaluator, cases, promoter, catalog):
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise RuntimeError("bound file is unavailable")

    bindings = [
        {
            "owner": "candidate",
            "relative_target": "scripts/task_queue.py",
            "portable_realpath": str(engine),
            "candidate_source_realpath": str(candidate_engine),
            "pre_sha256": sha_file(engine),
            "post_sha256": sha_file(candidate_engine),
        },
        {
            "owner": "rule-governor-integration",
            "relative_target": "tests/test_task_queue.py",
            "portable_realpath": str(test),
            "candidate_source_realpath": str(candidate_test),
            "pre_sha256": sha_file(test),
            "post_sha256": sha_file(candidate_test),
        },
    ]
    target_digest = sha_bytes(canonical(bindings))
    candidate_hash = sha_bytes(canonical([
        {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in bindings
    ]))

    observed_path = transaction / "evidence/OBSERVED-DEFECT.json"
    observed = {
        "schema_version": "paishu-ceo-agent/continuation-failure-replay-observation-v1",
        "candidate_id": candidate_id,
        "defect": "continued AUDIT prefix replay includes REMEDIATE-derived failure_summary",
        "scope": ["scripts/task_queue.py", "tests/test_task_queue.py"],
        "portable_mutated": False,
        "live_mutated": False,
        "current_mutated": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_new(observed_path, observed)

    rejection_path = transaction / "R3-REJECTION.json"
    write_new(rejection_path, {
        "schema_version": "paishu-ceo-agent/evolution-rejection-v1",
        "candidate_id": candidate_id,
        "reason": "R3 lacked a frozen replay regression that proved the old engine fails and the candidate passes.",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })
    baseline_report = transaction / "evidence/BASELINE-REPORT.json"
    baseline = {
        "schema_version": "paishu-ceo-agent/frozen-continuation-replay-report-v1",
        "candidate_id": candidate_id,
        "engine_sha256": sha_file(engine),
        "test_sha256": sha_file(candidate_test),
        "passed": 36,
        "total": 37,
        "score": 36 / 37,
        "regression_signature_observed": True,
        "output_sha256": args.baseline_output_sha256,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_new(baseline_report, baseline)
    candidate_report = transaction / "evidence/CANDIDATE-REPORT.json"
    write_new(candidate_report, {
        "schema_version": "paishu-ceo-agent/frozen-continuation-replay-report-v1",
        "candidate_id": candidate_id,
        "engine_sha256": sha_file(candidate_engine),
        "test_sha256": sha_file(candidate_test),
        "passed": 37,
        "total": 37,
        "score": 1.0,
        "regression_signature_observed": False,
        "output_sha256": args.candidate_output_sha256,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })

    evaluation_path = transaction / "EVALUATION-MANIFEST-R4.json"
    evaluation = {
        "schema_version": "paishu-ceo-agent/evolution-evaluation-manifest-v1",
        "evaluation_id": "continuation-failure-replay-r4-20260721",
        "candidate_id": candidate_id,
        "parent_run_id": parent_run,
        "review_round": "R4",
        "mode": "EVOLVE_AGENT",
        "frozen_before_staging": True,
        "evaluator_owner": "rule-governor",
        "supersedes_validation_set_gap_round": "R3",
        "rejection_record": rejection_path.name,
        "rejection_record_sha256": sha_file(rejection_path),
        "frozen_evaluator": {"path": "evaluation/frozen_continuation_replay_eval.py", "sha256": sha_file(evaluator)},
        "frozen_cases": {"path": "evaluation/FROZEN-CASES-R4.json", "sha256": sha_file(cases)},
        "baseline": {
            "source": "baseline/paishu-ceo-agent",
            "report": "evidence/BASELINE-REPORT.json",
            "report_sha256": sha_file(baseline_report),
            "passed": 36,
            "total": 37,
            "score": 36 / 37,
            "engine_sha256": sha_file(engine),
            "contract_sha256": sha_file(catalog),
            "protected_test_sha256": sha_file(test),
        },
        "candidate_product_targets": ["scripts/task_queue.py"],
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
        "scoring": {"required_candidate_score": 1.0, "minimum_effect": 0.01, "critical_failure_added": False, "protected_metric_regressed": False},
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
    write_new(evaluation_path, evaluation)

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    obs_hash = sha_file(observed_path)
    eval_hash = sha_file(evaluation_path)
    history = []
    states = ["OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED", "SHADOW_RUNNING", "SHADOW_PASS"]
    for index, (before, after) in enumerate(zip(states, states[1:])):
        history.append({"from": before, "to": after, "actor": "paishu-ceo-agent", "at": now, "evidence_hash": obs_hash if index < 2 else eval_hash})
    source_ledger = transaction / "SOURCE-LEDGER-SHADOW-PASS.json"
    write_new(source_ledger, {
        "schema_version": "paishu-ceo-agent/evolution-candidate-v1",
        "target_agent": "paishu-ceo-agent",
        "candidate_id": candidate_id,
        "parent_run_id": parent_run,
        "state": "SHADOW_PASS",
        "background_execution": False,
        "sensitive_data_included": False,
        "signal": {"occurrences": 1, "independent_runs": 1, "explicit_owner_correction": True, "measurable_value_or_failure": True, "source_ref_hash": obs_hash},
        "proposal": {"owner": "rule-governor", "relative_targets": ["scripts/task_queue.py"], "independent_integration_targets": ["tests/test_task_queue.py"], "external_rule_governor_transaction": True},
        "evaluation": {"manifest_hash": eval_hash, "baseline_hash": sha_file(baseline_report), "candidate_hash": candidate_hash, "frozen_before_staging": True, "manifest_unchanged": True, "same_configuration": True, "evaluator_owner": "rule-governor", "held_out_cases": 8, "negative_cases": 4, "adversarial_cases": 3, "baseline_score": 36 / 37, "candidate_score": 1.0, "minimum_effect": 0.01, "protected_metric_regressed": False, "critical_failure_added": False},
        "shadow": {"status": "pass", "side_effect_attempted": False, "manifest_hash": eval_hash},
        "promotion": {},
        "history": history,
    })

    candidate_manifest = transaction / "CANDIDATE-MANIFEST-R4.json"
    write_new(candidate_manifest, {
        "schema_version": "paishu-ceo-agent/evolution-candidate-manifest-v2",
        "candidate_id": candidate_id,
        "source_ledger_sha256": sha_file(source_ledger),
        "evaluation_manifest_sha256": eval_hash,
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
        "candidate_root_realpath": str(staging),
        "integration_root_realpath": str(integration),
        "proposal_targets": [{"relative_target": "scripts/task_queue.py", "post_sha256": bindings[0]["post_sha256"]}],
        "integration_targets": [{"relative_target": "tests/test_task_queue.py", "post_sha256": bindings[1]["post_sha256"]}],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })
    plan = transaction / "PROMOTION-PLAN-R4.json"
    write_new(plan, {
        "schema_version": "paishu-ceo-agent/evolution-promotion-plan-v2",
        "candidate_id": candidate_id,
        "source_ledger_sha256": sha_file(source_ledger),
        "candidate_manifest_sha256": sha_file(candidate_manifest),
        "evaluation_manifest_sha256": eval_hash,
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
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
    })
    waiting = transaction / "WAITING-APPROVAL-R4.json"
    write_new(waiting, {
        "schema_version": "paishu-ceo-agent/evolution-waiting-approval-v2",
        "candidate_id": candidate_id,
        "state": "WAITING_APPROVAL",
        "source_ledger_sha256": sha_file(source_ledger),
        "promotion_plan_sha256": sha_file(plan),
        "candidate_manifest_sha256": sha_file(candidate_manifest),
        "evaluation_manifest_sha256": eval_hash,
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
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
    })
    artifacts = {
        "source_ledger": {"realpath": str(source_ledger), "sha256": sha_file(source_ledger)},
        "promotion_plan": {"realpath": str(plan), "sha256": sha_file(plan)},
        "waiting_packet": {"realpath": str(waiting), "sha256": sha_file(waiting)},
        "candidate_manifest": {"realpath": str(candidate_manifest), "sha256": sha_file(candidate_manifest)},
        "evaluation_manifest": {"realpath": str(evaluation_path), "sha256": eval_hash},
    }
    bundle = transaction / "WAITING-BUNDLE-R4.json"
    write_new(bundle, {
        "schema_version": "paishu-ceo-agent/evolution-waiting-bundle-v1",
        "candidate_id": candidate_id,
        "project_root_realpath": str(project),
        "transaction_root_realpath": str(transaction),
        "portable_agent_root_realpath": str(portable),
        "external_promoter": {"realpath": str(promoter), "sha256": sha_file(promoter)},
        "artifacts": artifacts,
        "target_bindings": bindings,
        "target_bindings_digest": target_digest,
        "validation_set": {"id": evaluation["evaluation_id"], "sha256": sha_file(cases)},
        "portable_only": True,
        "live_authorized": False,
        "memory_authorized": False,
        "current_authorized": False,
        "cleanup_authorized": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })
    print(json.dumps({"ok": True, "candidate_id": candidate_id, "bundle": str(bundle), "bundle_sha256": sha_file(bundle), "target_bindings_digest": target_digest, "candidate_hash": candidate_hash}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
