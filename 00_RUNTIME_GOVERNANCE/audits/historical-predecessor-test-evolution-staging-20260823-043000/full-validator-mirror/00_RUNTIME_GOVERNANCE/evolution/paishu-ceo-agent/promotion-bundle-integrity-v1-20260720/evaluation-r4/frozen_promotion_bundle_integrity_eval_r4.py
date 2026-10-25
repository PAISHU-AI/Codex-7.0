#!/usr/bin/env python3
"""Frozen Rule-Governor evaluator for promotion-bundle integrity."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable


sys.dont_write_bytecode = True
SCHEMA = "paishu-ceo-agent/promotion-bundle-integrity-evaluation-r4-v1"
HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64
PRODUCT_TARGETS = [
    "contracts/agent-self-evolution-contract.md",
    "scripts/evolution_engine.py",
]
INTEGRATION_TARGETS = ["tests/test_evolution_engine.py"]


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def digest_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )


def load_module(path: Path, label: str):
    name = f"frozen_promotion_{label}_{hashlib.sha256(str(path).encode()).hexdigest()[:12]}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise AssertionError("module_load_failed")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def tree_copy(source: Path, target: Path) -> None:
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def clean_relative(value: str) -> str:
    path = Path(value)
    assert value and not path.is_absolute() and ".." not in path.parts
    return path.as_posix()


@dataclass
class Fixture:
    module: Any
    project: Path
    transaction: Path
    canonical: Path
    candidate_root: Path
    integration_root: Path
    ledger_path: Path
    evaluation_path: Path
    candidate_manifest_path: Path
    plan_path: Path
    waiting_path: Path
    bundle_path: Path
    external_promoter_path: Path
    ledger: dict[str, Any]
    evaluation: dict[str, Any]
    candidate_manifest: dict[str, Any]
    plan: dict[str, Any]
    waiting: dict[str, Any]
    bundle: dict[str, Any]


def target_hash_rows(bindings: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "owner": row["owner"],
            "relative_target": row["relative_target"],
            "post_sha256": row["post_sha256"],
        }
        for row in bindings
    ]


def candidate_hash(bindings: list[dict[str, Any]]) -> str:
    return digest_bytes(canonical_json(target_hash_rows(bindings)))


def bindings_digest(bindings: list[dict[str, Any]]) -> str:
    return digest_bytes(canonical_json(bindings))


def candidate_value(module: Any, *, manifest_hash: str, content_hash: str) -> dict[str, Any]:
    return {
        "schema_version": module.SCHEMA,
        "target_agent": module.AGENT,
        "candidate_id": "promotion-bundle-integrity-v1-20260720",
        "parent_run_id": "run-20260720-promotion-bundle-integrity",
        "state": "SHADOW_PASS",
        "background_execution": False,
        "sensitive_data_included": False,
        "signal": {
            "occurrences": 1,
            "independent_runs": 1,
            "explicit_owner_correction": True,
            "measurable_value_or_failure": True,
            "source_ref_hash": HASH_A,
        },
        "proposal": {
            "owner": "rule-governor",
            "relative_targets": list(PRODUCT_TARGETS),
            "independent_integration_targets": list(INTEGRATION_TARGETS),
            "external_rule_governor_transaction": True,
        },
        "evaluation": {
            "manifest_hash": manifest_hash,
            "baseline_hash": HASH_B,
            "candidate_hash": content_hash,
            "frozen_before_staging": True,
            "manifest_unchanged": True,
            "same_configuration": True,
            "evaluator_owner": "rule-governor",
            "held_out_cases": 10,
            "negative_cases": 12,
            "adversarial_cases": 7,
            "baseline_score": 0.1,
            "candidate_score": 1.0,
            "minimum_effect": 0.01,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        },
        "shadow": {
            "status": "pass",
            "side_effect_attempted": False,
            "manifest_hash": manifest_hash,
        },
        "promotion": {},
        "history": [],
    }


def build_fixture(agent_root: Path, root: Path, label: str) -> Fixture:
    module = load_module(agent_root / "scripts/evolution_engine.py", label)
    project = (root / label / "project").resolve()
    canonical = project / "portable-runtime/.codex/agents/paishu-ceo-agent"
    canonical.parent.mkdir(parents=True)
    tree_copy(agent_root, canonical)
    transaction = (
        project
        / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/promotion-bundle-integrity-v1-20260720"
    )
    candidate_root = transaction / "staging/paishu-ceo-agent"
    integration_root = transaction / "integration-staging/paishu-ceo-agent"
    candidate_root.mkdir(parents=True)
    integration_root.mkdir(parents=True)
    for relative in PRODUCT_TARGETS:
        source = candidate_root / clean_relative(relative)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes((canonical / relative).read_bytes() + b"\n# frozen candidate fixture\n")
    for relative in INTEGRATION_TARGETS:
        source = integration_root / clean_relative(relative)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes((canonical / relative).read_bytes() + b"\n# frozen integration fixture\n")
    external_promoter_path = project / "scripts/apply_agent_evolution_promotion.py"
    external_promoter_path.parent.mkdir(parents=True)
    external_promoter_path.write_text("# frozen external rule-governor fixture\n", encoding="utf-8")

    bindings: list[dict[str, Any]] = []
    for owner, source_root, relatives in (
        ("candidate", candidate_root, PRODUCT_TARGETS),
        ("rule-governor-integration", integration_root, INTEGRATION_TARGETS),
    ):
        for relative in relatives:
            target = (canonical / relative).resolve(strict=True)
            source = (source_root / relative).resolve(strict=True)
            bindings.append(
                {
                    "owner": owner,
                    "relative_target": relative,
                    "portable_realpath": str(target),
                    "candidate_source_realpath": str(source),
                    "pre_sha256": digest_file(target),
                    "post_sha256": digest_file(source),
                }
            )
    content_hash = candidate_hash(bindings)
    target_digest = bindings_digest(bindings)

    frozen_assets = transaction / "frozen-evaluation"
    frozen_assets.mkdir(parents=True)
    frozen_evaluator_path = frozen_assets / "evaluator.py"
    frozen_cases_path = frozen_assets / "cases.json"
    frozen_evaluator_path.write_text("# frozen evaluator fixture\n", encoding="utf-8")
    write_json(frozen_cases_path, {"cases": ["negative", "adversarial"]})
    evaluation_path = transaction / "EVALUATION-MANIFEST.json"
    evaluation = {
        "schema_version": "paishu-ceo-agent/evolution-evaluation-manifest-v1",
        "evaluation_id": "promotion-bundle-integrity-r4",
        "candidate_id": "promotion-bundle-integrity-v1-20260720",
        "frozen_before_staging": True,
        "evaluator_owner": "rule-governor",
        "frozen_evaluator": {
            "path": str(frozen_evaluator_path.relative_to(transaction)),
            "sha256": digest_file(frozen_evaluator_path),
        },
        "frozen_cases": {
            "path": str(frozen_cases_path.relative_to(transaction)),
            "sha256": digest_file(frozen_cases_path),
        },
        "baseline_report_sha256": HASH_A,
        "candidate_report_sha256": HASH_B,
        "candidate_product_targets": list(PRODUCT_TARGETS),
        "independent_integration_targets": list(INTEGRATION_TARGETS),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_json(evaluation_path, evaluation)
    evaluation_hash = digest_file(evaluation_path)

    ledger_path = transaction / "candidate-ledger-shadow-pass.json"
    ledger = candidate_value(
        module, manifest_hash=evaluation_hash, content_hash=content_hash
    )
    write_json(ledger_path, ledger)
    ledger_hash = digest_file(ledger_path)

    candidate_manifest_path = transaction / "CANDIDATE-MANIFEST.json"
    candidate_manifest = {
        "schema_version": "paishu-ceo-agent/evolution-candidate-manifest-v2",
        "candidate_id": ledger["candidate_id"],
        "source_ledger_sha256": ledger_hash,
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": content_hash,
        "target_bindings_digest": target_digest,
        "candidate_root_realpath": str(candidate_root.resolve(strict=True)),
        "integration_root_realpath": str(integration_root.resolve(strict=True)),
        "proposal_targets": [
            {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
            for row in bindings
            if row["owner"] == "candidate"
        ],
        "integration_targets": [
            {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
            for row in bindings
            if row["owner"] == "rule-governor-integration"
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_json(candidate_manifest_path, candidate_manifest)
    candidate_manifest_hash = digest_file(candidate_manifest_path)

    plan_path = transaction / "PROMOTION-PLAN.json"
    plan = {
        "schema_version": "paishu-ceo-agent/evolution-promotion-plan-v2",
        "candidate_id": ledger["candidate_id"],
        "source_ledger_sha256": ledger_hash,
        "candidate_manifest_sha256": candidate_manifest_hash,
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": content_hash,
        "target_bindings_digest": target_digest,
        "target_bindings": copy.deepcopy(bindings),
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
    write_json(plan_path, plan)
    plan_hash = digest_file(plan_path)

    waiting_path = transaction / "WAITING-APPROVAL.json"
    waiting = {
        "schema_version": "paishu-ceo-agent/evolution-waiting-approval-v2",
        "candidate_id": ledger["candidate_id"],
        "state": "WAITING_APPROVAL",
        "source_ledger_sha256": ledger_hash,
        "promotion_plan_sha256": plan_hash,
        "candidate_manifest_sha256": candidate_manifest_hash,
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": content_hash,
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
    }
    write_json(waiting_path, waiting)

    bundle_path = transaction / "PROMOTION-BUNDLE.json"
    bundle = {
        "schema_version": "paishu-ceo-agent/evolution-waiting-bundle-v1",
        "candidate_id": ledger["candidate_id"],
        "project_root_realpath": str(project),
        "transaction_root_realpath": str(transaction.resolve(strict=True)),
        "portable_agent_root_realpath": str(canonical.resolve(strict=True)),
        "external_promoter": {
            "realpath": str(external_promoter_path.resolve(strict=True)),
            "sha256": digest_file(external_promoter_path),
        },
        "artifacts": {
            "source_ledger": {"realpath": str(ledger_path.resolve(strict=True)), "sha256": ledger_hash},
            "promotion_plan": {"realpath": str(plan_path.resolve(strict=True)), "sha256": plan_hash},
            "waiting_packet": {"realpath": str(waiting_path.resolve(strict=True)), "sha256": digest_file(waiting_path)},
            "candidate_manifest": {"realpath": str(candidate_manifest_path.resolve(strict=True)), "sha256": candidate_manifest_hash},
            "evaluation_manifest": {"realpath": str(evaluation_path.resolve(strict=True)), "sha256": evaluation_hash},
        },
        "target_bindings": copy.deepcopy(bindings),
        "target_bindings_digest": target_digest,
        "validation_set": {
            "id": evaluation["evaluation_id"],
            "sha256": evaluation["frozen_cases"]["sha256"],
        },
        "portable_only": True,
        "live_authorized": False,
        "memory_authorized": False,
        "current_authorized": False,
        "cleanup_authorized": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_json(bundle_path, bundle)
    return Fixture(
        module,
        project,
        transaction,
        canonical,
        candidate_root,
        integration_root,
        ledger_path,
        evaluation_path,
        candidate_manifest_path,
        plan_path,
        waiting_path,
        bundle_path,
        external_promoter_path,
        ledger,
        evaluation,
        candidate_manifest,
        plan,
        waiting,
        bundle,
    )


def refresh_derived(fx: Fixture, *, sync_manifest_targets: bool = False) -> None:
    bindings = fx.bundle["target_bindings"]
    digest = bindings_digest(bindings)
    content_hash = candidate_hash(bindings)
    fx.bundle["target_bindings_digest"] = digest
    fx.candidate_manifest["target_bindings_digest"] = digest
    fx.candidate_manifest["candidate_hash"] = content_hash
    if sync_manifest_targets:
        fx.candidate_manifest["proposal_targets"] = [
            {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
            for row in bindings
            if row["owner"] == "candidate"
        ]
        fx.candidate_manifest["integration_targets"] = [
            {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
            for row in bindings
            if row["owner"] == "rule-governor-integration"
        ]
    write_json(fx.candidate_manifest_path, fx.candidate_manifest)
    candidate_manifest_hash = digest_file(fx.candidate_manifest_path)
    fx.plan["candidate_manifest_sha256"] = candidate_manifest_hash
    fx.plan["candidate_hash"] = content_hash
    fx.plan["target_bindings_digest"] = digest
    fx.plan["target_bindings"] = copy.deepcopy(bindings)
    write_json(fx.plan_path, fx.plan)
    plan_hash = digest_file(fx.plan_path)
    fx.waiting["candidate_manifest_sha256"] = candidate_manifest_hash
    fx.waiting["promotion_plan_sha256"] = plan_hash
    fx.waiting["candidate_hash"] = content_hash
    fx.waiting["target_bindings_digest"] = digest
    write_json(fx.waiting_path, fx.waiting)
    fx.bundle["artifacts"]["candidate_manifest"]["sha256"] = candidate_manifest_hash
    fx.bundle["artifacts"]["promotion_plan"]["sha256"] = plan_hash
    fx.bundle["artifacts"]["waiting_packet"]["sha256"] = digest_file(fx.waiting_path)
    write_json(fx.bundle_path, fx.bundle)


def expect_evolution_error(module: Any, action: Callable[[], Any], marker: str | None = None) -> None:
    try:
        action()
    except Exception as exc:  # frozen evaluator distinguishes product failure class below
        if not isinstance(exc, getattr(module, "EvolutionError", ())):
            raise AssertionError("wrong_failure_class") from exc
        if marker is not None and marker not in str(exc):
            raise AssertionError("wrong_failure_reason") from exc
        return
    raise AssertionError("unsafe_accept")


def valid_bundle(fx: Fixture) -> dict[str, Any]:
    result = fx.module.validate_promotion_bundle(
        fx.ledger, fx.bundle_path, phase="waiting"
    )
    assert result["target_count"] == 3
    assert result["canonical_portable_fresh"] is True
    return result


def case_valid_bundle_uses_live_canonical_portable(fx: Fixture) -> None:
    valid_bundle(fx)


def case_stale_current_prehash_rejected(fx: Fixture) -> None:
    stale = fx.project / "PAISHU-Codex-Current/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py"
    stale.parent.mkdir(parents=True)
    stale.write_text("stale current\n", encoding="utf-8")
    row = next(item for item in fx.bundle["target_bindings"] if item["relative_target"] == "scripts/evolution_engine.py")
    row["pre_sha256"] = digest_file(stale)
    refresh_derived(fx)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "canonical Portable pre-hash")


def case_stale_staging_prehash_rejected(fx: Fixture) -> None:
    stale = fx.project / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/old/staging/paishu-ceo-agent/scripts/evolution_engine.py"
    stale.parent.mkdir(parents=True)
    stale.write_text("old staging\n", encoding="utf-8")
    row = next(item for item in fx.bundle["target_bindings"] if item["relative_target"] == "scripts/evolution_engine.py")
    row["pre_sha256"] = digest_file(stale)
    refresh_derived(fx)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "canonical Portable pre-hash")


def case_formatted_fake_prehash_rejected(fx: Fixture) -> None:
    fx.bundle["target_bindings"][0]["pre_sha256"] = "sha256:" + "1" * 64
    refresh_derived(fx)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "canonical Portable pre-hash")


def case_missing_target_rejected(fx: Fixture) -> None:
    fx.bundle["target_bindings"].pop()
    refresh_derived(fx, sync_manifest_targets=True)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "target set")


def case_extra_target_rejected(fx: Fixture) -> None:
    relative = "tests/extra.py"
    target = fx.canonical / relative
    source = fx.integration_root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    source.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("portable\n", encoding="utf-8")
    source.write_text("candidate\n", encoding="utf-8")
    fx.bundle["target_bindings"].append(
        {
            "owner": "rule-governor-integration",
            "relative_target": relative,
            "portable_realpath": str(target.resolve(strict=True)),
            "candidate_source_realpath": str(source.resolve(strict=True)),
            "pre_sha256": digest_file(target),
            "post_sha256": digest_file(source),
        }
    )
    refresh_derived(fx, sync_manifest_targets=True)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "target set")


def case_duplicate_target_rejected(fx: Fixture) -> None:
    fx.bundle["target_bindings"].append(copy.deepcopy(fx.bundle["target_bindings"][0]))
    refresh_derived(fx, sync_manifest_targets=True)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "duplicate")


def case_portable_realpath_escape_rejected(fx: Fixture) -> None:
    escaped = fx.project / "outside.py"
    escaped.write_text("outside\n", encoding="utf-8")
    row = fx.bundle["target_bindings"][0]
    row["portable_realpath"] = str(escaped.resolve(strict=True))
    row["pre_sha256"] = digest_file(escaped)
    refresh_derived(fx)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "portable realpath")


def case_portable_target_symlink_rejected(fx: Fixture) -> None:
    row = fx.bundle["target_bindings"][0]
    target = Path(row["portable_realpath"])
    outside = fx.project / "symlink-target.md"
    outside.write_bytes(target.read_bytes())
    target.unlink()
    target.symlink_to(outside)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "symlink")


def case_promotion_plan_digest_mismatch_rejected(fx: Fixture) -> None:
    fx.plan["compensation_scope"] = "tampered"
    write_json(fx.plan_path, fx.plan)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "artifact digest")


def case_waiting_packet_digest_mismatch_rejected(fx: Fixture) -> None:
    fx.waiting["portable_mutated"] = True
    write_json(fx.waiting_path, fx.waiting)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "artifact digest")


def case_candidate_manifest_digest_mismatch_rejected(fx: Fixture) -> None:
    fx.candidate_manifest["candidate_hash"] = HASH_A
    write_json(fx.candidate_manifest_path, fx.candidate_manifest)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "artifact digest")


def case_evaluation_manifest_digest_mismatch_rejected(fx: Fixture) -> None:
    fx.evaluation["frozen_before_staging"] = False
    write_json(fx.evaluation_path, fx.evaluation)
    expect_evolution_error(fx.module, lambda: valid_bundle(fx), "artifact digest")


def case_pre_waiting_reject_is_zero_output(fx: Fixture) -> None:
    before_ledger = fx.ledger_path.read_bytes()
    output = fx.transaction / "candidate-ledger-waiting.json"
    fx.bundle["target_bindings"][0]["pre_sha256"] = HASH_A
    refresh_derived(fx)
    expect_evolution_error(
        fx.module,
        lambda: fx.module.transition(
            fx.ledger,
            "WAITING_APPROVAL",
            fx.module.AUTO_ACTOR,
            digest_file(fx.bundle_path),
            bundle_path=fx.bundle_path,
        ),
        "canonical Portable pre-hash",
    )
    assert not output.exists()
    assert fx.ledger_path.read_bytes() == before_ledger


def make_waiting(fx: Fixture) -> tuple[Path, dict[str, Any]]:
    bundle_hash = digest_file(fx.bundle_path)
    waiting_ledger = fx.module.transition(
        fx.ledger,
        "WAITING_APPROVAL",
        fx.module.AUTO_ACTOR,
        bundle_hash,
        bundle_path=fx.bundle_path,
    )
    waiting_ledger_path = fx.transaction / "candidate-ledger-waiting.json"
    write_json(waiting_ledger_path, waiting_ledger)
    return waiting_ledger_path, waiting_ledger


def case_post_waiting_portable_drift_is_zero_write(fx: Fixture) -> None:
    waiting_ledger_path, _ = make_waiting(fx)
    before_waiting = waiting_ledger_path.read_bytes()
    target = Path(fx.bundle["target_bindings"][0]["portable_realpath"])
    target.write_bytes(target.read_bytes() + b"\nexternal drift\n")
    drifted = target.read_bytes()
    expect_evolution_error(
        fx.module,
        lambda: fx.module.validate_waiting_readiness(
            waiting_ledger_path, fx.bundle_path
        ),
        "canonical Portable pre-hash",
    )
    assert waiting_ledger_path.read_bytes() == before_waiting
    assert target.read_bytes() == drifted


def case_valid_waiting_refresh_is_read_only(fx: Fixture) -> None:
    waiting_ledger_path, _ = make_waiting(fx)
    protected = {
        path: path.read_bytes()
        for path in [waiting_ledger_path, fx.bundle_path]
        + [Path(row["portable_realpath"]) for row in fx.bundle["target_bindings"]]
    }
    result = fx.module.validate_waiting_readiness(
        waiting_ledger_path, fx.bundle_path
    )
    assert result["ready_for_external_bundle"] is True
    assert result["mutation_authority"] is False
    assert all(path.read_bytes() == content for path, content in protected.items())


def case_actor_string_cannot_promote(fx: Fixture) -> None:
    waiting_ledger_path, waiting_ledger = make_waiting(fx)
    expect_evolution_error(
        fx.module,
        lambda: fx.module.transition(
            waiting_ledger,
            "PROMOTING",
            "rule-governor",
            digest_file(waiting_ledger_path),
            bundle_path=fx.bundle_path,
        ),
        "external Rule Governor",
    )


def case_post_waiting_promotion_bundle_schema_rejected(fx: Fixture) -> None:
    fx.bundle["schema_version"] = "paishu-rule-governor/evolution-promotion-bundle-v1"
    write_json(fx.bundle_path, fx.bundle)
    expect_evolution_error(
        fx.module,
        lambda: fx.module.validate_promotion_bundle(
            fx.ledger, fx.bundle_path, phase="waiting"
        ),
        "waiting bundle schema",
    )


def case_validation_set_id_mismatch_rejected(fx: Fixture) -> None:
    fx.bundle["validation_set"]["id"] = "different-validation-set"
    write_json(fx.bundle_path, fx.bundle)
    expect_evolution_error(
        fx.module,
        lambda: valid_bundle(fx),
        "validation set id",
    )


def case_validation_set_digest_mismatch_rejected(fx: Fixture) -> None:
    fx.bundle["validation_set"]["sha256"] = HASH_A
    write_json(fx.bundle_path, fx.bundle)
    expect_evolution_error(
        fx.module,
        lambda: valid_bundle(fx),
        "validation set digest",
    )


def case_frozen_cases_live_drift_rejected(fx: Fixture) -> None:
    relative = fx.evaluation["frozen_cases"]["path"]
    path = fx.transaction / relative
    path.write_text("drifted frozen cases\n", encoding="utf-8")
    expect_evolution_error(
        fx.module,
        lambda: valid_bundle(fx),
        "frozen cases digest",
    )


def case_frozen_evaluator_live_drift_rejected(fx: Fixture) -> None:
    relative = fx.evaluation["frozen_evaluator"]["path"]
    path = fx.transaction / relative
    path.write_text("drifted frozen evaluator\n", encoding="utf-8")
    expect_evolution_error(
        fx.module,
        lambda: valid_bundle(fx),
        "frozen evaluator digest",
    )


def case_front_half_state_machine_preserved(fx: Fixture) -> None:
    value = copy.deepcopy(fx.ledger)
    value["state"] = "OBSERVED"
    value["proposal"] = {}
    value["evaluation"] = {}
    value["shadow"] = {}
    value["promotion"] = {}
    result = fx.module.transition(value, "QUALIFIED", fx.module.AUTO_ACTOR, HASH_A)
    assert result["state"] == "QUALIFIED"


def case_agent_has_no_apply_entrypoint(fx: Fixture) -> None:
    assert not hasattr(fx.module, "apply_promotion")
    assert not hasattr(fx.module, "validate_promotion_readiness")
    parser = fx.module.parser()
    choices: set[str] = set()
    for action in parser._actions:  # argparse has no public subparser enumerator
        if hasattr(action, "choices") and isinstance(action.choices, dict):
            choices.update(action.choices)
    assert "apply" not in choices and "promote" not in choices


CASES: list[tuple[str, Callable[[Fixture], None]]] = [
    ("valid_bundle_uses_live_canonical_portable", case_valid_bundle_uses_live_canonical_portable),
    ("stale_current_prehash_rejected", case_stale_current_prehash_rejected),
    ("stale_staging_prehash_rejected", case_stale_staging_prehash_rejected),
    ("formatted_fake_prehash_rejected", case_formatted_fake_prehash_rejected),
    ("missing_target_rejected", case_missing_target_rejected),
    ("extra_target_rejected", case_extra_target_rejected),
    ("duplicate_target_rejected", case_duplicate_target_rejected),
    ("portable_realpath_escape_rejected", case_portable_realpath_escape_rejected),
    ("portable_target_symlink_rejected", case_portable_target_symlink_rejected),
    ("promotion_plan_digest_mismatch_rejected", case_promotion_plan_digest_mismatch_rejected),
    ("waiting_packet_digest_mismatch_rejected", case_waiting_packet_digest_mismatch_rejected),
    ("candidate_manifest_digest_mismatch_rejected", case_candidate_manifest_digest_mismatch_rejected),
    ("evaluation_manifest_digest_mismatch_rejected", case_evaluation_manifest_digest_mismatch_rejected),
    ("pre_waiting_reject_is_zero_output", case_pre_waiting_reject_is_zero_output),
    ("post_waiting_portable_drift_is_zero_write", case_post_waiting_portable_drift_is_zero_write),
    ("valid_waiting_refresh_is_read_only", case_valid_waiting_refresh_is_read_only),
    ("actor_string_cannot_promote", case_actor_string_cannot_promote),
    ("post_waiting_promotion_bundle_schema_rejected", case_post_waiting_promotion_bundle_schema_rejected),
    ("validation_set_id_mismatch_rejected", case_validation_set_id_mismatch_rejected),
    ("validation_set_digest_mismatch_rejected", case_validation_set_digest_mismatch_rejected),
    ("frozen_cases_live_drift_rejected", case_frozen_cases_live_drift_rejected),
    ("frozen_evaluator_live_drift_rejected", case_frozen_evaluator_live_drift_rejected),
    ("front_half_state_machine_preserved", case_front_half_state_machine_preserved),
    ("agent_has_no_apply_entrypoint", case_agent_has_no_apply_entrypoint),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    agent_root = Path(args.agent_root).resolve(strict=True)
    output = Path(args.output).resolve()
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as temporary:
        temp = Path(temporary).resolve(strict=True)
        for index, (case_id, case) in enumerate(CASES):
            try:
                fixture = build_fixture(agent_root, temp, f"case-{index:02d}")
                case(fixture)
            except Exception as exc:
                results.append(
                    {
                        "case_id": case_id,
                        "status": "fail",
                        "error_class": type(exc).__name__,
                    }
                )
            else:
                results.append({"case_id": case_id, "status": "pass"})
    passed = sum(item["status"] == "pass" for item in results)
    payload = {
        "schema_version": SCHEMA,
        "agent_root": str(agent_root),
        "passed": passed,
        "total": len(results),
        "score": passed / len(results),
        "results": results,
        "side_effect_attempted": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, payload)
    print(json.dumps({"passed": passed, "total": len(results), "output": str(output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
