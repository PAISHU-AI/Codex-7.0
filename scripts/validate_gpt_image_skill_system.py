#!/usr/bin/env python3
"""Validate the canonical PAISHU GPT-Image Skill system."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any, Iterable

sys.dont_write_bytecode = True


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENGINE = "gpt-image-visual-engine"
CORE_VERTICALS = {
    "gpt-image-brand-identity-studio",
    "gpt-image-character-consistency-studio",
    "gpt-image-collage-editor",
    "gpt-image-ecommerce-visual-studio",
    "gpt-image-frontend-mobile",
    "gpt-image-frontend-web",
    "gpt-image-in-image-localization-editor",
    "gpt-image-knowledge-visualizer",
    "gpt-image-poster-studio",
    "gpt-image-ppt-expert",
    "gpt-image-sequential-story-studio",
    "gpt-image-typography-studio",
}
VISUAL_ASSET_VERTICAL = "gpt-image-visual-asset-studio"
VISUAL_ASSET_DEMAND = "reference-bound-visual-asset-card"
RETIRED = {
    "brandkit",
    "font-design-prompt-generator",
    "gpt-image-content-factory",
    "imagegen-frontend-mobile",
    "imagegen-frontend-web",
    "paishu-social-card-skill-main",
    "poster-prompt-designer",
    "taizhang-collage-prompter",
}
BANNED_MODEL_PATTERNS = {
    "legacy-model-family-a": re.compile(r"\bmidjourney\b", re.IGNORECASE),
    "legacy-model-family-b": re.compile(r"\bnano[ -]?banana\b", re.IGNORECASE),
    "legacy-model-family-c": re.compile(r"\bjimeng\b", re.IGNORECASE),
    "legacy-model-family-d": re.compile(r"\bimagen\b", re.IGNORECASE),
    "legacy-model-family-e": re.compile(r"\bideogram\b", re.IGNORECASE),
    "legacy-model-family-f": re.compile(r"\bdall(?:[ -]|·)?e\b", re.IGNORECASE),
    "legacy-model-family-g": re.compile(r"\bgpt-image-1\.5\b", re.IGNORECASE),
}
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".js", ".mjs", ".ts", ".sh"}


def load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skills-root",
        type=Path,
        default=PROJECT_ROOT / "portable-runtime/.codex/skills",
    )
    parser.add_argument("--candidate", action="store_true", help="validate isolated candidate before Portable promotion")
    parser.add_argument("--run-tests", action="store_true", help="run the focused standard-library test module")
    return parser.parse_args(argv)


def frontmatter_name(skill_file: Path) -> str | None:
    text = skill_file.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", text.split("\n---\n", 1)[0])
    return match.group(1) if match else None


def validate(argv: Iterable[str] | None = None) -> tuple[dict[str, Any], int]:
    args = parse_args(argv)
    skills_root = args.skills_root.resolve()
    errors: list[str] = []
    checks: list[str] = []

    def require(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    generator = load_module("paishu_image_registry_validator", PROJECT_ROOT / "scripts/generate_gpt_image_registry.py")
    registry_path = skills_root / ENGINE / "registry/image-generation-registry.json"
    try:
        registry = generator.build_registry(skills_root)
        expected_bytes = generator.registry_bytes(registry)
        require(registry_path.is_file(), "generated registry exists")
        require(registry_path.is_file() and registry_path.read_bytes() == expected_bytes, "generated registry is deterministic and current")
    except Exception as exc:  # validator must report all actionable failures together
        registry = {"verticals": [], "vertical_count": 0}
        errors.append(f"registry validation failed: {exc}")

    discovered = {item.get("skill_name") for item in registry.get("verticals", [])}
    require(CORE_VERTICALS <= discovered, "all 12 approved vertical owners are registered")
    require(VISUAL_ASSET_VERTICAL in discovered, "reference-bound visual-asset-card vertical is registered")
    require(not any((skills_root / name).exists() for name in RETIRED), "retired Portable Skill folders are absent")

    engine_manifest_path = skills_root / ENGINE / "references/engine-manifest.json"
    try:
        engine_manifest = json.loads(engine_manifest_path.read_text(encoding="utf-8"))
        require(engine_manifest.get("model_execution_path") == "system-built-in-gpt-image-surface", "engine uses the sole built-in execution path")
        require(engine_manifest.get("softwareAgent") == {"name": "ChatGPT", "version": "gpt-image"}, "engine softwareAgent metadata is canonical")
        require(engine_manifest.get("direct_builtin_invocation_owner") is True, "engine is the sole direct invocation owner")
        require(engine_manifest.get("model_payload_source") == "generation_instruction_only", "engine sends only final prompt to model")
        excluded = set(engine_manifest.get("model_payload_excludes", []))
        require("reasoning_or_analysis" in excluded and "creative_brief" in excluded, "engine excludes reasoning and briefs from model payload")
        require(engine_manifest.get("domain_strategy_owner") is False, "engine does not own domain strategy")
        require(engine_manifest.get("global_router") is False, "engine is not a global router")
        require(engine_manifest.get("external_execution_allowed") is False, "engine forbids external execution")
        require(engine_manifest.get("fallback_allowed") is False, "engine forbids fallback")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"engine manifest invalid: {exc}")

    for skill_name in sorted(discovered):
        skill_dir = skills_root / skill_name
        skill_file = skill_dir / "SKILL.md"
        agent_file = skill_dir / "agents/openai.yaml"
        manifest_file = skill_dir / "references/image-generation-manifest.json"
        require(skill_file.is_file(), f"{skill_name}: SKILL.md exists")
        require(agent_file.is_file(), f"{skill_name}: agents/openai.yaml exists")
        require(manifest_file.is_file(), f"{skill_name}: vertical manifest exists")
        if skill_file.is_file():
            require(frontmatter_name(skill_file) == skill_name, f"{skill_name}: frontmatter name matches folder")
        if manifest_file.is_file():
            try:
                manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
                require(manifest.get("owner") == skill_name, f"{skill_name}: has exactly one owner")
                policy_name = manifest.get("invocation_policy")
                expected_policy = "allow_implicit_invocation: true" if policy_name == "intent-routed" else "allow_implicit_invocation: false"
                require(policy_name in {"intent-routed", "explicit-only"}, f"{skill_name}: invocation policy is supported")
                require(agent_file.is_file() and expected_policy in agent_file.read_text(encoding="utf-8"), f"{skill_name}: openai policy matches vertical manifest")
                policy = manifest.get("model_policy", {})
                require(policy.get("execution_path") == "system-built-in-gpt-image-surface", f"{skill_name}: model policy is canonical")
                require(policy.get("softwareAgent") == {"name": "ChatGPT", "version": "gpt-image"}, f"{skill_name}: softwareAgent metadata is canonical")
                require(policy.get("direct_builtin_invocation_allowed") is False, f"{skill_name}: cannot invoke the built-in surface")
                require(policy.get("external_execution_allowed") is False, f"{skill_name}: external execution is false")
                require(policy.get("fallback_allowed") is False, f"{skill_name}: fallback is false")
                require(manifest.get("engine_dependency") == {"skill_name": ENGINE, "required": True}, f"{skill_name}: engine dependency is required")
                require(manifest.get("contracts") == {"job": "paishu-image-job/v1", "result": "paishu-image-result/v1"}, f"{skill_name}: job and result contracts are bound")
                require(bool(manifest.get("exclusions")), f"{skill_name}: exclusions are declared")
                qa = manifest.get("qa_profile", {})
                require(bool(qa.get("profile_id")) and bool(qa.get("required_checks")), f"{skill_name}: QA profile is declared")
                require(qa.get("exact_glyph_qa") is True, f"{skill_name}: exact glyph QA is mandatory")
            except json.JSONDecodeError as exc:
                errors.append(f"{skill_name}: invalid manifest JSON: {exc}")

    engine_agent = skills_root / ENGINE / "agents/openai.yaml"
    require(engine_agent.is_file() and "allow_implicit_invocation: false" in engine_agent.read_text(encoding="utf-8"), "engine is not implicitly routed")
    for contract in ("paishu-image-job.schema.json", "paishu-image-result.schema.json", "vertical-manifest.schema.json", "image-generation-registry.schema.json"):
        require((skills_root / ENGINE / "contracts" / contract).is_file(), f"contract exists: {contract}")
    image_job_schema_path = skills_root / ENGINE / "contracts/paishu-image-job.schema.json"
    if image_job_schema_path.is_file():
        try:
            image_job_schema = json.loads(image_job_schema_path.read_text(encoding="utf-8"))
            required = set(image_job_schema.get("required", []))
            boundary = image_job_schema.get("properties", {}).get("model_prompt_boundary", {})
            boundary_required = set(boundary.get("required", []))
            excluded_items = boundary.get("properties", {}).get("excluded_from_model_payload", {}).get("items", {}).get("enum", [])
            require("model_prompt_boundary" in required, "image job requires model prompt boundary")
            require("model_receives_only_generation_instruction" in boundary_required, "image job declares generation-instruction-only model payload")
            require("reasoning_or_analysis" in excluded_items and "creative_brief" in excluded_items, "image job excludes reasoning and creative brief from model payload")
        except json.JSONDecodeError as exc:
            errors.append(f"image job schema invalid: {exc}")
    engine_skill_path = skills_root / ENGINE / "SKILL.md"
    if engine_skill_path.is_file():
        engine_skill_text = engine_skill_path.read_text(encoding="utf-8")
        require("generation_instruction` only" in engine_skill_text, "engine instructions enforce prompt-only model payload")
        require("must not be fed to that image surface" in engine_skill_text, "engine instructions forbid feeding reasoning to the built-in image surface")

    for skill_name in sorted(discovered | {ENGINE}):
        skill_dir = skills_root / skill_name
        if not skill_dir.is_dir():
            continue
        for path in skill_dir.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for label, pattern in BANNED_MODEL_PATTERNS.items():
                if pattern.search(text):
                    errors.append(f"{path.relative_to(skills_root)}: banned still-image branch token ({label})")

    cases_path = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evals/gpt-image-skill-system/cases.json"
    owner_by_demand: dict[str, str] = {}
    operations_by_owner: dict[str, set[str]] = {}
    try:
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
        for item in registry.get("verticals", []):
            operations_by_owner[item["owner"]] = set(item["operations"])
            for demand_class in item["demand_classes"]:
                if demand_class in owner_by_demand:
                    errors.append(f"demand class has multiple owners: {demand_class}")
                owner_by_demand[demand_class] = item["owner"]
        passed_cases = 0
        for case in cases:
            owner_ok = owner_by_demand.get(case["demand_class"]) == case["expected_owner"]
            operation_ok = "expected_operation" not in case or case["expected_operation"] in operations_by_owner.get(case["expected_owner"], set())
            if owner_ok and operation_ok:
                passed_cases += 1
            else:
                errors.append(f"evaluation case failed: {case['id']}")
        require(len(cases) == 21, "frozen evaluation has 21 positive/negative/adversarial cases")
        require(passed_cases == len(cases), "all frozen routing cases pass")
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        cases = []
        passed_cases = 0
        errors.append(f"evaluation fixtures invalid: {exc}")

    visual_asset_cases_path = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evals/gpt-image-skill-system/visual-asset-card-cases.json"
    try:
        visual_asset_cases = json.loads(visual_asset_cases_path.read_text(encoding="utf-8"))
        require(len(visual_asset_cases) == 12, "visual-asset-card evaluation has 12 bounded cases")
        require(len({case["id"] for case in visual_asset_cases}) == len(visual_asset_cases), "visual-asset-card evaluation IDs are unique")
        visual_asset_passed = 0
        for case in visual_asset_cases:
            expected_owner = case["expected_owner"]
            actual_owner = owner_by_demand.get(case["demand_class"])
            owner_ok = actual_owner == expected_owner
            operation_ok = expected_owner is None or case.get("expected_operation") in operations_by_owner.get(expected_owner, set())
            if owner_ok and operation_ok:
                visual_asset_passed += 1
            else:
                errors.append(f"visual-asset-card evaluation case failed: {case['id']}")
        require(visual_asset_passed == len(visual_asset_cases), "all visual-asset-card category and negative controls pass")
        require(owner_by_demand.get(VISUAL_ASSET_DEMAND) == VISUAL_ASSET_VERTICAL, "visual-asset-card has one exact registered image owner")
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        visual_asset_cases = []
        visual_asset_passed = 0
        errors.append(f"visual-asset-card evaluation fixtures invalid: {exc}")

    visual_asset_entry = skills_root / "visual-asset-card/agents/openai.yaml"
    require(visual_asset_entry.is_file() and "allow_implicit_invocation: true" in visual_asset_entry.read_text(encoding="utf-8"), "visual-asset-card is the bounded semantic entry")

    governance_script = skills_root / "yonghu-preferences/scripts/image_generation_governance.py"
    require(governance_script.is_file(), "image repetition governance executable exists")
    if governance_script.is_file():
        try:
            governance = load_module("paishu_image_governance_validator", governance_script)
            require(governance.MINIMUM_OCCURRENCES == 4, "more-than-three supported completions is the image threshold")
            require(governance.MINIMUM_RUNS == 2, "image threshold requires at least two independent runs")
        except Exception as exc:
            errors.append(f"image repetition governance import failed: {exc}")

    if not args.candidate:
        user_skills = skills_root / "yonghu-preferences/user-skills"
        image_route = "image-generation-governance-style.md"
        for file_name in ("INDEX.md", "routing-core.md"):
            path = user_skills / file_name
            require(
                path.is_file() and image_route not in path.read_text(encoding="utf-8"),
                f"V7 hot bootstrap excludes the image routing hook from {file_name}",
            )
        cold_router = user_skills / "skill-router-style.md"
        require(
            cold_router.is_file()
            and image_route in cold_router.read_text(encoding="utf-8"),
            "V7 cold skill router retains the image routing hook",
        )
        runtime_manifest_path = (
            skills_root / "yonghu-preferences/references/runtime-manifest.json"
        )
        try:
            runtime_manifest = json.loads(
                runtime_manifest_path.read_text(encoding="utf-8")
            )
            cold_router_source = (
                "portable-runtime/.codex/skills/yonghu-preferences/"
                "user-skills/skill-router-style.md"
            )
            require(
                cold_router_source
                in set(runtime_manifest.get("required_source_paths", [])),
                "V7 runtime manifest registers the cold skill router",
            )
            require(
                cold_router_source
                not in set(runtime_manifest.get("fixed_bootstrap_source_paths", [])),
                "V7 cold skill router is excluded from fixed bootstrap",
            )
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"V7 runtime manifest invalid: {exc}")
        release_check = PROJECT_ROOT / "scripts/final_release_check.sh"
        require(release_check.is_file() and "validate_gpt_image_skill_system.py" in release_check.read_text(encoding="utf-8"), "final_release_check invokes the image system validator")
        require((PROJECT_ROOT / "docs/governance/gpt-image-skill-system.md").is_file(), "project image-system governance doc exists")
        require("gpt-image-visual-engine" in (PROJECT_ROOT / ".ai_project.md").read_text(encoding="utf-8"), ".ai_project records the canonical image system")

    test_result: dict[str, Any] | None = None
    if args.run_tests and not errors:
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        environment["PAISHU_IMAGE_SKILLS_ROOT"] = str(skills_root)
        environment["PAISHU_IMAGE_GOVERNANCE_SCRIPT"] = str(governance_script)
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "tests.test_gpt_image_skill_system", "-v"],
            cwd=PROJECT_ROOT,
            env=environment,
            text=True,
            capture_output=True,
            check=False,
        )
        test_result = {
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        }
        require(completed.returncode == 0, "focused image-system tests pass")

    total_cases = len(cases)
    payload = {
        "schema_version": "paishu-image-skill-system/validation-v1",
        "status": "pass" if not errors else "fail",
        "skills_root": str(skills_root),
        "candidate_mode": args.candidate,
        "engine": ENGINE,
        "core_vertical_count": len(CORE_VERTICALS),
        "registered_vertical_count": registry.get("vertical_count", 0),
        "evaluation": {
            "passed": passed_cases,
            "total": total_cases,
            "score": (passed_cases / total_cases) if total_cases else 0.0,
        },
        "visual_asset_evaluation": {
            "passed": visual_asset_passed,
            "total": len(visual_asset_cases),
        },
        "checks_passed": len(checks),
        "errors": errors,
        "tests": test_result,
    }
    return payload, 0 if not errors else 1


def main(argv: Iterable[str] | None = None) -> int:
    payload, status = validate(argv)
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
