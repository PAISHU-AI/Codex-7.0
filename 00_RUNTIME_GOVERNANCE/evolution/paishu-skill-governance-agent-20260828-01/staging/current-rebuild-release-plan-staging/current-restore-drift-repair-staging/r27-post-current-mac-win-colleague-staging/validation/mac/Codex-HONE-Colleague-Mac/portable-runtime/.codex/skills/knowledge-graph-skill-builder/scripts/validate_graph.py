#!/usr/bin/env python3
"""
validate_graph.py · KG-as-Skill graph validator

Detects the auto-checkable anti-patterns before packaging:
  AP-03 broken edges       (edge src/dst not in nodes)
  AP-02 orphan nodes       (no edges AND not in index)
  AP-05 monolith entries   (entry file size outlier warning)
  AP-01 pseudo-graph       (cross-ref edge ratio > 30%)
  AP-06 missing source_ref (node without provenance)
  AP-09 stale-risk         (time-sensitive node without last_verified — advisory)

Usage:
  python3 scripts/validate_graph.py --graph <kb>/graph [--entries <kb>/entries]

Exit: 0 = clean (P0 all pass) | 1 = P0 violation | 2 = script error
Deps: Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import json
import sys
from datetime import date
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    if not path.exists():
        return rows
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            print(f"❌ {path.name}:{i} invalid JSON: {e}")
            raise
    return rows


def read_index_ids(index_md: Path) -> set[str]:
    """Crude scan of index.md for registered node ids (kebab tokens after '→ entries/')."""
    ids: set[str] = set()
    if not index_md.exists():
        return ids
    txt = index_md.read_text(encoding="utf-8")
    import re
    for m in re.finditer(r'entries/([a-z0-9-]+)\.md', txt):
        ids.add(m.group(1))
    for m in re.finditer(r'→\s*([a-z0-9-]+(?:\s*,\s*[a-z0-9-]+)*)\s*$', txt, re.MULTILINE):
        for tok in m.group(1).split(','):
            ids.add(tok.strip())
    return ids


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate a KG-as-Skill graph")
    ap.add_argument("--graph", type=Path, required=True, help="path to graph/ dir")
    ap.add_argument("--entries", type=Path, default=None, help="path to entries/ dir (optional, for AP-05)")
    args = ap.parse_args()

    gdir = args.graph
    if not gdir.is_dir():
        print(f"ERROR: {gdir} not a directory", file=sys.stderr)
        return 2

    try:
        nodes = load_jsonl(gdir / "nodes.jsonl")
        edges = load_jsonl(gdir / "edges.jsonl")
    except json.JSONDecodeError:
        return 1

    node_ids = {n.get("id") for n in nodes if n.get("id")}
    index_ids = read_index_ids(gdir / "index.md")

    p0: list[str] = []
    p1: list[str] = []

    # AP-03 broken edges
    for e in edges:
        if e.get("src") not in node_ids:
            p0.append(f"AP-03 broken edge: src '{e.get('src')}' not in nodes")
        if e.get("dst") not in node_ids:
            p0.append(f"AP-03 broken edge: dst '{e.get('dst')}' not in nodes")

    # AP-02 orphan nodes
    connected = set()
    for e in edges:
        connected.add(e.get("src"))
        connected.add(e.get("dst"))
    for nid in node_ids:
        if nid not in connected and nid not in index_ids:
            p0.append(f"AP-02 orphan node: '{nid}' has no edges and not in index")

    # AP-01 pseudo-graph: cross-ref ratio
    if edges:
        xref = sum(1 for e in edges if e.get("type") == "cross-ref")
        ratio = xref / len(edges)
        if ratio > 0.30:
            p0.append(f"AP-01 pseudo-graph: cross-ref edges {ratio:.0%} > 30%")

    # AP-06 missing source_ref
    for n in nodes:
        if not n.get("source_ref"):
            p1.append(f"AP-06 missing source_ref: node '{n.get('id')}'")

    # AP-09 freshness: time-sensitive nodes need a fresh last_verified
    # time-sensitive = explicit flag, or type in {rule, entity, case} (likely current-state)
    today = date.today()
    for n in nodes:
        ts = n.get("time_sensitive")
        likely_ts = ts is True or (ts is None and n.get("type") in {"rule", "entity", "case"})
        if not likely_ts:
            continue
        lv = n.get("last_verified")
        if not lv:
            p1.append(f"AP-09 时效:'{n.get('id')}' 时效敏感却无 last_verified")
            continue
        try:
            y, m, d = (int(x) for x in str(lv).split("-")[:3])
            age_days = (today - date(y, m, d)).days
            if age_days > 365:
                p1.append(f"AP-09 时效:'{n.get('id')}' last_verified={lv} 已 {age_days//30} 月(>12月)→ 待复核")
        except (ValueError, TypeError):
            p1.append(f"AP-09 时效:'{n.get('id')}' last_verified 格式非法 '{lv}'(应 YYYY-MM-DD)")

    # AP-05 monolith entries (size outlier > 3x median)
    if args.entries and args.entries.is_dir():
        sizes = {p.name: p.stat().st_size for p in args.entries.glob("*.md")}
        if sizes:
            vals = sorted(sizes.values())
            median = vals[len(vals) // 2]
            for name, sz in sizes.items():
                if median > 0 and sz > 3 * median:
                    p1.append(f"AP-05 monolith warning: {name} is {sz//median}x median size")

    # Report
    print(f"━━━ Graph: {len(nodes)} nodes, {len(edges)} edges ━━━")
    if not p0 and not p1:
        print("✅ clean — no anti-patterns detected")
        return 0
    for v in p0:
        print(f"❌ [P0] {v}")
    for v in p1:
        print(f"⚠️  [P1] {v}")
    print(f"\nP0: {len(p0)}  P1: {len(p1)}")
    return 1 if p0 else 0


if __name__ == "__main__":
    sys.exit(main())
