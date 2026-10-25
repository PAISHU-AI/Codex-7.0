#!/usr/bin/env python3
"""
audit_next_read.py · Chained self-navigation auditor

Verifies the 📍 Next-Read chain of a Skill (or any KG-as-Skill product):
  - DEAD LINK   : a 📍/router link points to a file that does not exist     [P0]
  - UNREACHABLE : a chain .md is not reachable from SKILL.md via the chain   [P0]
  - NO FOOTER   : a chain .md lacks a 📍 Next-Read footer                     [P1]
  - NO REANCHOR : a footer lacks the re-anchor discipline line (↩/重锚/回主路由) [advisory]

Navigation model (the thing being audited):
  reading an .md doc = reading its "📍 Next-Read Recommendations · 下一步" footer
  and following the → links to the next doc. Master route (SKILL.md) ignites once;
  each footer carries a re-anchor line so the model can self-return to the route.

Path convention: footer/router links are SKILL-ROOT-relative (resolved against --skill-dir).

Usage:
  python3 scripts/audit_next_read.py --skill-dir <path>

Exit: 0 = chain healthy (no P0) | 1 = P0 found | 2 = script error
Deps: Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import re
import sys
from collections import deque
from pathlib import Path

# files that are not part of the navigation chain
EXEMPT_MD = {"README.md", "CHANGELOG.md"}
# dirs whose .md files are expected to be chain docs (need footer + reachable)
CHAIN_DIRS = {"engines", "references", "templates", "examples", "checklists"}

FOOTER_MARK = "📍"
LINKABLE = r"(?:md|py|json|jsonl)"
# markdown link:  ](./path)  or  ](path)
RE_MD_LINK = re.compile(r"\]\((?:\./)?([\w./\-]+?\.%s)\)" % LINKABLE)
# table-cell backtick path:  `path`
RE_TICK = re.compile(r"`(?:\./)?([\w./\-]+?\.%s)`" % LINKABLE)
RE_REANCHOR = re.compile(r"(↩|重锚|回主路由|回到主路由|return to route)", re.IGNORECASE)


def norm(p: str) -> str:
    return p.lstrip("./").strip()


def footer_region(text: str) -> str:
    i = text.find(FOOTER_MARK)
    return text[i:] if i != -1 else ""


def collect_targets(md_path: Path, is_root: bool) -> set[str]:
    """Root file: scan whole file (it's the router). Others: scan footer only.

    Link = explicit markdown link (any line)  OR  backtick path on a nav line
    (a line containing '→'). Prose backtick mentions (no arrow) are NOT links,
    so they don't cause false dead-link reports.
    """
    text = md_path.read_text(encoding="utf-8")
    scan = text if is_root else footer_region(text)
    targets = set()
    for line in scan.splitlines():
        for m in RE_MD_LINK.finditer(line):
            targets.add(norm(m.group(1)))
        if "→" in line:
            # strip markdown links first so their backticked link-TEXT
            # (e.g. [`foo.md`](./references/foo.md)) isn't re-counted as a bare path
            stripped = re.sub(r"\[[^\]]*\]\([^)]*\)", "", line)
            for m in RE_TICK.finditer(stripped):
                targets.add(norm(m.group(1)))
    return targets


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit the 📍 Next-Read chain")
    ap.add_argument("--skill-dir", type=Path, required=True)
    args = ap.parse_args()
    root = args.skill_dir
    if not root.is_dir():
        print(f"ERROR: {root} not a directory", file=sys.stderr)
        return 2
    skill_md = root / "SKILL.md"
    if not skill_md.exists():
        print("ERROR: SKILL.md not found", file=sys.stderr)
        return 2

    all_md = [p for p in root.rglob("*.md")]
    p0: list[str] = []
    p1: list[str] = []
    adv: list[str] = []

    # 1. build link graph + dead-link check
    graph: dict[str, set[str]] = {}
    for md in all_md:
        rel = norm(str(md.relative_to(root)))
        is_root = (rel == "SKILL.md")
        targets = collect_targets(md, is_root)
        graph[rel] = set()
        for t in targets:
            if not (root / t).exists():
                p0.append(f"DEAD LINK: {rel}  →  {t}  (target missing)")
            elif t.endswith(".md"):
                graph[rel].add(t)

    # 2. reachability BFS from SKILL.md
    reachable = {"SKILL.md"}
    q = deque(["SKILL.md"])
    while q:
        cur = q.popleft()
        for nxt in graph.get(cur, ()):
            if nxt not in reachable:
                reachable.add(nxt)
                q.append(nxt)

    for md in all_md:
        rel = norm(str(md.relative_to(root)))
        if rel == "SKILL.md" or md.name in EXEMPT_MD:
            continue
        in_chain_dir = md.parent.name in CHAIN_DIRS
        text = md.read_text(encoding="utf-8")
        has_footer = FOOTER_MARK in text
        # P0 unreachable: only for chain docs
        if in_chain_dir and rel not in reachable:
            p0.append(f"UNREACHABLE: {rel}  (no chain path from SKILL.md)")
        # P1 missing footer
        if in_chain_dir and not has_footer:
            p1.append(f"NO FOOTER: {rel}  (chain doc lacks 📍 Next-Read)")
        # advisory: re-anchor line
        if has_footer and not RE_REANCHOR.search(footer_region(text)):
            adv.append(f"NO REANCHOR: {rel}  (footer lacks ↩ 重锚 discipline line)")

    # report
    print(f"━━━ Next-Read chain: {len(all_md)} .md files, {len(reachable)} reachable from SKILL.md ━━━")
    if not (p0 or p1 or adv):
        print("✅ chain healthy — no dead links, no orphans, footers + re-anchor present")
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
