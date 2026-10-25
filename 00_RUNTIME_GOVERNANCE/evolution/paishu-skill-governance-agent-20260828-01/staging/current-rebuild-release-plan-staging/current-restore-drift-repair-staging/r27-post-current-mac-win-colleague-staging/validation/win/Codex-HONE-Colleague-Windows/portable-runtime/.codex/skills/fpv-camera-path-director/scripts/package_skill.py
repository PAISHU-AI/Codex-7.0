#!/usr/bin/env python3
"""
package_skill.py · 把 fpv-camera-path-director 打包为 .skill (ZIP 格式)

死守 skill-forge §0 铁律:
  Package Format = ZIP  /  File Extension = .skill  (二者须同时成立)
  L3 字节级校验:首 4 字节 == ZIP magic PK\\x03\\x04

用法:
  python3 scripts/package_skill.py --skill-dir <root> --output <dist-dir>

退出码: 0=成功并通过 L2/L3 校验 / 1=校验失败 / 2=脚本错误
依赖: Python 3.10+ 标准库
作者: <UserName> · Copyright © 2026 by <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import re
import sys
import zipfile
from pathlib import Path

ZIP_MAGIC = b'PK\x03\x04'
REQUIRED_SUFFIX = '.skill'
EXCLUDE = {'evals', '.git', '.github', '__pycache__', '.DS_Store',
           'node_modules', 'dist', '.pytest_cache', '.ruff_cache', '.mypy_cache'}


def extract_name(skill_md: Path) -> str:
    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return ""
    end = re.search(r'^---\s*$', content[3:], re.MULTILINE)
    if not end:
        return ""
    fm = content[3:3 + end.start()]
    m = re.search(r'^name:\s*([a-z0-9-]+)', fm, re.MULTILINE)
    return m.group(1).strip() if m else ""


def verify_l2(skill_dir: Path) -> list[str]:
    """V 检查 · 对齐本 skill(Creative 范式 / e01-e05)结构。"""
    issues = []
    if not (skill_dir / "SKILL.md").exists():
        issues.append("V1: SKILL.md 缺失")
    if not (skill_dir / "README.md").exists():
        issues.append("V2: README.md 缺失")
    if not (skill_dir / "LICENSE").exists():
        issues.append("V3: LICENSE 缺失")
    if not (skill_dir / "shared" / "anti-patterns.md").exists():
        issues.append("V4: shared/anti-patterns.md 缺失")
    name = extract_name(skill_dir / "SKILL.md")
    if not name:
        issues.append("V5: frontmatter name 无法解析")
    engines = skill_dir / "engines"
    eng_files = list(engines.glob("e*.md")) if engines.exists() else []
    if len(eng_files) < 1:
        issues.append("V6: engines/ 下无引擎文件")
    # V7: SKILL.md body ≤ 500 行(Anthropic 红线)
    body_lines = (skill_dir / "SKILL.md").read_text(encoding="utf-8").count("\n")
    if body_lines > 500:
        issues.append(f"V7: SKILL.md {body_lines} 行 > 500 红线")
    # V8: description ≤ 1024 字符
    md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    dm = re.search(r'description:\s*>-\n((?:.*\n)*?)metadata:', md)
    if dm and len(dm.group(1)) > 1024:
        issues.append(f"V8: description {len(dm.group(1))} 字符 > 1024 红线")
    return issues


def is_excluded(rel: Path) -> bool:
    return any(p in EXCLUDE for p in rel.parts)


def build_zip(skill_dir: Path, out: Path) -> tuple[bool, str]:
    try:
        inc = exc = 0
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(skill_dir.rglob('*')):
                if not p.is_file():
                    continue
                rel = p.relative_to(skill_dir)
                if is_excluded(rel):
                    exc += 1
                    continue
                zf.write(p, Path(skill_dir.name) / rel)
                inc += 1
        return True, f"打包 {inc} 个文件(排除 {exc})"
    except (zipfile.BadZipFile, OSError) as e:
        return False, f"打包失败: {type(e).__name__}: {e}"


def verify_l3(path: Path) -> tuple[bool, str]:
    if path.suffix != REQUIRED_SUFFIX:
        return False, f"L3: 后缀 '{path.suffix}' != '{REQUIRED_SUFFIX}'"
    with open(path, 'rb') as f:
        magic = f.read(4)
    if magic != ZIP_MAGIC:
        return False, f"L3: 字节 {magic!r} != ZIP magic {ZIP_MAGIC!r}"
    return True, f"L3: ZIP magic + .skill 后缀校验通过 ({path.name})"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill-dir", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--include-version", action="store_true")
    a = ap.parse_args()

    skill_dir = Path(a.skill_dir).resolve()
    out_dir = Path(a.output).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    name = extract_name(skill_dir / "SKILL.md")
    if not name:
        print("✗ 无法从 SKILL.md 解析 name")
        return 2

    print("== L2 结构校验 ==")
    issues = verify_l2(skill_dir)
    if issues:
        for i in issues:
            print(f"  ✗ {i}")
        return 1
    print("  ✓ V1-V8 全通过")

    out_path = out_dir / f"{name}.skill"
    ok, msg = build_zip(skill_dir, out_path)
    print(f"== 打包 == {msg}")
    if not ok:
        return 1

    ok, msg = verify_l3(out_path)
    print(f"== L3 字节校验 == {msg}")
    if not ok:
        out_path.unlink(missing_ok=True)
        return 1

    print(f"\n✓ 成功: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
