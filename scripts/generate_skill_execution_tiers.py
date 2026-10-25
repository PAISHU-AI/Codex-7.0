#!/usr/bin/env python3
"""Generate the current execution-tier catalog from portable skill metadata."""

from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILLS = PROJECT / "portable-runtime/.codex/skills"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"
SOURCE_ONLY = {
    "paishu-design": "skill_system/paishu-rebranded-skills/paishu-design/SKILL.md",
    "paishu-social-card-skill-source": "skill_system/paishu-rebranded-skills/paishu-social-card-skill/SKILL.md",
    "paishu-ppt-skill-source": "skill_system/paishu-rebranded-skills/paishu-ppt-skill/SKILL.md",
}
RETIRED_ALIASES = ["paishu-social-card-skill-main", "nihai-tcm-consultant"]


def skill_name(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(r"^name:\s*[\"']?([^\n\"']+)", text, re.MULTILINE)
    if not match:
        raise ValueError(f"frontmatter name missing: {path}")
    return match.group(1).strip()


def disables_implicit_invocation(skill_md: Path) -> bool:
    config = skill_md.parent / "agents/openai.yaml"
    if not config.is_file():
        return False
    return bool(
        re.search(
            r"^\s*allow_implicit_invocation:\s*false\s*(?:#.*)?$",
            config.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
    )


def main() -> None:
    skill_paths = sorted(SKILLS.glob("*/SKILL.md"))
    names = sorted(skill_name(path) for path in skill_paths)
    explicit_only = sorted(
        skill_name(path)
        for path in skill_paths
        if skill_name(path) != "yonghu-preferences" and disables_implicit_invocation(path)
    )
    explicit_only_set = set(explicit_only)
    catalog = {
        "schema_version": 1,
        "authority": "portable-runtime/.codex/skills",
        "tiers": {
            "foundation": ["yonghu-preferences"],
            "intent-routed": [
                name
                for name in names
                if name != "yonghu-preferences" and name not in explicit_only_set
            ],
            "explicit-only": explicit_only,
            "source-only": SOURCE_ONLY,
            "retired-aliases": RETIRED_ALIASES,
        },
    }
    OUTPUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"written={OUTPUT.relative_to(PROJECT)} active_skills={len(names)}")


if __name__ == "__main__":
    main()
