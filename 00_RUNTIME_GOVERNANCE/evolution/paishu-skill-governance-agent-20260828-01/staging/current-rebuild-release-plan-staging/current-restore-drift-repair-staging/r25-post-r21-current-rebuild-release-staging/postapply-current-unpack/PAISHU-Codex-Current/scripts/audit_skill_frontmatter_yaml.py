#!/usr/bin/env python3
"""Audit canonical Skill frontmatter against PAISHU's strict YAML-safe subset."""

from __future__ import annotations

import json
from pathlib import Path

from audit_portable_runtime import load_frontmatter, validate_skill


PROJECT = Path(__file__).resolve().parents[1]
SKILLS = PROJECT / "portable-runtime/.codex/skills"


def main() -> None:
    failures: list[dict[str, str]] = []
    skill_dirs = sorted(path for path in SKILLS.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())
    for skill_dir in skill_dirs:
        frontmatter = load_frontmatter(skill_dir / "SKILL.md")
        if "__error__" in frontmatter:
            failures.append({"skill": skill_dir.name, "error": str(frontmatter["__error__"])})
            continue
        valid, message = validate_skill(skill_dir)
        if not valid:
            failures.append({"skill": skill_dir.name, "error": message})

    result = {
        "ok": not failures,
        "parser": "PAISHU strict YAML-safe frontmatter subset",
        "checked": len(skill_dirs),
        "invalid": len(failures),
        "failures": failures,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
