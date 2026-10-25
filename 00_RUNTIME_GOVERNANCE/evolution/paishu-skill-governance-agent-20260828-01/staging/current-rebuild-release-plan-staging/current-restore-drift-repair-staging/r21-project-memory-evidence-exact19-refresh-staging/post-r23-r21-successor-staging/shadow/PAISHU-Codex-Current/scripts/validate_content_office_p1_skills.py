#!/usr/bin/env python3
"""Validate the four PAISHU P1 content and office workflow Skills."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = PROJECT / "portable-runtime/.codex/skills"
ROUTER = SKILLS_ROOT / "yonghu-preferences/user-skills/skill-router-style.md"
INDEX = SKILLS_ROOT / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
SKILLS = (
    "research-whitepaper-writer",
    "case-study-proof-builder",
    "podcast-production-studio",
    "multilingual-transcreation-governor",
)
REQUIRED_FILES = (
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/output-contract.md",
    "references/source-attribution.md",
    "evals/cases.json",
)


def content_group_rows(text: str) -> set[tuple[str, str]]:
    section = text.split("## Legacy Compatibility Group: Content / Creative", 1)
    if len(section) != 2:
        return set()
    body = section[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| `([^`]+)` \| `([^`]+)` \|$", body, re.MULTILINE))


def compile_python(path: Path) -> str | None:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except (OSError, SyntaxError) as exc:
        return str(exc)
    return None


def run_tests(skill: Path) -> tuple[int, str | None]:
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(skill / "tests"), "-v"],
        text=True,
        capture_output=True,
        check=False,
    )
    combined = result.stdout + result.stderr
    match = re.search(r"Ran (\d+) tests?", combined)
    count = int(match.group(1)) if match else 0
    return count, None if result.returncode == 0 else combined[-4000:]


def main() -> int:
    errors: list[str] = []
    router_text = ROUTER.read_text(encoding="utf-8")
    index_text = INDEX.read_text(encoding="utf-8")
    group_rows = content_group_rows(index_text)
    total_tests = 0

    for name in SKILLS:
        skill = SKILLS_ROOT / name
        for relative in REQUIRED_FILES:
            if not (skill / relative).is_file():
                errors.append(f"{name}: missing {relative}")
        if not (skill / "scripts").is_dir() or not list((skill / "scripts").glob("*.py")):
            errors.append(f"{name}: missing Python validator")
        if not (skill / "tests").is_dir() or not list((skill / "tests").glob("test_*.py")):
            errors.append(f"{name}: missing unit tests")

        skill_file = skill / "SKILL.md"
        skill_text = skill_file.read_text(encoding="utf-8") if skill_file.is_file() else ""
        unfinished_markers = (
            "TO" + "DO",
            "T" + "BD",
            "place" + "holder",
            "lorem" + " ipsum",
        )
        if any(
            re.search(rf"\b{re.escape(marker)}\b", skill_text, re.IGNORECASE)
            for marker in unfinished_markers
        ):
            errors.append(f"{name}: unresolved template marker")
        if not re.search(rf"^name:\s*{re.escape(name)}\s*$", skill_text, re.MULTILINE):
            errors.append(f"{name}: frontmatter name mismatch")
        if 'active_route: "PAISHU Source Route"' not in skill_text:
            errors.append(f"{name}: active route metadata missing")

        config_file = skill / "agents/openai.yaml"
        config = config_file.read_text(encoding="utf-8") if config_file.is_file() else ""
        if f"${name}" not in config:
            errors.append(f"{name}: default prompt does not mention ${name}")
        if not re.search(r"^\s*allow_implicit_invocation:\s*true\s*$", config, re.MULTILINE):
            errors.append(f"{name}: intent-routed policy missing")
        if name not in router_text:
            errors.append(f"{name}: router entry missing")
        if (name, name) not in group_rows:
            errors.append(f"{name}: Content / Creative compatibility mapping missing")

        for python_file in sorted(skill.rglob("*.py")):
            failure = compile_python(python_file)
            if failure:
                errors.append(f"{name}: invalid Python {python_file.relative_to(skill)}: {failure}")
        try:
            cases = json.loads((skill / "evals/cases.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: invalid eval cases: {exc}")
        else:
            if not isinstance(cases, list) or len(cases) < 3:
                errors.append(f"{name}: eval suite must contain at least three cases")

        test_count, failure = run_tests(skill)
        total_tests += test_count
        if failure:
            errors.append(f"{name}: unit tests failed: {failure}")

    result = {
        "ok": not errors,
        "suite": "paishu-content-office-p1-v1",
        "skill_count": len(SKILLS),
        "unit_test_count": total_tests,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
