#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IQS · 洞察质量评分器 (零依赖)
用法: python3 iqs_score.py  然后按提示输入六维分(0-5)
或:   from iqs_score import score; score({...})
Copyright (c) 2026 by <UserName>. All rights reserved.
"""

DIMS = [
    ("non_obvious", "非显而易见"),
    ("causal",      "因果深度"),
    ("specific",    "特异性"),
    ("evidence",    "证据质量"),
    ("actionable",  "可行动性"),
    ("tension",     "张力表达"),
]
PASS = 22

def score(d):
    """d: dict of dim->0..5 ; 返回 (总分, 是否过线, 置信封顶值或None, 提示列表)"""
    total = 0
    notes = []
    for k, label in DIMS:
        v = int(d.get(k, 0))
        if not 0 <= v <= 5:
            raise ValueError(f"{label} 须 0-5,收到 {v}")
        total += v
    cap = None
    if int(d.get("evidence", 0)) <= 2:
        cap = 3
        notes.append("证据维≤2 → 置信封顶 3/5(下游引用须遵守)")
    if total < PASS:
        notes.append(f"IQS {total}/30 < {PASS},未过线:回炉或降级标注")
    else:
        notes.append(f"IQS {total}/30 ≥ {PASS},通过")
    return total, total >= PASS, cap, notes

def _cli():
    print("IQS 洞察质量评分器 — 各维输入 0-5")
    d = {}
    for k, label in DIMS:
        raw = input(f"  {label}: ").strip() or "0"
        d[k] = int(raw)
    total, ok, cap, notes = score(d)
    print(f"\n总分: {total}/30  {'✅ 通过' if ok else '❌ 未过线'}"
          + (f"  | 置信封顶 {cap}/5" if cap else ""))
    for n in notes:
        print("  -", n)

if __name__ == "__main__":
    _cli()
