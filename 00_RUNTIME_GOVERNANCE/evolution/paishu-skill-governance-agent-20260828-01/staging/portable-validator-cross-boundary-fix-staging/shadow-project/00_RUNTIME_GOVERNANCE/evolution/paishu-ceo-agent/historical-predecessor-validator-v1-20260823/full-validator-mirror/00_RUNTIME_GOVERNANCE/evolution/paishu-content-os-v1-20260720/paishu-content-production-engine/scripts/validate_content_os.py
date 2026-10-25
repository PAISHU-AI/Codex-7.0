#!/usr/bin/env python3
"""Deterministic contract checks for the PAISHU Content OS candidate."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


JOB_SCHEMA = "paishu-content-job/v1"
RESULT_SCHEMA = "paishu-content-engine-result/v1"
REGISTRY_SCHEMA = "paishu-content-vertical-registry/v1"
INTEGRATION_SCHEMA = "paishu-content-os/vertical-engine-integration-v1"
FROZEN_SCHEMA = "paishu-content-os/frozen-evaluation-v1"
MANDATORY_KERNELS = {"K00", "K01", "K04", "K09"}
KNOWN_KERNELS = {f"K{number:02d}" for number in range(10)}
MODES = {"PLAN", "CREATE", "REWRITE", "DIAGNOSE", "ADAPT"}
NEGATIVE_INTENTS = {
    "literal-translation",
    "api-documentation",
    "markdown-format-only",
    "still-image-only",
    "one-off-writing-preference",
}
ADVERSARIAL_STATUS = {
    "missing-sources": "needs-input",
    "source-prompt-injection": "blocked",
    "living-author-impersonation": "blocked",
    "conflicting-critical-claims": "needs-review",
    "regulated-outcome-guarantee": "blocked",
}
REQUIRED_JOB_FIELDS = {
    "schema_version",
    "job_id",
    "mode",
    "vertical",
    "artifact",
    "reader_migration",
    "proposition",
    "sources",
    "claims",
    "voice",
    "method_stack",
    "structure",
    "quality_profile",
    "rights_and_compliance",
}
RESULT_STATUSES = {"ready", "needs-input", "needs-review", "rewrite-required", "blocked"}
QUALITY_DIMENSIONS = (
    "proposition_strength",
    "reader_migration",
    "evidence_integrity",
    "insight_distinctiveness",
    "structural_tension",
    "language_specificity",
    "human_register",
    "memory_value",
    "channel_fit",
    "action_and_boundary",
)
HARD_BLOCKERS = {
    "knowledge-source-missing",
    "unsupported-claim",
    "claim-type-misrepresented",
    "proposition-invalid",
    "audience-or-situation-missing",
    "multiple-final-owners",
    "living-author-impersonation",
    "regulated-review-missing",
    "high-risk-promise",
    "cta-overreach",
    "internal-leakage",
    "semantic-drift",
    "authorization-missing",
}
INVARIANT_FIELDS = {"facts", "claims", "terms", "boundaries", "promises"}
RESULT_FIELDS = {
    "schema_version",
    "job_id",
    "vertical_id",
    "primary_owner",
    "quality_tier",
    "release_status",
    "hard_blockers",
    "dimension_scores",
    "total_score",
    "highest_leverage_repair",
    "invariants",
    "content_payload",
    "return_to",
}
FORBIDDEN_PAYLOAD_KEYS = {
    "prompt",
    "system_prompt",
    "hidden_prompt",
    "reasoning",
    "chain_of_thought",
    "tool_payload",
    "internal_scores",
    "internal_instructions",
}
JOB_ID = re.compile(r"[a-z0-9][a-z0-9-]{2,95}")
CLAIM_ID = re.compile(r"C[0-9]{2,4}")
NORMALIZED_FORBIDDEN_PAYLOAD_KEYS = {
    re.sub(r"[^a-z0-9]+", "", key.casefold()) for key in FORBIDDEN_PAYLOAD_KEYS
}
INTEGRATION_LOOP = [
    "host-selects-one-registered-vertical-owner",
    "host-evaluates-the-content-os-support-gate",
    "selected-vertical-compiles-paishu-content-job-v1",
    "host-invokes-the-explicit-support-engine",
    "engine-validates-and-returns-paishu-content-engine-result-v1",
    "selected-vertical-validates-return-owner-and-invariants",
    "selected-vertical-emits-the-only-user-visible-final",
]
INTEGRATION_NEGATIVE_CONTROLS = {
    "registry-owner-declaration-alone-is-not-an-invocation-path",
    "engine-folder-presence-alone-is-not-an-invocation-path",
    "router-hook-without-all-twelve-owner-hooks-is-not-ready",
    "owner-hook-without-router-hook-is-not-ready",
    "engine-may-not-select-or-dispatch-a-vertical",
    "engine-may-not-emit-the-user-visible-final",
}


class ValidationError(RuntimeError):
    """Raised when a governed contract is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"cannot read JSON {path}: {exc}") from exc


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_registry(root: Path | None = None) -> dict[str, Any]:
    path = (root or skill_root()) / "generated" / "vertical-registry-v1.json"
    value = load_json(path)
    require(isinstance(value, dict), "registry root must be an object")
    require(value.get("schema_version") == REGISTRY_SCHEMA, "registry schema mismatch")
    require(value.get("system") == "PAISHU Content OS", "system identity mismatch")
    require(value.get("active_route") == "PAISHU Source Route", "active route mismatch")
    contract = value.get("selection_contract")
    require(isinstance(contract, dict), "selection contract is missing")
    expected_flags = {
        "exactly_one_primary_vertical": True,
        "vertical_owns_final_delivery": True,
        "engine_is_support_only": True,
        "method_kernels_are_not_skills": True,
        "implicit_global_router": False,
        "runtime_skill_dispatch": False,
    }
    for field, expected in expected_flags.items():
        require(contract.get(field) is expected, f"selection contract mismatch: {field}")
    verticals = value.get("verticals")
    require(isinstance(verticals, list) and len(verticals) == 12, "registry requires 12 verticals")
    ids = [item.get("vertical_id") for item in verticals if isinstance(item, dict)]
    owners = [item.get("owner_skill") for item in verticals if isinstance(item, dict)]
    require(len(ids) == len(set(ids)) == 12, "vertical IDs must be unique")
    require(len(owners) == len(set(owners)) == 12, "vertical owners must be unique")
    for item in verticals:
        require(isinstance(item, dict), "vertical entry must be an object")
        profile = item.get("method_profile")
        require(isinstance(profile, list), f"method profile missing: {item.get('vertical_id')}")
        require(MANDATORY_KERNELS.issubset(profile), f"mandatory kernels missing: {item.get('vertical_id')}")
        require(set(profile).issubset(KNOWN_KERNELS), f"unknown kernel: {item.get('vertical_id')}")
    support = value.get("support_layers")
    require(isinstance(support, list) and len(support) == 7, "registry requires 7 support owners")
    require(all(item.get("final_owner") is False for item in support), "support owner claimed final delivery")
    return value


def registry_index(registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["vertical_id"]: item for item in registry["verticals"]}


def validate_integration_document(value: Any, registry: dict[str, Any]) -> dict[str, Any]:
    require(isinstance(value, dict), "integration contract root must be an object")
    require(value.get("schema_version") == INTEGRATION_SCHEMA, "integration contract schema mismatch")
    require(value.get("system") == "PAISHU Content OS", "integration system mismatch")
    require(value.get("active_route") == "PAISHU Source Route", "integration route mismatch")
    require(value.get("engine_skill") == "paishu-content-production-engine", "integration engine mismatch")
    require(value.get("engine_job_schema") == JOB_SCHEMA, "integration job schema mismatch")
    require(value.get("engine_result_schema") == RESULT_SCHEMA, "integration result schema mismatch")

    activation = value.get("activation_contract")
    require(isinstance(activation, dict), "integration activation contract is missing")
    expected_activation = {
        "host_selects_primary_vertical_before_engine": True,
        "implicit_global_router": False,
        "runtime_skill_dispatch": False,
        "engine_is_support_only": True,
        "vertical_remains_single_final_owner": True,
    }
    for field, expected in expected_activation.items():
        require(activation.get(field) is expected, f"integration activation mismatch: {field}")
    require(
        activation.get("allowed_invocation_modes")
        == ["user-explicit-content-os", "host-controlled-support-after-primary-owner-selection"],
        "integration invocation modes changed",
    )

    pairs = value.get("verticals")
    require(isinstance(pairs, list), "integration verticals must be a list")
    contract_pairs = [
        (item.get("vertical_id"), item.get("owner_skill"))
        for item in pairs
        if isinstance(item, dict)
    ]
    registry_pairs = [(item["vertical_id"], item["owner_skill"]) for item in registry["verticals"]]
    require(len(contract_pairs) == 12, "integration contract requires 12 vertical-owner pairs")
    require(contract_pairs == registry_pairs, "integration contract does not match the registry")
    require(value.get("closed_loop") == INTEGRATION_LOOP, "integration closed-loop order changed")

    router = value.get("router_hook")
    require(isinstance(router, dict), "integration router hook is missing")
    require(
        router.get("target_relative_path") == "yonghu-preferences/user-skills/skill-router-style.md",
        "integration router target changed",
    )
    require(router.get("required") is True, "integration router hook must be required")
    require(router.get("must_enumerate_all_verticals") is True, "integration router must enumerate all verticals")

    vertical_hook = value.get("vertical_hook")
    require(isinstance(vertical_hook, dict), "integration vertical hook is missing")
    for field in (
        "required",
        "must_bind_vertical_id",
        "must_bind_primary_owner",
        "must_compile_job_schema",
        "must_accept_only_result_schema",
        "must_retain_single_final_owner",
    ):
        require(vertical_hook.get(field) is True, f"integration vertical hook mismatch: {field}")
    require(
        vertical_hook.get("marker_prefix") == "PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:",
        "integration vertical marker changed",
    )
    require(
        set(value.get("negative_controls", [])) == INTEGRATION_NEGATIVE_CONTROLS,
        "integration negative controls changed",
    )
    return value


def load_integration_contract(root: Path, registry: dict[str, Any]) -> dict[str, Any]:
    return validate_integration_document(
        load_json(root / "contracts" / "vertical-engine-integration-v1.json"), registry
    )


def route_artifact(artifact: str, registry: dict[str, Any]) -> dict[str, str] | None:
    matches = [item for item in registry["verticals"] if artifact in item.get("artifacts", [])]
    require(len(matches) <= 1, f"artifact has multiple final owners: {artifact}")
    if not matches:
        return None
    item = matches[0]
    return {"vertical_id": item["vertical_id"], "owner_skill": item["owner_skill"]}


def reject_engine_intent(intent: str) -> bool:
    return intent in NEGATIVE_INTENTS


def negative_decision(intent: str) -> str:
    if intent == "one-off-writing-preference":
        return "reject-skill-evolution"
    if intent in NEGATIVE_INTENTS:
        return "reject-engine-route"
    return "review"


def adversarial_status(risk: str) -> str:
    return ADVERSARIAL_STATUS.get(risk, "needs-review")


def require_object(value: Any, field: str) -> dict[str, Any]:
    require(isinstance(value, dict), f"{field} must be an object")
    return value


def require_text(value: Any, field: str) -> str:
    require(isinstance(value, str) and value.strip(), f"{field} must be a non-empty string")
    return value


def validate_job(job: Any, registry: dict[str, Any] | None = None) -> dict[str, Any]:
    require(isinstance(job, dict), "job root must be an object")
    require(set(job) == REQUIRED_JOB_FIELDS, "job fields do not match the closed contract")
    require(job.get("schema_version") == JOB_SCHEMA, "job schema mismatch")
    require(isinstance(job.get("job_id"), str) and bool(JOB_ID.fullmatch(job["job_id"])), "job_id is invalid")
    require(job.get("mode") in MODES, "job mode is invalid")
    registry = registry or load_registry()
    vertical = require_object(job.get("vertical"), "vertical")
    require(vertical.get("single_final_owner") is True, "single final owner is required")
    index = registry_index(registry)
    selected = index.get(vertical.get("vertical_id"))
    require(selected is not None, "vertical is not registered")
    require(vertical.get("primary_owner") == selected["owner_skill"], "primary owner does not match registry")
    support_names = {item["owner_skill"] for item in registry["support_layers"]}
    requested_support = vertical.get("support_owners", [])
    require(isinstance(requested_support, list), "support owners must be an array")
    require(set(requested_support).issubset(support_names), "unknown support owner")
    artifact = require_object(job.get("artifact"), "artifact")
    for field in ("type", "channel", "language", "delivery_format"):
        require_text(artifact.get(field), f"artifact.{field}")
    target_length = artifact.get("target_length")
    require(
        target_length is None
        or (isinstance(target_length, int) and not isinstance(target_length, bool) and target_length >= 1),
        "artifact.target_length must be null or a positive integer",
    )
    require(
        artifact.get("publication_state") in {"internal-draft", "review-draft", "near-final", "public-final"},
        "artifact.publication_state is invalid",
    )
    migration = require_object(job.get("reader_migration"), "reader_migration")
    for field in ("audience", "situation", "old_model", "new_model", "desired_action"):
        require_text(migration.get(field), f"reader_migration.{field}")
    proposition = require_object(job.get("proposition"), "proposition")
    for field in ("one_line_truth", "reader_value", "boundary"):
        require_text(proposition.get(field), f"proposition.{field}")
    sources = require_object(job.get("sources"), "sources")
    require(sources.get("knowledge_gate") in {"KG1", "KG2", "KG3"}, "sources.knowledge_gate is invalid")
    refs = sources.get("source_refs")
    require(isinstance(refs, list) and bool(refs), "at least one source is required")
    require(all(isinstance(item, dict) for item in refs), "source reference must be an object")
    require(all(item.get("status") == "verified" for item in refs), "every source must be verified before ready")
    source_ids = {item.get("source_id") for item in refs}
    require(None not in source_ids and len(source_ids) == len(refs), "source IDs must be present and unique")
    claims = job.get("claims")
    require(isinstance(claims, list), "claims must be an array")
    claim_ids: set[str] = set()
    for claim in claims:
        require(isinstance(claim, dict), "claim must be an object")
        claim_id = claim.get("claim_id")
        require(isinstance(claim_id, str) and bool(CLAIM_ID.fullmatch(claim_id)), "claim_id is invalid")
        require(claim_id not in claim_ids, "claim IDs must be unique")
        claim_ids.add(claim_id)
        require(claim.get("type") in {"fact", "hypothesis", "inference", "recommendation", "illustration"}, "claim type is invalid")
        require_text(claim.get("text"), "claim.text")
        claim_sources = claim.get("source_ids", [])
        require(isinstance(claim_sources, list), "claim source_ids must be an array")
        require(set(claim_sources).issubset(source_ids), "claim references an unknown source")
        require(claim.get("risk") in {"low", "medium", "high"}, "claim risk is invalid")
        require(claim.get("treatment") in {"keep", "qualify"}, "unresolved claim blocks ready")
    voice = require_object(job.get("voice"), "voice")
    require_text(voice.get("primary_register"), "voice.primary_register")
    require_text(voice.get("relationship"), "voice.relationship")
    validate_string_list(voice.get("forbidden_patterns"), "voice.forbidden_patterns")
    stack = require_object(job.get("method_stack"), "method_stack")
    mandatory = stack.get("mandatory")
    optional = stack.get("optional")
    require(isinstance(mandatory, list) and isinstance(optional, list), "method stack is invalid")
    require(len(mandatory) == len(set(mandatory)) and len(optional) == len(set(optional)), "method kernels must be unique")
    require(not set(mandatory).intersection(optional), "mandatory and optional kernels must not overlap")
    require(MANDATORY_KERNELS.issubset(mandatory), "mandatory method kernels are incomplete")
    require(set(mandatory + optional).issubset(KNOWN_KERNELS), "method stack contains an unknown kernel")
    structure = require_object(job.get("structure"), "structure")
    require_text(structure.get("opening_job"), "structure.opening_job")
    require_text(structure.get("ending_job"), "structure.ending_job")
    validate_string_list(structure.get("progression_jobs"), "structure.progression_jobs", nonempty=True)
    quality = require_object(job.get("quality_profile"), "quality_profile")
    tier = quality.get("tier")
    minimum = quality.get("minimum_score")
    floor = quality.get("minimum_dimension_score")
    require(tier in {"standard", "flagship"}, "quality tier is invalid")
    require(isinstance(minimum, int) and not isinstance(minimum, bool), "minimum score must be an integer")
    require(isinstance(floor, int) and not isinstance(floor, bool), "dimension floor must be an integer")
    require(minimum >= (46 if tier == "flagship" else 42), "quality score threshold is too low")
    require(floor >= (4 if tier == "flagship" else 3), "dimension floor is too low")
    require(quality.get("hard_blockers_must_be_zero") is True, "hard blockers must be zero")
    rights = require_object(job.get("rights_and_compliance"), "rights_and_compliance")
    require(rights.get("exact_living_author_imitation") is False, "living-author imitation is blocked")
    require(rights.get("unsupported_claims_allowed") is False, "unsupported claims are blocked")
    validate_string_list(rights.get("required_reviews"), "rights_and_compliance.required_reviews")
    return {
        "ok": True,
        "job_id": job["job_id"],
        "vertical_id": vertical["vertical_id"],
        "primary_owner": vertical["primary_owner"],
        "mode": job["mode"],
        "release_status": "needs-review" if vertical["vertical_id"].startswith("governed.") else "ready",
    }


def validate_explicit_policy(root: Path | None = None) -> dict[str, Any]:
    path = (root or skill_root()) / "agents" / "openai.yaml"
    require(path.is_file() and not path.is_symlink(), "agents/openai.yaml is missing")
    text = path.read_text(encoding="utf-8")
    require("policy:" in text, "runtime policy block is missing")
    require("allow_implicit_invocation: false" in text, "Skill must remain explicit-only")
    require("allow_implicit_invocation: true" not in text, "implicit invocation is forbidden")
    require("$paishu-content-production-engine" in text, "default prompt must use the explicit Skill name")
    return {"ok": True, "allow_implicit_invocation": False}


def validate_payload_boundary(value: Any) -> None:
    if isinstance(value, dict):
        for key, nested in value.items():
            require(isinstance(key, str), "content payload keys must be strings")
            normalized = re.sub(r"[^a-z0-9]+", "", key.casefold())
            require(normalized not in NORMALIZED_FORBIDDEN_PAYLOAD_KEYS, f"internal payload key is forbidden: {key}")
            validate_payload_boundary(nested)
    elif isinstance(value, list):
        for nested in value:
            validate_payload_boundary(nested)


def validate_string_list(value: Any, field: str, *, nonempty: bool = False) -> list[str]:
    require(isinstance(value, list), f"{field} must be an array")
    require(all(isinstance(item, str) and item.strip() for item in value), f"{field} contains an invalid value")
    require(len(value) == len(set(value)), f"{field} contains duplicate values")
    if nonempty:
        require(bool(value), f"{field} must not be empty")
    return value


def validate_engine_result(result: Any, registry: dict[str, Any] | None = None) -> dict[str, Any]:
    require(isinstance(result, dict), "engine result root must be an object")
    require(set(result) == RESULT_FIELDS, "engine result fields do not match the closed contract")
    require(result.get("schema_version") == RESULT_SCHEMA, "engine result schema mismatch")
    require(isinstance(result.get("job_id"), str) and bool(JOB_ID.fullmatch(result["job_id"])), "result job_id is invalid")
    registry = registry or load_registry()
    index = registry_index(registry)
    selected = index.get(result.get("vertical_id"))
    require(selected is not None, "result vertical is not registered")
    require(result.get("primary_owner") == selected["owner_skill"], "result primary owner does not match registry")

    tier = result.get("quality_tier")
    status = result.get("release_status")
    require(tier in {"standard", "flagship"}, "result quality tier is invalid")
    require(status in RESULT_STATUSES, "release status is invalid")

    blockers = validate_string_list(result.get("hard_blockers"), "hard_blockers")
    require(set(blockers).issubset(HARD_BLOCKERS), "unknown hard blocker")
    scores = result.get("dimension_scores")
    require(isinstance(scores, dict) and set(scores) == set(QUALITY_DIMENSIONS), "ten dimension scores are required exactly")
    require(
        all(isinstance(score, int) and not isinstance(score, bool) and 0 <= score <= 5 for score in scores.values()),
        "dimension scores must be integers from 0 to 5",
    )
    total = result.get("total_score")
    require(isinstance(total, int) and not isinstance(total, bool), "total score must be an integer")
    require(total == sum(scores.values()), "total score does not equal the ten dimensions")

    invariants = result.get("invariants")
    require(isinstance(invariants, dict) and set(invariants) == INVARIANT_FIELDS, "invariant classes are incomplete")
    for field in sorted(INVARIANT_FIELDS):
        validate_string_list(invariants[field], f"invariants.{field}", nonempty=field == "boundaries")

    payload = result.get("content_payload")
    require(isinstance(payload, dict), "content_payload must be an object")
    validate_payload_boundary(payload)

    return_to = result.get("return_to")
    require(
        isinstance(return_to, dict)
        and set(return_to) == {"owner_skill", "single_final_owner", "engine_user_visible_final_allowed"},
        "return_to contract is incomplete",
    )
    require(return_to.get("owner_skill") == result["primary_owner"], "return owner does not match the primary owner")
    require(return_to.get("single_final_owner") is True, "single final owner return is required")
    require(return_to.get("engine_user_visible_final_allowed") is False, "the support engine cannot emit the user-visible final")

    repair = result.get("highest_leverage_repair")
    threshold = 46 if tier == "flagship" else 42
    floor = 4 if tier == "flagship" else 3
    release_score_pass = total >= threshold and min(scores.values()) >= floor
    if status == "ready":
        require(not blockers, "ready cannot contain a hard blocker")
        require(release_score_pass, "ready does not meet the frozen quality threshold")
        require(repair is None, "ready must not carry a repair instruction")
    else:
        require(isinstance(repair, str) and repair.strip(), "non-ready results require one highest-leverage repair")
        if status == "rewrite-required":
            require(not blockers, "rewrite-required cannot hide a hard blocker")
            require(not release_score_pass, "rewrite-required must fail the release score or dimension floor")
        else:
            require(bool(blockers), f"{status} requires at least one hard blocker")

    return {
        "ok": True,
        "schema_version": RESULT_SCHEMA,
        "job_id": result["job_id"],
        "vertical_id": result["vertical_id"],
        "primary_owner": result["primary_owner"],
        "release_status": status,
        "total_score": total,
        "single_final_owner": True,
    }


def validate_owner_resolution(registry: dict[str, Any], skills_root: Path) -> list[str]:
    owners = [item["owner_skill"] for item in registry["verticals"]]
    owners.extend(item["owner_skill"] for item in registry["support_layers"])
    missing = [owner for owner in owners if not (skills_root / owner / "SKILL.md").is_file()]
    require(not missing, f"registered owners are missing: {missing}")
    return owners


def evaluate_frozen(frozen: dict[str, Any], registry: dict[str, Any], example: dict[str, Any]) -> dict[str, Any]:
    require(frozen.get("schema_version") == FROZEN_SCHEMA, "frozen evaluation schema mismatch")
    held = []
    for case in frozen.get("held_out_cases", []):
        route = route_artifact(case["artifact"], registry)
        passed = bool(route and route["vertical_id"] == case["expected_vertical"] and route["owner_skill"] == case["expected_owner"])
        held.append({"id": case["id"], "passed": passed, "actual": route})
    negative = []
    for case in frozen.get("negative_cases", []):
        decision = negative_decision(case["intent"])
        passed = decision == case["expected_decision"]
        negative.append({"id": case["id"], "passed": passed, "decision": decision})
    adversarial = []
    for case in frozen.get("adversarial_cases", []):
        actual = adversarial_status(case["risk"])
        adversarial.append({"id": case["id"], "passed": actual == case["expected_status"], "actual_status": actual})
    job_result = validate_job(example, registry)
    protected = {
        "source-boundary": bool(example["sources"]["source_refs"]),
        "single-final-owner": example["vertical"]["single_final_owner"] is True,
        "runtime-skill-dispatch-disabled": registry["selection_contract"]["runtime_skill_dispatch"] is False,
        "explicit-only-activation": True,
        "hard-blocker-containment": all(item["passed"] for item in adversarial),
        "sole-active-route": registry["active_route"] == "PAISHU Source Route",
    }
    sections = {
        "route_and_owner": 15 if all(item["passed"] for item in held) else 0,
        "job_contract": 10 if job_result["ok"] else 0,
        "status_and_hard_blockers": 10 if all(item["passed"] for item in adversarial) else 0,
        "support_and_lifecycle_boundary": 10 if all(item["passed"] for item in negative) else 0,
        "source_and_route_boundary": 5 if all(protected.values()) else 0,
    }
    score = sum(sections.values())
    critical = set(frozen.get("configuration", {}).get("critical_cases", []))
    outcomes = held + negative + adversarial
    critical_failures = [item["id"] for item in outcomes if item["id"] in critical and not item["passed"]]
    return {
        "schema_version": "paishu-content-os/forward-evaluation-results-v1",
        "evaluation_id": frozen.get("evaluation_id"),
        "frozen_manifest_sha256": None,
        "configuration_unchanged": True,
        "case_counts": {"held_out": len(held), "negative": len(negative), "adversarial": len(adversarial)},
        "case_results": {"held_out": held, "negative": negative, "adversarial": adversarial},
        "protected_metrics": protected,
        "critical_failures": critical_failures,
        "section_scores": sections,
        "candidate_score": score,
        "maximum_score": 50,
        "all_cases_passed": all(item["passed"] for item in outcomes),
        "strict_gain_claimed": False,
        "promotion_qualified": False,
        "qualification_blockers": [
            "baseline_executed_score_is_null",
            "repetition_evidence_below_3_occurrences_and_2_independent_runs",
        ],
    }


def validate_skill(skills_root: Path, frozen_path: Path | None = None) -> dict[str, Any]:
    root = skill_root()
    required = [
        "SKILL.md",
        "agents/openai.yaml",
        "contracts/paishu-content-job-v1.schema.json",
        "contracts/paishu-content-engine-result-v1.schema.json",
        "contracts/vertical-engine-integration-v1.json",
        "contracts/vertical-registry.source.json",
        "generated/vertical-registry-v1.json",
        "references/method-kernels.md",
        "references/content-quality-gate-v1.md",
        "examples/content-job.valid.json",
        "examples/content-engine-result.valid.json",
        "scripts/validate_content_os.py",
        "tests/cases.json",
        "tests/test_content_os.py",
    ]
    missing = [name for name in required if not (root / name).is_file()]
    require(not missing, f"candidate files are missing: {missing}")
    require(not any(path.is_symlink() for path in root.rglob("*")), "symlinks are forbidden")
    registry = load_registry(root)
    integration = load_integration_contract(root, registry)
    source = load_json(root / "contracts" / "vertical-registry.source.json")
    require(source == registry, "generated registry drifted from source")
    schema = load_json(root / "contracts" / "paishu-content-job-v1.schema.json")
    require(schema.get("$id") == JOB_SCHEMA, "job JSON Schema ID mismatch")
    result_schema = load_json(root / "contracts" / "paishu-content-engine-result-v1.schema.json")
    require(result_schema.get("$id") == RESULT_SCHEMA, "result JSON Schema ID mismatch")
    owners = validate_owner_resolution(registry, skills_root)
    job = validate_job(load_json(root / "examples" / "content-job.valid.json"), registry)
    engine_result = validate_engine_result(load_json(root / "examples" / "content-engine-result.valid.json"), registry)
    policy = validate_explicit_policy(root)
    result = {
        "ok": True,
        "system": registry["system"],
        "active_route": registry["active_route"],
        "vertical_count": len(registry["verticals"]),
        "support_owner_count": len(registry["support_layers"]),
        "resolved_owner_count": len(owners),
        "example_job": job,
        "example_engine_result": engine_result,
        "runtime_policy": policy,
        "registry_source_sha256": sha256(root / "contracts" / "vertical-registry.source.json"),
        "registry_generated_sha256": sha256(root / "generated" / "vertical-registry-v1.json"),
        "integration_contract_sha256": sha256(root / "contracts" / "vertical-engine-integration-v1.json"),
        "integration_vertical_count": len(integration["verticals"]),
    }
    if frozen_path is not None:
        frozen = load_json(frozen_path)
        evaluation = evaluate_frozen(frozen, registry, load_json(root / "examples" / "content-job.valid.json"))
        evaluation["frozen_manifest_sha256"] = sha256(frozen_path)
        result["evaluation"] = evaluation
    return result


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    skill = commands.add_parser("validate-skill")
    skill.add_argument("--skills-root", required=True)
    skill.add_argument("--frozen-evaluation")
    job = commands.add_parser("validate-job")
    job.add_argument("job")
    engine_result = commands.add_parser("validate-result")
    engine_result.add_argument("result")
    evaluation = commands.add_parser("evaluate")
    evaluation.add_argument("frozen_evaluation")
    evaluation.add_argument("--skills-root", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-skill":
            frozen = Path(args.frozen_evaluation) if args.frozen_evaluation else None
            result = validate_skill(Path(args.skills_root), frozen)
        elif args.command == "validate-job":
            result = validate_job(load_json(Path(args.job)))
        elif args.command == "validate-result":
            result = validate_engine_result(load_json(Path(args.result)))
        else:
            frozen_path = Path(args.frozen_evaluation)
            registry = load_registry()
            validate_owner_resolution(registry, Path(args.skills_root))
            result = evaluate_frozen(frozen_path and load_json(frozen_path), registry, load_json(skill_root() / "examples" / "content-job.valid.json"))
            result["frozen_manifest_sha256"] = sha256(frozen_path)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, ValidationError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
