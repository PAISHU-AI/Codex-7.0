from __future__ import annotations

import fcntl
import importlib.util
import json
import os
import shutil
import stat
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest


SCRIPT = Path(os.environ.get(
    "PAISHU_PROMOTER_UNDER_TEST",
    str(Path(__file__).resolve().parents[1] / "scripts/apply_agent_evolution_promotion.py"),
)).resolve()
SPEC = importlib.util.spec_from_file_location("apply_agent_evolution_promotion", SCRIPT)
assert SPEC and SPEC.loader
promotion = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = promotion
SPEC.loader.exec_module(promotion)


def canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    import hashlib

    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_json(path: Path, value: Any, mode: int = 0o644) -> None:
    path.write_bytes(json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8") + b"\n")
    path.chmod(mode)


@dataclass
class Fixture:
    project: Path
    context: Any
    transaction: Path
    portable: Path
    bundle_path: Path
    authorization_path: Path
    receipt_path: Path
    bundle: dict[str, Any]
    artifacts: dict[str, Path]
    targets: list[Path]
    sources: list[Path]
    protected: list[Path]


def _artifact_hashes(fixture: Fixture) -> dict[str, str]:
    return {name: sha_file(path) for name, path in fixture.artifacts.items()}


def reseal(fixture: Fixture) -> None:
    hashes = _artifact_hashes(fixture)
    fixture.bundle["artifacts"] = {
        name: {"realpath": str(fixture.artifacts[name]), "sha256": hashes[name]}
        for name in promotion.ARTIFACT_NAMES
    }
    fixture.bundle["target_bindings_digest"] = sha_bytes(
        canonical(fixture.bundle["target_bindings"]),
    )
    without = {key: value for key, value in fixture.bundle.items() if key != "bundle_sha256"}
    fixture.bundle["bundle_sha256"] = sha_bytes(canonical(without))
    write_json(fixture.bundle_path, fixture.bundle)
    authorization = {
        "schema_version": promotion.AUTHORIZATION_SCHEMA,
        "approved": True,
        "action_class": "A3",
        "candidate_id": fixture.bundle["candidate_id"],
        "bundle_sha256": fixture.bundle["bundle_sha256"],
        "executor_sha256": fixture.bundle["executor_sha256"],
        "target_bindings_digest": fixture.bundle["target_bindings_digest"],
        "portable_only": True,
        "live": False,
        "memory": False,
        "current": False,
        "cleanup": False,
        "approval_is_identity_authentication": False,
        "platform_permission_granted_by_approval": False,
    }
    write_json(fixture.authorization_path, authorization, 0o600)


@pytest.fixture
def governed(tmp_path: Path) -> Fixture:
    project = tmp_path.resolve() / "project"
    portable = project / "portable-runtime/.codex/agents/paishu-ceo-agent"
    evolution = project / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent"
    state = project / "00_RUNTIME_GOVERNANCE/state"
    transaction = evolution / "candidate-transaction-0001"
    for path in (
        portable / "contracts",
        portable / "tests",
        project / "portable-runtime/.codex/memories",
        project / "PAISHU-Codex-Current",
        project / "live-sentinel",
        project / "00_RUNTIME_GOVERNANCE/queues",
        state,
        transaction / "staging/paishu-ceo-agent/contracts",
        transaction / "integration-staging/paishu-ceo-agent/tests",
    ):
        path.mkdir(parents=True, exist_ok=True)

    targets = [portable / "contracts/a.md", portable / "tests/test_a.py"]
    sources = [
        transaction / "staging/paishu-ceo-agent/contracts/a.md",
        transaction / "integration-staging/paishu-ceo-agent/tests/test_a.py",
    ]
    pre = [b"old contract\n", b"old test\n"]
    post = [b"new contract\n", b"new test\n"]
    for target, payload in zip(targets, pre, strict=True):
        target.write_bytes(payload)
        target.chmod(0o644)
    for source, payload in zip(sources, post, strict=True):
        source.write_bytes(payload)
        source.chmod(0o644)

    bindings = []
    for owner, relative, target, source in (
        ("candidate", "contracts/a.md", targets[0], sources[0]),
        ("rule-governor-integration", "tests/test_a.py", targets[1], sources[1]),
    ):
        bindings.append({
            "owner": owner,
            "relative_target": relative,
            "portable_realpath": str(target),
            "candidate_source_realpath": str(source),
            "pre_sha256": sha_file(target),
            "pre_size": target.stat().st_size,
            "pre_mode": stat.S_IMODE(target.stat().st_mode),
            "post_sha256": sha_file(source),
            "post_size": source.stat().st_size,
            "post_mode": stat.S_IMODE(source.stat().st_mode),
        })

    artifacts = {
        "waiting": transaction / "WAITING-BUNDLE.json",
        "plan": transaction / "PLAN.json",
        "candidate": transaction / "CANDIDATE.json",
        "evaluation": transaction / "EVALUATION.json",
        "waiting_ledger": transaction / "LEDGER-WAITING.json",
    }
    source_ledger_path = transaction / "LEDGER-SHADOW-PASS.json"
    waiting_packet_path = transaction / "WAITING-PACKET.json"
    candidate_id = transaction.name
    frozen_cases_path = transaction / "evaluation/FROZEN-CASES.json"
    frozen_evaluator_path = transaction / "evaluation/frozen_evaluator.py"
    frozen_cases_path.parent.mkdir(parents=True)
    frozen_cases_path.write_bytes(b'{"cases":["portable-only","compensated-recovery"]}\n')
    frozen_evaluator_path.write_bytes(b'raise SystemExit("frozen evaluator fixture")\n')
    rejection_path = transaction / "RULE-GOVERNOR-REJECTION-R3.json"
    rejection_path.write_bytes(b'{"round":"R3","status":"rejected"}\n')
    baseline_source = transaction / "baseline/paishu-ceo-agent"
    baseline_source.mkdir(parents=True)
    baseline_report = transaction / "evidence/BASELINE-REPORT-R4.json"
    baseline_report.parent.mkdir(parents=True)
    baseline_report.write_bytes(b'{"passed":2,"total":24}\n')
    product_targets = [bindings[0]["relative_target"]]
    integration_targets = [bindings[1]["relative_target"]]
    write_json(artifacts["evaluation"], {
        "schema_version": "paishu-ceo-agent/evolution-evaluation-manifest-v1",
        "evaluation_id": "frozen-validation-set-0001",
        "candidate_id": candidate_id,
        "parent_run_id": "run-20260720-test-promoter",
        "review_round": "R4",
        "mode": "EVOLVE_AGENT",
        "frozen_before_staging": True,
        "evaluator_owner": "rule-governor",
        "supersedes_validation_set_gap_round": "R3",
        "rejection_record": "RULE-GOVERNOR-REJECTION-R3.json",
        "rejection_record_sha256": sha_file(rejection_path),
        "frozen_evaluator": {
            "path": "evaluation/frozen_evaluator.py",
            "sha256": sha_file(frozen_evaluator_path),
        },
        "frozen_cases": {
            "path": "evaluation/FROZEN-CASES.json",
            "sha256": sha_file(frozen_cases_path),
        },
        "baseline": {
            "source": "baseline/paishu-ceo-agent",
            "report": "evidence/BASELINE-REPORT-R4.json",
            "report_sha256": sha_file(baseline_report),
            "passed": 2,
            "total": 24,
            "score": 2 / 24,
            "engine_sha256": "sha256:" + "1" * 64,
            "contract_sha256": "sha256:" + "2" * 64,
            "protected_test_sha256": "sha256:" + "3" * 64,
        },
        "candidate_product_targets": product_targets,
        "independent_integration_targets": integration_targets,
        "interface_contract": {
            "agent_pre_waiting_schema": promotion.WAITING_BUNDLE_SCHEMA,
            "project_post_waiting_schema": promotion.BUNDLE_SCHEMA,
            "compatibility_alias_allowed": False,
            "validation_set_id_source": "evaluation_manifest.evaluation_id",
            "validation_set_sha256_source": "evaluation_manifest.frozen_cases.sha256",
            "external_promoter_project_relative_path": "scripts/apply_agent_evolution_promotion.py",
            "agent_validator_is_sufficient_authority": False,
            "platform_permission_is_separate": True,
        },
        "scoring": {
            "required_candidate_score": 1.0,
            "minimum_effect": 0.01,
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
    })
    waiting_targets = [
        {field: row[field] for field in promotion.WAITING_TARGET_FIELDS}
        for row in bindings
    ]
    candidate_hash_rows = [
        {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in waiting_targets
    ]
    candidate_hash = sha_bytes(canonical(candidate_hash_rows))
    target_digest = sha_bytes(canonical(waiting_targets))
    lineage = [
        "OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
        "SHADOW_RUNNING", "SHADOW_PASS",
    ]
    source_history = [
        {
            "from": source_state,
            "to": destination_state,
            "actor": "paishu-ceo-agent",
            "at": f"2026-07-20T00:00:0{index}+00:00",
            "evidence_hash": "sha256:" + str(index + 4) * 64,
        }
        for index, (source_state, destination_state) in enumerate(
            zip(lineage, lineage[1:]),
        )
    ]
    source_ledger = {
        "schema_version": promotion.AGENT_CANDIDATE_SCHEMA,
        "target_agent": "paishu-ceo-agent",
        "candidate_id": candidate_id,
        "parent_run_id": "run-20260720-test-promoter",
        "state": "SHADOW_PASS",
        "background_execution": False,
        "sensitive_data_included": False,
        "signal": {
            "occurrences": 1,
            "independent_runs": 1,
            "explicit_owner_correction": True,
            "measurable_value_or_failure": True,
            "source_ref_hash": "sha256:" + "4" * 64,
        },
        "proposal": {
            "owner": "rule-governor",
            "relative_targets": product_targets,
            "independent_integration_targets": integration_targets,
            "external_rule_governor_transaction": True,
        },
        "evaluation": {
            "manifest_hash": sha_file(artifacts["evaluation"]),
            "baseline_hash": sha_file(baseline_report),
            "candidate_hash": candidate_hash,
            "frozen_before_staging": True,
            "manifest_unchanged": True,
            "same_configuration": True,
            "evaluator_owner": "rule-governor",
            "held_out_cases": 10,
            "negative_cases": 12,
            "adversarial_cases": 7,
            "baseline_score": 2 / 24,
            "candidate_score": 1.0,
            "minimum_effect": 0.01,
            "critical_failure_added": False,
            "protected_metric_regressed": False,
        },
        "shadow": {
            "status": "pass",
            "side_effect_attempted": False,
            "manifest_hash": sha_file(artifacts["evaluation"]),
        },
        "promotion": {},
        "history": source_history,
    }
    write_json(source_ledger_path, source_ledger)
    write_json(artifacts["candidate"], {
        "schema_version": promotion.CANDIDATE_MANIFEST_SCHEMA,
        "candidate_id": candidate_id,
        "source_ledger_sha256": sha_file(source_ledger_path),
        "evaluation_manifest_sha256": sha_file(artifacts["evaluation"]),
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
        "candidate_root_realpath": str(transaction / "staging/paishu-ceo-agent"),
        "integration_root_realpath": str(transaction / "integration-staging/paishu-ceo-agent"),
        "proposal_targets": [{
            "relative_target": bindings[0]["relative_target"],
            "post_sha256": bindings[0]["post_sha256"],
        }],
        "integration_targets": [{
            "relative_target": bindings[1]["relative_target"],
            "post_sha256": bindings[1]["post_sha256"],
        }],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })
    write_json(artifacts["plan"], {
        "schema_version": promotion.PROMOTION_PLAN_SCHEMA,
        "candidate_id": candidate_id,
        "source_ledger_sha256": sha_file(source_ledger_path),
        "candidate_manifest_sha256": sha_file(artifacts["candidate"]),
        "evaluation_manifest_sha256": sha_file(artifacts["evaluation"]),
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
        "target_bindings": waiting_targets,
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
    write_json(waiting_packet_path, {
        "schema_version": promotion.WAITING_PACKET_SCHEMA,
        "candidate_id": candidate_id,
        "state": "WAITING_APPROVAL",
        "source_ledger_sha256": sha_file(source_ledger_path),
        "promotion_plan_sha256": sha_file(artifacts["plan"]),
        "candidate_manifest_sha256": sha_file(artifacts["candidate"]),
        "evaluation_manifest_sha256": sha_file(artifacts["evaluation"]),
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
    validation_set_sha = sha_file(frozen_cases_path)
    write_json(artifacts["waiting"], {
        "schema_version": promotion.WAITING_BUNDLE_SCHEMA,
        "candidate_id": candidate_id,
        "project_root_realpath": str(project),
        "transaction_root_realpath": str(transaction),
        "portable_agent_root_realpath": str(portable),
        "external_promoter": {"realpath": str(SCRIPT), "sha256": sha_file(SCRIPT)},
        "artifacts": {
            "source_ledger": {"realpath": str(source_ledger_path), "sha256": sha_file(source_ledger_path)},
            "promotion_plan": {"realpath": str(artifacts["plan"]), "sha256": sha_file(artifacts["plan"])},
            "waiting_packet": {"realpath": str(waiting_packet_path), "sha256": sha_file(waiting_packet_path)},
            "candidate_manifest": {"realpath": str(artifacts["candidate"]), "sha256": sha_file(artifacts["candidate"])},
            "evaluation_manifest": {"realpath": str(artifacts["evaluation"]), "sha256": sha_file(artifacts["evaluation"])},
        },
        "target_bindings": waiting_targets,
        "target_bindings_digest": target_digest,
        "validation_set": {"id": "frozen-validation-set-0001", "sha256": validation_set_sha},
        "portable_only": True,
        "live_authorized": False,
        "memory_authorized": False,
        "current_authorized": False,
        "cleanup_authorized": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    })
    waiting_ledger = json.loads(json.dumps(source_ledger))
    waiting_ledger["state"] = "WAITING_APPROVAL"
    waiting_ledger["promotion"] = {
        "bundle_schema": promotion.WAITING_BUNDLE_SCHEMA,
        "bundle_sha256": sha_file(artifacts["waiting"]),
        "promotion_plan_sha256": sha_file(artifacts["plan"]),
        "candidate_manifest_sha256": sha_file(artifacts["candidate"]),
        "evaluation_manifest_sha256": sha_file(artifacts["evaluation"]),
        "candidate_hash": candidate_hash,
        "target_bindings_digest": target_digest,
        "external_promoter_sha256": sha_file(SCRIPT),
        "approval_required": True,
        "approved": False,
        "mutation_authority": False,
        "external_promoter_required": True,
    }
    waiting_ledger["history"] = [*source_history, {
        "from": "SHADOW_PASS",
        "to": "WAITING_APPROVAL",
        "actor": "paishu-ceo-agent",
        "at": "2026-07-20T00:00:00+00:00",
        "evidence_hash": sha_file(artifacts["waiting"]),
    }]
    write_json(artifacts["waiting_ledger"], waiting_ledger)

    context = promotion.ProjectContext(
        executor=SCRIPT,
        project_root=project,
        portable_agent_root=portable,
        evolution_root=evolution,
        state_root=state,
        lock_path=state / ".agent-evolution-promotion.lock",
    )
    bundle_path = transaction / "BUNDLE.json"
    authorization_path = transaction / "AUTHORIZATION.json"
    receipt_path = transaction / "RECEIPT.json"
    bundle = {
        "schema_version": promotion.BUNDLE_SCHEMA,
        "candidate_id": candidate_id,
        "transaction_root": str(transaction),
        "portable_agent_root": str(portable),
        "executor_sha256": sha_file(SCRIPT),
        "artifacts": {},
        "target_bindings": bindings,
        "target_bindings_digest": "",
        "validation_set_id": "frozen-validation-set-0001",
        "validation_set_sha256": validation_set_sha,
        "portable_only": True,
        "live": False,
        "memory": False,
        "current": False,
        "bundle_sha256": "",
    }
    protected = [
        project / "portable-runtime/.codex/memories/memory.md",
        project / "PAISHU-Codex-Current/current.txt",
        project / "live-sentinel/live.txt",
        project / "00_RUNTIME_GOVERNANCE/queues/history.json",
    ]
    for index, path in enumerate(protected):
        path.write_text(f"protected-{index}\n")
    fixture = Fixture(
        project=project,
        context=context,
        transaction=transaction,
        portable=portable,
        bundle_path=bundle_path,
        authorization_path=authorization_path,
        receipt_path=receipt_path,
        bundle=bundle,
        artifacts=artifacts,
        targets=targets,
        sources=sources,
        protected=protected,
    )
    reseal(fixture)
    return fixture


def snapshots(paths: list[Path]) -> dict[str, tuple[bytes, int]]:
    return {str(path): (path.read_bytes(), stat.S_IMODE(path.stat().st_mode)) for path in paths}


def assert_prestate(fixture: Fixture) -> None:
    for row in fixture.bundle["target_bindings"]:
        target = Path(row["portable_realpath"])
        assert sha_file(target) == row["pre_sha256"]
        assert target.stat().st_size == row["pre_size"]
        assert stat.S_IMODE(target.stat().st_mode) == row["pre_mode"]



def prepare_only(governed: Fixture) -> dict[str, Any]:
    bundle, _ = promotion.load_bundle(governed.bundle_path, governed.context, target_expectation="pre")
    _auth, auth_data = promotion.load_authorization(governed.authorization_path, bundle)
    return promotion._prepare(
        governed.context, governed.bundle_path, bundle, governed.authorization_path,
        auth_data, governed.receipt_path,
    )


def _noop_row(tmp_path: Path) -> tuple[dict[str, Any], Path]:
    tmp_path.mkdir(parents=True, exist_ok=True)
    payload = b"already promoted bytes\n"
    target = tmp_path / "target.md"
    source = tmp_path / "source.md"
    temp = tmp_path / ".paishu-promote-bound-0000.tmp"
    preimage = tmp_path / "preimage-0000.bin"
    for path, mode in ((target, 0o644), (source, 0o644), (temp, 0o600), (preimage, 0o600)):
        path.write_bytes(payload)
        path.chmod(mode)
    row = {
        "owner": "candidate",
        "relative_target": "contracts/noop.md",
        "portable_realpath": str(target),
        "candidate_source_realpath": str(source),
        "pre_sha256": sha_file(target),
        "pre_size": len(payload),
        "pre_mode": 0o644,
        "post_sha256": sha_file(source),
        "post_size": len(payload),
        "post_mode": 0o644,
        "temp_realpath": str(temp),
        "preimage_realpath": str(preimage),
        "phase": "APPLIED",
    }
    return row, temp

