#!/usr/bin/env python3
"""Build six independent ecommerce .skill packages and one orchestration bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
KNOWLEDGE = PROJECT / "knowledge-retrieval/02_SOP/ecommerce-six-blades"
COMPILED = PROJECT / "knowledge-retrieval/99_COMPILED_SKILLS"
PIPELINE_CONTRACT = KNOWLEDGE / "kb/pipeline-contract.md"
SOURCE_FILE = KNOWLEDGE / "source/电商内容组合拳.md"
SOURCE_SHA256 = "d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b"
SCHEMA_VERSION = "commerce-content-pipeline/v1"
ACTIVE_ROUTE = "PAISHU Source Route"
RELEASE_VERSION = "1.0.0"

SKILLS = [
    ("extract-ecommerce-review-pains", "差评官", "review-pain-map"),
    ("identify-ecommerce-niche-angles", "锐角切入官", "niche-entry-map"),
    ("map-ecommerce-content-whitespace", "空位测绘官", "content-whitespace-map"),
    ("compile-ecommerce-knowledge-base", "总知识库编译官", "commerce-master-kb"),
    ("forge-ecommerce-hook-scripts", "钩子脚本锻造官", "hook-script-batch"),
    ("rewrite-ecommerce-scripts-for-speech", "脚本口语化改写官", "spoken-script-batch"),
]

REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/pipeline-contract.md",
    "references/output-contract.md",
    "references/source-attribution.md",
    "scripts/validate_artifact.py",
    "scripts/test_validate_artifact.py",
)

EXCLUDED_PARTS = {"__pycache__", ".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".swp"}
ZIP_TIMESTAMP = (2026, 7, 17, 0, 0, 0)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def included_file(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    return (
        path.is_file()
        and not any(part in EXCLUDED_PARTS for part in relative.parts)
        and path.suffix not in EXCLUDED_SUFFIXES
    )


def add_zip_file(bundle: zipfile.ZipFile, source: Path, archive_name: str) -> None:
    info = zipfile.ZipInfo(archive_name, ZIP_TIMESTAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o100644 & 0xFFFF) << 16
    bundle.writestr(info, source.read_bytes())


def write_skill_archive(skill_dir: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    with zipfile.ZipFile(temporary, "w") as bundle:
        for path in sorted(skill_dir.rglob("*")):
            if included_file(path, skill_dir):
                add_zip_file(bundle, path, path.relative_to(skill_dir).as_posix())
    temporary.replace(target)


def copy_skill_tree(source: Path, target: Path) -> None:
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "*.swp"),
    )


def unique_release_paths(output_dir: Path, base_name: str) -> tuple[Path, Path, Path]:
    candidate = base_name
    counter = 1
    while True:
        release_dir = output_dir / candidate
        archive = output_dir / f"{candidate}.zip"
        checksum = output_dir / f"{candidate}.zip.SHA256.txt"
        if not release_dir.exists() and not archive.exists() and not checksum.exists():
            return release_dir, archive, checksum
        counter += 1
        candidate = f"{base_name}-{counter}"


def validate_sources() -> list[dict[str, str]]:
    errors: list[str] = []
    if not SOURCE_FILE.is_file() or sha256_file(SOURCE_FILE) != SOURCE_SHA256:
        errors.append("source hash mismatch")
    if not PIPELINE_CONTRACT.is_file():
        errors.append("missing canonical pipeline contract")

    inventory: list[dict[str, str]] = []
    canonical_contract = PIPELINE_CONTRACT.read_bytes() if PIPELINE_CONTRACT.is_file() else b""
    for name, display_name, artifact_type in SKILLS:
        skill_dir = PORTABLE_SKILLS / name
        missing = [relative for relative in REQUIRED_SKILL_FILES if not (skill_dir / relative).is_file()]
        if missing:
            errors.append(f"{name}: missing {', '.join(missing)}")
            continue
        if (skill_dir / "references/pipeline-contract.md").read_bytes() != canonical_contract:
            errors.append(f"{name}: pipeline contract differs from canonical source")
        inventory.append(
            {
                "name": name,
                "display_name": display_name,
                "artifact_type": artifact_type,
            }
        )
    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    return inventory


def readme_text() -> str:
    rows = "\n".join(
        f"{index}. `{name}.skill` — {display_name} — `{artifact_type}`"
        for index, (name, display_name, artifact_type) in enumerate(SKILLS, 1)
    )
    return f"""# PAISHU 电商六把刀

本交付包含六个可独立安装、独立调用的 Skill，以及一条由全局路由和
`{SCHEMA_VERSION}` artifact 契约编排的固定闭环。没有第七个总控 Skill。

## 六个独立 Skill

{rows}

## 目录

- `packages/`：六个可单独安装的 `.skill` 包。
- `skills/`：六个 Skill 的可审阅展开目录。
- `orchestration/commerce-content-pipeline-v1.md`：唯一闭环编排契约。
- `docs/`：语义权威、公共契约、合规边界和来源说明。
- `source/`：用户提供的原始 Prompt 来源。
- `INSTALL.md`：安装与调用说明。
- `MANIFEST.json` 与 `SHA256SUMS`：机器可读清单与文件哈希。

活动路由只有 `{ACTIVE_ROUTE}`；`Content / Creative` 只是兼容查询分组。
"""


def install_text() -> str:
    names = " \\\n  ".join(f"skills/{name}" for name, _, _ in SKILLS)
    examples = "\n".join(
        f"- 独立调用：`使用 ${name}，输出 {artifact_type}`"
        for name, _, artifact_type in SKILLS
    )
    return f"""# 安装与调用

## Codex 全局安装

在解压后的交付目录执行：

```bash
cp -R {names} "$CODEX_HOME/skills/"
```

若未设置 `CODEX_HOME`，通常可把目标替换为 `$HOME/.codex/skills/`。
安装前后都应核对目标目录，避免覆盖同名的未保存修改。

## 独立调用

{examples}

## 完整闭环调用

明确说“使用电商六把刀完整闭环，从差评到口语脚本跑完”，全局路由才会按
六刀固定顺序加载。孤立出现“电商”“差评”“内容”或“脚本”不会启动全链。
"""


def orchestration_text() -> str:
    chain = "\n".join(
        f"{index}. `{name}` -> `{artifact_type}`"
        for index, (name, _, artifact_type) in enumerate(SKILLS, 1)
    )
    return f"""# 电商六把刀闭环编排

## 触发

仅当用户明确要求“电商六把刀”“六刀闭环”“从差评到口语脚本完整跑完”或
表达等价端到端意图时启动全链。单阶段意图只加载对应 Skill。

## 固定顺序

{chain}

## 交接

- 所有阶段使用 `{SCHEMA_VERSION}`。
- 组合模式在 `source_refs` 中使用 `artifact:<artifact_type>:<artifact_id>` 引用上游。
- 只有 `ready` 继续；`needs-input` 和 `needs-review` 停止并汇总缺口。
- 第四刀为事实分配 `fact_id`；第五、六刀必须原样保留事实引用。
- 第六刀是完整闭环唯一的用户可见最终交付所有者。
- 编排由全局 route 与 artifact contract 完成，不存在第七个 orchestrator Skill。

完整公共 envelope、状态和证据规则见 `docs/pipeline-contract.md`。
"""


def write_release_archive(release_dir: Path, archive: Path) -> None:
    with zipfile.ZipFile(archive, "w") as bundle:
        for path in sorted(release_dir.rglob("*")):
            if included_file(path, release_dir):
                archive_name = f"{release_dir.name}/{path.relative_to(release_dir).as_posix()}"
                add_zip_file(bundle, path, archive_name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--release-name",
        default=f"PAISHU-电商六把刀-6Skills-v{RELEASE_VERSION}",
    )
    args = parser.parse_args()

    inventory = validate_sources()
    COMPILED.mkdir(parents=True, exist_ok=True)
    compiled_rows: list[dict[str, str]] = []
    for row in inventory:
        skill_dir = PORTABLE_SKILLS / row["name"]
        package = COMPILED / f"{row['name']}.skill"
        write_skill_archive(skill_dir, package)
        row = dict(row)
        row["package"] = f"packages/{package.name}"
        row["sha256"] = sha256_file(package)
        compiled_rows.append(row)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    release_dir, archive, archive_checksum = unique_release_paths(
        args.output_dir, args.release_name
    )

    with tempfile.TemporaryDirectory(prefix="ecommerce-six-blades-", dir=args.output_dir) as temp:
        staged = Path(temp) / release_dir.name
        (staged / "packages").mkdir(parents=True)
        (staged / "skills").mkdir()
        (staged / "orchestration").mkdir()
        (staged / "docs").mkdir()
        (staged / "source").mkdir()

        for row in compiled_rows:
            name = row["name"]
            shutil.copy2(COMPILED / f"{name}.skill", staged / "packages")
            copy_skill_tree(PORTABLE_SKILLS / name, staged / "skills" / name)

        shutil.copy2(KNOWLEDGE / "kb/ecommerce-six-blades-spec.md", staged / "docs")
        shutil.copy2(KNOWLEDGE / "kb/pipeline-contract.md", staged / "docs")
        shutil.copy2(KNOWLEDGE / "kb/compliance-reference.md", staged / "docs")
        shutil.copy2(KNOWLEDGE / "kb/source-attribution.md", staged / "docs")
        shutil.copy2(SOURCE_FILE, staged / "source")

        (staged / "README.md").write_text(readme_text(), encoding="utf-8")
        (staged / "INSTALL.md").write_text(install_text(), encoding="utf-8")
        (staged / "orchestration/commerce-content-pipeline-v1.md").write_text(
            orchestration_text(), encoding="utf-8"
        )

        manifest = {
            "suite": "PAISHU 电商六把刀",
            "release_version": RELEASE_VERSION,
            "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "active_route": ACTIVE_ROUTE,
            "compatibility_group": "Content / Creative",
            "schema_version": SCHEMA_VERSION,
            "business_skill_count": 6,
            "orchestrator_skill_count": 0,
            "orchestration_contract_count": 1,
            "source_sha256": SOURCE_SHA256,
            "skills": compiled_rows,
        }
        (staged / "MANIFEST.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        hash_rows = []
        for path in sorted(staged.rglob("*")):
            if included_file(path, staged) and path.name != "SHA256SUMS":
                hash_rows.append(f"{sha256_file(path)}  {path.relative_to(staged).as_posix()}")
        (staged / "SHA256SUMS").write_text("\n".join(hash_rows) + "\n", encoding="utf-8")

        shutil.move(str(staged), release_dir)

    write_release_archive(release_dir, archive)
    archive_checksum.write_text(
        f"{sha256_file(archive)}  {archive.name}\n", encoding="utf-8"
    )

    print(f"release_dir={release_dir}")
    print(f"archive={archive}")
    print(f"archive_sha256={sha256_file(archive)}")
    print(f"compiled_skill_count={len(compiled_rows)}")
    return 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    raise SystemExit(main())
