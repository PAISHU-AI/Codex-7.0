#!/usr/bin/env python3
"""Read-only release policy for package-excluded Finder metadata residue."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import stat
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Iterable


SCHEMA = "paishu-release/package-excluded-ds-store-gate-result-v1"
TOLERATED_NAME = ".DS_Store"
FROZEN_CONTRACT_SHA256 = "ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb"


class GateBlocked(ValueError):
    """Fail-closed release-policy result."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition: bool, code: str) -> None:
    if not condition:
        raise GateBlocked(code)


def load_bound_contract(contract_path: Path, expected_sha256: str) -> ModuleType:
    require(contract_path.is_file() and not contract_path.is_symlink(), "PACKAGE_CONTRACT_MISSING")
    require(sha256_file(contract_path) == expected_sha256, "PACKAGE_CONTRACT_DRIFT")
    spec = importlib.util.spec_from_file_location("candidate_bound_current_package_contract", contract_path)
    require(spec is not None and spec.loader is not None, "PACKAGE_CONTRACT_LOAD_FAILURE")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    require(TOLERATED_NAME in getattr(module, "EXCLUDED_NAMES", set()), "PACKAGE_CONTRACT_EXCLUSION_MISSING")
    require(
        TOLERATED_NAME in getattr(module, "IGNORED_DELIVERY_SURFACE_FILES", set()),
        "PACKAGE_SURFACE_EXCLUSION_MISSING",
    )
    return module


def validate_zip_exclusion(zip_path: Path) -> int:
    require(zip_path.is_file() and not zip_path.is_symlink(), "CURRENT_ZIP_MISSING")
    try:
        with zipfile.ZipFile(zip_path) as bundle:
            members = bundle.infolist()
            offending = [
                info.filename
                for info in members
                if TOLERATED_NAME in Path(info.filename).parts
            ]
    except (OSError, zipfile.BadZipFile) as exc:
        raise GateBlocked("CURRENT_ZIP_INVALID") from exc
    require(not offending, "CURRENT_ZIP_CONTAINS_DS_STORE")
    return len(members)


def validate_residue_paths(paths: Iterable[Path]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    seen: set[str] = set()
    for raw_path in paths:
        path = Path(raw_path)
        key = str(path)
        require(key not in seen, "RESIDUE_DUPLICATE_PATH")
        seen.add(key)
        try:
            metadata = path.lstat()
        except FileNotFoundError as exc:
            raise GateBlocked("RESIDUE_PATH_MISSING") from exc
        require(not stat.S_ISLNK(metadata.st_mode), "RESIDUE_SYMLINK_BLOCK")
        require(stat.S_ISREG(metadata.st_mode), "RESIDUE_NOT_REGULAR_FILE")
        require(path.name == TOLERATED_NAME, "RESIDUE_NOT_DS_STORE")
        rows.append(
            {
                "path": str(path),
                "size": metadata.st_size,
                "inode": metadata.st_ino,
                "sha256": sha256_file(path),
            }
        )
    return rows


def evaluate(
    residue_paths: Iterable[Path],
    *,
    contract_path: Path,
    contract_sha256: str,
    zip_path: Path,
) -> dict[str, object]:
    """Evaluate without mutation; raises GateBlocked for every non-tolerated state."""
    paths = list(residue_paths)
    load_bound_contract(contract_path, contract_sha256)
    zip_member_count = validate_zip_exclusion(zip_path)
    rows = validate_residue_paths(paths)
    return {
        "schema": SCHEMA,
        "ok": True,
        "status": "zero-residue" if not rows else "tolerated-warning",
        "warning_code": None if not rows else "PACKAGE_EXCLUDED_DS_STORE_TOLERATED",
        "residue_count": len(rows),
        "residue": rows,
        "package_contract_path": str(contract_path),
        "package_contract_sha256": contract_sha256,
        "current_zip_path": str(zip_path),
        "current_zip_sha256": sha256_file(zip_path),
        "current_zip_member_count": zip_member_count,
        "package_exclusion_proven": True,
        "cleaner_report_contract_preserved": True,
        "p0_receipt_contract_preserved": True,
        "cleanup_authority": False,
        "mutation_authority": False,
        "mutation_performed": False,
    }


def render_result(result: dict[str, object]) -> str:
    return json.dumps(result, ensure_ascii=False, sort_keys=True)

