#!/usr/bin/env python3
"""
package_skill.py · 自包含 Skill 打包器（零依赖，Python 3.10+ stdlib）

铁律：包格式 = ZIP，扩展名 = .skill，二者必须同时成立。

用法：
  python3 scripts/package_skill.py --skill-dir <skill根目录> --output <输出目录>
退出码：0=成功且通过 L2/L3 校验 / 1=校验失败 / 2=脚本错误
作者：<UserName>
"""
from __future__ import annotations
import argparse, re, sys, zipfile
from pathlib import Path

ZIP_MAGIC = b"PK\x03\x04"
REQUIRED_SUFFIX = ".skill"
EXCLUDE = {"evals", ".git", ".github", "__pycache__", ".DS_Store", "node_modules",
           "dist", ".pytest_cache", ".ruff_cache", ".mypy_cache"}
EXCLUDE_SUFFIX = {".pyc", ".log", ".tmp"}

def parse_frontmatter(skill_md: Path) -> dict:
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return {}
    fm, body = m.group(1), text[m.end():]
    name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    desc = re.search(r"description:\s*>-?\n((?:[ \t]+.*\n?)+)", fm)
    return {
        "name": (name.group(1).strip() if name else ""),
        "description": (desc.group(1) if desc else ""),
        "body_lines": body.count("\n") + 1,
    }

def l2_validate(root: Path) -> list[str]:
    errs = []
    skill_md = root / "SKILL.md"
    if not skill_md.exists():
        return ["V4: SKILL.md 缺失"]
    fm = parse_frontmatter(skill_md)
    if not fm.get("name"):
        errs.append("V1: frontmatter 缺 name")
    elif len(fm["name"]) > 64:
        errs.append(f"V1: name 超 64 字符（{len(fm['name'])}）")
    desc_len = len(re.sub(r"\s+", " ", fm.get("description", "")).strip())
    if desc_len == 0:
        errs.append("V2: frontmatter 缺 description")
    elif desc_len > 1024:
        errs.append(f"V2: description 超 1024 字符（{desc_len}）")
    if fm.get("body_lines", 0) > 500:
        errs.append(f"V3: SKILL.md 正文超 500 行（{fm['body_lines']}）")
    if not (root / "references").is_dir():
        errs.append("V4: references/ 缺失")
    if not (root / "README.md").exists():
        errs.append("V4: README.md 缺失")
    # V6: 反模式库存在性
    if not (root / "references" / "anti-patterns.md").exists():
        errs.append("V6: references/anti-patterns.md 缺失")
    # V7: SKILL.md 内所有相对链接必须解析到真实文件（拦截断链）
    body = skill_md.read_text(encoding="utf-8")
    for rel in re.findall(r"\]\(\./([^)]+)\)", body):
        if not (root / rel).exists():
            errs.append(f"V7: SKILL.md 断链 → ./{rel}")
    return errs

def iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        if any(part in EXCLUDE for part in p.parts):
            continue
        if p.suffix in EXCLUDE_SUFFIX:
            continue
        if p.is_file():
            yield p

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill-dir", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    root = Path(a.skill_dir).resolve()
    out = Path(a.output).resolve()
    out.mkdir(parents=True, exist_ok=True)

    errs = l2_validate(root)
    if errs:
        print("❌ L2 校验失败：")
        for e in errs:
            print("   -", e)
        return 1
    print("✅ L2 校验通过（name/description/正文行数/必需文件）")

    name = parse_frontmatter(root / "SKILL.md")["name"]
    pkg = out / f"{name}{REQUIRED_SUFFIX}"
    with zipfile.ZipFile(pkg, "w", zipfile.ZIP_DEFLATED) as z:
        for f in iter_files(root):
            z.write(f, f.relative_to(root).as_posix())

    with open(pkg, "rb") as f:
        if f.read(4) != ZIP_MAGIC:
            print("❌ L3 ZIP magic 校验失败")
            pkg.unlink(missing_ok=True)
            return 1
    if pkg.suffix != REQUIRED_SUFFIX:
        print("❌ L3 扩展名非 .skill")
        return 1
    print(f"✅ L3 校验通过（ZIP magic + .skill 扩展名）")
    print(f"📦 打包完成：{pkg}")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa
        print("脚本错误：", exc)
        sys.exit(2)
