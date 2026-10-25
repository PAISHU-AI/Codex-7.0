#!/usr/bin/env python3
"""Build a no-content, source-bound preflight for the v4 knowledge projection.

This module deliberately has no service, database, provider, or network client.
It accepts only files named by the current marker's publish manifest and emits
relative path, byte hash, byte size, MIME type, and a deterministic allowlist
digest.  It is a preflight artifact, never an ingest executor.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import mimetypes
from pathlib import Path
from typing import Any, Iterable


SCHEMA = "paishu-ceo-agent/v4-ingest-preflight-v1"
MARKER_SCHEMA = "paishu/local-knowledge-root-v1"
V4_COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"
MARKER_RELATIVE_PATH = "knowledge-retrieval/.paishu-knowledge-root.json"


class PreflightError(RuntimeError):
    """A source-bound preflight condition failed before any external action."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def clean_relative(value: object, field: str) -> Path:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise PreflightError(f"{field} must be a non-empty relative path")
    path = Path(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise PreflightError(f"{field} must be a clean relative path")
    return path


def clean_glob(value: object, field: str) -> str:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise PreflightError(f"{field} must be a non-empty relative glob")
    path = Path(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise PreflightError(f"{field} must be a clean relative glob")
    return value


def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def regular_nonsymlink(path: Path, label: str) -> Path:
    if not path.is_file() or path.is_symlink():
        raise PreflightError(f"{label} must be an existing regular non-symlink file")
    return path.resolve(strict=True)


def load_marker(project_root: Path, marker_relative: str = MARKER_RELATIVE_PATH) -> tuple[dict[str, Any], Path, Path]:
    root = project_root.resolve(strict=True)
    if not root.is_dir() or root.is_symlink():
        raise PreflightError("project root must be a regular non-symlink directory")
    marker_path = root / clean_relative(marker_relative, "marker path")
    marker_real = regular_nonsymlink(marker_path, "marker")
    if not inside(marker_real, root):
        raise PreflightError("marker resolves outside project root")
    try:
        marker = json.loads(marker_real.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PreflightError("marker is not valid JSON") from exc
    if not isinstance(marker, dict) or marker.get("schema_version") != MARKER_SCHEMA:
        raise PreflightError("marker schema mismatch")
    knowledge_root = marker_real.parent.resolve(strict=True)
    if knowledge_root.is_symlink() or not inside(knowledge_root, root):
        raise PreflightError("knowledge root is invalid")
    return marker, marker_real, knowledge_root


def active_v4_projection(marker: dict[str, Any]) -> dict[str, Any]:
    projections = marker.get("vector_projections")
    if not isinstance(projections, list):
        raise PreflightError("marker vector_projections must be a list")
    matches = [
        value for value in projections
        if isinstance(value, dict)
        and value.get("id") == V4_COLLECTION
        and value.get("collection") == V4_COLLECTION
        and value.get("status") == "active"
        and value.get("sole_active_collection") is True
    ]
    if len(matches) != 1:
        raise PreflightError("marker must contain exactly one active sole v4 projection")
    return matches[0]


def parse_manifest(path: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    in_included = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw == "included:":
            in_included = True
            continue
        if not in_included:
            continue
        if raw.startswith("- file:"):
            if current is not None:
                entries.append(current)
            current = {"file": raw.split(":", 1)[1].strip().strip('"')}
            continue
        if current is None or not raw.startswith("  ") or ":" not in raw:
            continue
        key, value = raw.strip().split(":", 1)
        current[key] = value.strip().strip('"')
    if current is not None:
        entries.append(current)
    if not entries:
        raise PreflightError("publish manifest included list must not be empty")
    return entries


def normalized_requested_files(values: Iterable[str] | None) -> list[Path] | None:
    if values is None:
        return None
    result = [clean_relative(value, "requested file") for value in values]
    if not result:
        raise PreflightError("requested file set must not be empty")
    if len({path.as_posix() for path in result}) != len(result):
        raise PreflightError("requested file set contains duplicates")
    return result


def build_preflight(
    project_root: Path,
    *,
    marker_relative: str = MARKER_RELATIVE_PATH,
    requested_files: Iterable[str] | None = None,
) -> dict[str, Any]:
    marker, marker_path, knowledge_root = load_marker(project_root, marker_relative)
    projection = active_v4_projection(marker)
    excludes = marker.get("exclude_globs", [])
    if not isinstance(excludes, list):
        raise PreflightError("marker exclude_globs must be a list")
    excludes = [clean_glob(pattern, f"marker exclude_globs[{index}]") for index, pattern in enumerate(excludes)]
    publish_root_rel = clean_relative(projection.get("publish_root"), "publish_root")
    manifest_rel = clean_relative(projection.get("manifest"), "manifest")
    publish_root = (knowledge_root / publish_root_rel).resolve(strict=True)
    manifest_path = (knowledge_root / manifest_rel)
    if not publish_root.is_dir() or publish_root.is_symlink() or not inside(publish_root, knowledge_root):
        raise PreflightError("publish root must be a non-symlink directory inside the knowledge root")
    manifest_real = regular_nonsymlink(manifest_path, "publish manifest")
    if not inside(manifest_real, knowledge_root):
        raise PreflightError("publish manifest resolves outside the knowledge root")

    manifest_entries = parse_manifest(manifest_real)
    generic_publish_exclusion = publish_root_rel.as_posix() + "/**"
    allowed: dict[str, dict[str, str]] = {}
    for entry in manifest_entries:
        file_rel = clean_relative(entry.get("file"), "manifest file")
        key = file_rel.as_posix()
        if key in allowed:
            raise PreflightError("publish manifest contains a duplicate file")
        allowed[key] = entry
    requested = normalized_requested_files(requested_files)
    selected = sorted(allowed) if requested is None else sorted(path.as_posix() for path in requested)
    if not selected:
        raise PreflightError("source-bound allowlist must not be empty")
    entries: list[dict[str, Any]] = []
    for file_key in selected:
        if file_key not in allowed:
            raise PreflightError("requested file is outside the publish manifest allowlist")
        relative_to_root = (publish_root_rel / file_key).as_posix()
        matching_excludes = [pattern for pattern in excludes if fnmatch.fnmatchcase(relative_to_root, pattern)]
        # The current marker excludes the entire publish root from generic
        # discovery, while this manifest is its explicit bound projection
        # allowlist.  Any more-specific matching exclusion still wins and
        # fails closed, rather than silently expanding the ingest scope.
        if any(pattern != generic_publish_exclusion for pattern in matching_excludes):
            raise PreflightError("manifest file is excluded by marker policy")
        candidate = publish_root / file_key
        candidate_real = regular_nonsymlink(candidate, "manifest file")
        if not inside(candidate_real, publish_root) or not inside(candidate_real, knowledge_root):
            raise PreflightError("manifest file resolves outside the governed publish root")
        expected = allowed[file_key].get("publish_sha256")
        actual = sha256_file(candidate_real)
        if expected != actual:
            raise PreflightError("manifest file hash does not match its allowlisted publish hash")
        mime = mimetypes.guess_type(file_key)[0] or "application/octet-stream"
        entries.append({
            "relative_path": relative_to_root,
            "sha256": actual,
            "size_bytes": candidate_real.stat().st_size,
            "mime_type": mime,
        })
    allowlist_digest = sha256_bytes(canonical_json(entries))
    return {
        "schema_version": SCHEMA,
        "audit_mode": "read_only_preflight",
        "collection": V4_COLLECTION,
        "marker_sha256": sha256_file(marker_path),
        "manifest_sha256": sha256_file(manifest_real),
        "allowlist_digest": allowlist_digest,
        "entry_count": len(entries),
        "entries": entries,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--project-root", type=Path, required=True)
    root.add_argument("--marker", default=MARKER_RELATIVE_PATH)
    root.add_argument("--request-file", action="append")
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        result = build_preflight(args.project_root, marker_relative=args.marker, requested_files=args.request_file)
    except (PreflightError, OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"schema_version": SCHEMA, "ok": False, "error_class": type(exc).__name__, "error_code": "SOURCE_BOUND_PREFLIGHT_FAILED"}, sort_keys=True))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
