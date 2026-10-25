#!/usr/bin/env python3
"""Validate the PAISHU SOP Runbook Builder Skill and its routing contract."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILL_NAME = "sop-runbook-builder"
SKILL = PROJECT / "portable-runtime/.codex/skills" / SKILL_NAME
ROUTER = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md"
INDEX = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
REQUIRED_FILES = (
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/output-contract.md",
    "references/source-attribution.md",
    "scripts/validate_runbook_packet.py",
    "tests/test_validate_runbook_packet.py",
    "evals/cases.json",
)


def compile_python(path: Path) -> str | None:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except (OSError, SyntaxError) as exc:
        return str(exc)
    return None


def frontmatter_keys(text: str) -> list[str]:
    parts = text.split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        return []
    return re.findall(r"^([A-Za-z0-9_-]+):(?:\s|$)", parts[1], re.MULTILINE)


def run_tests() -> tuple[int, str | None]:
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SKILL / "tests"), "-v"],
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
    for relative in REQUIRED_FILES:
        if not (SKILL / relative).is_file():
            errors.append(f"missing {relative}")

    skill_file = SKILL / "SKILL.md"
    skill_text = skill_file.read_text(encoding="utf-8") if skill_file.is_file() else ""
    if len(skill_text.splitlines()) > 500:
        errors.append("SKILL.md exceeds 500 lines")
    if frontmatter_keys(skill_text) != ["name", "description"]:
        errors.append("SKILL.md frontmatter must contain only name and description")
    if not re.search(rf"^name:\s*{re.escape(SKILL_NAME)}\s*$", skill_text, re.MULTILINE):
        errors.append("frontmatter name mismatch")
    unfinished_markers = ("TO" + "DO", "T" + "BD", "place" + "holder", "lorem" + " ipsum")
    if any(re.search(rf"\b{re.escape(marker)}\b", skill_text, re.IGNORECASE) for marker in unfinished_markers):
        errors.append("SKILL.md contains an unresolved template marker")
    required_skill_phrases = (
        "policy-drafting-expert",
        "knowledge-base-architect",
        "runtime-automation-scripting",
        "live_action_performed_by_skill",
        "operational-ready",
    )
    for phrase in required_skill_phrases:
        if phrase not in skill_text:
            errors.append(f"SKILL.md missing boundary phrase: {phrase}")

    config_file = SKILL / "agents/openai.yaml"
    config = config_file.read_text(encoding="utf-8") if config_file.is_file() else ""
    if f"${SKILL_NAME}" not in config:
        errors.append(f"default prompt does not mention ${SKILL_NAME}")
    if not re.search(r"^\s*allow_implicit_invocation:\s*true\s*$", config, re.MULTILINE):
        errors.append("intent-routed policy missing")

    router_text = ROUTER.read_text(encoding="utf-8")
    if SKILL_NAME not in router_text:
        errors.append("router entry missing")
    index_text = INDEX.read_text(encoding="utf-8")
    expected_row = f"| `{SKILL_NAME}` | `{SKILL_NAME}` |"
    content_section = index_text.split("## Legacy Compatibility Group: Content / Creative", 1)
    if len(content_section) != 2 or expected_row not in content_section[1].split("\n## ", 1)[0]:
        errors.append("Content / Creative compatibility mapping missing")

    for python_file in sorted(SKILL.rglob("*.py")):
        failure = compile_python(python_file)
        if failure:
            errors.append(f"invalid Python {python_file.relative_to(SKILL)}: {failure}")

    try:
        cases = json.loads((SKILL / "evals/cases.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        cases = []
        errors.append(f"invalid eval cases: {exc}")
    if not isinstance(cases, list) or len(cases) < 6:
        errors.append("eval suite must contain at least six cases")
    elif sum(case.get("must_route") is False for case in cases if isinstance(case, dict)) < 3:
        errors.append("eval suite must contain at least three negative controls")

    test_count, failure = run_tests()
    if test_count < 7:
        errors.append(f"expected at least seven unit tests, found {test_count}")
    if failure:
        errors.append(f"unit tests failed: {failure}")

    result = {
        "ok": not errors,
        "skill": SKILL_NAME,
        "unit_test_count": test_count,
        "eval_case_count": len(cases) if isinstance(cases, list) else 0,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
