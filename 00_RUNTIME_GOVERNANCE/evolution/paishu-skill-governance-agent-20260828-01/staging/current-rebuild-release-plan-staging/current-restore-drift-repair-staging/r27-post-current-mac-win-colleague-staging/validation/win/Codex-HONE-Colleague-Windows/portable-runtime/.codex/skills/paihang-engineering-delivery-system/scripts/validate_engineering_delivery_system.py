#!/usr/bin/env python3
"""Deterministic checks for the <UserName> Engineering Delivery System candidate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


SYSTEM = "<UserName> Engineering Delivery System"
ENGINE = "paihang-engineering-delivery-system"


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON: {exc}") from exc


def require(condition: bool, errors: list[str], message: str) -> None:
    if not condition:
        errors.append(message)


def validate_candidate(root: Path) -> dict:
    errors: list[str] = []
    required = [
        "SKILL.md",
        "agents/openai.yaml",
        "contracts/engineering-delivery-registry.source.json",
        "generated/engineering-delivery-registry-v1.json",
        "contracts/engineering-delivery-handoff-v1.schema.json",
        "examples/engineering-delivery-handoff.valid.json",
        "scripts/validate_engineering_delivery_system.py",
        "tests/test_engineering_delivery_system.py",
    ]
    for rel in required:
        require((root / rel).is_file(), errors, f"missing {rel}")

    skill = (root / "SKILL.md").read_text() if (root / "SKILL.md").exists() else ""
    require("name: paihang-engineering-delivery-system" in skill, errors, "SKILL.md name mismatch")
    require("activation: \"explicit-only\"" in skill, errors, "SKILL.md must declare explicit-only")
    require("role: \"support-only\"" in skill, errors, "SKILL.md must declare support-only")
    require("may not" in skill.lower(), errors, "SKILL.md must include negative boundary")
    require("final owner" in skill.lower(), errors, "SKILL.md must preserve final owner boundary")

    registry = load_json(root / "contracts/engineering-delivery-registry.source.json")
    generated = load_json(root / "generated/engineering-delivery-registry-v1.json")
    require(registry.get("system") == SYSTEM, errors, "registry system mismatch")
    require(registry.get("engine_candidate") == ENGINE, errors, "registry candidate mismatch")
    require(registry.get("mutation_authority") is False, errors, "registry mutation_authority must be false")
    require(registry.get("activation") == "explicit-only", errors, "registry activation must be explicit-only")
    require(registry.get("role") == "support-only", errors, "registry role must be support-only")
    require(len(registry.get("domain_groups", [])) >= 5, errors, "registry must include at least five domain groups")
    hard = set(registry.get("hard_boundaries", []))
    for boundary in ["CEO_SCOPE_V1", "CLEANER_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1", "GPT_IMAGE_2_VISUAL_ENGINE", "PROVIDER_ADAPTERS"]:
        require(boundary in hard, errors, f"registry missing hard boundary {boundary}")
    require(generated.get("domain_group_count") == len(registry.get("domain_groups", [])), errors, "generated domain group count mismatch")
    require(generated.get("hard_boundary_count") == len(registry.get("hard_boundaries", [])), errors, "generated hard boundary count mismatch")

    schema = load_json(root / "contracts/engineering-delivery-handoff-v1.schema.json")
    example = load_json(root / "examples/engineering-delivery-handoff.valid.json")
    require(schema.get("$id") == "paihang-engineering-delivery-handoff/v1", errors, "handoff schema id mismatch")
    require(example.get("schema_version") == "paihang-engineering-delivery-handoff/v1", errors, "example schema mismatch")
    require(example.get("source_system") == SYSTEM, errors, "example source system mismatch")
    require(example.get("mutation_authority") is False, errors, "example mutation_authority must be false")
    require(example.get("final_owner") != ENGINE, errors, "example final owner must not be the support engine")
    require(example.get("task_slices") not in ([], None), errors, "example needs task_slices")
    forbidden = " ".join(example.get("forbidden_actions", [])).lower()
    for term in ["deployment", "provider", "git", "permission"]:
        require(term in forbidden, errors, f"example forbidden_actions must mention {term}")

    return {
        "ok": not errors,
        "system": SYSTEM,
        "candidate": ENGINE,
        "domain_groups": len(registry.get("domain_groups", [])),
        "hard_boundaries": len(registry.get("hard_boundaries", [])),
        "errors": errors,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["validate-candidate"])
    args = parser.parse_args(argv)

    if args.command == "validate-candidate":
        result = validate_candidate(Path.cwd())
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

