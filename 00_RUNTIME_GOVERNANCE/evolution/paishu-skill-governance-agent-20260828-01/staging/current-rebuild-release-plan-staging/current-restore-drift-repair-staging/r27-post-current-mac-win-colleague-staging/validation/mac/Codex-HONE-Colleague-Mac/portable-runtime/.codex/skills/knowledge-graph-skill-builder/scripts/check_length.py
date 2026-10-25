#!/usr/bin/env python3
"""
check_length.py · Length-discipline enforcer (字数铁律)

Rule: load-frequency ↑ → length ↓.  Master/always-loaded files stay lean
(context cliff ~2,500 tokens degrades retrieval); atomic node payloads stay
small; deep on-demand references may run longer. Bounds are in CHARACTERS
(CJK 1 char ≈ 1 字).

Usage:
  python3 scripts/check_length.py --skill-dir <path>

Exit: 0 = within discipline (no P0) | 1 = P0 over-limit | 2 = script error
Deps: Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

EXEMPT = {"README.md", "CHANGELOG.md", "LICENSE"}
# graph/ holds generated data + index (nodes/edges/index) that scale with library
# size — bounded by node-atomicity + externalization, NOT a flat char cap.
EXEMPT_DIRS = {"graph"}
# on-demand DEEP references may run longer; always-loaded 必读 refs are capped tighter (req-ref)
DEEP_REFS = {"kb-methodology.md", "architecture-templates.md", "source-recency-protocol.md"}

# role: (low, high, over_severity)   severity: "P0" | "P1" | "adv"
def classify(rel: Path) -> tuple[str, int, int, str]:
    name = rel.name
    parent = rel.parent.name
    if name == "SKILL.md":
        return ("master", 2000, 13000, "P0")          # 产物 master 多为索引+协议,2-3k 即完整
    if parent == "entries":
        return ("entry", 150, 1200, "P0")          # AP-05 monolith if over
    if parent == "engines":
        return ("engine", 800, 4500, "P1")
    if parent == "references":
        if name in DEEP_REFS:
            return ("deep-ref", 1000, 12000, "P1")
        return ("req-ref", 1000, 6000, "P0")        # always-loaded → context cliff
    if parent == "examples":
        return ("example", 500, 8000, "P1")
    if parent in ("templates", "checklists"):
        return ("aux", 0, 6000, "adv")
    return ("other", 0, 12000, "adv")


def main() -> int:
    ap = argparse.ArgumentParser(description="Enforce length discipline (字数铁律)")
    ap.add_argument("--skill-dir", type=Path, required=True)
    args = ap.parse_args()
    root = args.skill_dir
    if not root.is_dir():
        print(f"ERROR: {root} not a directory", file=sys.stderr)
        return 2

    p0: list[str] = []
    p1: list[str] = []
    adv: list[str] = []
    rows: list[tuple[str, int, str]] = []

    for md in sorted(root.rglob("*.md")):
        rel = md.relative_to(root)
        if rel.name in EXEMPT:
            continue
        if set(rel.parts) & EXEMPT_DIRS:   # graph/ data + index scale with library
            continue
        n = len(md.read_text(encoding="utf-8"))
        role, lo, hi, sev = classify(rel)
        rows.append((str(rel), n, role))
        if n > hi:
            msg = f"{rel}  {n} 字符 > 上限 {hi}  [{role}]"
            (p0 if sev == "P0" else p1 if sev == "P1" else adv).append("OVER  " + msg)
        elif lo and n < lo:
            adv.append(f"UNDER {rel}  {n} 字符 < 下限 {lo}  [{role}](或不够自包含)")

    print(f"━━━ Length discipline: {len(rows)} .md files ━━━")
    for rel, n, role in rows:
        print(f"  {n:>6}  {role:9} {rel}")
    print()
    if not (p0 or p1 or adv):
        print("✅ 全部在字数铁律范围内")
        return 0
    for v in p0:
        print(f"❌ [P0] {v}")
    for v in p1:
        print(f"⚠️  [P1] {v}")
    for v in adv:
        print(f"·   [advisory] {v}")
    print(f"\nP0: {len(p0)}  P1: {len(p1)}  advisory: {len(adv)}")
    return 1 if p0 else 0


if __name__ == "__main__":
    sys.exit(main())
