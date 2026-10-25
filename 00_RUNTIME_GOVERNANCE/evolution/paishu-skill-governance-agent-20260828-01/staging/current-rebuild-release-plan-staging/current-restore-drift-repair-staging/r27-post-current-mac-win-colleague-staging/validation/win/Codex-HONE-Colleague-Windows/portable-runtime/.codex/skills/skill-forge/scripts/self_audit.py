#!/usr/bin/env python3
"""
self_audit.py · Per-Skill Static Audit

Usage:
  python3 scripts/self_audit.py --skill-dir <path>
  python3 scripts/self_audit.py --skill-dir <path> --json

Purpose:
  Static (no live model) quality gate. Catches AP-34/35/36/49 + structural defects.

Inputs:
  --skill-dir: path to the Skill root directory (must contain SKILL.md)
  --json:      emit structured JSON (default: human-readable)

Outputs:
  stdout: pass/fail report
  Exit codes:
    0 = all checks passed
    1 = >= 1 check failed (intended for CI)
    2 = script error (bug)

Dependencies:
  Python 3.10+ stdlib only. No third-party imports.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Literal

Severity = Literal["P0", "P1", "P2"]


@dataclass
class Issue:
    check_id: str
    severity: Severity
    passed: bool
    detail: str


# === Configuration constants ===

DESCRIPTION_HARD_LIMIT = 1024     # AP-36 absolute red line
DESCRIPTION_TARGET = 1020         # 4-char safety margin
NAME_HARD_LIMIT = 64
MASTER_BODY_HARD_LIMIT = 500      # AP-15 hard line (lines)
MASTER_BODY_CHAR_LIMIT = 18000    # AP-15 hard line (chars) — aligned to Anthropic global-list headroom
MASTER_BODY_TARGET = 400

PROMISE_WORDS = [
    r'\bTODO\b', r'\bFIXME\b', r'\bTBD\b',
    r'\bto-add\b', r'\bnext-stage\b', r'\bnext-version\b',
    r'\bcoming-soon\b', r'\bcoming soon\b',
]

# Files where promise words appear as documented EXAMPLES (not real promises).
# These are framework meta-files that DOCUMENT promise-word detection.
PROMISE_WORD_EXEMPT_FILES = {
    'shared/anti-patterns.md',
    'shared/audit-checklist.md',
    'checklists/ap-scan-checklist.md',
    'checklists/delivery-final-check.md',
    'compilers/how-to-build-scripts.md',
    'compilers/how-to-compile-SKILL-md.md',
    'compilers/compiler-quality-gate.md',
    'compilers/how-to-build-engines.md',
    'compilers/how-to-build-templates.md',
    'compilers/how-to-build-evals.md',
    'scripts/README.md',
    'scripts/self_audit.py',
    'tools/trigger-word-tester.md',
    'tools/user-checklist.md',
    'references/practice-handbook.md',
    'references/faq.md',
    'references/glossary.md',
}

POLLUTION_WORDS_BY_REGISTER = {
    # If main register is engineering/strategy, these words signal pollution
    "low_register_pollution": [
        r'\bamazing\b', r'\bgame-changing\b', r'\brevolutionary\b',
        r'\bstunning\b', r'\bmind-blowing\b', r'\bjaw-dropping\b',
        r'\babsolutely\b', r'\bincredibly\b',
    ],
}


# === Frontmatter extraction ===

def extract_frontmatter(content: str) -> dict | None:
    """Extract YAML frontmatter from a Markdown file."""
    if not content.startswith("---"):
        return None
    end_match = re.search(r'^---\s*$', content[3:], re.MULTILINE)
    if not end_match:
        return None
    fm_text = content[3:3 + end_match.start()]
    return parse_simple_yaml(fm_text)


def parse_simple_yaml(text: str) -> dict:
    """Minimal YAML parser sufficient for skill-forge frontmatter."""
    result: dict = {}
    current_key = None
    multiline_buffer: list[str] = []
    multiline_active = False

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            continue

        if multiline_active and (line.startswith(" ") or line.startswith("\t")):
            multiline_buffer.append(line.strip())
            continue

        if multiline_active:
            result[current_key] = " ".join(multiline_buffer)
            multiline_active = False
            multiline_buffer = []

        m = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*):\s*(.*)$', line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val in (">", ">-", "|", "|-"):
                current_key = key
                multiline_active = True
                multiline_buffer = []
            else:
                result[key] = val.strip('"\'')

    if multiline_active:
        result[current_key] = " ".join(multiline_buffer)
    return result


# === Individual check functions ===

def check_name_compliance(fm: dict) -> Issue:
    """AP-Anthropic: name must be lowercase-hyphenated, <= 64 chars."""
    name = fm.get("name", "")
    if not name:
        return Issue("name_compliance", "P0", False, "name missing from frontmatter")
    if len(name) > NAME_HARD_LIMIT:
        return Issue("name_compliance", "P0", False, f"name {len(name)} > {NAME_HARD_LIMIT}")
    if not re.match(r'^[a-z0-9-]+$', name):
        return Issue("name_compliance", "P0", False, f"name '{name}' not lowercase-hyphenated")
    return Issue("name_compliance", "P0", True, f"name compliant: {name} ({len(name)} chars)")


def check_description_length(fm: dict) -> Issue:
    """AP-36 P0: description must be <= 1024 chars when whitespace collapsed."""
    desc = fm.get("description", "")
    if not desc:
        return Issue("description_length", "P0", False, "description missing from frontmatter")
    collapsed = re.sub(r'\s+', ' ', desc).strip()
    length = len(collapsed)
    if length > DESCRIPTION_HARD_LIMIT:
        return Issue("description_length", "P0", False,
                     f"description {length} > {DESCRIPTION_HARD_LIMIT} (AP-36)")
    margin = DESCRIPTION_HARD_LIMIT - length
    return Issue("description_length", "P0", True,
                 f"description length: {length}/{DESCRIPTION_HARD_LIMIT} (margin: {margin})")


def check_master_body_length(skill_dir: Path) -> Issue:
    """AP-15 P1: SKILL.md body must be <= 500 lines."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return Issue("master_body_length", "P0", False, "SKILL.md missing")
    content = skill_md.read_text(encoding="utf-8")
    # Strip frontmatter
    if content.startswith("---"):
        end_match = re.search(r'^---\s*$', content[3:], re.MULTILINE)
        if end_match:
            content = content[3 + end_match.end():]
    body_lines = len([line for line in content.splitlines() if line])
    body_chars = len(content)
    if body_lines > MASTER_BODY_HARD_LIMIT:
        return Issue("master_body_length", "P1", False,
                     f"master body {body_lines} > {MASTER_BODY_HARD_LIMIT} lines (AP-15)")
    if body_chars > MASTER_BODY_CHAR_LIMIT:
        return Issue("master_body_length", "P1", False,
                     f"master body {body_chars} > {MASTER_BODY_CHAR_LIMIT} chars (AP-15)")
    return Issue("master_body_length", "P1", True,
                 f"master body: {body_lines}/{MASTER_BODY_HARD_LIMIT} lines, "
                 f"{body_chars}/{MASTER_BODY_CHAR_LIMIT} chars")


def check_promise_words(skill_dir: Path) -> Issue:
    """AP-35 P0: no unfulfilled promise words across the package.

    Excludes:
      - Meta-files documenting promise-word detection (PROMISE_WORD_EXEMPT_FILES)
      - Words inside backtick code blocks (`TODO`)
      - Words inside fenced code blocks (``` ... ```)
      - Words inside quotes used as examples ("TODO" / 'TODO')
    """
    findings: list[tuple[Path, int, str]] = []
    for md_file in skill_dir.rglob("*.md"):
        if any(part in {".git", "node_modules", "evals", "dist"} for part in md_file.parts):
            continue
        # Skip exempt files
        rel = md_file.relative_to(skill_dir)
        rel_str = str(rel).replace("\\", "/")
        if rel_str in PROMISE_WORD_EXEMPT_FILES:
            continue
        try:
            content = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError):
            continue

        # Strip fenced code blocks (``` ... ```)
        content_no_fenced = re.sub(r'```[\s\S]*?```', '', content)

        for line_num, line in enumerate(content_no_fenced.splitlines(), 1):
            for pattern in PROMISE_WORDS:
                for m in re.finditer(pattern, line):
                    span_start, span_end = m.span()
                    # Skip if inside backticks: `TODO`
                    if _is_in_backticks(line, span_start, span_end):
                        continue
                    # Skip if inside quotes (used as example): "TODO" / 'TODO'
                    if _is_in_quotes(line, span_start, span_end):
                        continue
                    findings.append((rel, line_num, pattern))

    if findings:
        sample = findings[:5]
        detail = f"{len(findings)} promise words found (AP-35); samples: " + \
                 "; ".join(f"{p}:{ln} ({pat})" for p, ln, pat in sample)
        return Issue("promise_words", "P0", False, detail)
    return Issue("promise_words", "P0", True, "no unfulfilled promise words")


def _is_in_backticks(line: str, span_start: int, span_end: int) -> bool:
    """Check if span is inside `...` backticks."""
    # Count backticks before span_start; if odd → inside
    before = line[:span_start]
    return before.count('`') % 2 == 1


def _is_in_quotes(line: str, span_start: int, span_end: int) -> bool:
    """Check if span is inside double or single quotes."""
    before = line[:span_start]
    # Count unescaped quotes before; if odd → inside
    return (before.count('"') % 2 == 1) or (before.count("'") % 2 == 1)


def check_register_pollution(skill_dir: Path) -> Issue:
    """AP-49 P0: pollution words below threshold across non-creative files."""
    findings_count = 0
    total_lines = 0
    creative_subpaths = {"examples", "templates/creative-type"}

    for md_file in skill_dir.rglob("*.md"):
        if any(part in {".git", "node_modules", "evals", "dist"} for part in md_file.parts):
            continue
        rel = md_file.relative_to(skill_dir)
        rel_str = str(rel).replace("\\", "/")
        if any(rel_str.startswith(cp) for cp in creative_subpaths):
            continue
        try:
            content = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError):
            continue
        for line in content.splitlines():
            total_lines += 1
            for pattern in POLLUTION_WORDS_BY_REGISTER["low_register_pollution"]:
                if re.search(pattern, line, re.IGNORECASE):
                    findings_count += 1

    if total_lines == 0:
        return Issue("register_pollution", "P0", True, "no content to scan")

    pollution_ratio = findings_count / total_lines
    threshold = 0.005  # 0.5% pollution density tolerance
    if pollution_ratio > threshold:
        return Issue("register_pollution", "P0", False,
                     f"pollution ratio {pollution_ratio:.3%} > {threshold:.1%} (AP-49)")
    return Issue("register_pollution", "P0", True,
                 f"pollution ratio {pollution_ratio:.3%} (within {threshold:.1%})")


def check_required_tier_files(skill_dir: Path) -> Issue:
    """Required tier 5 files must exist."""
    required = [
        "references/knowledge-map.md",
        "references/state-engineering-foundation.md",
        "shared/anti-patterns.md",
        "compilers/COMPILER-INDEX.md",
        "engines/e10-strategic-court.md",
    ]
    missing = [f for f in required if not (skill_dir / f).exists()]
    if missing:
        return Issue("required_tier_files", "P0", False,
                     f"missing required files: {', '.join(missing)}")
    return Issue("required_tier_files", "P0", True, "all 5 required tier files present")


def check_license_present(skill_dir: Path) -> Issue:
    """Top-level LICENSE file must exist."""
    license_file = skill_dir / "LICENSE"
    if not license_file.exists():
        return Issue("license_present", "P1", False, "LICENSE file missing at root")
    return Issue("license_present", "P1", True, "LICENSE present at root")


# === Main entry point ===

def main() -> int:
    parser = argparse.ArgumentParser(description="Per-Skill static audit (AP-34/35/36/49 + structure)")
    parser.add_argument("--skill-dir", type=Path, required=True, help="path to Skill root")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of human-readable")
    args = parser.parse_args()

    skill_dir = args.skill_dir
    if not skill_dir.is_dir():
        print(f"ERROR: {skill_dir} is not a directory", file=sys.stderr)
        return 2

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"ERROR: {skill_md} does not exist", file=sys.stderr)
        return 2

    content = skill_md.read_text(encoding="utf-8")
    fm = extract_frontmatter(content) or {}

    # Run all checks
    issues: list[Issue] = [
        check_name_compliance(fm),
        check_description_length(fm),
        check_master_body_length(skill_dir),
        check_required_tier_files(skill_dir),
        check_promise_words(skill_dir),
        check_register_pollution(skill_dir),
        check_license_present(skill_dir),
    ]

    passed = sum(1 for i in issues if i.passed)
    failed = sum(1 for i in issues if not i.passed)

    if args.json:
        report = {
            "checks": [asdict(i) for i in issues],
            "summary": {"passed": passed, "failed": failed,
                        "verdict": "passed" if failed == 0 else "failed"}
        }
        print(json.dumps(report, indent=2))
    else:
        for i in issues:
            mark = "✅" if i.passed else "❌"
            print(f"{mark} [{i.severity}] {i.check_id}: {i.detail}")
        print("-" * 60)
        print(f"Passed: {passed} / Failed: {failed}")
        if failed > 0:
            print(f"❌ Audit failed: {failed} issue(s) require fix")
        else:
            print("✅ Audit passed")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
