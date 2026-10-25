#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_next_read.py · prototype-distiller 导航体检器
零依赖 · Python 3.10+

检查项:
  1. footer 缺失   —— 非归档 .md 是否带 📍 Next-Read footer
  2. 死链         —— Markdown 相对链接指向的 .md 文件是否存在
  3. 孤儿         —— 非入口 .md 是否被至少一个其他 .md 链入
  4. 环路提示     —— 是否存在 A↔B 直接互链构成的最短环(仅提示,不判错)

入口豁免(允许 0 入链):SKILL.md / README.md

用法:
  python3 scripts/audit_next_read.py [skill_dir]
"""
from __future__ import annotations
import sys
import re
from pathlib import Path

ARCHIVE_NAMES = {"README.md", "CHANGELOG.md"}
ENTRY_NAMES = {"SKILL.md", "README.md"}
FOOTER_MARK = "📍 Next-Read"
LINK_RE = re.compile(r"\]\(([^)]+\.md)(?:#[^)]*)?\)")


def resolve_root(argv: list[str]) -> Path:
    if len(argv) > 1:
        return Path(argv[1]).resolve()
    here = Path(__file__).resolve().parent
    return here.parent if here.name == "scripts" else Path.cwd().resolve()


def main() -> int:
    root = resolve_root(sys.argv)
    md_files = [
        f for f in sorted(root.rglob("*.md"))
        if "__pycache__" not in f.parts and "evals" not in f.parts
    ]
    rel_set = {f.relative_to(root).as_posix() for f in md_files}

    errors: list[str] = []
    notes: list[str] = []
    inbound: dict[str, set[str]] = {r: set() for r in rel_set}

    for f in md_files:
        rel = f.relative_to(root).as_posix()
        text = f.read_text(encoding="utf-8")

        # 1. footer
        if f.name not in ARCHIVE_NAMES and FOOTER_MARK not in text:
            errors.append(f"footer 缺失: {rel}")

        # 2. 死链 + 收集入链
        for raw in LINK_RE.findall(text):
            if raw.startswith(("http://", "https://", "mailto:")):
                continue
            target = (f.parent / raw).resolve()
            try:
                trel = target.relative_to(root).as_posix()
            except ValueError:
                errors.append(f"越界链接: {rel} → {raw}")
                continue
            if trel not in rel_set:
                errors.append(f"死链: {rel} → {raw}")
            else:
                inbound[trel].add(rel)

    # 3. 孤儿
    for rel in sorted(rel_set):
        name = rel.split("/")[-1]
        if name in ENTRY_NAMES:
            continue
        if not inbound[rel]:
            errors.append(f"孤儿(无入链): {rel}")

    # 4. 互链环路提示
    seen_pairs: set[tuple[str, str]] = set()
    for a in rel_set:
        for b in inbound[a]:
            if a in inbound.get(b, set()):
                pair = tuple(sorted((a, b)))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    # 回主控链接是设计内的,SKILL.md 参与的互链豁免提示
                    if "SKILL.md" not in pair:
                        notes.append(f"互链环路(检查是否预期): {pair[0]} ↔ {pair[1]}")

    print(f"🧭 audit_next_read · {root}")
    print(f"   扫描 .md: {len(md_files)} 个")
    if notes:
        print("— 提示 —")
        for n in notes:
            print(f"  ℹ️  {n}")
    if errors:
        print("— 错误 —")
        for e in errors:
            print(f"  ❌ {e}")
        print(f"\n结论: FAIL ({len(errors)} 错)")
        return 1
    print("\n结论: PASS ✅ (链路完整 · 无死链 · 无孤儿)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
