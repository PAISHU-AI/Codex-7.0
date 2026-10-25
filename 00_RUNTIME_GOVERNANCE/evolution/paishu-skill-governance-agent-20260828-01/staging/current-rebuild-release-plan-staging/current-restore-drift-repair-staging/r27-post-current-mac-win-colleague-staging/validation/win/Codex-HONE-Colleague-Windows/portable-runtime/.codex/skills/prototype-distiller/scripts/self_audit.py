#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
self_audit.py · prototype-distiller 自检器
零依赖 · Python 3.10+

检查项:
  1. SKILL.md frontmatter: name 存在且 ≤64 字符;description 存在且 ≤1024 字符
  2. 非归档 .md 文件均带 📍 Next-Read footer
  3. 全仓无占位/调试残留(TODO / FIXME / XXX / 草稿 / 待删 / <PLACEHOLDER>)
  4. required-tier(常驻必读)文件齐全
  5. 每个非归档 .md 带版权署名行

用法:
  python3 scripts/self_audit.py [skill_dir]   # 默认当前目录的上级(脚本在 scripts/ 下时)
"""
from __future__ import annotations
import sys
import re
from pathlib import Path

# 归档文件:不要求 Next-Read footer
ARCHIVE_NAMES = {"README.md", "CHANGELOG.md"}
# required-tier:常驻必读三件套
REQUIRED_TIER = [
    "references/knowledge-map.md",
    "references/transferability-foundation.md",
    "shared/anti-patterns.md",
]
FOOTER_MARK = "📍 Next-Read"
SIGN_MARK = "Copyright © 2026 by <UserName>"
PLACEHOLDER_PATTNS = [
    r"\bTODO\b", r"\bFIXME\b", r"\bXXX\b",
    r"<PLACEHOLDER>", r"待删", r"调试残留",
]
# 若某行本身是"禁止此类标记"的规则/清单项,豁免占位扫描(否则规则文本自伤)
GUARD_WORDS = ("残留", "禁止", "去痕", "反模式", "不得", "严禁", "forbidden", "marker", "标记")
NAME_MAX = 64
DESC_MAX = 1024


def resolve_root(argv: list[str]) -> Path:
    if len(argv) > 1:
        return Path(argv[1]).resolve()
    here = Path(__file__).resolve().parent
    # 若脚本位于 scripts/ 下,根是其上级;否则就是 cwd
    return here.parent if here.name == "scripts" else Path.cwd().resolve()


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    out: dict[str, str] = {}
    key = None
    buf: list[str] = []
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m and not line.startswith(" "):
            if key is not None:
                out[key] = " ".join(s.strip() for s in buf).strip()
            key, first = m.group(1), m.group(2)
            buf = [first] if first not in (">-", ">", "|") else []
        elif key is not None:
            buf.append(line)
    if key is not None:
        out[key] = " ".join(s.strip() for s in buf).strip()
    return out


def main() -> int:
    root = resolve_root(sys.argv)
    errors: list[str] = []
    warns: list[str] = []

    skill_md = root / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ FATAL: SKILL.md not found under {root}")
        return 2

    # 1. frontmatter
    fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append("SKILL.md frontmatter 缺 name")
    elif len(name) > NAME_MAX:
        errors.append(f"SKILL.md name 超长 {len(name)}>{NAME_MAX}")
    if not desc:
        errors.append("SKILL.md frontmatter 缺 description")
    elif len(desc) > DESC_MAX:
        errors.append(f"SKILL.md description 超长 {len(desc)}>{DESC_MAX}")

    # 4. required-tier
    for rel in REQUIRED_TIER:
        if not (root / rel).exists():
            errors.append(f"required-tier 缺失: {rel}")

    # 2/3/5. 遍历所有 .md
    md_files = sorted(root.rglob("*.md"))
    placeholder_re = re.compile("|".join(PLACEHOLDER_PATTNS))
    for f in md_files:
        if "__pycache__" in f.parts or "evals" in f.parts:
            continue
        rel = f.relative_to(root).as_posix()
        text = f.read_text(encoding="utf-8")
        # 占位残留(逐行扫描,豁免"禁止此类标记"的规则行)
        bad: set[str] = set()
        for line in text.splitlines():
            if any(g in line for g in GUARD_WORDS):
                continue
            bad.update(placeholder_re.findall(line))
        if bad:
            errors.append(f"{rel}: 占位/调试残留 {sorted(bad)}")
        # footer(归档豁免)
        if f.name not in ARCHIVE_NAMES and FOOTER_MARK not in text:
            errors.append(f"{rel}: 缺 📍 Next-Read footer")
        # 署名(归档也应带版权,SKILL.md 用主控署名)
        if SIGN_MARK not in text:
            warns.append(f"{rel}: 未见版权署名行")

    # 报告
    print(f"🔍 self_audit · {root}")
    print(f"   扫描 .md: {len([m for m in md_files if '__pycache__' not in m.parts])} 个")
    if warns:
        print("— 警告 —")
        for w in warns:
            print(f"  ⚠️  {w}")
    if errors:
        print("— 错误 —")
        for e in errors:
            print(f"  ❌ {e}")
        print(f"\n结论: FAIL ({len(errors)} 错 / {len(warns)} 警)")
        return 1
    print(f"\n结论: PASS ✅ (0 错 / {len(warns)} 警)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
