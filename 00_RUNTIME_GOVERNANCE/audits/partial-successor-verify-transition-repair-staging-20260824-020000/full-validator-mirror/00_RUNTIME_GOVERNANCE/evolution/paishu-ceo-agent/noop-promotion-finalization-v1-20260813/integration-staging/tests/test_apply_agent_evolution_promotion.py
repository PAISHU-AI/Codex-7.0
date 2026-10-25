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


def test_legal_inspect_apply_verify_is_portable_only(governed: Fixture) -> None:
    protected_before = snapshots(governed.protected)
    inspected = promotion.inspect(governed.bundle_path, context=governed.context)
    assert inspected["ok"] and not inspected["mutation_performed"]
    result = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    verified = promotion.verify(governed.receipt_path, context=governed.context)
    assert verified["ok"] and verified["arbitrary_argv_executed"] is False
    repeated = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert repeated["status"] == "ALREADY_APPLIED" and not repeated["mutation_performed"]
    assert snapshots(governed.protected) == protected_before
    for row in governed.bundle["target_bindings"]:
        assert promotion._target_matches(row, "post")
    receipt = json.loads(governed.receipt_path.read_text())
    assert stat.S_IMODE(governed.receipt_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(Path(receipt["prepared_manifest_realpath"]).stat().st_mode) == 0o600
    for row in receipt["targets"]:
        assert stat.S_IMODE(Path(row["preimage_realpath"]).stat().st_mode) == 0o600


def test_prepare_derives_and_atomically_publishes_the_outer_bundle(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    protected_before = snapshots([*governed.targets, *governed.protected])
    result = promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    assert result["ok"] and result["portable_mutation_performed"] is False
    assert result["approval_created"] is False and result["receipt_created"] is False
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    inspected = promotion.inspect(output, context=governed.context)
    assert inspected["ok"] and inspected["bundle_sha256"] == result["bundle_sha256"]
    assert snapshots([*governed.targets, *governed.protected]) == protected_before


def test_prepare_rejects_duplicate_output_without_replacing_it(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    before = output.read_bytes()
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert caught.value.code == "OUTPUT_EXISTS"
    assert output.read_bytes() == before


def test_prepare_rejects_inner_waiting_ledger_mismatch_without_output(governed: Fixture) -> None:
    ledger = json.loads(governed.artifacts["waiting_ledger"].read_text())
    ledger["promotion"]["bundle_sha256"] = "sha256:" + "0" * 64
    write_json(governed.artifacts["waiting_ledger"], ledger)
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


@pytest.mark.parametrize("drift", ["target", "source"])
def test_prepare_target_or_source_drift_leaves_no_output(
    governed: Fixture, drift: str,
) -> None:
    path = governed.targets[0] if drift == "target" else governed.sources[0]
    path.write_bytes(b"drift before prepare\n")
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


@pytest.mark.parametrize("tamper", ["executor", "old_schema", "extra_field"])
def test_prepare_rejects_executor_or_schema_contract_drift_without_output(
    governed: Fixture, tamper: str,
) -> None:
    waiting = json.loads(governed.artifacts["waiting"].read_text())
    if tamper == "executor":
        waiting["external_promoter"]["sha256"] = "sha256:" + "0" * 64
    elif tamper == "old_schema":
        waiting["schema_version"] = "paishu-rule-governor/evolution-promotion-bundle-v1"
    else:
        waiting["command"] = ["sh", "-c", "forbidden"]
    write_json(governed.artifacts["waiting"], waiting)
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_rejects_missing_and_symlink_inputs_without_output(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    missing = governed.transaction / "missing-ledger.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], missing, output,
            context=governed.context,
        )
    real = governed.transaction / "ledger-copy.json"
    shutil.copyfile(governed.artifacts["waiting_ledger"], real)
    link = governed.transaction / "ledger-link.json"
    link.symlink_to(real)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], link, output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_postcheck_drift_removes_its_exact_output(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion._write_bytes_new_atomic

    def write_then_drift(
        path: Path, payload: bytes, *, mode: int = 0o600,
    ) -> os.stat_result:
        created = original(path, payload, mode=mode)
        governed.sources[0].write_bytes(b"drift during publication\n")
        return created

    monkeypatch.setattr(promotion, "_write_bytes_new_atomic", write_then_drift)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_atomic_publication_failure_leaves_no_output_or_temp(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.link

    def fail_final_link(source: Any, destination: Any, **kwargs: Any) -> None:
        if Path(destination) == output:
            raise OSError("injected publication failure")
        original(source, destination, **kwargs)

    monkeypatch.setattr(promotion.os, "link", fail_final_link)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()
    assert not list(governed.transaction.glob(f".{output.name}.*"))


def test_prepare_output_name_is_absent_while_atomic_temp_is_written(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.write
    observed_write = False

    def observe_write(descriptor: int, payload: bytes) -> int:
        nonlocal observed_write
        observed_write = True
        assert not output.exists()
        return original(descriptor, payload)

    monkeypatch.setattr(promotion.os, "write", observe_write)
    promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    assert observed_write and output.exists()


@pytest.mark.parametrize("tamper", ["replace", "mode", "hardlink"])
def test_prepare_rejects_postpublication_output_identity_drift_without_unlink(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, tamper: str,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    sibling = governed.transaction / "third-party-hardlink.json"
    original = promotion._write_bytes_new_atomic
    published_payload = b""

    def publish_then_tamper(
        path: Path, payload: bytes, *, mode: int = 0o600,
    ) -> os.stat_result:
        nonlocal published_payload
        published_payload = payload
        created = original(path, payload, mode=mode)
        if tamper == "replace":
            path.unlink()
            path.write_bytes(payload)
            path.chmod(0o600)
            assert (path.stat().st_dev, path.stat().st_ino) != (
                created.st_dev, created.st_ino,
            )
        elif tamper == "mode":
            path.chmod(0o644)
        else:
            os.link(path, sibling)
        return created

    monkeypatch.setattr(promotion, "_write_bytes_new_atomic", publish_then_tamper)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert output.exists() and output.read_bytes() == published_payload
    if tamper == "mode":
        assert stat.S_IMODE(output.stat().st_mode) == 0o644
    if tamper == "hardlink":
        assert sibling.exists() and output.stat().st_nlink == 2


def test_prepare_rejects_atomic_temp_replacement_without_unlinking_replacement(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.link
    replacement: Path | None = None
    replacement_payload = b""

    def replace_temp_then_link(source: Any, destination: Any, **kwargs: Any) -> None:
        nonlocal replacement, replacement_payload
        replacement = Path(source)
        replacement_payload = replacement.read_bytes()
        replacement.unlink()
        replacement.write_bytes(replacement_payload)
        replacement.chmod(0o600)
        original(source, destination, **kwargs)

    monkeypatch.setattr(promotion.os, "link", replace_temp_then_link)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert caught.value.code == "ATOMIC_LINK_IDENTITY_DRIFT"
    assert replacement is not None and replacement.exists()
    assert replacement.read_bytes() == replacement_payload
    assert output.exists() and output.read_bytes() == replacement_payload


@pytest.mark.parametrize("tamper", ["content", "mode", "hardlink"])
def test_prepare_exception_preserves_modified_atomic_temp(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, tamper: str,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    captured: Path | None = None
    sibling = governed.transaction / "third-party-temp-hardlink.json"
    original = promotion.os.link

    def tamper_temp_then_fail(source: Any, destination: Any, **kwargs: Any) -> None:
        nonlocal captured
        captured = Path(source)
        if tamper == "content":
            captured.write_bytes(b"third-party modified temp\n")
        elif tamper == "mode":
            captured.chmod(0o644)
        else:
            original(captured, sibling)
        raise OSError("injected failure after temp tamper")

    monkeypatch.setattr(promotion.os, "link", tamper_temp_then_fail)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()
    assert captured is not None and captured.exists()
    if tamper == "content":
        assert captured.read_bytes() == b"third-party modified temp\n"
    elif tamper == "mode":
        assert stat.S_IMODE(captured.stat().st_mode) == 0o644
    else:
        assert sibling.exists() and captured.stat().st_nlink == 2


def test_prepare_cleans_exact_bound_pair_when_temp_unlink_first_fails(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.unlink
    injected = False
    captured: Path | None = None

    def fail_first_bound_temp_unlink(path: Any, *args: Any, **kwargs: Any) -> None:
        nonlocal injected, captured
        candidate = Path(path)
        if not injected and candidate.name.startswith(f".{output.name}."):
            injected = True
            captured = candidate
            raise OSError("injected first temp unlink failure")
        original(path, *args, **kwargs)

    monkeypatch.setattr(promotion.os, "unlink", fail_first_bound_temp_unlink)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert injected and captured is not None
    assert not output.exists() and not captured.exists()


@pytest.mark.parametrize("payload", [
    b'{"schema_version":"x","schema_version":"y"}',
    b'{"schema_version":NaN}',
])
def test_strict_json_rejects_duplicate_keys_and_nan(governed: Fixture, payload: bytes) -> None:
    before = snapshots(governed.targets)
    governed.bundle_path.write_bytes(payload)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "STRICT_JSON_REJECTED"
    assert snapshots(governed.targets) == before


def test_bundle_extra_field_is_rejected(governed: Fixture) -> None:
    governed.bundle["command"] = ["sh", "-c", "touch forbidden"]
    write_json(governed.bundle_path, governed.bundle)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "FIELD_SET_INVALID"


@pytest.mark.parametrize("tamper", ["waiting_schema", "ledger_bundle_digest", "readiness"])
def test_two_phase_waiting_chain_is_exact(governed: Fixture, tamper: str) -> None:
    if tamper == "waiting_schema":
        value = json.loads(governed.artifacts["waiting"].read_text())
        value["schema_version"] = promotion.BUNDLE_SCHEMA
        write_json(governed.artifacts["waiting"], value)
    elif tamper == "ledger_bundle_digest":
        value = json.loads(governed.artifacts["waiting_ledger"].read_text())
        value["promotion"]["bundle_sha256"] = "sha256:" + "0" * 64
        write_json(governed.artifacts["waiting_ledger"], value)
    else:
        waiting = json.loads(governed.artifacts["waiting"].read_text())
        source_path = Path(waiting["artifacts"]["source_ledger"]["realpath"])
        source = json.loads(source_path.read_text())
        source["evaluation"]["frozen_before_staging"] = False
        write_json(source_path, source)
        waiting["artifacts"]["source_ledger"]["sha256"] = sha_file(source_path)
        write_json(governed.artifacts["waiting"], waiting)
    reseal(governed)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


@pytest.mark.parametrize("name", ["FROZEN-CASES.json", "frozen_evaluator.py"])
def test_frozen_validation_files_are_independently_rehashed(
    governed: Fixture, name: str,
) -> None:
    frozen = governed.transaction / "evaluation" / name
    frozen.write_bytes(frozen.read_bytes() + b"drift\n")
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "WAITING_VALIDATION_MISMATCH"


@pytest.mark.parametrize("drift", ["artifact", "authorization", "source", "target"])
def test_all_drift_fails_before_first_target_write(governed: Fixture, drift: str) -> None:
    if drift == "artifact":
        governed.artifacts["evaluation"].write_text("drift\n")
    elif drift == "authorization":
        value = json.loads(governed.authorization_path.read_text())
        value["live"] = True
        write_json(governed.authorization_path, value, 0o600)
    elif drift == "source":
        governed.sources[0].write_text("drift\n")
    else:
        governed.targets[0].write_text("drift\n")
    before = snapshots(governed.targets)
    with pytest.raises(promotion.PromotionError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert snapshots(governed.targets) == before
    assert not governed.receipt_path.exists()


def test_wrong_executor_hash_and_stale_current_prehash_are_zero_write(governed: Fixture) -> None:
    before = snapshots(governed.targets)
    governed.bundle["executor_sha256"] = "sha256:" + "0" * 64
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "EXECUTOR_HASH_MISMATCH"
    assert snapshots(governed.targets) == before

    governed.bundle["executor_sha256"] = sha_file(SCRIPT)
    current = governed.protected[1]
    row = governed.bundle["target_bindings"][0]
    row["pre_sha256"] = sha_file(current)
    row["pre_size"] = current.stat().st_size
    row["pre_mode"] = stat.S_IMODE(current.stat().st_mode)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "TARGET_PREHASH_DRIFT"
    assert snapshots(governed.targets) == before


def test_artifact_race_during_preparation_fails_before_portable_write(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = snapshots(governed.targets)
    original = promotion._write_bytes_new
    injected = False

    def write_then_drift(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
        nonlocal injected
        original(path, payload, mode=mode)
        if not injected and path.name.startswith(".paishu-promote-"):
            injected = True
            governed.artifacts["evaluation"].write_text("raced\n")

    monkeypatch.setattr(promotion, "_write_bytes_new", write_then_drift)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "ARTIFACT_DRIFT"
    assert snapshots(governed.targets) == before
    assert not governed.receipt_path.exists()
    assert not list(governed.portable.rglob(".paishu-promote-*.tmp"))


def test_old_staging_source_is_rejected(governed: Fixture) -> None:
    old = governed.transaction / "baseline-r1/paishu-ceo-agent/contracts/a.md"
    old.parent.mkdir(parents=True)
    shutil.copyfile(governed.sources[0], old)
    old.chmod(0o644)
    governed.bundle["target_bindings"][0]["candidate_source_realpath"] = str(old)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "SOURCE_AUTHORITY_FORBIDDEN"


def test_integration_owner_cannot_use_candidate_staging(governed: Fixture) -> None:
    source = governed.transaction / "staging/paishu-ceo-agent/tests/test_a.py"
    source.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(governed.sources[1], source)
    source.chmod(0o644)
    governed.bundle["target_bindings"][1]["candidate_source_realpath"] = str(source)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "SOURCE_ROOT_INVALID"


@pytest.mark.parametrize("mutation", ["duplicate", "missing", "out_of_order", "outside"])
def test_binding_set_and_order_are_fail_closed(governed: Fixture, mutation: str) -> None:
    rows = governed.bundle["target_bindings"]
    if mutation == "duplicate":
        rows.append(dict(rows[0]))
    elif mutation == "missing":
        rows.pop()
    elif mutation == "out_of_order":
        rows.reverse()
    else:
        outside = governed.project / "outside.md"
        outside.write_bytes(governed.targets[0].read_bytes())
        rows[0]["portable_realpath"] = str(outside)
    reseal(governed)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


def test_symlink_leaf_ancestor_and_source_are_rejected(governed: Fixture) -> None:
    real = governed.project / "real-target.md"
    real.write_bytes(governed.targets[0].read_bytes())
    governed.targets[0].unlink()
    governed.targets[0].symlink_to(real)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)

    governed.targets[0].unlink()
    governed.targets[0].write_bytes(b"old contract\n")
    contracts = governed.portable / "contracts"
    external_dir = governed.project / "external-contracts"
    external_dir.mkdir()
    shutil.move(str(governed.targets[0]), external_dir / "a.md")
    contracts.rmdir()
    contracts.symlink_to(external_dir, target_is_directory=True)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)

    contracts.unlink()
    contracts.mkdir()
    (contracts / "a.md").write_bytes(b"old contract\n")
    source_real = governed.sources[0].with_name("real.md")
    governed.sources[0].rename(source_real)
    governed.sources[0].symlink_to(source_real)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


def test_authorization_mode_and_scope_are_strict(governed: Fixture) -> None:
    governed.authorization_path.chmod(0o644)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "PRIVATE_MODE_INVALID"
    governed.authorization_path.chmod(0o600)
    value = json.loads(governed.authorization_path.read_text())
    value["platform_permission_granted_by_approval"] = True
    write_json(governed.authorization_path, value, 0o600)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "AUTHORIZATION_BINDING_MISMATCH"


@pytest.mark.parametrize("replace_number", [1, 2])
def test_nth_target_replace_failure_compensates(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, replace_number: int,
) -> None:
    original = promotion.os.replace
    target_names = {str(path) for path in governed.targets}
    counter = 0

    def injected(source: Any, destination: Any) -> None:
        nonlocal counter
        original(source, destination)
        if str(destination) in target_names:
            counter += 1
            if counter == replace_number:
                raise RuntimeError("injected replace failure")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_receipt_and_fsync_failure_compensate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_write = promotion._write_json_replace
    count = 0

    def receipt_failure(path: Path, value: Any) -> None:
        nonlocal count
        count += 1
        if count == 2:
            raise OSError("injected receipt fsync failure")
        original_write(path, value)

    monkeypatch.setattr(promotion, "_write_json_replace", receipt_failure)
    with pytest.raises(OSError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_directory_fsync_and_keyboard_interrupt_compensate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_fsync = promotion._fsync_directory
    raised = False

    def fsync_failure(path: Path) -> None:
        nonlocal raised
        if not raised and path == governed.targets[0].parent and sha_file(governed.targets[0]) == governed.bundle["target_bindings"][0]["post_sha256"]:
            raised = True
            raise OSError("injected directory fsync failure")
        original_fsync(path)

    monkeypatch.setattr(promotion, "_fsync_directory", fsync_failure)
    with pytest.raises(OSError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert_prestate(governed)


def test_keyboard_interrupt_compensates(governed: Fixture, monkeypatch: pytest.MonkeyPatch) -> None:
    original = promotion.os.replace
    interrupted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal interrupted
        original(source, destination)
        if not interrupted and str(destination) == str(governed.targets[0]):
            interrupted = True
            raise KeyboardInterrupt

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(KeyboardInterrupt):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_third_party_drift_is_not_overwritten_during_compensation(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion.os.replace
    drifted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal drifted
        original(source, destination)
        if not drifted and str(destination) == str(governed.targets[0]):
            drifted = True
            governed.targets[0].write_bytes(b"third-party\n")
            raise RuntimeError("injected third-party drift")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATION_BLOCKED"
    assert governed.targets[0].read_bytes() == b"third-party\n"
    assert promotion._target_matches(governed.bundle["target_bindings"][1], "pre")


def test_mode_only_third_party_drift_is_not_overwritten(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion.os.replace
    drifted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal drifted
        original(source, destination)
        if not drifted and str(destination) == str(governed.targets[0]):
            drifted = True
            governed.targets[0].chmod(0o600)
            raise RuntimeError("injected mode-only drift")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATION_BLOCKED"
    assert sha_file(governed.targets[0]) == governed.bundle["target_bindings"][0]["post_sha256"]
    assert stat.S_IMODE(governed.targets[0].stat().st_mode) == 0o600


def prepare_only(governed: Fixture) -> dict[str, Any]:
    bundle, _ = promotion.load_bundle(governed.bundle_path, governed.context, target_expectation="pre")
    _auth, auth_data = promotion.load_authorization(governed.authorization_path, bundle)
    return promotion._prepare(
        governed.context, governed.bundle_path, bundle, governed.authorization_path,
        auth_data, governed.receipt_path,
    )


def test_prepared_and_applying_receipts_recover(governed: Fixture) -> None:
    prepared = prepare_only(governed)
    for row in prepared["targets"]:
        assert stat.S_IMODE(Path(row["temp_realpath"]).stat().st_mode) == 0o600
        assert stat.S_IMODE(Path(row["preimage_realpath"]).stat().st_mode) == 0o600
    assert stat.S_IMODE(governed.receipt_path.stat().st_mode) == 0o600
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"


def test_applying_receipt_recovers_unrecorded_replaced_target(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.replace(first["temp_realpath"], first["portable_realpath"])
    os.chmod(first["portable_realpath"], first["post_mode"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    for row in governed.bundle["target_bindings"]:
        assert promotion._target_matches(row, "post")


def test_recover_accepts_crash_window_temp_already_at_post_mode(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.chmod(first["temp_realpath"], first["post_mode"])
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert all(promotion._target_matches(row, "post") for row in receipt["targets"])


@pytest.mark.parametrize("drift", ["authorization", "artifact"])
def test_partial_recovery_control_drift_fails_closed_without_writes(
    governed: Fixture, drift: str,
) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.chmod(first["temp_realpath"], first["post_mode"])
    os.replace(first["temp_realpath"], first["portable_realpath"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    if drift == "authorization":
        value = json.loads(governed.authorization_path.read_text())
        value["approved"] = False
        write_json(governed.authorization_path, value, 0o600)
    else:
        governed.artifacts["evaluation"].write_bytes(b'{"drift":true}\n')
    before = snapshots(governed.targets)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert snapshots(governed.targets) == before
    assert json.loads(governed.receipt_path.read_text())["state"] == "APPLYING"


def test_forged_self_hashed_active_receipt_has_no_recovery_authority(
    governed: Fixture,
) -> None:
    receipt = prepare_only(governed)
    arbitrary = governed.portable / "contracts/untargeted.md"
    arbitrary.write_bytes(b"independent canonical content\n")
    arbitrary.chmod(0o644)
    before = snapshots([*governed.targets, arbitrary])
    row = receipt["targets"][0]
    forged_preimage = Path(row["preimage_realpath"])
    forged_preimage.write_bytes(b"forged rollback payload\n")
    forged_preimage.chmod(0o600)
    row.update({
        "relative_target": "contracts/untargeted.md",
        "portable_realpath": str(arbitrary),
        "pre_sha256": sha_file(forged_preimage),
        "pre_size": forged_preimage.stat().st_size,
        "pre_mode": 0o644,
        "post_sha256": sha_file(arbitrary),
        "post_size": arbitrary.stat().st_size,
        "post_mode": 0o644,
    })
    receipt["state"] = "APPLYING"
    receipt["target_bindings_digest"] = sha_bytes(canonical([
        {field: item[field] for field in promotion.TARGET_FIELDS}
        for item in receipt["targets"]
    ]))
    manifest_path = Path(receipt["prepared_manifest_realpath"])
    manifest = json.loads(manifest_path.read_text())
    manifest["target_bindings_digest"] = receipt["target_bindings_digest"]
    manifest["targets"][0].update({
        "relative_target": row["relative_target"],
        "portable_realpath": row["portable_realpath"],
        "preimage_sha256": row["pre_sha256"],
    })
    write_json(manifest_path, manifest, 0o600)
    receipt["prepared_manifest_sha256"] = sha_file(manifest_path)
    promotion._write_json_replace(governed.receipt_path, receipt)
    authorization = json.loads(governed.authorization_path.read_text())
    authorization["approved"] = False
    write_json(governed.authorization_path, authorization, 0o600)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert snapshots([*governed.targets, arbitrary]) == before


def test_recover_validates_all_controls_before_any_new_target_write(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    second = receipt["targets"][1]
    os.chmod(first["temp_realpath"], first["post_mode"])
    os.replace(first["temp_realpath"], first["portable_realpath"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    Path(first["preimage_realpath"]).unlink()
    Path(second["temp_realpath"]).write_bytes(b"corrupt pending temp\n")
    second_before = governed.targets[1].read_bytes()
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    persisted = json.loads(governed.receipt_path.read_text())
    assert persisted["state"] == "COMPENSATION_BLOCKED"
    assert governed.targets[1].read_bytes() == second_before


def test_prepared_authorization_drift_cannot_reach_first_target_write(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    prepare_only(governed)
    original = promotion.load_authorization
    calls = 0

    def revoke_after_initial(path: Path, bundle: dict[str, Any]) -> tuple[dict[str, Any], bytes]:
        nonlocal calls
        result = original(path, bundle)
        calls += 1
        if calls == 1:
            value = json.loads(path.read_text())
            value["approved"] = False
            write_json(path, value, 0o600)
        return result

    monkeypatch.setattr(promotion, "load_authorization", revoke_after_initial)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert_prestate(governed)
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"


def test_terminal_success_has_a_fresh_final_authority_gate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_json_replace
    revoked = False

    def revoke_after_last_target_receipt(path: Path, value: Any) -> None:
        nonlocal revoked
        original(path, value)
        if (
            not revoked
            and value.get("state") == "APPLYING"
            and value.get("completed_target_count") == len(value.get("targets", []))
        ):
            revoked = True
            authorization = json.loads(governed.authorization_path.read_text())
            authorization["approved"] = False
            write_json(governed.authorization_path, authorization, 0o600)

    monkeypatch.setattr(promotion, "_write_json_replace", revoke_after_last_target_receipt)
    with pytest.raises(promotion.PromotionError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert revoked
    assert_prestate(governed)
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"


def test_orphaned_pre_receipt_controls_are_safely_recovered(governed: Fixture) -> None:
    work, _manifest = promotion._work_paths(governed.receipt_path, governed.bundle)
    work.mkdir(mode=0o700)
    (work / "preimage-0000.bin").write_bytes(governed.targets[0].read_bytes())
    (work / "preimage-0000.bin").chmod(0o600)
    suffix = governed.bundle["bundle_sha256"][7:23]
    orphan_temp = governed.targets[0].parent / f".paishu-promote-{suffix}-0000.tmp"
    orphan_temp.write_bytes(governed.sources[0].read_bytes())
    orphan_temp.chmod(0o600)
    result = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert not orphan_temp.exists()


def test_unbound_orphan_controls_fail_closed_without_deletion(governed: Fixture) -> None:
    work, _manifest = promotion._work_paths(governed.receipt_path, governed.bundle)
    work.mkdir(mode=0o700)
    corrupt = work / "preimage-0000.bin"
    corrupt.write_bytes(b"unbound partial bytes")
    corrupt.chmod(0o600)
    suffix = governed.bundle["bundle_sha256"][7:23]
    orphan_temp = governed.targets[0].parent / f".paishu-promote-{suffix}-0000.tmp"
    orphan_temp.write_bytes(governed.sources[0].read_bytes())
    orphan_temp.chmod(0o600)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "ORPHAN_RECOVERY_BLOCKED"
    assert corrupt.exists() and orphan_temp.exists()
    assert not governed.receipt_path.exists()
    assert_prestate(governed)


def test_prepare_failure_never_unlinks_a_swapped_control(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_bytes_new
    swapped: Path | None = None

    def swap_then_fail(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
        nonlocal swapped
        original(path, payload, mode=mode)
        if swapped is None and path.name.startswith(".paishu-promote-"):
            swapped = path
            path.write_bytes(b"third-party swapped control\n")
            path.chmod(0o600)
            raise RuntimeError("injected failure after control swap")

    monkeypatch.setattr(promotion, "_write_bytes_new", swap_then_fail)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert swapped is not None
    assert swapped.read_bytes() == b"third-party swapped control\n"
    assert not governed.receipt_path.exists()
    assert_prestate(governed)


def test_terminal_receipt_tamper_cannot_claim_compensation(governed: Fixture) -> None:
    promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    receipt = json.loads(governed.receipt_path.read_text())
    receipt["state"] = "COMPENSATED"
    receipt["completed_target_count"] = 0
    receipt["failure"] = {"error_class": "tamper", "error_code": "FAKE"}
    for row in receipt["targets"]:
        row["phase"] = "COMPENSATED"
    promotion._write_json_replace(governed.receipt_path, receipt)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert caught.value.code == "RECEIPT_TARGET_DRIFT"


def test_lock_replacement_is_detected_and_compensated(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_json_replace
    replaced = False

    def replace_lock_after_applying(path: Path, value: Any) -> None:
        nonlocal replaced
        original(path, value)
        if not replaced and value.get("state") == "APPLYING":
            replaced = True
            governed.context.lock_path.unlink()
            governed.context.lock_path.write_bytes(b"")
            governed.context.lock_path.chmod(0o600)

    monkeypatch.setattr(promotion, "_write_json_replace", replace_lock_after_applying)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "LOCK_IDENTITY_DRIFT"
    assert_prestate(governed)


def test_global_lock_rejects_concurrent_apply(governed: Fixture) -> None:
    lock = governed.context.lock_path
    descriptor = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(promotion.PromotionError) as caught:
            promotion.apply(
                governed.bundle_path, governed.authorization_path, governed.receipt_path,
                context=governed.context,
            )
        assert caught.value.code == "PROMOTION_BUSY"
        assert not governed.receipt_path.exists()
        assert_prestate(governed)
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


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


def test_future_noop_apply_consumes_only_bound_temp(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    unrelated = tmp_path / ".paishu-promote-third-party.tmp"
    unrelated.write_bytes(b"third party\n")
    receipt_path = tmp_path / "receipt.json"
    receipt_path.write_bytes(b"{}\n")
    receipt_path.chmod(0o600)
    receipt = {
        "schema_version": promotion.RECEIPT_SCHEMA,
        "state": "PREPARED",
        "targets": [row],
        "completed_target_count": 0,
        "failure": None,
        "updated_at": "",
        "receipt_body_sha256": "",
    }
    result = promotion._apply_from_receipt(
        receipt_path,
        receipt,
        prewrite_check=lambda: None,
        assert_lock=lambda: None,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert not temp.exists()
    assert unrelated.read_bytes() == b"third party\n"


def test_noop_finalizer_is_idempotent_only_after_exact_poststate(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    assert promotion._consume_bound_noop_temp(row, allow_absent=False) is True
    assert promotion._consume_bound_noop_temp(row, allow_absent=True) is False


def test_noop_finalizer_rejects_symlink_without_touching_target(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    third_party = tmp_path / "third-party.bin"
    third_party.write_bytes(b"already promoted bytes\n")
    temp.unlink()
    temp.symlink_to(third_party)
    before = Path(row["portable_realpath"]).read_bytes()
    with pytest.raises(promotion.PromotionError):
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert temp.is_symlink() and third_party.exists()
    assert Path(row["portable_realpath"]).read_bytes() == before


def test_noop_finalizer_rejects_hardlink_without_deleting_either_name(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    alias = tmp_path / "third-party-hardlink.bin"
    os.link(temp, alias)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "NOOP_TEMP_IDENTITY_DRIFT"
    assert temp.exists() and alias.exists()


def test_noop_finalizer_rejects_target_or_source_drift(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    target = Path(row["portable_realpath"])
    target.write_bytes(b"third-party target drift\n")
    with pytest.raises(promotion.PromotionError):
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert temp.exists()

    row, temp = _noop_row(tmp_path / "second")
    Path(row["candidate_source_realpath"]).write_bytes(b"source drift\n")
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "SOURCE_DRIFT"
    assert temp.exists()


def test_noop_finalizer_rejects_unbound_or_incomplete_transaction(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    row["phase"] = "PREPARED"
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "NOOP_FINALIZATION_BINDING_INVALID"
    assert temp.exists()


def test_terminal_verifier_contract_rejects_bound_noop_residue() -> None:
    source = SCRIPT.read_text(encoding="utf-8")
    assert "TERMINAL_NOOP_TEMP_REMAINS" in source
    assert "finalize-terminal-noop-temps" in source
    assert "FINALIZATION_AUTHORIZATION_SCHEMA" in source
