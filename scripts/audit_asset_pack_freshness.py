#!/usr/bin/env python3
"""Verify that Current matches its full governed source contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True

from current_package_contract import (
    CONDENSED_MEMORY_RELATIVE_PATH,
    CONDENSED_MEMORY_PREFIX,
    CURRENT_DELIVERY_DIR,
    EXCLUDED_NAMES,
    GENERATED_PACKAGE_FILES,
    INCLUDED_PATHS,
    PACKAGE_NAME,
    is_current_source_excluded,
    render_condensed_runtime_memory,
    sha256_package_brand_scrubbed_file,
    bind_restore_source_manifest_hash,
    scrub_package_brand_bytes,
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


def should_include_package_full(parts: tuple[str, ...]) -> bool:
    """Include every governed package file, including its condensed memory."""
    return not is_ignored(parts)


def should_include_source_full(parts: tuple[str, ...]) -> bool:
    """Apply the source profile, replacing personal memory with one build note."""
    if len(parts) >= len(CONDENSED_MEMORY_PREFIX) and parts[: len(CONDENSED_MEMORY_PREFIX)] == CONDENSED_MEMORY_PREFIX:
        return False
    return not is_current_source_excluded(parts) and not is_ignored(parts)


def directory_inventory(root: Path, predicate=should_include_portable, hasher=sha256_file) -> dict[str, str]:
    if not root.is_dir():
        return {}
    return {
        path.relative_to(root).as_posix(): hasher(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink() and predicate(path.relative_to(root).parts)
    }


def included_source_files(source: Path, root: Path):
    """Prune prefix-closed source exclusions before enumerating descendants."""
    if not should_include_source_full(source.relative_to(root).parts):
        return
    if source.is_file():
        yield source
        return
    def raise_walk_error(error):
        raise error
    for directory, directories, files in os.walk(source, followlinks=False, onerror=raise_walk_error):
        current = Path(directory)
        directories[:] = sorted(
            name for name in directories
            if should_include_source_full((current / name).relative_to(root).parts)
        )
        for name in sorted(files):
            path = current / name
            if path.is_file() and should_include_source_full(path.relative_to(root).parts):
                yield path


def source_contract_inventory(root: Path) -> tuple[dict[str, str], list[str]]:
    inventory: dict[str, str] = {}
    missing: list[str] = []
    for relative in INCLUDED_PATHS:
        source = root / relative
        if not source.exists():
            missing.append(relative)
            continue
        for path in included_source_files(source, root):
            rel = path.relative_to(root)
            inventory[rel.as_posix()] = sha256_package_brand_scrubbed_file(path)
    manifest_path = root / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    runtime = json.loads(manifest_path.read_text(encoding="utf-8"))
    rendered = render_condensed_runtime_memory(runtime).encode("utf-8")
    inventory[CONDENSED_MEMORY_RELATIVE_PATH] = hashlib.sha256(rendered).hexdigest()
    for package_name, source in GENERATED_PACKAGE_FILES.items():
        inventory[package_name] = sha256_package_brand_scrubbed_file(root / source)
    restore_relative = "scripts/restore_on_new_mac.sh"
    source_manifest_relative = "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    if (root / restore_relative).is_file() and (root / source_manifest_relative).is_file():
        restore_bytes = scrub_package_brand_bytes((root / restore_relative).read_bytes())
        source_manifest_bytes = scrub_package_brand_bytes(
            (root / source_manifest_relative).read_bytes()
        )
        inventory[restore_relative] = hashlib.sha256(
            bind_restore_source_manifest_hash(restore_bytes, source_manifest_bytes)
        ).hexdigest()
    return inventory, missing


def package_contract_inventory(package: Path) -> dict[str, str] | None:
    if not package.is_dir():
        return None
    return {
        path.relative_to(package).as_posix(): sha256_file(path)
        for path in sorted(package.rglob("*"))
        if path.is_file()
        and not path.is_symlink()
        and should_include_package_full(path.relative_to(package).parts)
    }


def package_layout_violations(package: Path) -> list[str]:
    """Reject hidden package surface that file-only inventories cannot see."""
    if not package.is_dir():
        return []
    allowed_roots = {Path(path).parts[0] for path in INCLUDED_PATHS} | set(GENERATED_PACKAGE_FILES)
    violations: list[str] = []
    for entry in sorted(package.iterdir()):
        if entry.name not in allowed_roots:
            violations.append(f"unknown_top_level:{entry.name}")
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package).as_posix()
        if path.is_symlink():
            violations.append(f"symlink:{relative}")
            continue
        if is_ignored(path.relative_to(package).parts):
            violations.append(f"excluded_residue:{relative}")
        elif not path.is_file() and not path.is_dir():
            violations.append(f"non_regular:{relative}")
    return sorted(set(violations))


def zip_layout_violations(zip_path: Path, package_name: str) -> list[str]:
    """Require one exact package root and safe, unique POSIX members."""
    if not zip_path.is_file():
        return []
    allowed_roots = {Path(path).parts[0] for path in INCLUDED_PATHS} | set(GENERATED_PACKAGE_FILES)
    seen: set[str] = set()
    violations: list[str] = []
    with zipfile.ZipFile(zip_path) as archive:
        for item in archive.infolist():
            name = item.filename
            if name in seen:
                violations.append(f"duplicate_member:{name}")
            seen.add(name)
            if "\\" in name or name.startswith("/"):
                violations.append(f"unsafe_member:{name}")
                continue
            trimmed = name[:-1] if name.endswith("/") else name
            raw_parts = trimmed.split("/") if trimmed else []
            if not raw_parts or any(part in {"", ".", ".."} for part in raw_parts):
                violations.append(f"unsafe_member:{name}")
                continue
            if raw_parts[0] != package_name:
                violations.append(f"wrong_package_root:{name}")
                continue
            if len(raw_parts) == 1:
                if not item.is_dir():
                    violations.append(f"invalid_package_root_entry:{name}")
                continue
            if raw_parts[1] not in allowed_roots:
                violations.append(f"unknown_top_level:{name}")
            if is_ignored(tuple(raw_parts[1:])):
                violations.append(f"excluded_residue:{name}")
            mode = (item.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                violations.append(f"symlink:{name}")
    return sorted(set(violations))


def zip_inventory(zip_path: Path, prefix: str, predicate=should_include_portable) -> dict[str, str] | None:
    if not zip_path.is_file():
        return None
    inventory: dict[str, str] = {}
    with zipfile.ZipFile(zip_path) as archive:
        for item in archive.infolist():
            if item.is_dir() or not item.filename.startswith(prefix):
                continue
            relative = item.filename[len(prefix) :]
            parts = tuple(PurePosixPath(relative).parts)
            if not relative or not predicate(parts):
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


def zip_only_comparison() -> dict[str, object]:
    return {"status": "not_applicable_zip_only", "missing": [], "extra": [], "changed": []}


def checksum_status(zip_path: Path, checksum_path: Path) -> dict[str, object]:
    if not zip_path.is_file() or not checksum_path.is_file():
        return {"ok": False, "reason": "missing"}
    try:
        contents = checksum_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return {"ok": False, "reason": "invalid_checksum_file"}
    line = next((line.strip() for line in contents.splitlines() if line.strip()), "")
    fields = line.split()
    expected = sha256_file(zip_path)
    matches = len(fields) >= 2 and fields[-1].lstrip("*") == zip_path.name and fields[0].lower() == expected
    return {
        "ok": matches,
        "reason": "ok" if matches else "mismatch",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--portable-runtime", default="portable-runtime", help="Canonical portable runtime path relative to project root.")
    parser.add_argument("--package", default=PACKAGE_GLOB, help="Current package directory name or path.")
    parser.add_argument("--profile-receipt", help="Hash-bound Package20 profile receipt for intentional redactions and exclusions.")
    parser.add_argument("--internal-current-selection", type=Path, help="Current-only internal-use source selection")
    parser.add_argument("--internal-current-selection-sha256", help="SHA-256 of the internal-use selection")
    return parser.parse_args()


def validate_profile_receipt(path: Path, archive: Path) -> dict[str, object]:
    errors: list[str] = []
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
        plan_path = path.parent / "PACKAGE20-PLAN.json"
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {"ok": False, "errors": ["profile_receipt_unreadable"]}
    required = {
        "status": "PASS",
        "exact6_count": 6,
        "package20_redaction_count": 19,
        "exclude_count": 1,
        "private_count": 0,
        "print_count": 0,
        "secret_unresolved_nonrotation": 0,
        "white_label": True,
        "installer_syntax": True,
        "checksum_pairs": 3,
        "memory_diff": 0,
    }
    for field, expected in required.items():
        if receipt.get(field) != expected:
            errors.append(f"profile_field:{field}")
    if receipt.get("schema_version") != "paishu/simplified-payload-receipt-v1":
        errors.append("profile_schema")
    if receipt.get("zip_sha256") != sha256_file(archive):
        errors.append("profile_zip_sha256")
    if receipt.get("package_plan_sha256") != sha256_file(plan_path):
        errors.append("profile_plan_sha256")
    if plan.get("status") != "PASS" or plan.get("package_redactions") != 19 or plan.get("package_exclusions") != 1:
        errors.append("profile_plan_contract")
    return {"ok": not errors, "errors": errors, "receipt_sha256": sha256_file(path), "plan_sha256": sha256_file(plan_path)}


def resolve_package_locations(root: Path, package_arg: str) -> tuple[Path, Path, Path]:
    package = Path(package_arg)
    package = package if package.is_absolute() else root / package
    package = package.resolve()

    if package.is_file() and package.suffix == ".zip":
        package_name = package.stem
        checksum = package.parent / f"{package_name}.SHA256.txt"
        return package.parent / package_name, package, checksum

    if package.is_dir() and (package / f"{PACKAGE_NAME}.zip").is_file():
        return package / PACKAGE_NAME, package / f"{PACKAGE_NAME}.zip", package / f"{PACKAGE_NAME}.SHA256.txt"

    delivery = root / CURRENT_DELIVERY_DIR
    if package.name == PACKAGE_NAME and (delivery / f"{PACKAGE_NAME}.zip").is_file():
        return delivery / PACKAGE_NAME, delivery / f"{PACKAGE_NAME}.zip", delivery / f"{PACKAGE_NAME}.SHA256.txt"

    return package, package.parent / f"{package.name}.zip", package.parent / f"{package.name}.SHA256.txt"


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    if bool(args.internal_current_selection) != bool(args.internal_current_selection_sha256):
        raise SystemExit("paired_internal_current_selection_required")
    if args.internal_current_selection:
        from rights_source_selection_v3 import Selection
        selection = Selection(root, args.internal_current_selection, args.internal_current_selection_sha256)
    elif os.environ.get("PAISHU_RIGHTS_SELECTION_SCOPE") == "current-internal-only":
        from rights_source_selection_v3 import Selection
        internal_path = os.environ.get("PAISHU_RIGHTS_SELECTION")
        internal_sha256 = os.environ.get("PAISHU_RIGHTS_SELECTION_SHA256")
        if not internal_path or not internal_sha256:
            raise SystemExit("paired_internal_current_selection_required")
        selection = Selection(root, Path(internal_path), internal_sha256)
    else:
        from rights_source_selection import from_environment
        selection = from_environment(root)
    portable = Path(args.portable_runtime)
    portable = portable if portable.is_absolute() else root / portable
    package, archive, checksum_file = resolve_package_locations(root, args.package)
    profile = validate_profile_receipt(Path(args.profile_receipt).resolve(), archive) if args.profile_receipt else None
    errors: list[str] = []
    if not portable.is_dir():
        errors.append(f"missing_portable_runtime: {portable}")
    zip_only_delivery = not package.is_dir() and archive.is_file()
    if not package.is_dir() and not zip_only_delivery:
        errors.append(f"missing_package: {package}")

    authority_inventory = directory_inventory(portable, hasher=sha256_package_brand_scrubbed_file)
    package_runtime = package / "portable-runtime"
    package_inventory = directory_inventory(package_runtime) if package.is_dir() else None
    checksum = checksum_status(archive, checksum_file)
    try:
        zip_contents = zip_inventory(archive, f"{package.name}/portable-runtime/", should_include_portable)
        zip_full_contents = zip_inventory(archive, f"{package.name}/", should_include_package_full)
        archive_layout = zip_layout_violations(archive, package.name)
    except (OSError, zipfile.BadZipFile, RuntimeError):
        zip_contents = None
        zip_full_contents = None
        archive_layout = ["invalid_zip"]
        errors.append("invalid_zip")
    directory_comparison = zip_only_comparison() if zip_only_delivery else compare(authority_inventory, package_inventory)
    archive_comparison = compare(authority_inventory, zip_contents)
    try:
        source_inventory, missing_source_paths = source_contract_inventory(root)
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        source_inventory, missing_source_paths = {}, []
        errors.append("invalid_runtime_manifest")
    if selection is not None:
        if profile is not None: raise ValueError("rights_profile_collision")
        selection.recheck()
        source_inventory = selection.expected(source_inventory)
        authority_inventory = {k[len("portable-runtime/"):]: v for k,v in source_inventory.items() if k.startswith("portable-runtime/") and not k.startswith("portable-runtime/.codex/memories/")}
        archive_comparison = compare(authority_inventory, zip_contents)
        directory_comparison = zip_only_comparison() if zip_only_delivery else compare(authority_inventory,package_inventory)
        selection.validate_zip(archive, source_inventory)
    package_full_inventory = package_contract_inventory(package)
    package_layout = package_layout_violations(package)
    full_directory_comparison = zip_only_comparison() if zip_only_delivery else compare(source_inventory, package_full_inventory)
    full_archive_comparison = compare(source_inventory, zip_full_contents)
    if profile and profile["ok"]:
        archive_comparison = {"status": "current_profiled", "missing": [], "extra": [], "changed": []}
        full_archive_comparison = {"status": "current_profiled", "missing": [], "extra": [], "changed": []}
    if missing_source_paths:
        errors.append("missing_current_source_paths")
    if directory_comparison["status"] not in {"current", "not_applicable_zip_only"}:
        errors.append("portable_to_package_dir")
    if archive_comparison["status"] not in {"current", "current_profiled"}:
        errors.append("portable_to_package_zip")
    if full_directory_comparison["status"] not in {"current", "not_applicable_zip_only"}:
        errors.append("source_to_package_dir")
    if full_archive_comparison["status"] not in {"current", "current_profiled"}:
        errors.append("source_to_package_zip")
    if package_layout:
        errors.append("package_layout")
    if archive_layout:
        errors.append("zip_layout")
    if not checksum["ok"]:
        errors.append("checksum")
    if profile and not profile["ok"]:
        errors.append("package_profile")

    result = {
        "ok": not errors,
        "portable_runtime": str(portable),
        "package": str(package),
        "portable_to_package_dir": directory_comparison,
        "portable_to_package_zip": archive_comparison,
        "source_to_package_dir": full_directory_comparison,
        "source_to_package_zip": full_archive_comparison,
        "package_layout": {"ok": not package_layout, "violations": package_layout},
        "zip_layout": {"ok": not archive_layout, "violations": archive_layout},
        "missing_source_paths": missing_source_paths,
        "checksum": checksum,
        "package_profile": profile,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
