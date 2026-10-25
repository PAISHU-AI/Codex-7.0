#!/usr/bin/env python3
"""Verify that Current matches its full governed source contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

from current_package_contract import (
    CONDENSED_MEMORY_PREFIX,
    CONDENSED_MEMORY_RELATIVE_PATH,
    EXCLUDED_NAMES,
    INCLUDED_PATHS,
    PACKAGE_NAME,
    is_current_source_excluded,
    render_condensed_runtime_memory,
)

PACKAGE_GLOB = PACKAGE_NAME
IGNORED_PARTS = EXCLUDED_NAMES | {".system"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_ignored(parts: tuple[str, ...]) -> bool:
    return any(part in IGNORED_PARTS or ".bak-" in part or part.startswith("._") for part in parts)


def should_include_portable(parts: tuple[str, ...]) -> bool:
    if len(parts) >= 2 and parts[:2] == (".codex", "memories"):
        # The current package deliberately carries only one durable note; full
        # memory history belongs to the personal migration profile.
        return False
    return not is_ignored(parts)


def should_include_full(parts: tuple[str, ...]) -> bool:
    if len(parts) >= len(CONDENSED_MEMORY_PREFIX) and parts[: len(CONDENSED_MEMORY_PREFIX)] == CONDENSED_MEMORY_PREFIX:
        return False
    return not is_ignored(parts)


def should_include_source_full(parts: tuple[str, ...]) -> bool:
    """Apply the Current source profile without hiding package residue."""
    return not is_current_source_excluded(parts) and should_include_full(parts)


def should_include_package_full(parts: tuple[str, ...]) -> bool:
    """Inventory every non-junk package file, including unknown roots/memory."""
    return not is_ignored(parts)


def directory_inventory(root: Path, predicate=should_include_portable) -> dict[str, str]:
    if not root.is_dir():
        return {}
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and predicate(path.relative_to(root).parts)
    }


def source_contract_inventory(root: Path) -> tuple[dict[str, str], list[str]]:
    inventory: dict[str, str] = {}
    missing: list[str] = []
    for relative in INCLUDED_PATHS:
        source = root / relative
        if not source.exists():
            missing.append(relative)
            continue
        candidates = [source] if source.is_file() else sorted(source.rglob("*"))
        for path in candidates:
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if should_include_source_full(rel.parts):
                inventory[rel.as_posix()] = sha256_file(path)
    manifest = root / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    try:
        counts = json.loads(manifest.read_text(encoding="utf-8")).get("counts", {})
    except (OSError, json.JSONDecodeError):
        missing.append("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json:semantic-memory")
    else:
        rendered = render_condensed_runtime_memory(counts).encode("utf-8")
        inventory[CONDENSED_MEMORY_RELATIVE_PATH] = hashlib.sha256(rendered).hexdigest()
    return inventory, missing


def package_contract_inventory(package: Path) -> dict[str, str] | None:
    if not package.is_dir():
        return None
    return {
        path.relative_to(package).as_posix(): sha256_file(path)
        for path in sorted(package.rglob("*"))
        if path.is_file()
        and path.relative_to(package).parts
        and should_include_package_full(path.relative_to(package).parts)
    }


def zip_inventory(zip_path: Path, prefix: str, predicate=should_include_portable) -> dict[str, str] | None:
    if not zip_path.is_file():
        return None
    inventory: dict[str, str] = {}
    with zipfile.ZipFile(zip_path) as archive:
        for item in archive.infolist():
            if item.is_dir() or not item.filename.startswith(prefix):
                continue
            relative = item.filename[len(prefix) :]
            if not relative or not predicate(tuple(Path(relative).parts)):
                continue
            digest = hashlib.sha256()
            with archive.open(item) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            inventory[relative] = digest.hexdigest()
    return inventory


def compare(authority: dict[str, str], candidate: dict[str, str] | None) -> dict[str, object]:
    if candidate is None:
        return {"status": "missing", "missing": sorted(authority), "extra": [], "changed": []}
    missing = sorted(set(authority) - set(candidate))
    extra = sorted(set(candidate) - set(authority))
    changed = sorted(path for path in set(authority) & set(candidate) if authority[path] != candidate[path])
    return {
        "status": "current" if not missing and not extra and not changed else "stale",
        "missing": missing,
        "extra": extra,
        "changed": changed,
    }


def checksum_status(zip_path: Path, checksum_path: Path) -> dict[str, object]:
    if not zip_path.is_file() or not checksum_path.is_file():
        return {"ok": False, "reason": "missing"}
    line = next((line.strip() for line in checksum_path.read_text(encoding="utf-8").splitlines() if line.strip()), "")
    fields = line.split()
    return {
        "ok": len(fields) >= 2 and fields[-1].lstrip("*") == zip_path.name and fields[0].lower() == sha256_file(zip_path),
        "reason": "ok" if len(fields) >= 2 and fields[-1].lstrip("*") == zip_path.name and fields[0].lower() == sha256_file(zip_path) else "mismatch",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--portable-runtime", default="portable-runtime", help="Canonical portable runtime path relative to project root.")
    parser.add_argument("--package", default=PACKAGE_GLOB, help="Current package directory name or path.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    portable = Path(args.portable_runtime)
    portable = portable if portable.is_absolute() else root / portable
    package = Path(args.package)
    package = package if package.is_absolute() else root / package
    package = package.resolve()
    errors: list[str] = []
    if not portable.is_dir():
        errors.append(f"missing_portable_runtime: {portable}")
    if not package.is_dir():
        errors.append(f"missing_package: {package}")

    authority_inventory = directory_inventory(portable)
    package_runtime = package / "portable-runtime"
    package_inventory = directory_inventory(package_runtime) if package.is_dir() else None
    archive = package.parent / f"{package.name}.zip"
    checksum = checksum_status(archive, package.parent / f"{package.name}.SHA256.txt")
    zip_contents = zip_inventory(archive, f"{package.name}/portable-runtime/", should_include_portable)
    directory_comparison = compare(authority_inventory, package_inventory)
    archive_comparison = compare(authority_inventory, zip_contents)
    source_inventory, missing_source_paths = source_contract_inventory(root)
    package_full_inventory = package_contract_inventory(package)
    zip_full_contents = zip_inventory(archive, f"{package.name}/", should_include_package_full)
    full_directory_comparison = compare(source_inventory, package_full_inventory)
    full_archive_comparison = compare(source_inventory, zip_full_contents)
    if missing_source_paths:
        errors.append("missing_current_source_paths")
    if directory_comparison["status"] != "current":
        errors.append("portable_to_package_dir")
    if archive_comparison["status"] != "current":
        errors.append("portable_to_package_zip")
    if full_directory_comparison["status"] != "current":
        errors.append("source_to_package_dir")
    if full_archive_comparison["status"] != "current":
        errors.append("source_to_package_zip")
    if not checksum["ok"]:
        errors.append("checksum")

    result = {
        "ok": not errors,
        "portable_runtime": str(portable),
        "package": str(package),
        "portable_to_package_dir": directory_comparison,
        "portable_to_package_zip": archive_comparison,
        "source_to_package_dir": full_directory_comparison,
        "source_to_package_zip": full_archive_comparison,
        "missing_source_paths": missing_source_paths,
        "checksum": checksum,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
