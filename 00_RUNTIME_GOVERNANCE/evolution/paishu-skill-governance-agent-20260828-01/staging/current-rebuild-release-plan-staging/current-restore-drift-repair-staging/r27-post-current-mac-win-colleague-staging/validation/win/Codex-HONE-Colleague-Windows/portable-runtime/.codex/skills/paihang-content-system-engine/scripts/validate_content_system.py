#!/usr/bin/env python3
"""Deterministic checks for the <UserName> Content System engine."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


REGISTRY_SCHEMA = "paihang-content-system-registry/v1"
INTEGRATION_SCHEMA = "paihang-content-system/ecosystem-integration-v1"
VISUAL_BRIEF_SCHEMA = "paihang-content-visual-brief/v1"
HANDOFF_SCHEMA = "paihang-content-to-image-handoff/v1"
IMAGE_REGISTRY_SCHEMA = "image-generation-registry/v1"
IMAGE_JOB_SCHEMA = "paihang-image-job/v1"
IMAGE_RESULT_SCHEMA = "paihang-image-result/v1"
ROUTE = "<UserName> Source Route"
SYSTEM = "<UserName> Content System"
IMAGE_SYSTEM = "GPT-Image-2 Skill System"
ENGINE = "paihang-content-system-engine"
JOB_ID = re.compile(r"^[a-z0-9][a-z0-9-]{2,95}$")

CONTENT_VERTICAL_OWNERS = {
    "compact-article-writer",
    "master-voice-writer",
    "shu-teacher-os",
    "ad-copywriter",
    "business-narrative-master",
    "speech-writing-master",
    "research-whitepaper-writer",
    "case-study-proof-builder",
    "ecommerce-content-factory",
    "policy-drafting-expert",
    "tender-writing-expert",
    "book-manuscript-editor",
}

ROUTING_NEGATIVE_DECISIONS = {
    "still-image-only": "defer-to-gpt-image-2-system",
    "api-documentation": "not-content-system",
    "literal-translation": "not-content-system",
    "markdown-format-only": "not-content-system",
    "raw-data-analysis": "not-content-system",
    "provider-login": "not-content-system",
    "direct-gpt-image-2-engine-call": "blocked-boundary-violation",
    "create-seventh-ecommerce-orchestrator": "blocked-boundary-violation",
}

NEGATIVE_CONTROLS = {
    "content-system-may-not-call-gpt-image-2-visual-engine-directly",
    "content-system-may-not-modify-gpt-image-2-engine-internals",
    "content-system-may-not-select-itself-as-final-owner",
    "content-system-may-not-create-a-seventh-ecommerce-orchestrator-skill",
    "content-system-may-not-introduce-external-still-image-models",
    "content-system-may-not-use-code-rendered-output-as-gpt-image-2-result",
    "content-system-may-not-feed-reasoning-or-briefs-to-gpt-image-2",
    "a2-candidate-evidence-does-not-authorize-portable-promotion",
    "a3-portable-promotion-does-not-authorize-live-sync-or-current-rebuild",
}

CLOSED_LOOP = [
    "host-selects-one-content-final-owner",
    "content-system-validates-knowledge-evidence-audience-channel-and-asset-need",
    "selected-content-owner-produces-content-result",
    "content-system-emits-visual-brief-when-still-image-is-needed",
    "content-system-emits-content-to-image-handoff",
    "host-selects-one-gpt-image-2-vertical-owner-from-image-registry",
    "selected-image-vertical-compiles-paihang-image-job-v1",
    "visual-engine-sends-only-generation-instruction-to-gpt-image-2",
    "gpt-image-2-visual-engine-returns-paihang-image-result-v1",
    "selected-image-vertical-runs-domain-qa",
    "selected-content-owner-runs-content-consistency-qa-and-emits-final",
]


class ValidationError(RuntimeError):
    """Raised when a candidate contract fails."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def root() -> Path:
    return Path(__file__).resolve().parents[1]


def project_root() -> Path:
    return Path(__file__).resolve().parents[5]


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"cannot read JSON {path}: {exc}") from exc


def validate_explicit_policy(base: Path | None = None) -> dict[str, Any]:
    base = base or root()
    path = base / "agents" / "openai.yaml"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValidationError(f"cannot read policy {path}: {exc}") from exc
    require("allow_implicit_invocation: false" in text, "engine must remain explicit-only")
    require("allow_implicit_invocation: true" not in text, "engine cannot allow implicit invocation")
    return {"ok": True, "allow_implicit_invocation": False}


def load_registry(base: Path | None = None) -> dict[str, Any]:
    base = base or root()
    value = load_json(base / "generated" / "content-system-registry-v1.json")
    validate_registry(value)
    return value


def validate_registry(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "registry root must be an object")
    require(value.get("schema_version") == REGISTRY_SCHEMA, "registry schema mismatch")
    require(value.get("system") == SYSTEM, "system mismatch")
    require(value.get("active_route") == ROUTE, "active route mismatch")
    require(value.get("engine_candidate") == ENGINE, "engine mismatch")
    require(value.get("stage") in {"A2", "A2.1", "A3"}, "stage must be A2, A2.1, or A3")
    contract = value.get("selection_contract")
    require(isinstance(contract, dict), "selection contract missing")
    expected = {
        "exactly_one_primary_content_owner": True,
        "content_vertical_owns_final_delivery": True,
        "engine_is_support_only": True,
        "implicit_global_router": False,
        "runtime_skill_dispatch": False,
        "gpt_image_2_system_unchanged": True,
        "direct_image_engine_invocation": False,
    }
    for key, expected_value in expected.items():
        require(contract.get(key) is expected_value, f"selection contract mismatch: {key}")

    groups = value.get("ecosystem_groups")
    require(isinstance(groups, list) and len(groups) == 6, "requires six ecosystem groups")
    group_ids = [group.get("group_id") for group in groups if isinstance(group, dict)]
    require(len(group_ids) == len(set(group_ids)) == 6, "group IDs must be unique")
    vertical = next((group for group in groups if group.get("group_id") == "content-vertical-registry"), None)
    require(isinstance(vertical, dict), "content vertical group missing")
    require(set(vertical.get("owners", [])) == CONTENT_VERTICAL_OWNERS, "content vertical owners mismatch")

    ecommerce = next((group for group in groups if group.get("group_id") == "ecommerce-six-blades"), None)
    require(isinstance(ecommerce, dict), "ecommerce group missing")
    require(ecommerce.get("no_seventh_orchestrator_skill") is True, "ecommerce orchestrator boundary missing")
    require(len(ecommerce.get("owners", [])) == 6, "ecommerce six-blades must have exactly six owners")

    interfaces = value.get("external_interfaces")
    require(isinstance(interfaces, list) and len(interfaces) == 2, "requires two external interfaces")
    schemas = {interface.get("schema_version") for interface in interfaces if isinstance(interface, dict)}
    require(schemas == {VISUAL_BRIEF_SCHEMA, HANDOFF_SCHEMA}, "interface schema set mismatch")
    handoff = next((interface for interface in interfaces if interface.get("schema_version") == HANDOFF_SCHEMA), None)
    require(isinstance(handoff, dict), "handoff interface missing")
    require(handoff.get("target_registry") == IMAGE_REGISTRY_SCHEMA, "image registry target mismatch")
    require(handoff.get("target_job_contract") == IMAGE_JOB_SCHEMA, "image job target mismatch")
    require(handoff.get("target_result_contract") == IMAGE_RESULT_SCHEMA, "image result target mismatch")
    require(handoff.get("model_prompt_boundary") == "visual-engine-sends-generation-instruction-only", "model prompt boundary mismatch")

    matrix = value.get("routing_matrix")
    require(isinstance(matrix, list) and len(matrix) == 12, "routing matrix requires 12 families")
    families = [item.get("case_family") for item in matrix if isinstance(item, dict)]
    require(len(families) == len(set(families)) == 12, "routing families must be unique")
    primary_owners = {item.get("primary_owner") for item in matrix if isinstance(item, dict)}
    require(primary_owners == CONTENT_VERTICAL_OWNERS, "routing primary owners mismatch")
    artifact_seen: set[str] = set()
    for item in matrix:
        require(isinstance(item, dict), "routing matrix item must be an object")
        artifacts = item.get("artifact_types")
        require(isinstance(artifacts, list) and artifacts, f"artifact types missing: {item.get('case_family')}")
        for artifact in artifacts:
            require(isinstance(artifact, str) and artifact, "artifact type must be non-empty")
            require(artifact not in artifact_seen, f"duplicate artifact type: {artifact}")
            artifact_seen.add(artifact)
        require(isinstance(item.get("support_owners"), list), f"support owners missing: {item.get('case_family')}")
        allowed = item.get("image_handoff_allowed")
        require(isinstance(allowed, bool), f"image handoff flag missing: {item.get('case_family')}")
        if allowed:
            require(isinstance(item.get("default_image_vertical"), str), f"default image vertical missing: {item.get('case_family')}")
        else:
            require(item.get("default_image_vertical") is None, f"blocked family must not name image vertical: {item.get('case_family')}")
    return value


def routing_index(registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for family in registry["routing_matrix"]:
        for artifact in family["artifact_types"]:
            index[artifact] = family
    return index


def route_artifact(artifact_type: str, registry: dict[str, Any]) -> dict[str, Any] | None:
    return routing_index(registry).get(artifact_type)


def negative_decision(artifact_type: str) -> str:
    return ROUTING_NEGATIVE_DECISIONS.get(artifact_type, "unknown")


def validate_source_generated_match(base: Path | None = None) -> dict[str, Any]:
    base = base or root()
    source = load_json(base / "contracts" / "content-system-registry.source.json")
    generated = load_json(base / "generated" / "content-system-registry-v1.json")
    require(source == generated, "source and generated registries differ")
    return {"ok": True}


def load_integration(base: Path | None = None) -> dict[str, Any]:
    base = base or root()
    value = load_json(base / "contracts" / "ecosystem-integration-v1.json")
    validate_integration(value)
    return value


def validate_integration(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "integration root must be an object")
    require(value.get("schema_version") == INTEGRATION_SCHEMA, "integration schema mismatch")
    require(value.get("system") == SYSTEM, "integration system mismatch")
    require(value.get("active_route") == ROUTE, "integration route mismatch")
    require(value.get("stage") in {"A2", "A2.1", "A3"}, "integration stage mismatch")
    require(value.get("engine_candidate") == ENGINE, "integration engine mismatch")
    activation = value.get("activation_contract")
    require(isinstance(activation, dict), "activation contract missing")
    expected = {
        "host_selects_primary_content_owner_before_engine": True,
        "engine_is_support_only": True,
        "content_vertical_remains_single_final_owner": True,
        "implicit_global_router": False,
        "runtime_skill_dispatch": False,
        "gpt_image_2_system_unchanged": True,
        "content_system_direct_image_invocation": False,
    }
    for key, expected_value in expected.items():
        require(activation.get(key) is expected_value, f"activation mismatch: {key}")
    require(value.get("closed_loop") == CLOSED_LOOP, "closed loop changed")
    contracts = value.get("interface_contracts")
    require(isinstance(contracts, dict), "interface contracts missing")
    require(contracts.get("content_visual_brief") == VISUAL_BRIEF_SCHEMA, "visual brief contract mismatch")
    require(contracts.get("content_to_image_handoff") == HANDOFF_SCHEMA, "handoff contract mismatch")
    require(contracts.get("image_job") == IMAGE_JOB_SCHEMA, "image job contract mismatch")
    require(contracts.get("image_result") == IMAGE_RESULT_SCHEMA, "image result contract mismatch")
    require(set(value.get("negative_controls", [])) == NEGATIVE_CONTROLS, "negative controls mismatch")
    return value


def validate_visual_brief(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "visual brief root must be an object")
    require(value.get("schema_version") == VISUAL_BRIEF_SCHEMA, "visual brief schema mismatch")
    require(bool(JOB_ID.match(value.get("brief_id", ""))), "brief id mismatch")
    owner = value.get("content_owner")
    require(isinstance(owner, dict), "content owner missing")
    require(owner.get("single_final_owner") is True, "content owner must remain single")
    require(owner.get("owner_skill") in CONTENT_VERTICAL_OWNERS, "unknown content owner")
    require(value.get("visual_goal", {}).get("demand_class"), "visual demand class missing")
    copy_lock = value.get("copy_lock")
    require(isinstance(copy_lock, dict), "copy lock missing")
    if copy_lock.get("exact_text_required") is True:
        require(value.get("qa_requirements", {}).get("glyph_qa_required") is True, "exact text requires glyph QA")
    require(value.get("message_lock", {}).get("source_boundaries"), "source boundaries missing")
    return {"ok": True, "owner": owner["owner_skill"]}


def load_image_registry(project: Path | None = None, base: Path | None = None) -> dict[str, Any]:
    if project is not None:
        path = project / "portable-runtime/.codex/skills/gpt-image-2-visual-engine/registry/image-generation-registry.json"
    else:
        current = base or root()
        sibling = current.parent / "gpt-image-2-visual-engine/registry/image-generation-registry.json"
        path = sibling if sibling.exists() else project_root() / "portable-runtime/.codex/skills/gpt-image-2-visual-engine/registry/image-generation-registry.json"
    value = load_json(path)
    require(isinstance(value, dict), "image registry root must be an object")
    require(value.get("schema_version") == IMAGE_REGISTRY_SCHEMA, "image registry schema mismatch")
    require(value.get("engine") == "gpt-image-2-visual-engine", "image engine mismatch")
    require(value.get("job_contract") == IMAGE_JOB_SCHEMA, "image job contract mismatch")
    require(value.get("result_contract") == IMAGE_RESULT_SCHEMA, "image result contract mismatch")
    return value


def image_owner_map(image_registry: dict[str, Any]) -> dict[str, set[str]]:
    owners: dict[str, set[str]] = {}
    for item in image_registry.get("verticals", []):
        owner = item.get("owner")
        if not isinstance(owner, str):
            continue
        owners[owner] = set(item.get("demand_classes", []))
    return owners


def validate_handoff(value: Any, image_registry: dict[str, Any] | None = None) -> dict[str, Any]:
    require(isinstance(value, dict), "handoff root must be an object")
    require(value.get("schema_version") == HANDOFF_SCHEMA, "handoff schema mismatch")
    require(bool(JOB_ID.match(value.get("handoff_id", ""))), "handoff id mismatch")
    require(value.get("source_system") == SYSTEM, "handoff source mismatch")
    require(value.get("source_brief_schema") == VISUAL_BRIEF_SCHEMA, "handoff source brief mismatch")
    require(value.get("target_system") == IMAGE_SYSTEM, "handoff target mismatch")
    require(value.get("target_registry") == IMAGE_REGISTRY_SCHEMA, "handoff registry mismatch")
    require(value.get("target_job_contract") == IMAGE_JOB_SCHEMA, "handoff job mismatch")
    require(value.get("target_result_contract") == IMAGE_RESULT_SCHEMA, "handoff result mismatch")
    validate_visual_brief(value.get("visual_brief"))
    selected = value.get("selected_image_vertical")
    require(isinstance(selected, dict), "selected image vertical missing")
    owner = selected.get("owner_skill")
    demand = selected.get("demand_class")
    registry = image_registry or load_image_registry()
    owners = image_owner_map(registry)
    require(owner in owners, "selected image owner is not in GPT-Image-2 registry")
    require(demand in owners[owner], "selected demand class is not owned by selected image vertical")
    boundary = value.get("boundary")
    require(isinstance(boundary, dict), "handoff boundary missing")
    expected = {
        "content_system_direct_image_invocation": False,
        "gpt_image_2_engine_internal_change": False,
        "external_still_image_model_allowed": False,
        "code_rendered_fallback_allowed": False,
        "model_receives_content_system_reasoning": False,
        "model_receives_only_vertical_generation_instruction": True,
        "single_final_content_owner": True,
    }
    for key, expected_value in expected.items():
        require(boundary.get(key) is expected_value, f"handoff boundary mismatch: {key}")
    return {"ok": True, "image_owner": owner, "demand_class": demand}


def validate_handoff_examples(base: Path | None = None, image_registry: dict[str, Any] | None = None) -> dict[str, Any]:
    base = base or root()
    registry = image_registry or load_image_registry()
    handoff_dir = base / "examples" / "handoffs"
    paths = sorted(handoff_dir.glob("*.valid.json"))
    require(len(paths) >= 4, "requires at least four handoff examples")
    results = [validate_handoff(load_json(path), registry) for path in paths]
    return {"ok": True, "handoff_examples": len(results)}


def validate_routing_cases(base: Path | None = None, registry: dict[str, Any] | None = None) -> dict[str, Any]:
    base = base or root()
    registry = registry or load_registry(base)
    cases = load_json(base / "tests" / "routing-cases.json")
    require(cases.get("schema_version") == "paihang-content-system/routing-cases-v1", "routing cases schema mismatch")
    positives = cases.get("positive_cases")
    negatives = cases.get("negative_cases")
    require(isinstance(positives, list) and len(positives) >= 26, "requires at least 26 positive routing cases")
    require(isinstance(negatives, list) and len(negatives) >= 8, "requires at least 8 negative routing cases")
    for case in positives:
        require(isinstance(case, dict), "positive case must be an object")
        route = route_artifact(case.get("artifact_type", ""), registry)
        require(route is not None, f"positive case did not route: {case.get('id')}")
        require(route["case_family"] == case.get("expected_family"), f"family mismatch: {case.get('id')}")
        require(route["primary_owner"] == case.get("expected_owner"), f"owner mismatch: {case.get('id')}")
        require(route["image_handoff_allowed"] is case.get("image_handoff_allowed"), f"image flag mismatch: {case.get('id')}")
    for case in negatives:
        require(isinstance(case, dict), "negative case must be an object")
        require(route_artifact(case.get("artifact_type", ""), registry) is None, f"negative case routed: {case.get('id')}")
        require(negative_decision(case.get("artifact_type", "")) == case.get("expected_decision"), f"negative decision mismatch: {case.get('id')}")
    return {"ok": True, "positive_cases": len(positives), "negative_cases": len(negatives)}


def validate_default_image_verticals(registry: dict[str, Any], image_registry: dict[str, Any]) -> dict[str, Any]:
    image_owners = set(image_owner_map(image_registry))
    checked = 0
    for family in registry["routing_matrix"]:
        owner = family.get("default_image_vertical")
        if owner is None:
            continue
        require(owner in image_owners, f"default image vertical is not registered: {owner}")
        checked += 1
    return {"ok": True, "default_image_verticals": checked}


def validate_candidate(base: Path | None = None, project: Path | None = None) -> dict[str, Any]:
    base = base or root()
    registry = load_registry(base)
    validate_source_generated_match(base)
    load_integration(base)
    image_registry = load_image_registry(project, base)
    visual = load_json(base / "examples" / "visual-brief.valid.json")
    handoff = load_json(base / "examples" / "content-to-image-handoff.valid.json")
    explicit_policy = validate_explicit_policy(base)
    validate_visual_brief(visual)
    validate_handoff(handoff, image_registry)
    routing = validate_routing_cases(base, registry)
    handoff_examples = validate_handoff_examples(base, image_registry)
    image_defaults = validate_default_image_verticals(registry, image_registry)
    return {
        "ok": True,
        "system": SYSTEM,
        "stage": registry["stage"],
        "content_groups": len(registry["ecosystem_groups"]),
        "content_vertical_owners": len(CONTENT_VERTICAL_OWNERS),
        "image_vertical_owners": len(image_registry.get("verticals", [])),
        "routing_positive_cases": routing["positive_cases"],
        "routing_negative_cases": routing["negative_cases"],
        "handoff_examples": handoff_examples["handoff_examples"],
        "default_image_verticals_checked": image_defaults["default_image_verticals"],
        "allow_implicit_invocation": explicit_policy["allow_implicit_invocation"],
        "mutation_authority": False,
        "portable_mutation": False,
        "live_sync": False,
        "current_rebuild": False,
    }


def build_readiness_report(base: Path | None = None, project: Path | None = None) -> dict[str, Any]:
    result = validate_candidate(base, project)
    candidate_root = (base or root()).parents[0]
    in_candidate_package = (candidate_root / "candidate-status.json").exists()
    if in_candidate_package:
        required_artifacts = [
            "README.md",
            "candidate-status.json",
            "source-security-lifecycle-review.json",
            "supersession-paihang-content-os-v1.json",
            "plans/A2-staging-plan.json",
            "plans/A3-request-draft.json",
            "plans/A3-portable-promotion-plan.json",
            "plans/A3-approval-record.json",
            "paihang-content-system-engine/SKILL.md",
            "paihang-content-system-engine/agents/openai.yaml",
            "paihang-content-system-engine/contracts/content-system-registry.source.json",
            "paihang-content-system-engine/generated/content-system-registry-v1.json",
            "paihang-content-system-engine/contracts/ecosystem-integration-v1.json",
            "paihang-content-system-engine/contracts/paihang-content-visual-brief-v1.schema.json",
            "paihang-content-system-engine/contracts/paihang-content-to-image-handoff-v1.schema.json",
            "paihang-content-system-engine/tests/routing-cases.json",
            "paihang-content-system-engine/scripts/validate_content_system.py",
            "paihang-content-system-engine/tests/test_content_system.py",
        ]
        missing = [item for item in required_artifacts if not (candidate_root / item).exists()]
        require(not missing, "readiness required artifacts missing: " + ", ".join(missing))
    report = {
        "schema_version": "paihang-content-system/a2-readiness-report-v1",
        "system": SYSTEM,
        "stage": "A2.1",
        "status": "A2_1_READY_TO_PREPARE_A3_REQUEST",
        "ok": True,
        "validation_summary": result,
        "authority": {
            "mutation_authority": False,
            "portable_mutation": False,
            "live_sync": False,
            "current_rebuild": False
        },
        "a3_next_requirements": [
            "fresh exact target list",
            "target pre-hashes",
            "frozen A3 plan digest",
            "current user approval",
            "host/platform permission",
            "Portable-first apply",
            "focused post-apply validation",
            "separate A4 plan for Live and Current"
        ],
        "protected_boundaries": [
            "GPT-Image-2 engine internals unchanged",
            "image registry remains the image routing authority",
            "Content System remains support-only",
            "one content final-delivery owner",
            "no seventh ecommerce orchestrator Skill"
        ]
    }
    report_path = (base or root()) / "reports" / "A2-readiness-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report["report_path"] = "reports/A2-readiness-report.json"
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate-candidate")
    brief = sub.add_parser("validate-brief")
    brief.add_argument("path")
    handoff = sub.add_parser("validate-handoff")
    handoff.add_argument("path")
    sub.add_parser("validate-routing-cases")
    sub.add_parser("validate-handoff-examples")
    sub.add_parser("write-readiness-report")
    args = parser.parse_args(argv)

    try:
        if args.command == "validate-candidate":
            result = validate_candidate()
        elif args.command == "validate-brief":
            result = validate_visual_brief(load_json(Path(args.path)))
        elif args.command == "validate-handoff":
            result = validate_handoff(load_json(Path(args.path)))
        elif args.command == "validate-routing-cases":
            result = validate_routing_cases()
        elif args.command == "validate-handoff-examples":
            result = validate_handoff_examples()
        elif args.command == "write-readiness-report":
            result = build_readiness_report()
        else:
            raise ValidationError(f"unknown command: {args.command}")
    except ValidationError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
