#!/usr/bin/env python3
"""Freeze an exact, no-delete G15 Portable-to-Live mirror inventory.

This is deliberately a read-only preflight.  It proves the precise current
non-memory differences between the Portable authority and the Live execution
mirror, excludes only derived/runtime-managed files, and rejects symlinks,
unsafe roots, or Live-only files that would require a separately governed
disposition.  It neither applies a mirror nor grants A4 authority.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


SCHEMA = "paishu-ceo-agent/g15-live-mirror-preflight-v2"
EXCLUDED_NAMES = {".git", ".DS_Store", "__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


class PreflightError(RuntimeError):
    """The current derived-surface state cannot support a safe A4 proposal."""


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_root(path: Path, label: str) -> Path:
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise PreflightError(f"{label} is unavailable") from exc
    if (
        not path.is_absolute()
        or path.is_symlink()
        or not resolved.is_dir()
        or resolved.is_symlink()
        or resolved != path
    ):
        raise PreflightError(f"{label} must be an absolute canonical non-symlink directory")
    return resolved


def excluded(relative: Path, group: str) -> bool:
    if any(part in EXCLUDED_NAMES for part in relative.parts):
        return True
    if relative.suffix in EXCLUDED_SUFFIXES:
        return True
    if group == "codex_skills" and relative.parts and relative.parts[0] == ".system":
        return True
    return relative.name == "skill-inventory-snapshot.json"


def regular_files(root: Path, group: str) -> list[Path]:
    """Return every governed source file while rejecting non-excluded symlinks."""
    rows: list[Path] = []

    def visit(directory: Path, relative: Path) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError as exc:
            raise PreflightError(f"{group} inventory is unavailable") from exc
        for entry in entries:
            child_relative = relative / entry.name
            if excluded(child_relative, group):
                continue
            child = Path(entry.path)
            if entry.is_symlink():
                raise PreflightError(f"{group} contains a governed symlink")
            if entry.is_dir(follow_symlinks=False):
                visit(child, child_relative)
            elif entry.is_file(follow_symlinks=False):
                rows.append(child)
            else:
                raise PreflightError(f"{group} contains an unsupported governed entry")

    visit(root, Path())
    return rows


def checked_target(target_root: Path, relative: Path, group: str) -> Path:
    target = Path(os.path.realpath(target_root / relative))
    if target != target_root and target_root not in target.parents:
        raise PreflightError(f"{group} target escaped its root")
    if target.exists() and (target.is_symlink() or not target.is_file()):
        raise PreflightError(f"{group} target is not a regular file")
    parent = target.parent
    while parent != target_root and not parent.exists():
        parent = parent.parent
    if parent == target_root:
        if target_root.is_symlink() or not target_root.is_dir():
            raise PreflightError(f"{group} target root is unsafe")
    elif parent.is_symlink() or not parent.is_dir():
        raise PreflightError(f"{group} target parent is unsafe")
    return target


def inventory_group(
    source_root: Path,
    target_root: Path,
    group: str,
) -> list[dict[str, Any]]:
    source_root = canonical_root(source_root, f"{group} Portable root")
    target_root = canonical_root(target_root, f"{group} Live root")
    rows: list[dict[str, Any]] = []
    for source in regular_files(source_root, group):
        relative = source.relative_to(source_root)
        target = checked_target(target_root, relative, group)
        source_sha256 = sha256_file(source)
        target_pre_sha256 = "missing" if not target.exists() else sha256_file(target)
        if source_sha256 == target_pre_sha256:
            continue
        rows.append({
            "group": group,
            "relative_path": relative.as_posix(),
            "source_realpath": str(source),
            "source_sha256": source_sha256,
            "source_mode": stat.S_IMODE(source.stat(follow_symlinks=False).st_mode),
            "target_realpath": str(target),
            "target_pre_sha256": target_pre_sha256,
            "operation": "atomic-copy-no-delete",
        })
    return rows


def live_only_files(source_root: Path, target_root: Path, group: str) -> list[str]:
    source_root = canonical_root(source_root, f"{group} Portable root")
    target_root = canonical_root(target_root, f"{group} Live root")
    source_relatives = {
        path.relative_to(source_root).as_posix() for path in regular_files(source_root, group)
    }
    rows: list[str] = []
    for target in regular_files(target_root, group):
        relative = target.relative_to(target_root).as_posix()
        if relative not in source_relatives:
            rows.append(relative)
    return rows


def write_new(path: Path, value: Any) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise PreflightError("preflight output must be a new file under an existing directory")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(canonical_json(value))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def build_preflight(groups: list[tuple[str, Path, Path]]) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    group_summary: dict[str, dict[str, int]] = {}
    for name, source_root, target_root in groups:
        rows = inventory_group(source_root, target_root, name)
        only_live = live_only_files(source_root, target_root, name)
        if only_live:
            raise PreflightError(f"{name} has Live-only governed files requiring a separate disposition")
        entries.extend(rows)
        group_summary[name] = {"portable_to_live_target_count": len(rows), "live_only_count": 0}
    entries.sort(key=lambda row: row["target_realpath"])
    body = {
        "schema_version": SCHEMA,
        "operation": "read_only_current_g15_rebind",
        "portable_is_source_authority": True,
        "mutation_authority": False,
        "delete_allowed": False,
        "live_or_current_written": False,
        "derived_cache_excluded": True,
        "groups": group_summary,
        "entry_count": len(entries),
        "entries": entries,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    return {**body, "preflight_sha256": sha256_bytes(canonical_json(body))}

