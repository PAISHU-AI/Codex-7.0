#!/usr/bin/env python3
"""
PPT-Master Skill · 自动打包器
打包前先跑 audit_skill,通过后才生成 .skill

用法:
    python3 scripts/package_skill.py                     # 输出到当前目录
    python3 scripts/package_skill.py --output /tmp/      # 指定输出目录
    python3 scripts/package_skill.py --skip-audit        # 跳过自审(不推荐)

退出码:
    0 = 成功
    1 = 自审失败 / 打包失败

Copyright (c) 2026 by <UserName>. All rights reserved.
"""
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = ROOT.name


def get_version():
    """从 SKILL.md frontmatter 抽取 version"""
    skill_md = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r'version:\s*"?([^"\n]+)"?', skill_md)
    return m.group(1).strip() if m else "unknown"


def collect_files():
    """收集所有应该打包的文件,排除开发期产物"""
    exclude_patterns = {".DS_Store", "__pycache__", ".pyc", ".git"}
    files = []
    for p in ROOT.rglob("*"):
        if p.is_file():
            if any(ex in str(p) for ex in exclude_patterns):
                continue
            files.append(p)
    return sorted(files)


def run_audit():
    """跑自审脚本"""
    audit = ROOT / "scripts/audit_skill.py"
    if not audit.exists():
        print("⚠ 找不到 audit_skill.py,跳过自审")
        return True
    print("🔍 跑自审...\n")
    result = subprocess.run(
        [sys.executable, str(audit)],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.returncode != 0:
        print(f"\n❌ 自审未通过(退出码 {result.returncode})")
        return False
    print("\n✓ 自审通过")
    return True


def package(output_dir, skip_audit=False):
    if not skip_audit:
        if not run_audit():
            return False

    version = get_version()
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")
    out_path = Path(output_dir) / f"{SKILL_NAME}.skill"

    files = collect_files()
    print(f"\n📦 打包 {len(files)} 文件 → {out_path}")
    print(f"   version: {version}")
    print(f"   built:   {timestamp}\n")

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            arcname = SKILL_NAME + "/" + str(f.relative_to(ROOT))
            zf.write(f, arcname)
            size = f.stat().st_size
            if size > 1000:
                print(f"   {arcname}  ({size:,}B)")

    final_size = out_path.stat().st_size
    print(f"\n✓ 打包完成")
    print(f"   {out_path} ({final_size:,}B)")
    return True


def main():
    output = "."
    skip_audit = False
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--output":
            output = args[i + 1]
            i += 2
        elif args[i] == "--skip-audit":
            skip_audit = True
            i += 1
        else:
            i += 1

    Path(output).mkdir(parents=True, exist_ok=True)
    success = package(output, skip_audit=skip_audit)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
