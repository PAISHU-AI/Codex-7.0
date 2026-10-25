#!/usr/bin/env python3
"""
prompt-register-forge · .skill 打包脚本
=========================================
将 /home/claude/prompt-register-forge/ 目录打包为 .skill 文件（ZIP 格式），
用于交付 Skill 安装包。

Usage:
    python3 package_skill.py
Output:
    prompt-register-forge.skill (ZIP format)
"""

import os
import sys
import zipfile
from pathlib import Path


SKILL_ROOT = Path("/home/claude/prompt-register-forge")
OUTPUT_DIR = Path("/mnt/user-data/outputs")
SKILL_NAME = "prompt-register-forge"
SKILL_VERSION = "v1.1"


def list_files_in_skill():
    """列出 Skill 目录中所有应打包的文件"""
    files = []
    for root, dirs, filenames in os.walk(SKILL_ROOT):
        # 跳过隐藏目录和 __pycache__
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
        for filename in filenames:
            if filename.startswith("."):
                continue
            filepath = Path(root) / filename
            relpath = filepath.relative_to(SKILL_ROOT)
            files.append((filepath, relpath))
    return files


def package_skill():
    """将 Skill 目录打包为 .skill(ZIP) 文件"""
    if not SKILL_ROOT.exists():
        print(f"❌ Skill 源目录不存在: {SKILL_ROOT}")
        sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"{SKILL_NAME}.skill"
    if output_file.exists():
        output_file.unlink()
        print(f"🧹 已删除旧版本: {output_file}")

    files = list_files_in_skill()

    print(f"🔨 开始打包 {SKILL_NAME} {SKILL_VERSION}")
    print(f"📦 源目录: {SKILL_ROOT}")
    print(f"📄 文件数: {len(files)}")
    print("-" * 60)

    with zipfile.ZipFile(output_file, "w", zipfile.ZIP_DEFLATED) as zf:
        # 将所有文件打包到根目录（不是嵌套在 skill 子目录下）
        # 这样 .skill 文件解压后结构为：
        # prompt-register-forge/SKILL.md
        # prompt-register-forge/engines/...
        # prompt-register-forge/shared/...
        # 而不是 prompt-register-forge/prompt-register-forge/SKILL.md
        for filepath, relpath in files:
            arcname = str(Path(SKILL_NAME) / relpath)
            zf.write(filepath, arcname)
            size_kb = filepath.stat().st_size / 1024
            print(f"  ✅ {arcname}  ({size_kb:.1f} KB)")

    total_size_kb = output_file.stat().st_size / 1024
    print("-" * 60)
    print(f"✅ 打包完成: {output_file}")
    print(f"📊 总大小: {total_size_kb:.1f} KB")
    print(f"📊 文件数: {len(files)}")
    return output_file


def verify_skill(skill_file: Path):
    """简单校验 .skill 文件完整性"""
    print()
    print("🔍 校验 .skill 包...")
    required_files = [
        # 主控 + 文档
        "SKILL.md",
        "README.md",
        "CHANGELOG.md",
        # 七引擎
        "engines/e1-intent-decoder.md",
        "engines/e2-register-engine.md",
        "engines/e3-architect.md",
        "engines/e4-reasoning-topology.md",
        "engines/e5-context-ops.md",
        "engines/e6-flow-engineer.md",
        "engines/e7-quality-forge.md",
        # 三层知识地基 + 反模式 + 格式规范
        "shared/first-principles.md",
        "shared/llm-cognition.md",
        "shared/reasoning-rules.md",
        "shared/forbidden-patterns.md",
        "shared/formatting-spec.md",
        # 四模式范例
        "examples/forge-example.md",
        "examples/diagnose-example.md",
        "examples/agent-example.md",
        "examples/register-example.md",
        # 功能测试
        "evals/evals.json",
        # 打包脚本自身(便于二次打包)
        "scripts/package_skill.py",
    ]

    with zipfile.ZipFile(skill_file, "r") as zf:
        names = zf.namelist()
        missing = []
        for req in required_files:
            arcname = f"{SKILL_NAME}/{req}"
            if arcname not in names:
                missing.append(arcname)

        if missing:
            print(f"❌ 缺失必需文件:")
            for m in missing:
                print(f"   - {m}")
            return False
        else:
            print(f"✅ 全部 {len(required_files)} 个必需文件齐全")
            return True


if __name__ == "__main__":
    output = package_skill()
    if verify_skill(output):
        print()
        print("=" * 60)
        print(f"🔥 {SKILL_NAME} {SKILL_VERSION} 打包成功")
        print(f"📍 位置: {output}")
        print("=" * 60)
    else:
        print()
        print("⚠️  打包完成但校验失败，请检查缺失文件")
        sys.exit(1)
