#!/usr/bin/env python3
"""Verify skill execution tiers classify the portable runtime without activating source-only assets."""

from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILLS = PROJECT / "portable-runtime/.codex/skills"
CATALOG = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"
POLICY_FALSE = re.compile(
    r"^\s*allow_implicit_invocation:\s*false\s*(?:#.*)?$",
    re.MULTILINE,
)


def names_on_disk() -> set[str]:
    names = set()
    for path in SKILLS.glob("*/SKILL.md"):
        match = re.search(r"^name:\s*[\"']?([^\n\"']+)", path.read_text(encoding="utf-8-sig"), re.MULTILINE)
        if match:
            names.add(match.group(1).strip())
    return names


def explicit_policy_skills() -> tuple[set[str], list[str]]:
    names: set[str] = set()
    errors: list[str] = []
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        match = re.search(
            r"^name:\s*[\"']?([^\n\"']+)",
            skill_md.read_text(encoding="utf-8-sig"),
            re.MULTILINE,
        )
        if not match:
            continue
        name = match.group(1).strip()
        config = skill_md.parent / "agents/openai.yaml"
        if not config.is_file():
            continue
        text = config.read_text(encoding="utf-8")
        if not POLICY_FALSE.search(text):
            continue
        names.add(name)
        if f"${name}" not in text:
            errors.append(f"explicit-only-default-prompt-missing-skill-token:{name}")
    return names, errors


def semantic_explicit_only_skills() -> set[str]:
    names: set[str] = set()
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8-sig")
        if "Legacy explicit-only alias" not in text:
            continue
        match = re.search(r"^name:\s*[\"']?([^\n\"']+)", text, re.MULTILINE)
        if match:
            names.add(match.group(1).strip())
    return names


def main() -> None:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    tiers = data.get("tiers", {})
    active = set(tiers.get("foundation", [])) | set(tiers.get("intent-routed", [])) | set(tiers.get("explicit-only", []))
    source_only = set(tiers.get("source-only", {}))
    disk = names_on_disk()
    errors = []
    explicit_policy, policy_errors = explicit_policy_skills()
    semantic_explicit = semantic_explicit_only_skills()
    explicit_catalog = set(tiers.get("explicit-only", []))
    intent_catalog = set(tiers.get("intent-routed", []))
    errors.extend(policy_errors)
    if data.get("schema_version") != 1 or data.get("authority") != "portable-runtime/.codex/skills":
        errors.append("catalog-contract-invalid")
    if active != disk:
        errors.append("active-tier-set-does-not-match-portable-skills")
    if active & source_only:
        errors.append("source-only-asset-is-active")
    if explicit_catalog != explicit_policy:
        errors.append("explicit-only-tier-does-not-match-openai-policy")
    if intent_catalog & explicit_policy:
        errors.append("explicit-only-skill-is-intent-routed")
    if semantic_explicit - explicit_policy:
        errors.append("semantic-explicit-only-skill-lacks-openai-policy")
    if not all(isinstance(path, str) and (PROJECT / path).is_file() for path in tiers.get("source-only", {}).values()):
        errors.append("source-only-path-missing")
    result = {
        "ok": not errors,
        "active_skill_count": len(active),
        "explicit_only_count": len(explicit_catalog),
        "semantic_explicit_only_count": len(semantic_explicit),
        "source_only_count": len(source_only),
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
