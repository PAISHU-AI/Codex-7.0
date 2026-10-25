#!/usr/bin/env python3
"""Rebuild the sole current PAISHU workspace package from the portable runtime."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

from current_package_contract import (
    CONDENSED_MEMORY_RELATIVE_PATH,
    CURRENT_DELIVERY_DIR,
    EXCLUDED_NAMES,
    GENERATED_PACKAGE_FILES,
    INCLUDED_PATHS,
    PACKAGE_NAME,
    is_current_source_excluded,
    remove_delivery_surface_contents,
    render_condensed_runtime_memory,
    scrub_package_brand_tree,
)

PROJECT = Path(__file__).resolve().parents[1]
RUNTIME_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
PROMPTS_DIR = PROJECT / "skill_system/codex-v5"
RUNTIME_PROMPT = PROMPTS_DIR / "codex-prompt-v6.0-runtime.md"
FULL_PROMPT = PROMPTS_DIR / "codex-prompt-v6.0-full.md"


def ignored_copy_names(project_root: Path, directory: str, names: list[str]) -> set[str]:
    current = Path(directory)
    return {
        name
        for name in names
        if name in EXCLUDED_NAMES
        or ".bak-" in name
        or name.endswith((".pyc", ".pyo", ".swp"))
        or is_current_source_excluded((current / name).relative_to(project_root).parts)
    }


def copy_item(source: Path, destination: Path, *, project_root: Path = PROJECT) -> None:
    if source.is_dir():
        shutil.copytree(
            source,
            destination,
            ignore=lambda directory, names: ignored_copy_names(project_root, directory, names),
            dirs_exist_ok=True,
        )
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_archive(payload: Path, archive: Path) -> None:
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(payload.rglob("*")):
            if (
                path.is_file()
                and path.name not in EXCLUDED_NAMES
                and not is_current_source_excluded(path.relative_to(payload).parts)
            ):
                bundle.write(path, path.relative_to(payload.parent))


def write_packaged_system_prompts(payload: Path) -> None:
    for package_name, source in GENERATED_PACKAGE_FILES.items():
        shutil.copy2(PROJECT / source, payload / package_name)


def render_external_installer() -> str:
    return f"""#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
ZIP_PATH="${{1:-"$SCRIPT_DIR/{PACKAGE_NAME}.zip"}}"

if [[ ! -f "$ZIP_PATH" ]]; then
  echo "找不到 Current 安装 ZIP：$ZIP_PATH" >&2
  echo "用法：bash {PACKAGE_NAME}.install.sh /path/to/{PACKAGE_NAME}.zip" >&2
  exit 2
fi

if ! command -v unzip >/dev/null 2>&1; then
  echo "missing_required_command=unzip" >&2
  exit 2
fi

WORKDIR="$(mktemp -d "${{TMPDIR:-/tmp}}/paishu-codex-current-install.XXXXXX")"
cleanup() {{
  rm -rf "$WORKDIR"
}}
trap cleanup EXIT

unzip -q "$ZIP_PATH" -d "$WORKDIR"
PROJECT_DIR="$WORKDIR/{PACKAGE_NAME}"
if [[ ! -d "$PROJECT_DIR" ]]; then
  echo "ZIP 内未找到 {PACKAGE_NAME}/ 目录" >&2
  exit 3
fi

cd "$PROJECT_DIR"
bash scripts/restore_on_new_mac.sh --dry-run
bash scripts/restore_on_new_mac.sh --apply
bash scripts/verify_restored_runtime.sh

echo "current_install_complete=1"
echo "runtime 已写入：$HOME/.codex 和 $HOME/.agents"
echo "下一步：重新打开 Codex，让新 runtime 被发现。"
"""


def write_external_installer(project: Path) -> None:
    installer = project / f"{PACKAGE_NAME}.install.sh"
    installer.write_text(render_external_installer(), encoding="utf-8")
    installer.chmod(0o755)
    checksum = sha256(installer)
    (project / f"{installer.name}.SHA256.txt").write_text(
        f"{checksum}  {installer.name}\n",
        encoding="utf-8",
    )


def write_external_runtime_prompt(project: Path) -> None:
    prompt = project / f"{PACKAGE_NAME}.system-prompt-runtime.txt"
    shutil.copy2(RUNTIME_PROMPT, prompt)
    checksum = sha256(prompt)
    (project / f"{prompt.name}.SHA256.txt").write_text(
        f"{checksum}  {prompt.name}\n",
        encoding="utf-8",
    )


def write_condensed_runtime_memory(payload: Path) -> None:
    """Write a build-derived current-state note; full history stays in personal packs.

    Copying the lexicographically latest platform-memory note can make Current
    claim a superseded Skill or count after a governed replacement.  Current
    therefore carries one generated, non-personal release note derived from the
    machine-readable runtime manifest copied into the same payload.
    """
    memory_root = payload / "portable-runtime/.codex/memories"
    manifest_path = payload / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    try:
        runtime = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"invalid_runtime_manifest={manifest_path}:{exc}") from exc
    if memory_root.exists():
        shutil.rmtree(memory_root)
    target = payload / CONDENSED_MEMORY_RELATIVE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_condensed_runtime_memory(runtime), encoding="utf-8")


def main() -> None:
    prompts = PROJECT / "skill_system/codex-v5"
    expected_prompts = set(json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))["active_prompt_files"].values())
    found_prompts = {
        path.name
        for path in prompts.iterdir()
        if path.is_file() and path.name != ".DS_Store"
    }
    if found_prompts != expected_prompts:
        raise SystemExit(f"invalid_prompt_set={sorted(found_prompts)}")

    delivery = PROJECT / CURRENT_DELIVERY_DIR
    delivery.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="paishu-current-package-", dir=PROJECT) as staging:
        stage = Path(staging)
        payload = stage / PACKAGE_NAME
        payload.mkdir()
        for relative in INCLUDED_PATHS:
            source = PROJECT / relative
            if not source.exists():
                raise SystemExit(f"missing_required_path={relative}")
            copy_item(source, payload / relative)
        # Codex provisions `.system` on the target machine. It is not a
        # portable user asset and must not enter the current package.
        managed_system = payload / "portable-runtime/.codex/skills/.system"
        if managed_system.exists():
            shutil.rmtree(managed_system)
        write_condensed_runtime_memory(payload)
        write_packaged_system_prompts(payload)
        scrub_package_brand_tree(payload)
        archive = stage / f"{PACKAGE_NAME}.zip"
        checksum = stage / f"{PACKAGE_NAME}.SHA256.txt"
        write_archive(payload, archive)
        checksum.write_text(f"{sha256(archive)}  {archive.name}\n", encoding="utf-8")

        remove_delivery_surface_contents(delivery)
        shutil.move(str(archive), delivery / archive.name)
        shutil.move(str(checksum), delivery / checksum.name)

    write_external_installer(delivery)
    write_external_runtime_prompt(delivery)
    print(f"package_delivery={delivery}")
    print(f"package_zip={delivery / f'{PACKAGE_NAME}.zip'}")


if __name__ == "__main__":
    main()
