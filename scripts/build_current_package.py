#!/usr/bin/env python3
"""Rebuild the sole current PAISHU workspace package from the portable runtime."""

from __future__ import annotations

import argparse
import hashlib
import re
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

from current_package_contract import (
    CONDENSED_MEMORY_RELATIVE_PATH,
    CONDENSED_MEMORY_PREFIX,
    CURRENT_RUNTIME_MANIFEST,
    DELIVERY_SURFACE_EXPECTED_FILES,
    current_private_payload_hashes,
    snapshot_current_delivery_surface,
    validate_current_archive,
    CURRENT_DELIVERY_DIR,
    EXCLUDED_NAMES,
    GENERATED_PACKAGE_FILES,
    INCLUDED_PATHS,
    PACKAGE_NAME,
    is_current_source_excluded,
    remove_delivery_surface_contents,
    render_condensed_runtime_memory,
    scrub_package_brand_tree,
    bind_restore_source_manifest_hash,
    scrub_package_brand_bytes,
)

PROJECT = Path(__file__).resolve().parents[1]
RUNTIME_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
PROMPTS_DIR = PROJECT / "skill_system/codex"
RUNTIME_PROMPT = PROMPTS_DIR / "codex-prompt-v7.0-runtime.md"
FULL_PROMPT = PROMPTS_DIR / "codex-prompt-v7.0-full.md"
RIGHTS_SELECTION_V3_SHA256 = "c3a4a7ff49a8e40bacf11bce448983939630a2672a77a63175f8773fb7620593"
RIGHTS_SELECTION_V2_SHA256 = "9e6051aafab0a33aa1be76c5fcf518fc4a7cf542bb7110c6038d89a667f467e2"
RIGHTS_SELECTION_V1_SHA256 = "143ba85437696c9ae5dce460f9bddb00d1a02702ac5ace4a9462288a08f0af14"


def ignored_copy_names(project_root: Path, directory: str, names: list[str]) -> set[str]:
    current = Path(directory)
    return {
        name
        for name in names
        if name in EXCLUDED_NAMES
        or ".bak-" in name
        or name.endswith((".pyc", ".pyo", ".swp"))
        or (current / name).relative_to(project_root).parts in {
            CONDENSED_MEMORY_PREFIX, ("portable-runtime", ".codex", "skills", ".system"),
        }
        or is_current_source_excluded((current / name).relative_to(project_root).parts)
    }


def copy_item(source: Path, destination: Path, *, project_root: Path = PROJECT, source_selection=None) -> None:
    if source.is_symlink():
        raise ValueError("current_source_symlink")
    if source.is_dir():
        for directory, dirs, files in os.walk(source, followlinks=False):
            ignored = ignored_copy_names(project_root, directory, dirs + files)
            if source_selection is not None:
                from rights_source_selection import excluded
                ignored |= {name for name in dirs + files if excluded((Path(directory)/name).relative_to(project_root).as_posix())}
            dirs[:] = [name for name in dirs if name not in ignored]
            for name in dirs + [name for name in files if name not in ignored]:
                if (Path(directory) / name).is_symlink():
                    raise ValueError("current_source_symlink")
        shutil.copytree(
            source,
            destination,
            ignore=lambda directory, names: ignored_copy_names(project_root, directory, names) | ({name for name in names if __import__("rights_source_selection").excluded((Path(directory)/name).relative_to(project_root).as_posix())} if source_selection is not None else set()),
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
            if path.is_symlink():
                raise ValueError("current_staged_payload_symlink")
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
    if memory_root.exists() or memory_root.is_symlink():
        raise ValueError("current_unexpected_staged_memory_source")
    target = payload / CONDENSED_MEMORY_RELATIVE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_condensed_runtime_memory(runtime), encoding="utf-8")



def validate_staged_delivery(
    stage: Path, *, forbidden_payload_hashes: frozenset[str],
    expected_runtime_manifest: bytes, expected_prompt: bytes,
) -> dict[str, int]:
    expected = DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]
    if set(path.name for path in stage.iterdir()) != set(expected):
        raise ValueError("current_staged_artifact_set")
    for name in expected:
        path = stage / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("current_staged_artifact_nonregular")
    pairs = (
        (f"{PACKAGE_NAME}.zip", f"{PACKAGE_NAME}.SHA256.txt"),
        (f"{PACKAGE_NAME}.install.sh", f"{PACKAGE_NAME}.install.sh.SHA256.txt"),
        (f"{PACKAGE_NAME}.system-prompt-runtime.txt", f"{PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt"),
    )
    for target, sidecar in pairs:
        if (stage / sidecar).read_text() != f"{sha256(stage / target)}  {target}\n":
            raise ValueError("current_staged_checksum_mismatch")
    if (stage / f"{PACKAGE_NAME}.install.sh").read_text() != render_external_installer():
        raise ValueError("current_staged_installer_mismatch")
    if (stage / f"{PACKAGE_NAME}.system-prompt-runtime.txt").read_bytes() != expected_prompt:
        raise ValueError("current_staged_prompt_mismatch")
    return validate_current_archive(
        stage / f"{PACKAGE_NAME}.zip", forbidden_payload_hashes=forbidden_payload_hashes,
        expected_runtime_manifest=expected_runtime_manifest, expected_runtime_prompt=expected_prompt,
    )


def require_expected_prestate(delivery: Path, expected: dict[str, str] | None) -> None:
    """Bind exact six approved target hashes supplied by the external Queue owner.

    This comparison is not an approval validator. The caller must independently
    verify the Queue/plan approval before supplying its current_pre_hashes map.
    """
    targets = {str(delivery / name) for name in DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]}
    if not isinstance(expected, dict) or set(expected) != targets:
        raise ValueError("current_expected_prestate_exact_six_required")
    snapshot = snapshot_current_delivery_surface(delivery)
    for absolute, digest in expected.items():
        if not isinstance(digest, str) or (digest != "missing" and not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise ValueError("current_expected_prestate_invalid_hash")
        row = snapshot.get(Path(absolute).name)
        actual = "missing" if row is None else row[3]
        if actual != digest:
            raise ValueError("current_approved_prestate_mismatch")


def main(*, expected_prestate: dict[str, str] | None = None, source_selection=None, stage_only_output: Path | None = None) -> None:
    from rights_source_selection import from_environment
    source_selection = source_selection or from_environment(PROJECT)
    if source_selection is not None:
        source_selection.recheck(); source_selection.parity()
    prompts = PROJECT / "skill_system/codex"
    expected_prompts = set(json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))["active_prompt_files"].values())
    found_prompts = {path.name for path in prompts.iterdir() if path.is_file() and path.name != ".DS_Store"}
    if found_prompts != expected_prompts:
        raise SystemExit(f"invalid_prompt_set={sorted(found_prompts)}")
    delivery = PROJECT / CURRENT_DELIVERY_DIR
    # Old ZIP content may be stale/private. Only surface identity is checked here.
    require_expected_prestate(delivery, expected_prestate)
    before = snapshot_current_delivery_surface(delivery)
    private_hashes = current_private_payload_hashes(PROJECT)
    expected_prompt = RUNTIME_PROMPT.read_bytes()
    expected_manifest = scrub_package_brand_bytes((PROJECT / CURRENT_RUNTIME_MANIFEST).read_bytes())
    if source_selection is not None:
        expected_manifest = scrub_package_brand_bytes(source_selection.project_bytes(CURRENT_RUNTIME_MANIFEST, (PROJECT/CURRENT_RUNTIME_MANIFEST).read_bytes()))
    with tempfile.TemporaryDirectory(prefix="paishu-current-package-", dir=PROJECT) as staging:
        stage = Path(staging)
        payload = stage / PACKAGE_NAME
        payload.mkdir()
        for relative in INCLUDED_PATHS:
            source = PROJECT / relative
            if not source.exists():
                raise SystemExit(f"missing_required_path={relative}")
            copy_item(source, payload / relative, project_root=PROJECT, source_selection=source_selection)
        if source_selection is not None:
            for relative, data in source_selection.projected_files().items():
                (payload/relative).write_bytes(data)
        write_condensed_runtime_memory(payload)
        write_packaged_system_prompts(payload)
        scrub_package_brand_tree(payload)
        restore_script = payload / "scripts/restore_on_new_mac.sh"
        source_manifest = payload / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
        if restore_script.is_file() and source_manifest.is_file():
            restore_script.write_bytes(
                bind_restore_source_manifest_hash(
                    restore_script.read_bytes(), source_manifest.read_bytes()
                )
            )
        manifest = (payload / CURRENT_RUNTIME_MANIFEST).read_bytes()
        if manifest != expected_manifest:
            raise ValueError("current_runtime_manifest_changed")
        artifacts = stage / "delivery"
        artifacts.mkdir()
        archive = artifacts / f"{PACKAGE_NAME}.zip"
        write_archive(payload, archive)
        (artifacts / f"{PACKAGE_NAME}.SHA256.txt").write_text(
            f"{sha256(archive)}  {archive.name}\n", encoding="utf-8",
        )
        write_external_installer(artifacts)
        write_external_runtime_prompt(artifacts)
        validate_staged_delivery(
            artifacts, forbidden_payload_hashes=private_hashes,
            expected_runtime_manifest=manifest, expected_prompt=expected_prompt,
        )
        if source_selection is not None:
            from audit_asset_pack_freshness import source_contract_inventory
            raw_inventory, missing = source_contract_inventory(PROJECT)
            if missing: raise ValueError("rights_missing_sources")
            source_selection.recheck(); source_selection.parity()
            source_selection.validate_zip(archive, source_selection.expected(raw_inventory))
        current_manifest = (PROJECT / CURRENT_RUNTIME_MANIFEST).read_bytes()
        if source_selection is not None:
            current_manifest = source_selection.project_bytes(CURRENT_RUNTIME_MANIFEST,current_manifest)
        if (
            scrub_package_brand_bytes(current_manifest) != expected_manifest
            or RUNTIME_PROMPT.read_bytes() != expected_prompt
        ):
            raise ValueError("current_delivery_source_changed")
        if current_private_payload_hashes(PROJECT) != private_hashes:
            raise ValueError("current_private_source_changed")
        require_expected_prestate(delivery, expected_prestate)
        if snapshot_current_delivery_surface(delivery) != before:
            raise ValueError("current_surface_changed_before_publish")
        if stage_only_output is not None:
            review = stage_only_output
            if not review.is_absolute() or review.resolve() != review or PROJECT in review.parents or review.exists() or review.is_symlink() or not review.parent.is_dir():
                raise ValueError("current_stage_only_output_unsafe")
            try:
                shutil.copytree(artifacts, review)
                validate_staged_delivery(
                    review, forbidden_payload_hashes=private_hashes,
                    expected_runtime_manifest=manifest, expected_prompt=expected_prompt,
                )
                if source_selection is not None:
                    source_selection.validate_zip(review / f"{PACKAGE_NAME}.zip", source_selection.expected(raw_inventory))
            except Exception:
                if review.exists():
                    shutil.rmtree(review)
                raise
            print(f"current_stage_only={review}")
            print("current_publish_performed=false")
            return
        # All six complete artifacts and actual ZIP passed before touching Current.
        delivery.mkdir(parents=True, exist_ok=True)
        expected = DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]
        remove_delivery_surface_contents(delivery, expected_files=expected)
        for name in expected:
            os.replace(artifacts / name, delivery / name)
    if ".DS_Store" in before:
        print("current_surface_ignored_residue=.DS_Store")
    print(f"package_delivery={delivery}")
    print(f"package_zip={delivery / f'{PACKAGE_NAME}.zip'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-prestate", required=True, type=Path,
                        help="JSON object: exact six absolute target paths to approved raw SHA256 or missing; caller validates approval")
    parser.add_argument("--source-selection",type=Path)
    parser.add_argument("--source-selection-sha256")
    parser.add_argument("--source-selection-v2", action="store_true")
    parser.add_argument("--source-selection-v3", action="store_true", help="Current personal internal-use selection only")
    parser.add_argument("--stage-only-output", type=Path)
    args = parser.parse_args()
    if bool(args.source_selection)!=bool(args.source_selection_sha256):parser.error("paired source selection arguments required")
    if args.source_selection_v2 and args.source_selection_v3:parser.error("v2 and v3 are mutually exclusive")
    if (args.source_selection_v2 or args.source_selection_v3) and not args.source_selection:parser.error("v2/v3 requires paired source selection arguments")
    if args.source_selection_v2 or args.source_selection_v3:
        selector = PROJECT / "scripts/rights_source_selection_v2.py"
        selector_base = PROJECT / "scripts/rights_source_selection.py"
        if sha256(selector) != RIGHTS_SELECTION_V2_SHA256 or sha256(selector_base) != RIGHTS_SELECTION_V1_SHA256:
            raise SystemExit("current_rights_v2_implementation_drift")
        if args.source_selection_v3:
            selector_v3 = PROJECT / "scripts/rights_source_selection_v3.py"
            if sha256(selector_v3) != RIGHTS_SELECTION_V3_SHA256:
                raise SystemExit("current_rights_v3_implementation_drift")
            from rights_source_selection_v3 import Selection
        else:
            from rights_source_selection_v2 import Selection
    else:
        from rights_source_selection import Selection
    selection=Selection(PROJECT,args.source_selection,args.source_selection_sha256) if args.source_selection else None
    if args.expected_prestate.is_symlink() or not args.expected_prestate.is_file():
        raise SystemExit("current_expected_prestate_file_not_regular")
    main(expected_prestate=json.loads(args.expected_prestate.read_text(encoding="utf-8")),source_selection=selection,stage_only_output=args.stage_only_output)
