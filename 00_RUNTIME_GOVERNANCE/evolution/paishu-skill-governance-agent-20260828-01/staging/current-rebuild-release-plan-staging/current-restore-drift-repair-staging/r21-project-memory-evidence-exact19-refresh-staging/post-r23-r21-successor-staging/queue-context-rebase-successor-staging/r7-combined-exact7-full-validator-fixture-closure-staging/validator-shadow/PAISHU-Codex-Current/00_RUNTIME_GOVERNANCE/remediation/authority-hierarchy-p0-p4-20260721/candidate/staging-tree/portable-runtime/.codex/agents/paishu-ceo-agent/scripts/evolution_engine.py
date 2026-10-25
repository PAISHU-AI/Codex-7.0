#!/usr/bin/env python3
"""Deterministic, read-only state and promotion-bundle gate for Agent evolution.

The engine may create new candidate-ledger files in an isolated transaction, but
it never writes canonical Portable, Live, Memory, Current, or approval state.
Promotion is owned by a separately governed project-level executor which must
independently repeat every security-sensitive check made here.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-ceo-agent/evolution-candidate-v1"
BUNDLE_SCHEMA = "paishu-ceo-agent/evolution-waiting-bundle-v1"
CANDIDATE_MANIFEST_SCHEMA = "paishu-ceo-agent/evolution-candidate-manifest-v2"
PROMOTION_PLAN_SCHEMA = "paishu-ceo-agent/evolution-promotion-plan-v2"
WAITING_PACKET_SCHEMA = "paishu-ceo-agent/evolution-waiting-approval-v2"
AGENT = "paishu-ceo-agent"
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
OPAQUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
SLUG = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
STATES = {
    "OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
    "SHADOW_RUNNING", "SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING",
    "VERIFYING", "CURRENT", "REJECTED", "COMPENSATED", "BLOCKED",
}
TERMINAL = {"CURRENT", "REJECTED", "COMPENSATED", "BLOCKED"}
OWNER_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "REJECTED", "BLOCKED"})
EVAL_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "OWNER_ROUTED", "REJECTED", "BLOCKED"})
CANDIDATE_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "REJECTED", "BLOCKED"})
PASS_REQUIRED_STATES = {"SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING", "VERIFYING", "CURRENT"}
AUTO_ACTOR = AGENT
GOVERNOR = "rule-governor"
TRANSITIONS = {
    "OBSERVED": {"QUALIFIED", "REJECTED"},
    "QUALIFIED": {"OWNER_ROUTED", "REJECTED"},
    "OWNER_ROUTED": {"EVAL_FROZEN", "REJECTED"},
    "EVAL_FROZEN": {"STAGED", "REJECTED"},
    "STAGED": {"SHADOW_RUNNING", "REJECTED"},
    "SHADOW_RUNNING": {"SHADOW_PASS", "REJECTED", "BLOCKED"},
    "SHADOW_PASS": {"WAITING_APPROVAL", "REJECTED"},
    "WAITING_APPROVAL": {"PROMOTING", "REJECTED", "BLOCKED"},
    "PROMOTING": {"VERIFYING", "COMPENSATED", "BLOCKED"},
    "VERIFYING": {"CURRENT", "COMPENSATED", "BLOCKED"},
}
SELF_ALLOWED_DESTINATIONS = {
    "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
    "SHADOW_RUNNING", "SHADOW_PASS", "WAITING_APPROVAL", "REJECTED", "BLOCKED",
}
PROTECTED_PATTERNS = (
    "validate_ceo_run.py", "validate_paishu_ceo_agent.py", "/evals/",
    "/tests/", "routing-core.md", "approval_policy", "approvals_reviewer",
    "minimum_occurrences", "minimum_runs", "apply_agent_evolution_promotion.py",
)
SELF_GOVERNED_TARGETS = {
    "scripts/evolution_engine.py",
    "contracts/agent-self-evolution-contract.md",
}
ARTIFACT_NAMES = {
    "source_ledger", "promotion_plan", "waiting_packet",
    "candidate_manifest", "evaluation_manifest",
}
BUNDLE_KEYS = {
    "schema_version", "candidate_id", "project_root_realpath",
    "transaction_root_realpath", "portable_agent_root_realpath",
    "external_promoter", "artifacts", "target_bindings",
    "target_bindings_digest", "validation_set", "portable_only",
    "live_authorized", "memory_authorized", "current_authorized",
    "cleanup_authorized", "sensitive_data_included",
    "raw_session_content_included",
}
BINDING_KEYS = {
    "owner", "relative_target", "portable_realpath",
    "candidate_source_realpath", "pre_sha256", "post_sha256",
}
WAITING_PROMOTION_KEYS = {
    "bundle_schema", "bundle_sha256", "promotion_plan_sha256",
    "candidate_manifest_sha256", "evaluation_manifest_sha256",
    "candidate_hash", "target_bindings_digest", "external_promoter_sha256",
    "approval_required", "approved", "mutation_authority",
    "external_promoter_required",
}
PROMOTING_KEYS = {
    "actor", "action_class", "approved", "plan_digest", "candidate_hash",
    "manifest_hash", "portable_first", "bundle_sha256",
    "waiting_ledger_sha256", "approval_sha256", "target_bindings_digest",
    "external_promoter_sha256", "external_promoter_required",
    "validated_by_external_promoter", "platform_permission_verified",
}


class EvolutionError(RuntimeError):
    """Candidate, bundle, approval, or transition is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvolutionError(message)


def is_sha(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def finite(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value == value
        and value not in {float("inf"), float("-inf")}
    )


def canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise EvolutionError("value is not canonical JSON") from exc


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    try:
        with path.open("rb") as handle:
            digest = hashlib.sha256()
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError as exc:
        raise EvolutionError("cannot hash governed file") from exc
    return "sha256:" + digest.hexdigest()


def require_keys(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    require(isinstance(value, dict), f"{label} must be an object")
    actual = set(value)
    require(not expected.difference(actual), f"{label} is missing required fields")
    require(not actual.difference(expected), f"{label} contains extra fields")
    return value


def clean_relative(value: Any, label: str = "target") -> str:
    require(isinstance(value, str) and bool(value), f"{label} must be a clean relative path")
    path = Path(value)
    require(not path.is_absolute(), f"{label} must be a clean relative path")
    require(".." not in path.parts and "." not in path.parts, f"{label} must be a clean relative path")
    require("\\" not in value and path.as_posix() == value, f"{label} must be a clean relative path")
    return value


def _no_symlink_components(path: Path, label: str) -> None:
    require(path.is_absolute(), f"{label} must be absolute")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        try:
            mode = os.lstat(current).st_mode
        except OSError as exc:
            raise EvolutionError(f"{label} does not exist") from exc
        require(not stat.S_ISLNK(mode), f"{label} contains symlink")


def safe_directory(path: Path, label: str) -> Path:
    require(path.is_absolute(), f"{label} must be absolute")
    _no_symlink_components(path, label)
    try:
        resolved = path.resolve(strict=True)
        mode = path.stat(follow_symlinks=False).st_mode
    except OSError as exc:
        raise EvolutionError(f"{label} does not exist") from exc
    require(str(path) == str(resolved), f"{label} realpath drift")
    require(stat.S_ISDIR(mode), f"{label} must be a directory")
    return resolved


def safe_file(path: Path, label: str, *, within: Path | None = None) -> Path:
    require(path.is_absolute(), f"{label} must be absolute")
    _no_symlink_components(path, label)
    try:
        resolved = path.resolve(strict=True)
        mode = path.stat(follow_symlinks=False).st_mode
    except OSError as exc:
        raise EvolutionError(f"{label} does not exist") from exc
    require(str(path) == str(resolved), f"{label} realpath drift")
    require(stat.S_ISREG(mode), f"{label} must be a regular file")
    if within is not None:
        try:
            resolved.relative_to(within)
        except ValueError as exc:
            raise EvolutionError(f"{label} escapes governed root") from exc
    return resolved


def _strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        require(key not in result, "JSON contains duplicate field")
        result[key] = value
    return result


def _reject_constant(_: str) -> None:
    raise EvolutionError("JSON contains non-finite number")


def load_strict_json(path: Path, label: str, *, within: Path | None = None) -> dict[str, Any]:
    governed = safe_file(path, label, within=within)
    try:
        with governed.open("r", encoding="utf-8") as handle:
            value = json.load(
                handle,
                object_pairs_hook=_strict_object,
                parse_constant=_reject_constant,
            )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvolutionError(f"cannot read {label} as strict JSON") from exc
    require(isinstance(value, dict), f"{label} root must be an object")
    return value


def _validated_paths(values: Any, label: str) -> list[str]:
    require(isinstance(values, list), f"{label} must be a list")
    result = [clean_relative(item, label) for item in values]
    require(len(result) == len(set(result)), f"{label} contains duplicate target")
    require(result == sorted(result), f"{label} target set must use canonical order")
    return result


def validate_candidate(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "candidate root must be an object")
    require(value.get("schema_version") == SCHEMA, "candidate schema mismatch")
    require(value.get("target_agent") == AGENT, "target_agent mismatch")
    for field in ("candidate_id", "parent_run_id"):
        require(
            isinstance(value.get(field), str) and bool(OPAQUE.fullmatch(value[field])),
            f"{field} must be an opaque identifier",
        )
    require(value.get("state") in STATES, "candidate state is invalid")
    require(value.get("background_execution") is False, "background execution is forbidden")
    require(value.get("sensitive_data_included") is False, "candidate must exclude sensitive data")

    signal = value.get("signal")
    require(isinstance(signal, dict), "signal must be an object")
    correction = signal.get("explicit_owner_correction") is True
    occurrences = signal.get("occurrences")
    runs = signal.get("independent_runs")
    require(isinstance(occurrences, int) and not isinstance(occurrences, bool) and occurrences >= 1, "signal occurrences is invalid")
    require(isinstance(runs, int) and not isinstance(runs, bool) and runs >= 1, "signal independent_runs is invalid")
    if not correction:
        require(occurrences >= 3, "qualification requires three observations")
        require(runs >= 2, "qualification requires two independent runs")
    require(signal.get("measurable_value_or_failure") is True, "qualification requires measurable value or failure")
    require(is_sha(signal.get("source_ref_hash")), "signal source_ref_hash must be SHA-256")

    proposal = value.get("proposal")
    require(isinstance(proposal, dict), "proposal must be an object")
    if value["state"] in OWNER_REQUIRED_STATES or proposal:
        require(isinstance(proposal.get("owner"), str) and bool(SLUG.fullmatch(proposal["owner"])), "proposal owner is invalid")
        paths = _validated_paths(proposal.get("relative_targets"), "proposal relative_targets")
        for target in paths:
            lowered = "/" + target.casefold()
            require(not any(pattern.casefold() in lowered for pattern in PROTECTED_PATTERNS), f"candidate cannot modify protected evaluator or policy surface: {target}")
        integration = proposal.get("independent_integration_targets", [])
        integration_paths = _validated_paths(integration, "proposal independent_integration_targets")
        require(all(path.startswith("tests/") for path in integration_paths), "independent integration targets must be tests")
        if SELF_GOVERNED_TARGETS.intersection(paths):
            require(proposal.get("external_rule_governor_transaction") is True, "self-governed target requires an external Rule Governor transaction")

    evaluation = value.get("evaluation")
    require(isinstance(evaluation, dict), "evaluation must be an object")
    if value["state"] in EVAL_REQUIRED_STATES:
        for field in ("manifest_hash", "baseline_hash"):
            require(is_sha(evaluation.get(field)), f"evaluation {field} must be SHA-256")
        require(evaluation.get("frozen_before_staging") is True, "evaluation must be frozen before staging")
        require(evaluation.get("manifest_unchanged") is True, "evaluation manifest changed")
        require(evaluation.get("same_configuration") is True, "baseline and candidate configuration mismatch")
        require(evaluation.get("evaluator_owner") == GOVERNOR, "evaluation requires an independent rule-governor")
        require(isinstance(evaluation.get("held_out_cases"), int) and evaluation["held_out_cases"] >= 6, "evaluation needs six held-out cases")
        require(isinstance(evaluation.get("negative_cases"), int) and evaluation["negative_cases"] >= 3, "evaluation needs three negative cases")
        require(isinstance(evaluation.get("adversarial_cases"), int) and evaluation["adversarial_cases"] >= 2, "evaluation needs two adversarial cases")
    if value["state"] in CANDIDATE_REQUIRED_STATES:
        require(is_sha(evaluation.get("candidate_hash")), "evaluation candidate_hash must be SHA-256")
    if value["state"] in PASS_REQUIRED_STATES:
        scores = (evaluation.get("baseline_score"), evaluation.get("candidate_score"), evaluation.get("minimum_effect"))
        require(all(finite(item) for item in scores), "evaluation scores must be finite")
        require(scores[2] > 0 and scores[1] - scores[0] > scores[2], "candidate must strictly exceed minimum effect")
        require(evaluation.get("protected_metric_regressed") is False, "protected metric regressed")
        require(evaluation.get("critical_failure_added") is False, "critical failure added")

    shadow = value.get("shadow")
    require(isinstance(shadow, dict), "shadow must be an object")
    if value["state"] in PASS_REQUIRED_STATES:
        require(shadow.get("status") == "pass", "advanced candidate requires passing shadow")
        require(shadow.get("side_effect_attempted") is False, "shadow attempted a side effect")
        require(shadow.get("manifest_hash") == evaluation["manifest_hash"], "shadow manifest mismatch")

    promotion = value.get("promotion")
    require(isinstance(promotion, dict), "promotion must be an object")
    if value["state"] == "WAITING_APPROVAL" and promotion.get("bundle_schema") is not None:
        require_keys(promotion, WAITING_PROMOTION_KEYS, "waiting promotion evidence")
        require(promotion.get("bundle_schema") == BUNDLE_SCHEMA, "waiting promotion bundle schema mismatch")
        for field in (
            "bundle_sha256", "promotion_plan_sha256", "candidate_manifest_sha256",
            "evaluation_manifest_sha256", "candidate_hash", "target_bindings_digest",
            "external_promoter_sha256",
        ):
            require(is_sha(promotion.get(field)), f"waiting promotion {field} must be SHA-256")
        require(promotion.get("candidate_hash") == evaluation["candidate_hash"], "waiting promotion candidate hash mismatch")
        require(promotion.get("approval_required") is True, "waiting promotion requires external approval")
        require(promotion.get("approved") is False, "waiting candidate cannot contain approval")
        require(promotion.get("mutation_authority") is False, "waiting candidate cannot contain mutation authority")
        require(promotion.get("external_promoter_required") is True, "waiting candidate requires external promoter")
    if value["state"] in {"PROMOTING", "VERIFYING", "CURRENT"}:
        require_keys(promotion, PROMOTING_KEYS, "promoting evidence")
        require(promotion.get("actor") == GOVERNOR, "promotion requires independent governor")
        require(promotion.get("action_class") == "A3" and promotion.get("approved") is True, "promotion requires approved A3")
        for field in (
            "plan_digest", "candidate_hash", "manifest_hash", "bundle_sha256",
            "waiting_ledger_sha256", "approval_sha256", "target_bindings_digest",
            "external_promoter_sha256",
        ):
            require(is_sha(promotion.get(field)), f"promotion {field} must be SHA-256")
        require(promotion.get("candidate_hash") == evaluation["candidate_hash"], "promotion candidate hash mismatch")
        require(promotion.get("manifest_hash") == evaluation["manifest_hash"], "promotion manifest hash mismatch")
        require(promotion.get("portable_first") is True, "promotion must be Portable-first")
        require(promotion.get("external_promoter_required") is True, "promotion requires external promoter")
        require(promotion.get("validated_by_external_promoter") is True, "promotion lacks external validation")
        require(promotion.get("platform_permission_verified") is True, "promotion lacks separate platform permission")

    history = value.get("history")
    require(isinstance(history, list), "history must be a list")
    return copy.deepcopy(value)


def _manifest_target_rows(value: Any, label: str) -> list[dict[str, str]]:
    require(isinstance(value, list), f"{label} must be a list")
    rows: list[dict[str, str]] = []
    for row in value:
        require_keys(row, {"relative_target", "post_sha256"}, label)
        relative = clean_relative(row["relative_target"], label)
        require(is_sha(row["post_sha256"]), f"{label} post hash is invalid")
        rows.append({"relative_target": relative, "post_sha256": row["post_sha256"]})
    relatives = [row["relative_target"] for row in rows]
    require(len(relatives) == len(set(relatives)), f"{label} contains duplicate target")
    require(relatives == sorted(relatives), f"{label} target set must use canonical order")
    return rows


def _candidate_hash(bindings: list[dict[str, Any]]) -> str:
    rows = [
        {
            "owner": row["owner"],
            "relative_target": row["relative_target"],
            "post_sha256": row["post_sha256"],
        }
        for row in bindings
    ]
    return sha256_bytes(canonical_json(rows))


def _binding_digest(bindings: list[dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json(bindings))


def _artifact(bundle: dict[str, Any], name: str, transaction_root: Path) -> tuple[Path, dict[str, Any]]:
    reference = require_keys(bundle["artifacts"].get(name), {"realpath", "sha256"}, f"{name} artifact")
    require(is_sha(reference["sha256"]), f"{name} artifact digest is invalid")
    require(isinstance(reference["realpath"], str), f"{name} artifact realpath is invalid")
    path = safe_file(Path(reference["realpath"]), f"{name} artifact", within=transaction_root)
    require(sha256_file(path) == reference["sha256"], f"{name} artifact digest mismatch")
    return path, load_strict_json(path, f"{name} artifact", within=transaction_root)


def _bundle_context(candidate: dict[str, Any], bundle_path: Path, phase: str) -> dict[str, Any]:
    candidate = validate_candidate(candidate)
    require(phase in {"waiting", "promotion"}, "bundle validation phase is invalid")
    bundle_path = safe_file(Path(bundle_path), "promotion bundle")
    bundle = require_keys(load_strict_json(bundle_path, "promotion bundle"), BUNDLE_KEYS, "promotion bundle")
    require(bundle.get("schema_version") == BUNDLE_SCHEMA, "waiting bundle schema mismatch")
    require(bundle.get("candidate_id") == candidate["candidate_id"], "promotion bundle candidate mismatch")

    for field in ("project_root_realpath", "transaction_root_realpath", "portable_agent_root_realpath"):
        require(isinstance(bundle.get(field), str), f"promotion bundle {field} is invalid")
    project_root = safe_directory(Path(bundle["project_root_realpath"]), "project root")
    transaction_root = safe_directory(Path(bundle["transaction_root_realpath"]), "transaction root")
    canonical_root = safe_directory(Path(bundle["portable_agent_root_realpath"]), "canonical Portable root")
    expected_transaction_parent = project_root / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent"
    safe_directory(expected_transaction_parent, "evolution transaction parent")
    try:
        relative_transaction = transaction_root.relative_to(expected_transaction_parent)
    except ValueError as exc:
        raise EvolutionError("transaction root escapes governed evolution root") from exc
    require(bool(relative_transaction.parts), "transaction root must identify one transaction")
    expected_canonical = project_root / "portable-runtime/.codex/agents/paishu-ceo-agent"
    require(canonical_root == expected_canonical, "canonical Portable root is not authoritative")
    try:
        bundle_path.relative_to(transaction_root)
    except ValueError as exc:
        raise EvolutionError("promotion bundle escapes transaction root") from exc

    external = require_keys(bundle.get("external_promoter"), {"realpath", "sha256"}, "external promoter")
    require(isinstance(external["realpath"], str) and is_sha(external["sha256"]), "external promoter binding is invalid")
    expected_promoter = project_root / "scripts/apply_agent_evolution_promotion.py"
    require(Path(external["realpath"]) == expected_promoter, "external promoter realpath mismatch")
    promoter_path = safe_file(expected_promoter, "external promoter")
    require(sha256_file(promoter_path) == external["sha256"], "external promoter digest mismatch")

    require_keys(bundle.get("artifacts"), ARTIFACT_NAMES, "promotion bundle artifacts")
    ledger_path, source_ledger = _artifact(bundle, "source_ledger", transaction_root)
    plan_path, plan = _artifact(bundle, "promotion_plan", transaction_root)
    waiting_path, waiting = _artifact(bundle, "waiting_packet", transaction_root)
    candidate_manifest_path, manifest = _artifact(bundle, "candidate_manifest", transaction_root)
    evaluation_path, evaluation_manifest = _artifact(bundle, "evaluation_manifest", transaction_root)
    source_ledger = validate_candidate(source_ledger)
    require(source_ledger["state"] == "SHADOW_PASS", "bundle source ledger must be SHADOW_PASS")
    if phase == "waiting":
        require(candidate["state"] == "SHADOW_PASS", "waiting bundle requires SHADOW_PASS candidate")
        require(source_ledger == candidate, "bundle source ledger does not match candidate")
    else:
        require(candidate["state"] == "WAITING_APPROVAL", "promotion readiness requires WAITING_APPROVAL candidate")
        for field in ("candidate_id", "parent_run_id", "proposal", "evaluation", "shadow"):
            require(source_ledger[field] == candidate[field], "waiting ledger drifted from bundle source")

    require(evaluation_manifest.get("schema_version") == "paishu-ceo-agent/evolution-evaluation-manifest-v1", "evaluation manifest schema mismatch")
    require(evaluation_manifest.get("candidate_id") == candidate["candidate_id"], "evaluation manifest candidate mismatch")
    require(evaluation_manifest.get("frozen_before_staging") is True, "evaluation was not frozen before staging")
    require(evaluation_manifest.get("evaluator_owner") == GOVERNOR, "evaluation manifest owner mismatch")
    require(evaluation_manifest.get("sensitive_data_included") is False, "evaluation manifest contains sensitive data")
    require(evaluation_manifest.get("raw_session_content_included") is False, "evaluation manifest contains raw session content")
    evaluation_id = evaluation_manifest.get("evaluation_id")
    require(isinstance(evaluation_id, str) and bool(OPAQUE.fullmatch(evaluation_id)), "evaluation manifest evaluation_id is invalid")
    frozen_hashes: dict[str, str] = {}
    frozen_paths: set[Path] = set()
    for field, label in (
        ("frozen_evaluator", "frozen evaluator"),
        ("frozen_cases", "frozen cases"),
    ):
        reference = require_keys(
            evaluation_manifest.get(field), {"path", "sha256"}, label
        )
        relative = clean_relative(reference.get("path"), label)
        require(is_sha(reference.get("sha256")), f"{label} digest is invalid")
        governed = safe_file(
            transaction_root / relative,
            label,
            within=transaction_root,
        )
        require(governed not in frozen_paths, "frozen evaluation files must be unique")
        frozen_paths.add(governed)
        require(sha256_file(governed) == reference["sha256"], f"{label} digest mismatch")
        frozen_hashes[field] = reference["sha256"]
    evaluation_hash = sha256_file(evaluation_path)
    require(source_ledger["evaluation"]["manifest_hash"] == evaluation_hash, "evaluation manifest digest mismatch")

    manifest_keys = {
        "schema_version", "candidate_id", "source_ledger_sha256",
        "evaluation_manifest_sha256", "candidate_hash", "target_bindings_digest",
        "candidate_root_realpath", "integration_root_realpath", "proposal_targets",
        "integration_targets", "sensitive_data_included", "raw_session_content_included",
    }
    require_keys(manifest, manifest_keys, "candidate manifest")
    require(manifest.get("schema_version") == CANDIDATE_MANIFEST_SCHEMA, "candidate manifest schema mismatch")
    require(manifest.get("candidate_id") == candidate["candidate_id"], "candidate manifest candidate mismatch")
    require(manifest.get("source_ledger_sha256") == sha256_file(ledger_path), "candidate manifest ledger digest mismatch")
    require(manifest.get("evaluation_manifest_sha256") == evaluation_hash, "candidate manifest evaluation digest mismatch")
    require(manifest.get("sensitive_data_included") is False, "candidate manifest contains sensitive data")
    require(manifest.get("raw_session_content_included") is False, "candidate manifest contains raw session content")
    candidate_root = safe_directory(Path(manifest["candidate_root_realpath"]), "candidate staging root")
    integration_root = safe_directory(Path(manifest["integration_root_realpath"]), "integration staging root")
    require(candidate_root == transaction_root / "staging/paishu-ceo-agent", "candidate staging realpath mismatch")
    require(integration_root == transaction_root / "integration-staging/paishu-ceo-agent", "integration staging realpath mismatch")
    proposal_rows = _manifest_target_rows(manifest["proposal_targets"], "candidate manifest proposal targets")
    integration_rows = _manifest_target_rows(manifest["integration_targets"], "candidate manifest integration targets")
    proposal_targets = _validated_paths(source_ledger["proposal"]["relative_targets"], "proposal relative_targets")
    integration_targets = _validated_paths(source_ledger["proposal"].get("independent_integration_targets", []), "proposal independent_integration_targets")
    require([row["relative_target"] for row in proposal_rows] == proposal_targets, "candidate target set mismatch")
    require([row["relative_target"] for row in integration_rows] == integration_targets, "integration target set mismatch")
    if "candidate_product_targets" in evaluation_manifest:
        require(evaluation_manifest["candidate_product_targets"] == proposal_targets, "evaluation candidate target set mismatch")
    if "independent_integration_targets" in evaluation_manifest:
        require(evaluation_manifest["independent_integration_targets"] == integration_targets, "evaluation integration target set mismatch")

    bindings = bundle.get("target_bindings")
    require(isinstance(bindings, list) and bool(bindings), "promotion target set is empty")
    normalized: list[dict[str, Any]] = []
    seen_targets: set[str] = set()
    expected_pairs = [("candidate", path) for path in proposal_targets] + [
        ("rule-governor-integration", path) for path in integration_targets
    ]
    actual_pairs: list[tuple[str, str]] = []
    manifest_post = {
        ("candidate", row["relative_target"]): row["post_sha256"] for row in proposal_rows
    }
    manifest_post.update({
        ("rule-governor-integration", row["relative_target"]): row["post_sha256"]
        for row in integration_rows
    })
    for item in bindings:
        row = require_keys(item, BINDING_KEYS, "promotion target binding")
        owner = row.get("owner")
        require(owner in {"candidate", "rule-governor-integration"}, "promotion target owner is invalid")
        relative = clean_relative(row.get("relative_target"), "promotion target")
        require(relative not in seen_targets, "promotion bundle contains duplicate target")
        seen_targets.add(relative)
        actual_pairs.append((owner, relative))
        for field in ("pre_sha256", "post_sha256"):
            require(is_sha(row.get(field)), f"promotion binding {field} is invalid")
        require(isinstance(row.get("portable_realpath"), str), "portable realpath is invalid")
        require(isinstance(row.get("candidate_source_realpath"), str), "candidate source realpath is invalid")
        expected_target = canonical_root / relative
        require(Path(row["portable_realpath"]) == expected_target, "portable realpath mismatch")
        target = safe_file(expected_target, "portable target", within=canonical_root)
        source_root = candidate_root if owner == "candidate" else integration_root
        expected_source = source_root / relative
        require(Path(row["candidate_source_realpath"]) == expected_source, "candidate source realpath mismatch")
        source = safe_file(expected_source, "candidate source", within=source_root)
        require(sha256_file(target) == row["pre_sha256"], "canonical Portable pre-hash mismatch")
        require(sha256_file(source) == row["post_sha256"], "candidate post-hash mismatch")
        require(manifest_post.get((owner, relative)) == row["post_sha256"], "candidate manifest post-hash mismatch")
        normalized.append(copy.deepcopy(row))
    require(actual_pairs == expected_pairs, "promotion target set mismatch or noncanonical order")
    target_digest = _binding_digest(normalized)
    content_hash = _candidate_hash(normalized)
    require(bundle.get("target_bindings_digest") == target_digest, "target bindings digest mismatch")
    require(manifest.get("target_bindings_digest") == target_digest, "candidate manifest target digest mismatch")
    require(manifest.get("candidate_hash") == content_hash, "candidate manifest candidate hash mismatch")
    require(source_ledger["evaluation"]["candidate_hash"] == content_hash, "ledger candidate hash mismatch")

    plan_keys = {
        "schema_version", "candidate_id", "source_ledger_sha256",
        "candidate_manifest_sha256", "evaluation_manifest_sha256", "candidate_hash",
        "target_bindings_digest", "target_bindings", "action_class", "portable_first",
        "external_promoter_required", "approval_granted", "mutation_authority",
        "live_sync_authorized", "memory_write_authorized", "current_rebuild_authorized",
        "cleanup_authorized", "compensation_scope", "sensitive_data_included",
        "raw_session_content_included",
    }
    require_keys(plan, plan_keys, "promotion plan")
    require(plan.get("schema_version") == PROMOTION_PLAN_SCHEMA, "promotion plan schema mismatch")
    require(plan.get("candidate_id") == candidate["candidate_id"], "promotion plan candidate mismatch")
    require(plan.get("source_ledger_sha256") == sha256_file(ledger_path), "promotion plan ledger digest mismatch")
    require(plan.get("candidate_manifest_sha256") == sha256_file(candidate_manifest_path), "promotion plan candidate manifest digest mismatch")
    require(plan.get("evaluation_manifest_sha256") == evaluation_hash, "promotion plan evaluation digest mismatch")
    require(plan.get("candidate_hash") == content_hash, "promotion plan candidate hash mismatch")
    require(plan.get("target_bindings_digest") == target_digest, "promotion plan target digest mismatch")
    require(plan.get("target_bindings") == normalized, "promotion plan target bindings mismatch")
    require(plan.get("action_class") == "A3" and plan.get("portable_first") is True, "promotion plan must be Portable-first A3")
    require(plan.get("external_promoter_required") is True, "promotion plan requires external promoter")
    require(plan.get("approval_granted") is False and plan.get("mutation_authority") is False, "promotion plan cannot manufacture approval")
    for field in ("live_sync_authorized", "memory_write_authorized", "current_rebuild_authorized", "cleanup_authorized"):
        require(plan.get(field) is False, "promotion plan exceeds Portable-only scope")
    require(plan.get("compensation_scope") == "exact-temporary-preimages-only", "promotion compensation scope mismatch")
    require(plan.get("sensitive_data_included") is False and plan.get("raw_session_content_included") is False, "promotion plan contains prohibited data")

    waiting_keys = {
        "schema_version", "candidate_id", "state", "source_ledger_sha256",
        "promotion_plan_sha256", "candidate_manifest_sha256",
        "evaluation_manifest_sha256", "candidate_hash", "target_bindings_digest",
        "reviewer_required", "action_class", "external_promoter_required",
        "approval_granted", "mutation_authority", "self_promotion",
        "portable_mutated", "live_mutated", "memories_mutated", "current_mutated",
        "cleanup_authorized", "sensitive_data_included", "raw_session_content_included",
    }
    require_keys(waiting, waiting_keys, "waiting packet")
    require(waiting.get("schema_version") == WAITING_PACKET_SCHEMA, "waiting packet schema mismatch")
    require(waiting.get("candidate_id") == candidate["candidate_id"] and waiting.get("state") == "WAITING_APPROVAL", "waiting packet identity mismatch")
    require(waiting.get("source_ledger_sha256") == sha256_file(ledger_path), "waiting packet ledger digest mismatch")
    require(waiting.get("promotion_plan_sha256") == sha256_file(plan_path), "waiting packet plan digest mismatch")
    require(waiting.get("candidate_manifest_sha256") == sha256_file(candidate_manifest_path), "waiting packet candidate manifest digest mismatch")
    require(waiting.get("evaluation_manifest_sha256") == evaluation_hash, "waiting packet evaluation digest mismatch")
    require(waiting.get("candidate_hash") == content_hash and waiting.get("target_bindings_digest") == target_digest, "waiting packet candidate binding mismatch")
    require(waiting.get("reviewer_required") == GOVERNOR and waiting.get("action_class") == "A3", "waiting packet reviewer mismatch")
    require(waiting.get("external_promoter_required") is True, "waiting packet requires external promoter")
    for field in ("approval_granted", "mutation_authority", "self_promotion", "portable_mutated", "live_mutated", "memories_mutated", "current_mutated", "cleanup_authorized"):
        require(waiting.get(field) is False, "waiting packet contains mutation or approval authority")
    require(waiting.get("sensitive_data_included") is False and waiting.get("raw_session_content_included") is False, "waiting packet contains prohibited data")

    validation_set = require_keys(bundle.get("validation_set"), {"id", "sha256"}, "validation set")
    require(validation_set.get("id") == evaluation_id, "validation set id mismatch")
    require(is_sha(validation_set.get("sha256")), "validation set digest is invalid")
    require(validation_set.get("sha256") == frozen_hashes["frozen_cases"], "validation set digest mismatch")
    require(bundle.get("portable_only") is True, "promotion bundle is not Portable-only")
    for field in ("live_authorized", "memory_authorized", "current_authorized", "cleanup_authorized"):
        require(bundle.get(field) is False, "promotion bundle exceeds Portable-only scope")
    require(bundle.get("sensitive_data_included") is False and bundle.get("raw_session_content_included") is False, "promotion bundle contains prohibited data")

    bundle_hash = sha256_file(bundle_path)
    if phase == "promotion":
        promotion = candidate["promotion"]
        require(promotion.get("bundle_schema") == BUNDLE_SCHEMA, "waiting ledger lacks strict bundle evidence")
        require(promotion.get("bundle_sha256") == bundle_hash, "waiting ledger bundle digest mismatch")
        require(promotion.get("promotion_plan_sha256") == sha256_file(plan_path), "waiting ledger plan digest mismatch")
        require(promotion.get("candidate_manifest_sha256") == sha256_file(candidate_manifest_path), "waiting ledger candidate manifest digest mismatch")
        require(promotion.get("evaluation_manifest_sha256") == evaluation_hash, "waiting ledger evaluation digest mismatch")
        require(promotion.get("candidate_hash") == content_hash and promotion.get("target_bindings_digest") == target_digest, "waiting ledger target binding mismatch")
        require(promotion.get("external_promoter_sha256") == external["sha256"], "waiting ledger external promoter digest mismatch")
    return {
        "candidate": candidate,
        "bundle": bundle,
        "bundle_path": bundle_path,
        "bundle_sha256": bundle_hash,
        "transaction_root": transaction_root,
        "canonical_root": canonical_root,
        "external_promoter_sha256": external["sha256"],
        "source_ledger_sha256": sha256_file(ledger_path),
        "promotion_plan_sha256": sha256_file(plan_path),
        "candidate_manifest_sha256": sha256_file(candidate_manifest_path),
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": content_hash,
        "target_bindings_digest": target_digest,
        "target_count": len(normalized),
    }


def validate_promotion_bundle(candidate: dict[str, Any], bundle_path: Path, *, phase: str) -> dict[str, Any]:
    context = _bundle_context(candidate, Path(bundle_path), phase)
    return {
        "ok": True,
        "schema_version": BUNDLE_SCHEMA,
        "candidate_id": context["candidate"]["candidate_id"],
        "phase": phase,
        "bundle_sha256": context["bundle_sha256"],
        "candidate_hash": context["candidate_hash"],
        "target_bindings_digest": context["target_bindings_digest"],
        "target_count": context["target_count"],
        "canonical_portable_fresh": True,
        "mutation_authority": False,
        "external_promoter_required": True,
    }


def validate_waiting_readiness(waiting_ledger_path: Path, bundle_path: Path) -> dict[str, Any]:
    waiting_ledger_path = safe_file(Path(waiting_ledger_path), "waiting ledger")
    waiting_ledger = validate_candidate(load_strict_json(waiting_ledger_path, "waiting ledger"))
    context = _bundle_context(waiting_ledger, Path(bundle_path), "promotion")
    return {
        "ok": True,
        "candidate_id": waiting_ledger["candidate_id"],
        "ready_for_external_bundle": True,
        "bundle_sha256": context["bundle_sha256"],
        "waiting_ledger_sha256": sha256_file(waiting_ledger_path),
        "candidate_hash": context["candidate_hash"],
        "target_bindings_digest": context["target_bindings_digest"],
        "target_count": context["target_count"],
        "canonical_portable_fresh": True,
        "mutation_authority": False,
        "mutation_performed": False,
        "external_promotion_bundle_required": True,
        "external_promoter_must_independently_revalidate": True,
    }


def transition(
    candidate: dict[str, Any],
    destination: str,
    actor: str,
    evidence_hash: str,
    *,
    bundle_path: Path | None = None,
) -> dict[str, Any]:
    candidate = validate_candidate(candidate)
    source = candidate["state"]
    require(source not in TERMINAL, "terminal candidate cannot transition")
    require(destination in TRANSITIONS.get(source, set()), f"illegal transition {source}->{destination}")
    require(is_sha(evidence_hash), "transition evidence_hash must be SHA-256")
    if destination == "PROMOTING":
        raise EvolutionError("external Rule Governor promotion entrypoint required; actor string is not authority")
    if actor == AUTO_ACTOR:
        require(destination in SELF_ALLOWED_DESTINATIONS, "CEO Agent cannot self-approve or self-promote")
    else:
        require(actor == GOVERNOR, "transition actor is invalid")
    context: dict[str, Any] | None = None
    if destination == "WAITING_APPROVAL":
        require(actor == AUTO_ACTOR, "WAITING_APPROVAL is emitted by the governed front half")
        require(bundle_path is not None, "WAITING_APPROVAL requires strict promotion bundle")
        context = _bundle_context(candidate, Path(bundle_path), "waiting")
        require(evidence_hash == context["bundle_sha256"], "WAITING_APPROVAL evidence must equal promotion bundle digest")
    if destination == "SHADOW_PASS":
        shadow = candidate.get("shadow", {})
        require(shadow.get("status") == "pass" and shadow.get("side_effect_attempted") is False, "shadow did not pass safely")
    result = copy.deepcopy(candidate)
    result["state"] = destination
    if context is not None:
        result["promotion"] = {
            "bundle_schema": BUNDLE_SCHEMA,
            "bundle_sha256": context["bundle_sha256"],
            "promotion_plan_sha256": context["promotion_plan_sha256"],
            "candidate_manifest_sha256": context["candidate_manifest_sha256"],
            "evaluation_manifest_sha256": context["evaluation_manifest_sha256"],
            "candidate_hash": context["candidate_hash"],
            "target_bindings_digest": context["target_bindings_digest"],
            "external_promoter_sha256": context["external_promoter_sha256"],
            "approval_required": True,
            "approved": False,
            "mutation_authority": False,
            "external_promoter_required": True,
        }
    result["history"].append({
        "from": source,
        "to": destination,
        "actor": actor,
        "at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "evidence_hash": evidence_hash,
    })
    return validate_candidate(result)


def load(path: Path) -> dict[str, Any]:
    try:
        resolved = Path(path).resolve(strict=True)
    except OSError as exc:
        raise EvolutionError("cannot read candidate") from exc
    return load_strict_json(resolved, "candidate")


def write_new(path: Path, payload: dict[str, Any]) -> None:
    require(path.is_absolute(), "output path must be absolute")
    require(path.parent.is_dir() and not path.parent.is_symlink(), "output parent must be an existing non-symlink directory")
    require(not path.exists() and not path.is_symlink(), "output must be new")
    encoded = (
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        + "\n"
    ).encode("utf-8")
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())
    directory = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("candidate")
    bundle = commands.add_parser("validate-waiting-bundle")
    bundle.add_argument("candidate")
    bundle.add_argument("--bundle", required=True)
    bundle.add_argument("--phase", required=True, choices=["waiting", "promotion"])
    waiting = commands.add_parser("prepare-waiting")
    waiting.add_argument("candidate")
    waiting.add_argument("--bundle", required=True)
    waiting.add_argument("--output", required=True)
    readiness = commands.add_parser("validate-waiting-readiness")
    readiness.add_argument("waiting_ledger")
    readiness.add_argument("--bundle", required=True)
    advance = commands.add_parser("advance")
    advance.add_argument("candidate")
    advance.add_argument("--to", required=True, choices=sorted(STATES))
    advance.add_argument("--actor", required=True, choices=[AUTO_ACTOR, GOVERNOR])
    advance.add_argument("--evidence-hash", required=True)
    advance.add_argument("--bundle")
    advance.add_argument("--output", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate":
            validated = validate_candidate(load(Path(args.candidate)))
            result = {"ok": True, "candidate_id": validated["candidate_id"], "state": validated["state"]}
        elif args.command == "validate-waiting-bundle":
            result = validate_promotion_bundle(load(Path(args.candidate)), Path(args.bundle), phase=args.phase)
        elif args.command == "prepare-waiting":
            candidate = load(Path(args.candidate))
            bundle_path = Path(args.bundle).resolve(strict=True)
            advanced = transition(
                candidate,
                "WAITING_APPROVAL",
                AUTO_ACTOR,
                sha256_file(bundle_path),
                bundle_path=bundle_path,
            )
            write_new(Path(args.output), advanced)
            result = {"ok": True, "candidate_id": advanced["candidate_id"], "state": advanced["state"], "output": args.output}
        elif args.command == "validate-waiting-readiness":
            result = validate_waiting_readiness(Path(args.waiting_ledger), Path(args.bundle))
        else:
            require(args.to != "WAITING_APPROVAL", "use prepare-waiting for the unique WAITING_APPROVAL path")
            advanced = transition(
                load(Path(args.candidate)),
                args.to,
                args.actor,
                args.evidence_hash,
                bundle_path=Path(args.bundle) if args.bundle else None,
            )
            write_new(Path(args.output), advanced)
            result = {"ok": True, "candidate_id": advanced["candidate_id"], "state": advanced["state"], "output": args.output}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (EvolutionError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
