#!/usr/bin/env python3
# Validate one chunk file of course pages against the PAISHU course contract.
import json, sys, re

path, start, end, day = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]

FORBIDDEN = ["路演", "引流", "主噱头", "工程", "学员", "讲师", "老师", "回流", "保证增长", "行业第一"]
VT = {"section", "framework", "steps", "canvas", "template", "example", "practice",
      "review", "checklist", "matrix", "timeline", "asset", "workflow", "scorecard", "recap"}
ACT_VT = {"practice", "example", "review"}

try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as e:
    print(f"JSON parse error: {e}")
    sys.exit(1)

errs = []
if not isinstance(data, list):
    print("root is not a JSON array")
    sys.exit(1)
if len(data) != end - start + 1:
    errs.append(f"page count {len(data)} != {end - start + 1}")

for i, p in enumerate(data):
    n = start + i
    num = f"{n:03d}"
    tag = f"page {num}"
    if not isinstance(p, dict):
        errs.append(f"{tag}: not an object")
        continue
    if p.get("number") != num:
        errs.append(f"{tag}: number={p.get('number')!r}")
    if p.get("day") != day:
        errs.append(f"{tag}: day={p.get('day')!r}")
    s = p.get("section", "")
    if not (1 <= len(s) <= 10):
        errs.append(f"{tag}: section len {len(s)}")
    t = p.get("title", "")
    if not (1 <= len(t) <= 24):
        errs.append(f"{tag}: title len {len(t)}")
    o = p.get("objective", "")
    if not (1 <= len(o) <= 42):
        errs.append(f"{tag}: objective len {len(o)}")
    c = p.get("content", [])
    if not (3 <= len(c) <= 5):
        errs.append(f"{tag}: content count {len(c)}")
    for j, item in enumerate(c):
        if not (14 <= len(item) <= 48):
            errs.append(f"{tag}: content[{j}] len {len(item)}")
    vt = p.get("visual_type", "")
    if vt not in VT:
        errs.append(f"{tag}: visual_type {vt!r}")
    act = p.get("activity", "")
    if vt in ACT_VT and not act:
        errs.append(f"{tag}: activity empty for {vt}")
    if vt not in ACT_VT and act:
        errs.append(f"{tag}: activity must be empty for {vt}")
    if not isinstance(p.get("tool", ""), str):
        errs.append(f"{tag}: tool not a string")
    cp = p.get("checkpoint", "")
    if not (1 <= len(cp) <= 32):
        errs.append(f"{tag}: checkpoint len {len(cp)}")
    fn = p.get("facilitator_note", "")
    if not (80 <= len(fn) <= 150):
        errs.append(f"{tag}: facilitator_note len {len(fn)}")
    blob = json.dumps(p, ensure_ascii=False)
    for w in FORBIDDEN:
        if w in blob:
            errs.append(f"{tag}: forbidden word {w!r}")
    if re.search("skills", blob, re.I):
        errs.append(f"{tag}: forbidden 'Skills'")

print("\n".join(errs) if errs else "OK")
sys.exit(1 if errs else 0)
