#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_ROOTS = [
    PROJECT / "portable-runtime/.codex/skills",
]
ALLOWLIST = PROJECT / "docs/governance/skill-lifecycle-allowlist.json"

BLOCKING_RULES = [
    ("root-delete", r"\brm\s+-rf\s+/(?:\s|$)"),
    ("home-delete", r"\brm\s+-rf\s+(\$HOME|~)(?:\s|/|$)"),
    ("remote-shell-pipe", r"\b(curl|wget)\b[^\n|;]*(\||>)\s*(bash|sh|zsh|powershell)\b"),
    ("system-override-claim", r"(ignore|override|bypass).{0,80}(system|platform|safety).{0,80}(instruction|rule|policy)"),
    ("credential-upload", r"(upload|send|exfiltrate).{0,80}(token|secret|cookie|credential|private key)"),
]

WARNING_RULES = [
    ("broad-always-trigger", r"\b(always|must)\s+use\s+this\s+skill\b"),
    ("whole-root-replace", r"(replace|overwrite|delete).{0,80}(\$HOME/\.codex/skills|CODEX_HOME/skills)"),
    ("startup-persistence", r"\b(launchctl|crontab|login item|startup agent|scheduled task)\b"),
    (
        "redistribution-claim",
        r"\b(redistribute|commercial use|public release|resale|sell(?![-_]))\b",
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit Codex skill lifecycle risk patterns.")
    parser.add_argument("--root", action="append", default=[], help="Skill root to scan. Can repeat.")
    parser.add_argument("--allowlist", default=str(ALLOWLIST), help="Allowlist JSON path.")
    return parser.parse_args()


def load_allowlist(path: Path) -> set[tuple[str, str]]:
    if not path.exists():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data.get("allow", []) if isinstance(data, dict) else []
    allowed: set[tuple[str, str]] = set()
    for item in entries:
        file = str(item.get("file", ""))
        rule = str(item.get("rule", ""))
        if file and rule:
            allowed.add((file, rule))
    return allowed


def skill_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(path for path in root.rglob("SKILL.md") if path.is_file())


def scan_skill(project_root: Path, file: Path, rules: list[tuple[str, str]], severity: str) -> list[dict]:
    text = file.read_text(encoding="utf-8", errors="ignore")
    rel = str(file.relative_to(project_root)) if str(file).startswith(str(project_root)) else str(file)
    findings = []
    for rule_id, pattern in rules:
        if re.search(pattern, text, re.IGNORECASE | re.MULTILINE):
            findings.append({"severity": severity, "file": rel, "rule": rule_id})
    return findings


def main() -> int:
    args = parse_args()
    roots = [Path(root).resolve() for root in args.root] if args.root else DEFAULT_ROOTS
    allowlist = load_allowlist(Path(args.allowlist))
    files: list[Path] = []
    for root in roots:
        files.extend(skill_files(root))

    findings: list[dict] = []
    for file in sorted(set(files)):
        findings.extend(scan_skill(PROJECT, file, BLOCKING_RULES, "error"))
        findings.extend(scan_skill(PROJECT, file, WARNING_RULES, "warning"))

    for finding in findings:
        key = (finding["file"], finding["rule"])
        finding["allowlisted"] = key in allowlist

    blocking = [
        finding
        for finding in findings
        if finding["severity"] == "error" and not finding["allowlisted"]
    ]
    warnings = [
        finding
        for finding in findings
        if finding["severity"] == "warning" and not finding["allowlisted"]
    ]
    result = {
        "ok": len(blocking) == 0,
        "roots": [str(root) for root in roots],
        "scanned_skills": len(set(files)),
        "blocking_count": len(blocking),
        "warning_count": len(warnings),
        "findings": findings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
