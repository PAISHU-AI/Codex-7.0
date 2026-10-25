#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
package_skill.py · prototype-distiller 打包器
零依赖 · Python 3.10+

铁律(AP-34): 交付资产必须是 ZIP 容器 + .skill 扩展名,首四字节 PK\\x03\\x04。

流程:
  1. 前置校验:SKILL.md 与 required-tier 三件套存在
  2. 打包整个技能目录为 ZIP(排除 __pycache__ / .DS_Store / evals / *.pyc / 旧 .skill)
  3. 输出 <name>.skill
  4. 回读首四字节,确认 == b"PK\\x03\\x04",否则判失败

用法:
  python3 scripts/package_skill.py [skill_dir] [-o OUT_DIR]
"""
from __future__ import annotations
import sys
import zipfile
from pathlib import Path

REQUIRED = [
    "SKILL.md",
    "references/knowledge-map.md",
    "references/transferability-foundation.md",
    "shared/anti-patterns.md",
]
EXCLUDE_DIRS = {"__pycache__", "evals", ".git"}
EXCLUDE_SUFFIX = {".pyc", ".skill"}
EXCLUDE_NAMES = {".DS_Store"}
ZIP_MAGIC = b"PK\x03\x04"


def resolve_args(argv: list[str]) -> tuple[Path, Path]:
    args = argv[1:]
    out_dir: Path | None = None
    skill_dir: Path | None = None
    i = 0
    while i < len(args):
        if args[i] in ("-o", "--out"):
            out_dir = Path(args[i + 1]).resolve()
            i += 2
        else:
            skill_dir = Path(args[i]).resolve()
            i += 1
    if skill_dir is None:
        here = Path(__file__).resolve().parent
        skill_dir = here.parent if here.name == "scripts" else Path.cwd().resolve()
    if out_dir is None:
        out_dir = skill_dir.parent
    return skill_dir, out_dir


def included(path: Path, root: Path) -> bool:
    parts = path.relative_to(root).parts
    if any(p in EXCLUDE_DIRS for p in parts):
        return False
    if path.name in EXCLUDE_NAMES:
        return False
    if path.suffix in EXCLUDE_SUFFIX:
        return False
    return True


def main() -> int:
    root, out_dir = resolve_args(sys.argv)
    name = root.name

    # 1. 前置校验
    missing = [r for r in REQUIRED if not (root / r).exists()]
    if missing:
        print("❌ 打包中止 · 缺少必备文件:")
        for m in missing:
            print(f"   - {m}")
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{name}.skill"
    if out_path.exists():
        out_path.unlink()

    # 2. 打包(顶层目录名 = name,符合解包预期)
    files = [f for f in sorted(root.rglob("*")) if f.is_file() and included(f, root)]
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            arc = Path(name) / f.relative_to(root)
            zf.write(f, arc.as_posix())

    # 4. magic 校验
    with open(out_path, "rb") as fh:
        head = fh.read(4)
    ok = head == ZIP_MAGIC
    magic_note = "✅ PK\\x03\\x04" if ok else "❌ 非 ZIP"

    print(f"📦 package_skill · {name}")
    print(f"   源: {root}")
    print(f"   打入文件: {len(files)} 个")
    print(f"   输出: {out_path} ({out_path.stat().st_size} bytes)")
    print(f"   首四字节: {head!r}  {magic_note}")
    if not ok:
        print("\n结论: FAIL · 资产非 ZIP 容器,违反 AP-34")
        return 1
    print("\n结论: PASS ✅ · 资产为合法 ZIP/.skill")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
