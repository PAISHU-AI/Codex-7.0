#!/usr/bin/env python3
"""
PPT-Master Skill · 三级防御链自审脚本
结构层 → 内容层 → 集成层

用法:
    cd <ppt-master 根目录>
    python3 scripts/audit_skill.py

退出码:
    0 = 通过(无 BLOCKER)
    1 = 阻断(有 BLOCKER)

Copyright (c) 2026 by <UserName>. All rights reserved.
"""
import json
import re
import sys
from pathlib import Path
from collections import Counter

# 自动定位 skill 根目录(脚本所在目录的父级)
ROOT = Path(__file__).resolve().parent.parent
issues = {"BLOCKER": [], "MAJOR": [], "MINOR": []}


def add(level, code, msg):
    issues[level].append(f"[{code}] {msg}")


# ============================================================
# Layer 1 · 结构验证
# ============================================================
print("═" * 60)
print("Layer 1 · 结构验证")
print("═" * 60)

required = [
    "SKILL.md",
    "shared/theme-library.md",
    "shared/theme-library.json",
    "shared/theme-engine-matrix.md",
    "shared/color-library.md",
    "shared/template-gallery.md",
    "shared/typography-system.md",
    "shared/slide-design-system.md",
    "shared/storytelling-framework.md",
    "shared/delivery-checklist.md",
]
for f in required:
    p = ROOT / f
    if not p.exists():
        add("BLOCKER", "L1-001", f"必备文件缺失:{f}")
    else:
        print(f"  ✓ {f} ({p.stat().st_size:,}B)")

skill_md = (ROOT / "SKILL.md").read_text(encoding="utf-8")
shared_refs = set(re.findall(r'`?shared/([a-zA-Z0-9\-_.]+)`?', skill_md))
shared_refs = {r for r in shared_refs if "*" not in r and "X" not in r}
print(f"\n  SKILL.md 中 shared/ 引用:{len(shared_refs)} 处")
for ref in sorted(shared_refs):
    target = ROOT / "shared" / ref
    if not target.exists():
        add("BLOCKER", "L1-002", f"SKILL.md 引用不存在文件:shared/{ref}")
    else:
        print(f"    ✓ shared/{ref}")

engine_refs = set(re.findall(r'engines/([a-zA-Z0-9\-_.]+)', skill_md))
engine_refs = {r for r in engine_refs if "*" not in r and not r.startswith("eXX")}
for ref in sorted(engine_refs):
    target = ROOT / "engines" / ref
    if not target.exists():
        add("MAJOR", "L1-003", f"SKILL.md 引用不存在引擎:engines/{ref}")

# ============================================================
# Layer 2 · 内容验证
# ============================================================
print("\n" + "═" * 60)
print("Layer 2 · 内容验证")
print("═" * 60)

json_path = ROOT / "shared/theme-library.json"
valid_keys = set()
try:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    themes = data["themes"]
    print(f"  ✓ JSON 解析成功,{len(themes)} 主题")

    required_fields = ["key", "name", "gammaThemeId", "mode", "tones", "colors", "semantic", "useCase"]
    semantic_keys = ["bg", "surface", "brand", "accent", "fg"]
    valid_modes = {"light", "dark", "colorful"}
    hex_pattern = re.compile(r'^#[0-9a-fA-F]{6}$')

    for t in themes:
        for field in required_fields:
            if field not in t:
                add("MAJOR", "L2-001", f"主题 {t.get('key', '?')} 缺字段:{field}")
        if len(t.get("colors", [])) != 5:
            add("MAJOR", "L2-002", f"主题 {t['key']} 颜色数 ≠ 5")
        missing = [k for k in semantic_keys if k not in t.get("semantic", {})]
        if missing:
            add("MAJOR", "L2-003", f"主题 {t['key']} semantic 缺 token:{missing}")
        for i, c in enumerate(t.get("colors", [])):
            if not hex_pattern.match(c):
                add("MAJOR", "L2-004", f"主题 {t['key']} colors[{i}]={c} 格式非法")
        if t.get("mode") not in valid_modes:
            add("MAJOR", "L2-005", f"主题 {t['key']} mode={t.get('mode')} 不合法")

    keys = [t["key"] for t in themes]
    dup_keys = [k for k, c in Counter(keys).items() if c > 1]
    if dup_keys:
        add("BLOCKER", "L2-006", f"key 重复:{dup_keys}")

    if data.get("totalThemes") != len(themes):
        add("MAJOR", "L2-008", f"totalThemes={data.get('totalThemes')} ≠ 实际 {len(themes)}")

    mode_dist = Counter(t["mode"] for t in themes)
    print(f"  ✓ mode 分布:{dict(mode_dist)}")
    valid_keys = set(keys)

except json.JSONDecodeError as e:
    add("BLOCKER", "L2-000", f"JSON 解析失败:{e}")

# ============================================================
# Layer 3 · 集成验证
# ============================================================
print("\n" + "═" * 60)
print("Layer 3 · 集成验证")
print("═" * 60)

tlib_md = (ROOT / "shared/theme-library.md").read_text(encoding="utf-8")
matrix_md = (ROOT / "shared/theme-engine-matrix.md").read_text(encoding="utf-8")

matrix_tokens = set(re.findall(r'`([a-z][a-z0-9\-]{2,})`', matrix_md))
mentioned_in_matrix = matrix_tokens & valid_keys
unmentioned = valid_keys - mentioned_in_matrix
print(f"  ✓ matrix 覆盖主题:{len(mentioned_in_matrix)}/{len(valid_keys)}")
if len(unmentioned) > 0:
    add("MINOR", "L3-010", f"{len(unmentioned)} 主题未在 matrix 出现:{sorted(unmentioned)[:5]}...")

if "模式I" not in skill_md and "模式 I" not in skill_md:
    add("MAJOR", "L3-003", "SKILL.md 未植入模式 I 主题直召")
else:
    print("  ✓ 模式 I 主题直召已植入")

trigger_match = re.search(r'## 触发词总览(.*?)(?=\n## )', skill_md, re.DOTALL)
if trigger_match and "主题" not in trigger_match.group(1):
    add("MAJOR", "L3-004", "触发词总览未含'主题'")
else:
    print("  ✓ 触发词总览含'主题'")

desc_match = re.search(r'description:\s*>-\s*\n((?:\s+.+\n)+)', skill_md)
if desc_match:
    desc = re.sub(r'\s+', ' ', desc_match.group(1)).strip()
    if len(desc) > 1024:
        add("BLOCKER", "L3-005", f"description {len(desc)} > 1024 红线")
    else:
        print(f"  ✓ description 长度:{len(desc)} (红线 1024)")

skill_lines = skill_md.count('\n')
if skill_lines > 500:
    add("MAJOR", "L3-006", f"SKILL.md {skill_lines} 行 > 500 红线")
else:
    print(f"  ✓ SKILL.md 行数:{skill_lines} (红线 500)")

token_in_lib = "bg/surface/brand/accent/fg" in tlib_md or "`bg`" in tlib_md
token_in_matrix = "bg / surface / brand / accent / fg" in matrix_md or "`bg`" in matrix_md
token_in_skill = "bg/surface/brand/accent/fg" in skill_md
print(f"  ✓ 5 token 一致性:lib={token_in_lib}/matrix={token_in_matrix}/skill={token_in_skill}")

if "theme-library" not in skill_md:
    add("BLOCKER", "L3-008", "SKILL.md 未引用 theme-library")
if "theme-engine-matrix" not in skill_md:
    add("BLOCKER", "L3-009", "SKILL.md 未引用 theme-engine-matrix")

# ============================================================
# 报告
# ============================================================
print("\n" + "═" * 60)
print("自审报告")
print("═" * 60)

total = sum(len(v) for v in issues.values())
for level in ["BLOCKER", "MAJOR", "MINOR"]:
    if issues[level]:
        print(f"\n{level} ({len(issues[level])}):")
        for i in issues[level]:
            print(f"  {i}")

if total == 0:
    print("\n🎯 零问题——可直接打包")
    sys.exit(0)
else:
    print(f"\n⚠ {total} 项 (B:{len(issues['BLOCKER'])} M:{len(issues['MAJOR'])} m:{len(issues['MINOR'])})")
    sys.exit(1 if issues['BLOCKER'] else 0)
