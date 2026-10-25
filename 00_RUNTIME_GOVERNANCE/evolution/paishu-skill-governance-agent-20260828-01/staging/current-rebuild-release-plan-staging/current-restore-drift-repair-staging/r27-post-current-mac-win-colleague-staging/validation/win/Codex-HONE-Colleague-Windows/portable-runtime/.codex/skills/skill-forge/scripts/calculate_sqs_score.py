#!/usr/bin/env python3
"""
calculate_sqs_score.py · SQS Static Scoring (D1-D9)

Usage:
  python3 scripts/calculate_sqs_score.py --skill-dir <path>
  python3 scripts/calculate_sqs_score.py --skill-dir <path> --json

Purpose:
  Compute SQS dimensions D1-D9 mechanically.
  D10 (Strategic) is a script-placeholder (5/10); live E10 court provides actual.

Inputs:
  --skill-dir: path to Skill root
  --json:      JSON output

Outputs:
  D1-D9 scores + technical_subtotal + d10_placeholder + total + verdict
  Exit codes:
    0 = scoring completed
    2 = script error

Schema: schemas/sqs-output.schema.md

Dependencies:
  Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path


# === Configuration ===
PASS_THRESHOLD = 81
EXCELLENT_THRESHOLD = 91
D10_PLACEHOLDER = 5


# === Helpers ===

def read_text_safe(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, PermissionError, OSError):
        return ""


def extract_frontmatter_field(skill_md: Path, field: str) -> str:
    content = read_text_safe(skill_md)
    if not content.startswith("---"):
        return ""
    end = re.search(r'^---\s*$', content[3:], re.MULTILINE)
    if not end:
        return ""
    fm = content[3:3 + end.start()]
    m = re.search(rf'^{field}:\s*(.+?)$', fm, re.MULTILINE)
    return m.group(1).strip().strip('"\'') if m else ""


def count_md_files(skill_dir: Path) -> int:
    return sum(1 for p in skill_dir.rglob("*.md")
               if not any(part in {".git", "evals", "node_modules", "dist"}
                          for part in p.parts))


# === Dimension scoring ===

def score_d1_authority(skill_dir: Path) -> tuple[int, str]:
    """D1: Master single-source-of-truth holds."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return (0, "SKILL.md missing")
    content = read_text_safe(skill_md)
    sst_indicators = ["Single Source of Truth", "Single-Source-of-Truth", "single source of truth"]
    if any(indicator in content for indicator in sst_indicators):
        return (10, "master declares Single Source of Truth")
    return (6, "master lacks explicit SST declaration")


def score_d2_char_budget(skill_dir: Path) -> tuple[int, str]:
    """D2: Anthropic red-line compliance."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return (0, "SKILL.md missing")
    content = read_text_safe(skill_md)

    # Extract name (simple)
    name_match = re.search(r'^name:\s*(\S+)', content, re.MULTILINE)
    name = name_match.group(1).strip().strip('"\'') if name_match else ""

    # Extract description — handle multiline `>-` YAML block
    desc_collapsed = ""
    m = re.search(r'description:\s*>-?\s*\n((?:[ \t]+.+\n?)+)', content)
    if m:
        # Indented continuation lines
        raw_lines = m.group(1).splitlines()
        # Strip leading indentation per line
        desc_collapsed = " ".join(line.strip() for line in raw_lines if line.strip())
    else:
        # Fallback: single-line description
        m2 = re.search(r'^description:\s*(.+)$', content, re.MULTILINE)
        if m2:
            desc_collapsed = m2.group(1).strip().strip('"\'')

    issues = []
    if len(name) > 64:
        issues.append(f"name {len(name)}>64")
    if len(desc_collapsed) > 1024:
        issues.append(f"desc {len(desc_collapsed)}>1024 (AP-36)")
    body_lines = len([l for l in content.splitlines() if l])
    if body_lines > 500:
        issues.append(f"body {body_lines}>500 (AP-15)")

    if issues:
        return (5, "; ".join(issues))
    return (10, f"name={len(name)}/64, desc={len(desc_collapsed)}/1024, body={body_lines}/500")


def score_d3_ap_defense(skill_dir: Path) -> tuple[int, str]:
    """D3: Anti-pattern coverage."""
    ap_file = skill_dir / "shared" / "anti-patterns.md"
    if not ap_file.exists():
        return (3, "shared/anti-patterns.md missing")
    content = read_text_safe(ap_file)
    # Count distinct AP-XX references
    ap_codes = set(re.findall(r'AP-\d{2}|AP-TWR-\d{2}', content))
    if len(ap_codes) >= 50:
        return (10, f"{len(ap_codes)} APs catalogued")
    if len(ap_codes) >= 30:
        return (8, f"{len(ap_codes)} APs catalogued (target 61)")
    if len(ap_codes) >= 10:
        return (6, f"{len(ap_codes)} APs catalogued (under target)")
    return (3, f"only {len(ap_codes)} APs catalogued")


def score_d4_state_engineering(skill_dir: Path) -> tuple[int, str]:
    """D4: SC-01~05 coverage."""
    sef = skill_dir / "references" / "state-engineering-foundation.md"
    if not sef.exists():
        return (3, "state-engineering-foundation.md missing")
    content = read_text_safe(sef)
    sc_codes = set(re.findall(r'SC-0[1-5]', content))
    if len(sc_codes) >= 5:
        return (10, f"all SC-01~05 covered")
    if len(sc_codes) >= 3:
        return (7, f"SC coverage partial: {sorted(sc_codes)}")
    return (3, f"SC coverage thin: {sorted(sc_codes)}")


def score_d5_register(skill_dir: Path) -> tuple[int, str]:
    """D5: Register consistency."""
    rg = skill_dir / "references" / "register-glossary.md"
    if not rg.exists():
        return (5, "register-glossary.md missing — discipline only")
    content = read_text_safe(rg)
    registers = set(re.findall(r'R[1-5]', content))
    if len(registers) >= 5:
        return (10, "register-glossary defines R1-R5")
    return (7, f"register-glossary partial: {sorted(registers)}")


def score_d6_packaging(skill_dir: Path) -> tuple[int, str]:
    """D6: Packaging protocol present."""
    pp = skill_dir / "shared" / "packaging-protocol.md"
    pkg_script = skill_dir / "scripts" / "package_skill.py"
    if not pp.exists() or not pkg_script.exists():
        missing = []
        if not pp.exists():
            missing.append("packaging-protocol.md")
        if not pkg_script.exists():
            missing.append("package_skill.py")
        return (5, f"missing: {', '.join(missing)}")
    return (10, "packaging-protocol + package_skill.py both present")


def score_d7_doc_impl(skill_dir: Path) -> tuple[int, str]:
    """D7: Promise-implementation (delegated to self_audit.py)."""
    audit_script = skill_dir / "scripts" / "self_audit.py"
    if not audit_script.exists():
        return (5, "self_audit.py missing — can't verify")
    try:
        result = subprocess.run(
            [sys.executable, str(audit_script), "--skill-dir", str(skill_dir), "--json"],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 2:
            return (3, "self_audit.py errored")
        report = json.loads(result.stdout)
        promise_check = next((c for c in report["checks"] if c["check_id"] == "promise_words"), None)
        if promise_check and promise_check["passed"]:
            return (10, "no promise-word orphans")
        if promise_check:
            return (5, promise_check["detail"][:80])
        return (7, "promise_words check absent")
    except (subprocess.TimeoutExpired, json.JSONDecodeError, KeyError):
        return (5, "promise-word check inconclusive")


def score_d8_dogfooding(skill_dir: Path) -> tuple[int, str]:
    """D8: External spec compliance + freshness (last_audit_at)."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return (0, "SKILL.md missing")
    content = read_text_safe(skill_md)
    m = re.search(r'last_audit_at:\s*"?(\d{4}-\d{2}-\d{2})"?', content)
    if not m:
        return (5, "last_audit_at not declared")
    try:
        audit_date = date.fromisoformat(m.group(1))
    except ValueError:
        return (5, f"last_audit_at format invalid: {m.group(1)}")
    age_days = (date.today() - audit_date).days
    # Standard methodology Skill: 6mo re-audit, 12mo auto-deprecate
    if age_days <= 180:
        multiplier = 1.0
    elif age_days <= 365:
        multiplier = 0.7
    else:
        multiplier = 0.3
    # Assume base 10 if no other dogfooding signals; reduce by multiplier
    score = int(round(10 * multiplier))
    return (score, f"last_audit_at {audit_date.isoformat()}, age {age_days}d, multiplier {multiplier}")


def score_d9_user_journey(skill_dir: Path) -> tuple[int, str]:
    """D9: Playbooks/tools/examples coverage."""
    has_playbooks = (skill_dir / "playbooks").exists() and \
                    any((skill_dir / "playbooks").glob("*.md"))
    has_tools = (skill_dir / "tools").exists() and \
                any((skill_dir / "tools").glob("*.md"))
    has_examples = (skill_dir / "examples").exists() and \
                   any((skill_dir / "examples").glob("**/README.md"))
    present = sum([has_playbooks, has_tools, has_examples])
    if present == 3:
        return (10, "playbooks + tools + examples all present")
    if present == 2:
        return (7, f"2/3 user-journey layers present")
    if present == 1:
        return (5, "1/3 user-journey layers present")
    return (3, "no user-journey layers")


# === Verdict logic ===

def verdict_tier(total: int, red_card_count: int = 0) -> str:
    if red_card_count >= 3:
        return "Block"  # card-priority override
    if total >= EXCELLENT_THRESHOLD:
        return "Excellent"
    if total >= PASS_THRESHOLD:
        return "Pass"
    return "Rebuild"


# === Main ===

def main() -> int:
    parser = argparse.ArgumentParser(description="SQS static scoring (D1-D9)")
    parser.add_argument("--skill-dir", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    skill_dir = args.skill_dir
    if not skill_dir.is_dir():
        print(f"ERROR: {skill_dir} is not a directory", file=sys.stderr)
        return 2

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"ERROR: {skill_md} missing", file=sys.stderr)
        return 2

    name = extract_frontmatter_field(skill_md, "name")
    version = ""
    content = read_text_safe(skill_md)
    vm = re.search(r'version:\s*"([^"]+)"', content)
    if vm:
        version = vm.group(1)

    dims = {
        "D1_authority":         score_d1_authority(skill_dir),
        "D2_char_budget":        score_d2_char_budget(skill_dir),
        "D3_ap_defense":         score_d3_ap_defense(skill_dir),
        "D4_state_engineering":  score_d4_state_engineering(skill_dir),
        "D5_register":           score_d5_register(skill_dir),
        "D6_packaging":          score_d6_packaging(skill_dir),
        "D7_doc_impl":           score_d7_doc_impl(skill_dir),
        "D8_dogfooding":         score_d8_dogfooding(skill_dir),
        "D9_user_journey":       score_d9_user_journey(skill_dir),
    }

    technical_subtotal = sum(score for score, _ in dims.values())
    d10 = D10_PLACEHOLDER
    total = technical_subtotal + d10
    tier = verdict_tier(total)

    if args.json:
        report = {
            "target": {"name": name, "version": version,
                       "audit_date": date.today().isoformat()},
            "dimensions": {k: {"score": s, "notes": n} for k, (s, n) in dims.items()},
            "D10_strategy": {"score": d10, "source": "script-placeholder"},
            "technical_subtotal": technical_subtotal,
            "strategic_d10": d10,
            "total": total,
            "verdict": {
                "tier": tier,
                "pass_threshold": PASS_THRESHOLD,
                "excellence_threshold": EXCELLENT_THRESHOLD,
                "override_rule": "card priority > score",
            },
            "d10_note": "needs E10 court for actual D10",
        }
        print(json.dumps(report, indent=2))
    else:
        print(f"SQS Report · {name} {version or ''}".rstrip())
        print(f"Audit date: {date.today().isoformat()}")
        print("-" * 60)
        for dim, (score, notes) in dims.items():
            print(f"  {dim:<26} {score:>3}/10 · {notes}")
        print(f"  {'D10_strategy':<26} {d10:>3}/10 · script-placeholder (needs E10 court)")
        print("-" * 60)
        print(f"Technical (D1-D9):     {technical_subtotal}/90")
        print(f"Strategic (D10):       {d10}/10")
        print(f"Total:                 {total}/100")
        print(f"Verdict:               {tier}")
        if tier in {"Pass", "Excellent"}:
            print("Note: live E10 Strategic Court required for final verdict.")
            print("      Card-priority override: 3+ red cards = Block regardless of score.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
