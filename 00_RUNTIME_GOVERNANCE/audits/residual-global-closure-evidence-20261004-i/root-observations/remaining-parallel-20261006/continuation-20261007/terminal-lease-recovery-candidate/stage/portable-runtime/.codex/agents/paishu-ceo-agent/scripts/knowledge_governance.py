#!/usr/bin/env python3
"""Read-only local and vector knowledge governance for PAISHU CEO Agent."""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import ipaddress
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


SCHEMA = "paishu-ceo-agent/knowledge-governance-audit-v1"
MARKER_SCHEMA = "paishu/local-knowledge-root-v1"
MARKER_NAME = ".paishu-knowledge-root.json"
SHA_RE = re.compile(r"^sha256:[a-f0-9]{64}$")
TOP_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s*(.*))?$")
ROOT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
COLLECTION_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
REQUIRED_METADATA = ("id", "owner", "status", "access_tier", "last_reviewed", "source_ref")
IGNORED_SCAN_PARTS = {
    ".git",
    ".pytest_cache",
    ".venv",
    "__pycache__",
    "node_modules",
    "portable-runtime",
    "PAISHU-Codex-Current",
    "output",
    "dist",
    "build",
}
IGNORED_FILE_PARTS = {".DS_Store", "__pycache__", ".git", ".pytest_cache"}
IGNORED_SUFFIXES = {".pyc", ".pyo", ".swp"}
DEFAULT_ENV_FILE = (
    Path.home()
    / "Library/Application Support/PAISHU/knowledge-service/config/.env"
)


class GovernanceError(RuntimeError):
    """Invalid audit configuration or unavailable required evidence."""


def reject_constant(value: str) -> None:
    raise GovernanceError(f"non-finite JSON constant is forbidden: {value}")


def strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise GovernanceError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=strict_object,
            parse_constant=reject_constant,
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise GovernanceError(f"cannot read JSON {path.name}: {exc}") from exc


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def sha256_tree(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(candidate for candidate in root.rglob("*") if candidate.is_file()):
        relative = path.relative_to(root)
        if any(part in IGNORED_FILE_PARTS for part in relative.parts):
            continue
        if path.suffix.lower() in IGNORED_SUFFIXES:
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


def relative_display(path: Path, project: Path) -> str:
    try:
        return path.relative_to(project).as_posix()
    except ValueError:
        return f"external:{sha256_bytes(str(path).encode('utf-8'))[7:23]}"


def unquote_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def top_level_yaml(path: Path) -> tuple[dict[str, str], dict[str, list[str]]]:
    scalars: dict[str, str] = {}
    lists: dict[str, list[str]] = {}
    active_list: str | None = None
    lines = path.read_text(encoding="utf-8").splitlines()
    # Markdown-first documents may preserve a complete legacy Markdown body,
    # including a second historical frontmatter block. Only the leading
    # document frontmatter is metadata; scanning the body would overwrite the
    # governed source_ref/id with historical embedded values.
    if path.suffix.lower() == ".md" and lines and lines[0].strip() == "---":
        try:
            end = next(index for index, value in enumerate(lines[1:], 1)
                       if value.strip() == "---")
        except StopIteration:
            end = len(lines)
        lines = lines[1:end]
    for raw in lines:
        match = TOP_KEY_RE.match(raw)
        if match:
            key, value = match.groups()
            parsed = unquote_scalar(value or "")
            scalars[key] = parsed
            active_list = key if not parsed else None
            if active_list:
                lists.setdefault(key, [])
            continue
        if active_list and raw.startswith("  - "):
            lists[active_list].append(unquote_scalar(raw[4:]))
        elif raw and not raw.startswith((" ", "#")):
            active_list = None
    return scalars, lists


def clean_relative(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise GovernanceError(f"{label} must be a non-empty relative path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise GovernanceError(f"{label} must stay inside its knowledge root")
    return path.as_posix()


def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def ignored_scan_path(path: Path, project: Path) -> bool:
    try:
        relative = path.relative_to(project)
    except ValueError:
        return True
    if any(part in IGNORED_SCAN_PARTS for part in relative.parts):
        return True
    return relative.parts[:2] in {
        ("00_RUNTIME_GOVERNANCE", "audits"),
        ("00_RUNTIME_GOVERNANCE", "evolution"),
    }


def matches_exclude(relative: str, patterns: Iterable[str]) -> bool:
    for pattern in patterns:
        if fnmatch.fnmatch(relative, pattern):
            return True
        if pattern.endswith("/**") and relative.startswith(pattern[:-3].rstrip("/") + "/"):
            return True
    return False


def finding(
    code: str,
    message: str,
    *,
    severity: str = "high",
    action_class: str = "A3",
    root_id: str | None = None,
    projection_id: str | None = None,
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "code": code,
        "severity": severity,
        "action_class": action_class,
        "message": message,
    }
    if root_id:
        row["root_id"] = root_id
    if projection_id:
        row["projection_id"] = projection_id
    if evidence:
        row["evidence"] = evidence
    return row


def validate_marker(path: Path, project: Path) -> dict[str, Any]:
    value = load_json(path)
    if not isinstance(value, dict):
        raise GovernanceError("knowledge marker must be an object")
    if value.get("schema_version") != MARKER_SCHEMA:
        raise GovernanceError("knowledge marker schema mismatch")
    root_id = value.get("id")
    if not isinstance(root_id, str) or not ROOT_ID_RE.fullmatch(root_id):
        raise GovernanceError("knowledge marker id is invalid")
    globs = value.get("metadata_globs", ["**/metadata.yml", "**/metadata.yaml"])
    excludes = value.get("exclude_globs", [])
    if not isinstance(globs, list) or not globs:
        raise GovernanceError("metadata_globs must be a non-empty list")
    if not isinstance(excludes, list):
        raise GovernanceError("exclude_globs must be a list")
    for index, pattern in enumerate([*globs, *excludes]):
        clean_relative(pattern, f"marker glob[{index}]")
    projections = value.get("vector_projections", [])
    if not isinstance(projections, list):
        raise GovernanceError("vector_projections must be a list")
    projection_ids: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, projection in enumerate(projections):
        if not isinstance(projection, dict):
            raise GovernanceError(f"vector_projections[{index}] must be an object")
        projection_id = projection.get("id")
        collection = projection.get("collection")
        if not isinstance(projection_id, str) or not ROOT_ID_RE.fullmatch(projection_id):
            raise GovernanceError(f"vector_projections[{index}] id is invalid")
        if projection_id in projection_ids:
            raise GovernanceError(f"duplicate projection id: {projection_id}")
        projection_ids.add(projection_id)
        if not isinstance(collection, str) or not COLLECTION_RE.fullmatch(collection):
            raise GovernanceError(f"{projection_id} collection is invalid")
        audit_manifest = projection.get("audit_manifest")
        if audit_manifest is not None:
            audit_manifest = clean_relative(
                audit_manifest,
                f"{projection_id}.audit_manifest",
            )
        normalized.append(
            {
                "id": projection_id,
                "collection": collection,
                "publish_root": clean_relative(projection.get("publish_root"), f"{projection_id}.publish_root"),
                "manifest": clean_relative(projection.get("manifest"), f"{projection_id}.manifest"),
                "audit_manifest": audit_manifest,
                "service_url": projection.get("service_url", "http://127.0.0.1:8765"),
                "service_required": projection.get("service_required", True) is not False,
                "sole_active_collection": projection.get("sole_active_collection", True) is not False,
                "owner": projection.get("owner", "PAISHU Knowledge Steward"),
                "access_tier": projection.get("access_tier", "internal"),
                "status": projection.get("status", "active"),
                "language": projection.get("language", "zh-CN"),
            }
        )
    root = path.parent.resolve()
    if path.is_symlink() or not root.is_dir() or root.is_symlink() or not inside(root, project):
        raise GovernanceError("knowledge marker must belong to a non-symlink project directory")
    return {
        "id": root_id,
        "root": root,
        "path": relative_display(root, project),
        "metadata_globs": globs,
        "exclude_globs": excludes,
        "vector_projections": normalized,
    }


def project_files_named(project: Path, names: set[str]) -> list[Path]:
    """Find scan inputs without entering already-excluded directory subtrees."""
    matches: list[Path] = []

    def raise_walk_error(error: OSError) -> None:
        raise error

    for directory, directories, files in os.walk(
        project, followlinks=False, onerror=raise_walk_error,
    ):
        current = Path(directory)
        directories[:] = sorted(
            name for name in directories
            if not ignored_scan_path(current / name, project)
        )
        matches.extend(
            current / name for name in files
            if name in names and not ignored_scan_path(current / name, project)
        )
    return sorted(matches)


def discover_roots(project: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    roots: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    ids: set[str] = set()
    for marker in project_files_named(project, {MARKER_NAME}):
        if ignored_scan_path(marker, project):
            continue
        try:
            root = validate_marker(marker, project)
            if root["id"] in ids:
                findings.append(
                    finding(
                        "KG-DUPLICATE-ROOT-ID",
                        "Two registered knowledge roots use the same id.",
                        root_id=root["id"],
                    )
                )
                continue
            ids.add(root["id"])
            roots.append(root)
        except GovernanceError as exc:
            findings.append(
                finding(
                    "KG-MARKER-INVALID",
                    str(exc),
                    evidence={"marker": relative_display(marker, project)},
                )
            )
    if not roots:
        findings.append(
            finding(
                "KG-NO-REGISTERED-ROOT",
                f"No {MARKER_NAME} knowledge root is registered.",
            )
        )
    return roots, findings


def metadata_paths(root: dict[str, Any]) -> list[Path]:
    paths: set[Path] = set()
    for pattern in root["metadata_globs"]:
        for path in root["root"].glob(pattern):
            if not path.is_file() or path.is_symlink():
                continue
            relative = path.relative_to(root["root"]).as_posix()
            if matches_exclude(relative, root["exclude_globs"]):
                continue
            paths.add(path)
    return sorted(paths)


def source_refs(scalars: dict[str, str], lists: dict[str, list[str]]) -> list[str]:
    values = list(lists.get("source_ref") or [])
    if scalars.get("source_ref"):
        values.extend(item.strip() for item in scalars["source_ref"].split(";") if item.strip())
    return values


def source_exists(metadata: Path, root: Path, reference: str) -> bool:
    candidate = metadata.parent
    while candidate == root or root in candidate.parents:
        if (candidate / reference).exists():
            return True
        if candidate == root:
            break
        candidate = candidate.parent
    return False


def audit_metadata(
    root: dict[str, Any],
    project: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for path in metadata_paths(root):
        scalars, lists = top_level_yaml(path)
        missing = [key for key in REQUIRED_METADATA if not scalars.get(key) and not lists.get(key)]
        if not scalars.get("title") and not scalars.get("name"):
            missing.append("title|name")
        refs = source_refs(scalars, lists)
        missing_sources = [ref for ref in refs if not source_exists(path, root["root"], ref)]
        display = relative_display(path, project)
        if missing:
            findings.append(
                finding(
                    "KG-METADATA-MISSING",
                    "Knowledge metadata is missing required fields.",
                    root_id=root["id"],
                    evidence={"path": display, "fields": sorted(missing)},
                )
            )
        if missing_sources:
            findings.append(
                finding(
                    "KG-SOURCE-REF-MISSING",
                    "Knowledge metadata references missing source files.",
                    root_id=root["id"],
                    evidence={"path": display, "missing_count": len(missing_sources)},
                )
            )
        records.append(
            {
                "path": display,
                "id": scalars.get("id"),
                "access_tier": scalars.get("access_tier"),
                "complete": not missing and not missing_sources,
            }
        )
    return records, findings


def find_unregistered_candidates(
    project: Path,
    roots: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    registered = [root["root"] for root in roots]
    candidates: set[str] = set()
    for path in project_files_named(project, {"metadata.yml", "metadata.yaml"}):
        if any(inside(path, root) for root in registered):
            continue
        candidates.add(relative_display(path.parent, project))
    if candidates:
        findings.append(
            finding(
                "KG-UNREGISTERED-CANDIDATE",
                "Metadata-bearing knowledge candidates exist outside registered roots.",
                action_class="A3",
                evidence={"candidate_count": len(candidates), "candidate_parents": sorted(candidates)[:20]},
            )
        )
    return findings


def read_manifest_entries(manifest: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    in_included = False
    for raw in manifest.read_text(encoding="utf-8").splitlines():
        if raw == "included:":
            in_included = True
            continue
        if in_included and raw == "excluded:":
            if current:
                entries.append(current)
            break
        if not in_included:
            continue
        if raw.startswith("- file: "):
            if current:
                entries.append(current)
            current = {"file": unquote_scalar(raw[len("- file: ") :])}
            continue
        if current and raw.startswith("  "):
            match = TOP_KEY_RE.match(raw[2:])
            if match:
                key, value = match.groups()
                current[key] = unquote_scalar(value or "")
    if in_included and current and (not entries or entries[-1] is not current):
        entries.append(current)
    return entries


def normalized_content_hash(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt"}:
        content = path.read_text(encoding="utf-8", errors="replace").strip()
    elif suffix == ".json":
        content = json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False, indent=2).strip()
    elif suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            content = "\n".join(json.dumps(row, ensure_ascii=False) for row in csv.DictReader(handle)).strip()
    else:
        raise GovernanceError(f"unsupported deterministic vector source extension: {suffix or '<none>'}")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def audit_explicit_manifest(
    root: dict[str, Any],
    projection: dict[str, Any],
) -> tuple[dict[str, str], list[dict[str, Any]], int]:
    """Audit stable external IDs against canonical Markdown bytes.

    This manifest is an audit-only view of the current vector projection.  It
    does not replace the historical publish manifest or authorize ingestion.
    """
    relative_manifest = projection.get("audit_manifest")
    try:
        relative_manifest = clean_relative(relative_manifest, "projection audit_manifest")
    except GovernanceError as exc:
        return {}, [finding(
            "KG-AUDIT-MANIFEST-PATH-INVALID",
            str(exc),
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0
    manifest = (root["root"] / relative_manifest).resolve()
    if not inside(manifest, root["root"]):
        return {}, [finding(
            "KG-AUDIT-MANIFEST-PATH-ESCAPE",
            "The audit manifest leaves the registered root.",
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0
    if not manifest.is_file() or manifest.is_symlink():
        return {}, [finding(
            "KG-AUDIT-MANIFEST-MISSING",
            "The explicit vector audit manifest is missing.",
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0
    try:
        payload = load_json(manifest)
    except GovernanceError as exc:
        return {}, [finding(
            "KG-AUDIT-MANIFEST-INVALID",
            str(exc),
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0
    if not isinstance(payload, dict) or payload.get("schema_version") != "paishu/vector-audit-manifest-v1":
        return {}, [finding(
            "KG-AUDIT-MANIFEST-INVALID",
            "The explicit vector audit manifest schema is invalid.",
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0
    documents = payload.get("documents")
    if (
        payload.get("collection") != projection["collection"]
        or payload.get("owner") != projection.get("owner", "PAISHU")
        or payload.get("access_tier") != projection.get("access_tier", "internal")
        or not isinstance(documents, list)
        or isinstance(payload.get("document_count"), bool)
        or payload.get("document_count") != len(documents or [])
    ):
        return {}, [finding(
            "KG-AUDIT-MANIFEST-INVALID",
            "The explicit vector audit manifest header is inconsistent with the projection.",
            root_id=root["id"],
            projection_id=projection["id"],
        )], 0

    findings: list[dict[str, Any]] = []
    content_hashes: dict[str, str] = {}
    seen_external_ids: set[str] = set()
    seen_knowledge_ids: set[str] = set()
    seen_documents: set[str] = set()
    for entry in documents:
        if not isinstance(entry, dict):
            findings.append(finding(
                "KG-AUDIT-MANIFEST-ENTRY-INVALID",
                "An explicit vector audit manifest entry is not an object.",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        external_id = entry.get("external_id")
        knowledge_id = entry.get("knowledge_id")
        canonical_value = entry.get("canonical_document")
        expected_hash = entry.get("sha256")
        if (
            not isinstance(external_id, str)
            or not external_id
            or Path(external_id).name != external_id
            or Path(external_id).suffix.lower() != ".md"
            or not isinstance(knowledge_id, str)
            or not knowledge_id
            or not isinstance(canonical_value, str)
            or not canonical_value
            or entry.get("status") != "active"
            or entry.get("access_tier") != projection.get("access_tier", "internal")
            or not SHA_RE.fullmatch(expected_hash or "")
        ):
            findings.append(finding(
                "KG-AUDIT-MANIFEST-ENTRY-INVALID",
                "An explicit vector audit manifest entry has invalid identity or governance fields.",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        if (
            external_id in seen_external_ids
            or knowledge_id in seen_knowledge_ids
            or canonical_value in seen_documents
        ):
            findings.append(finding(
                "KG-AUDIT-MANIFEST-DUPLICATE",
                "The explicit vector audit manifest contains a duplicate identity or canonical path.",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        seen_external_ids.add(external_id)
        seen_knowledge_ids.add(knowledge_id)
        seen_documents.add(canonical_value)
        try:
            relative_document = clean_relative(canonical_value, "canonical_document")
        except GovernanceError as exc:
            findings.append(finding(
                "KG-AUDIT-DOCUMENT-PATH-INVALID",
                str(exc),
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        relative_path = Path(relative_document)
        canonical_candidate = root["root"] / relative_path
        canonical = canonical_candidate.resolve()
        if not inside(canonical, root["root"]):
            findings.append(finding(
                "KG-AUDIT-DOCUMENT-PATH-ESCAPE",
                "A canonical knowledge document leaves the registered root.",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        if (
            canonical.suffix.lower() != ".md"
            or not canonical.is_file()
            or any(
                (root["root"] / Path(*relative_path.parts[:index])).is_symlink()
                for index in range(1, len(relative_path.parts) + 1)
            )
        ):
            findings.append(finding(
                "KG-AUDIT-DOCUMENT-MISSING",
                "A canonical Markdown knowledge document is missing or is a symlink.",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        actual_hash = sha256_file(canonical)
        if actual_hash != expected_hash:
            findings.append(finding(
                "KG-AUDIT-DOCUMENT-HASH-MISMATCH",
                "A canonical knowledge document hash does not match the audit manifest.",
                action_class="A2",
                root_id=root["id"],
                projection_id=projection["id"],
            ))
            continue
        content_hashes[external_id] = actual_hash.removeprefix("sha256:")
    return content_hashes, findings, len(documents)


def audit_manifest(
    root: dict[str, Any],
    projection: dict[str, Any],
    project: Path,
) -> tuple[dict[str, str], list[dict[str, Any]], int]:
    if projection.get("audit_manifest"):
        return audit_explicit_manifest(root, projection)
    findings: list[dict[str, Any]] = []
    publish_root = (root["root"] / projection["publish_root"]).resolve()
    manifest = (root["root"] / projection["manifest"]).resolve()
    if not inside(publish_root, root["root"]) or not inside(manifest, root["root"]):
        return {}, [finding("KG-PROJECTION-PATH-ESCAPE", "Projection paths leave the registered root.", root_id=root["id"], projection_id=projection["id"])], 0
    if not publish_root.is_dir() or publish_root.is_symlink():
        return {}, [finding("KG-PUBLISH-ROOT-MISSING", "Vector publish root is missing.", root_id=root["id"], projection_id=projection["id"])], 0
    if not manifest.is_file() or manifest.is_symlink():
        return {}, [finding("KG-PUBLISH-MANIFEST-MISSING", "Vector publish manifest is missing.", root_id=root["id"], projection_id=projection["id"])], 0
    entries = read_manifest_entries(manifest)
    seen: set[str] = set()
    content_hashes: dict[str, str] = {}
    for entry in entries:
        filename = entry.get("file", "")
        if not filename or filename in seen:
            findings.append(finding("KG-PUBLISH-DUPLICATE", "Publish manifest has a missing or duplicate file.", root_id=root["id"], projection_id=projection["id"]))
            continue
        seen.add(filename)
        try:
            relative_file = clean_relative(filename, "manifest file")
            relative_source = clean_relative(entry.get("source_asset"), "manifest source_asset")
        except GovernanceError as exc:
            findings.append(finding("KG-PUBLISH-PATH-INVALID", str(exc), root_id=root["id"], projection_id=projection["id"]))
            continue
        publish = (publish_root / relative_file).resolve()
        source = (root["root"] / relative_source).resolve()
        if not inside(publish, publish_root) or not inside(source, root["root"]):
            findings.append(finding("KG-PUBLISH-PATH-ESCAPE", "Manifest target leaves its governed root.", root_id=root["id"], projection_id=projection["id"]))
            continue
        if not SHA_RE.fullmatch(entry.get("publish_sha256", "")):
            findings.append(finding("KG-PUBLISH-HASH-INVALID", "Publish hash is missing or invalid.", root_id=root["id"], projection_id=projection["id"]))
        if not publish.is_file() or publish.is_symlink():
            findings.append(finding("KG-PUBLISH-FILE-MISSING", "A manifest publish file is missing.", root_id=root["id"], projection_id=projection["id"]))
        elif entry.get("publish_sha256") != sha256_file(publish):
            findings.append(finding("KG-PUBLISH-HASH-MISMATCH", "A publish file hash does not match the manifest.", action_class="A2", root_id=root["id"], projection_id=projection["id"]))
        else:
            try:
                content_hashes[(Path(projection["publish_root"]) / relative_file).as_posix()] = normalized_content_hash(publish)
            except (GovernanceError, OSError, UnicodeError, json.JSONDecodeError) as exc:
                findings.append(finding("KG-VECTOR-HASH-UNSUPPORTED", str(exc), root_id=root["id"], projection_id=projection["id"]))
        if not SHA_RE.fullmatch(entry.get("source_asset_sha256", "")):
            findings.append(finding("KG-SOURCE-HASH-INVALID", "Source asset hash is missing or invalid.", root_id=root["id"], projection_id=projection["id"]))
        if not source.is_dir() or source.is_symlink():
            findings.append(finding("KG-SOURCE-ASSET-MISSING", "A manifest source asset is missing.", root_id=root["id"], projection_id=projection["id"]))
        elif entry.get("source_asset_sha256") != sha256_tree(source):
            findings.append(finding("KG-SOURCE-HASH-MISMATCH", "A source asset hash does not match the manifest.", action_class="A2", root_id=root["id"], projection_id=projection["id"]))
    return content_hashes, findings, len(entries)


def loopback_service_url(value: Any) -> str:
    if not isinstance(value, str):
        raise GovernanceError("service_url must be a string")
    parsed = urlparse(value)
    if parsed.scheme != "http" or not parsed.hostname or parsed.username or parsed.password:
        raise GovernanceError("service_url must be an unauthenticated http loopback URL")
    host = parsed.hostname.casefold()
    allowed = host == "localhost"
    if not allowed:
        try:
            allowed = ipaddress.ip_address(host).is_loopback
        except ValueError:
            allowed = False
    if not allowed or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        raise GovernanceError("service_url must resolve only to a loopback origin")
    return value.rstrip("/")


class _LoopbackRedirectHandler(HTTPRedirectHandler):
    def redirect_request(
        self,
        req: Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> Request | None:
        parsed = urlparse(newurl)
        loopback_service_url(f"{parsed.scheme}://{parsed.netloc}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def dotenv_token(path: Path | None) -> str:
    token = os.environ.get("KNOWLEDGE_SERVICE_API_TOKEN", "")
    if token:
        return token
    target = path or DEFAULT_ENV_FILE
    try:
        lines = target.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise GovernanceError("knowledge service credential file is unavailable") from exc
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "KNOWLEDGE_SERVICE_API_TOKEN":
            return unquote_scalar(value.strip())
    raise GovernanceError("knowledge service API token is unavailable")


def request_json(base: str, path: str, token: str | None, timeout: float) -> Any:
    base = loopback_service_url(base)
    headers = {"Accept": "application/json"}
    if token:
        headers["X-PAISHU-KB-Token"] = token
    request = Request(base + path, headers=headers)
    opener = build_opener(ProxyHandler({}), _LoopbackRedirectHandler())
    try:
        with opener.open(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise GovernanceError(f"knowledge service returned HTTP {exc.code}") from exc
    except (URLError, TimeoutError, OSError, json.JSONDecodeError, UnicodeError) as exc:
        raise GovernanceError("knowledge service evidence is unavailable") from exc


def live_snapshot(base: str, collection: str, env_file: Path | None, timeout: float) -> dict[str, Any]:
    token = dotenv_token(env_file)
    return {
        "health": request_json(base, "/health", None, timeout),
        "collections": request_json(base, "/v1/collections", token, timeout),
        "dashboard": request_json(base, "/v1/dashboard", token, timeout),
        "manifests": {
            collection: request_json(
                base,
                f"/v1/documents/manifest?collection_slug={quote(collection)}",
                token,
                timeout,
            )
        },
    }


def external_id_state(
    external_id: str,
    documents: list[dict[str, Any]],
) -> bool | None:
    direct = [row for row in documents if row.get("external_id") == external_id]
    if len(direct) == 1 and isinstance(direct[0].get("enabled"), bool):
        return direct[0]["enabled"]
    suffix = "/" + external_id.lstrip("/")
    matches = []
    for row in documents:
        source_uri = row.get("source_uri")
        if isinstance(source_uri, str) and unquote(urlparse(source_uri).path).endswith(suffix):
            matches.append(row)
    if len(matches) == 1 and isinstance(matches[0].get("enabled"), bool):
        return matches[0]["enabled"]
    match_states = [row.get("enabled") for row in matches if isinstance(row.get("enabled"), bool)]
    if matches and len(match_states) == len(matches) and len(set(match_states)) == 1:
        return match_states[0]
    return None


def document_matches_external_id(row: dict[str, Any], external_id: str) -> bool:
    if row.get("external_id") == external_id:
        return True
    source_uri = row.get("source_uri")
    if not isinstance(source_uri, str):
        return False
    suffix = "/" + external_id.lstrip("/")
    return unquote(urlparse(source_uri).path).endswith(suffix)


def unresolved_dashboard_states(
    documents: list[dict[str, Any]],
    external_ids: set[str],
) -> list[bool]:
    states: list[bool] = []
    for row in documents:
        if any(document_matches_external_id(row, external_id) for external_id in external_ids):
            continue
        enabled = row.get("enabled")
        if isinstance(enabled, bool):
            states.append(enabled)
    return states


def audit_vector(
    root: dict[str, Any],
    projection: dict[str, Any],
    source_hashes: dict[str, str],
    snapshot: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    findings: list[dict[str, Any]] = []
    repair_plan: list[dict[str, Any]] = []
    projection_id = projection["id"]
    collection = projection["collection"]
    health = snapshot.get("health")
    collections_payload = snapshot.get("collections")
    dashboard = snapshot.get("dashboard")
    manifests = snapshot.get("manifests")
    if not isinstance(health, dict) or health.get("status") != "ok":
        findings.append(finding("KG-VECTOR-HEALTH-FAILED", "Vector knowledge service health is not ok.", action_class="A4", root_id=root["id"], projection_id=projection_id))
    collections = collections_payload.get("collections") if isinstance(collections_payload, dict) else None
    if not isinstance(collections, list):
        collections = []
    slugs = sorted(row.get("slug") for row in collections if isinstance(row, dict) and isinstance(row.get("slug"), str))
    collection_ok = collection in slugs and (not projection["sole_active_collection"] or slugs == [collection])
    if not collection_ok:
        findings.append(
            finding(
                "KG-VECTOR-COLLECTION-DRIFT",
                "The configured vector collection is missing or is not the sole active collection.",
                action_class="A4",
                root_id=root["id"],
                projection_id=projection_id,
                evidence={"expected": collection, "active_collections": slugs},
            )
        )
    manifest_payload = manifests.get(collection) if isinstance(manifests, dict) else None
    database_hashes = manifest_payload.get("content_hashes") if isinstance(manifest_payload, dict) else None
    if not isinstance(database_hashes, dict):
        database_hashes = {}
    database_hashes = {str(key): str(value) for key, value in database_hashes.items()}
    missing = sorted(set(source_hashes).difference(database_hashes))
    changed = sorted(key for key in set(source_hashes).intersection(database_hashes) if source_hashes[key] != database_hashes[key])
    extras = sorted(set(database_hashes).difference(source_hashes))
    documents = dashboard.get("documents") if isinstance(dashboard, dict) else None
    if not isinstance(documents, list):
        documents = []
    disabled_extras: list[str] = []
    enabled_extras: list[str] = []
    unknown_extras: list[str] = []
    for external_id in extras:
        state = external_id_state(external_id, [row for row in documents if isinstance(row, dict)])
        if state is False:
            disabled_extras.append(external_id)
        elif state is True:
            enabled_extras.append(external_id)
        else:
            unknown_extras.append(external_id)
    if unknown_extras:
        unresolved_states = unresolved_dashboard_states(
            [row for row in documents if isinstance(row, dict)],
            set(database_hashes),
        )
        if len(unresolved_states) == len(unknown_extras) and all(state is False for state in unresolved_states):
            disabled_extras.extend(unknown_extras)
            unknown_extras = []
        elif len(unresolved_states) == len(unknown_extras) and all(state is True for state in unresolved_states):
            enabled_extras.extend(unknown_extras)
            unknown_extras = []
    if missing or changed:
        findings.append(
            finding(
                "KG-VECTOR-CONTENT-DRIFT",
                "Vector documents do not match the current governed publish source.",
                action_class="A4",
                root_id=root["id"],
                projection_id=projection_id,
                evidence={"missing_documents": len(missing), "changed_documents": len(changed)},
            )
        )
        repair_plan.append(
            {
                "id": f"VECTOR-SYNC-{root['id']}-{projection_id}",
                "action_class": "A4",
                "approval_required": True,
                "operation": "reingest-governed-source",
                "root_id": root["id"],
                "projection_id": projection_id,
                "collection": collection,
                "source_document_count": len(source_hashes),
                "source_manifest_digest": sha256_bytes(canonical_json(source_hashes)),
                "database_manifest_digest": sha256_bytes(canonical_json(database_hashes)),
                "missing_documents": len(missing),
                "changed_documents": len(changed),
                "retain_disabled_extras": True,
                "required_preconditions": [
                    "exact source-root realpath and pre-hash binding",
                    "fresh PostgreSQL dump with pg_restore --list validation",
                    "same-collection post-ingest parity audit",
                ],
                "forbidden_operations": [
                    "delete_document",
                    "enable_document",
                    "disable_document",
                    "create_collection",
                    "delete_collection",
                ],
            }
        )
    if enabled_extras:
        findings.append(
            finding(
                "KG-VECTOR-ENABLED-EXTRA",
                "Database-only vector documents remain enabled for retrieval.",
                action_class="A4",
                root_id=root["id"],
                projection_id=projection_id,
                evidence={"enabled_extra_count": len(enabled_extras)},
            )
        )
    if unknown_extras:
        findings.append(
            finding(
                "KG-VECTOR-EXTRA-STATE-UNKNOWN",
                "Database-only vector document state cannot be proven.",
                action_class="A4",
                root_id=root["id"],
                projection_id=projection_id,
                evidence={"unknown_extra_count": len(unknown_extras)},
            )
        )
    if missing or changed or enabled_extras or unknown_extras or not collection_ok:
        status = "drifted"
    elif disabled_extras:
        status = "synced_with_disabled_extras"
    else:
        status = "synced"
    result = {
        "root_id": root["id"],
        "projection_id": projection_id,
        "collection": collection,
        "status": status,
        "source_documents": len(source_hashes),
        "database_documents": len(database_hashes),
        "missing_documents": len(missing),
        "changed_documents": len(changed),
        "disabled_extras": len(disabled_extras),
        "enabled_extras": len(enabled_extras),
        "unknown_extras": len(unknown_extras),
    }
    return result, findings, repair_plan


def audit(args: argparse.Namespace) -> dict[str, Any]:
    project = args.project_root.expanduser().resolve()
    if not project.is_dir() or project.is_symlink():
        raise GovernanceError("project root must be a non-symlink directory")
    roots, findings = discover_roots(project)
    findings.extend(find_unregistered_candidates(project, roots))
    root_rows: list[dict[str, Any]] = []
    all_metadata: list[dict[str, Any]] = []
    vector_rows: list[dict[str, Any]] = []
    repair_plan: list[dict[str, Any]] = []
    publish_total = 0
    supplied_snapshot = load_json(args.vector_snapshot) if args.vector_snapshot else None
    if supplied_snapshot is not None and not isinstance(supplied_snapshot, dict):
        raise GovernanceError("vector snapshot must be an object")
    for root in roots:
        metadata, metadata_findings = audit_metadata(root, project)
        findings.extend(metadata_findings)
        all_metadata.extend(metadata)
        id_owners: dict[str, list[str]] = {}
        for record in metadata:
            if record.get("id"):
                id_owners.setdefault(record["id"], []).append(record["path"])
        for knowledge_id, paths in sorted(id_owners.items()):
            if len(paths) > 1:
                findings.append(
                    finding(
                        "KG-METADATA-DUPLICATE-ID",
                        "A knowledge metadata id is duplicated inside one registered root.",
                        root_id=root["id"],
                        evidence={"id": knowledge_id, "record_count": len(paths)},
                    )
                )
        projection_rows: list[dict[str, Any]] = []
        for projection in root["vector_projections"]:
            source_hashes, manifest_findings, manifest_count = audit_manifest(root, projection, project)
            findings.extend(manifest_findings)
            publish_total += manifest_count
            projection_row: dict[str, Any] = {
                "id": projection["id"],
                "collection": projection["collection"],
                "publish_records": manifest_count,
                "source_manifest_digest": sha256_bytes(canonical_json(source_hashes)),
            }
            projection_rows.append(projection_row)
            if args.service_mode == "off":
                vector_rows.append(
                    {
                        "root_id": root["id"],
                        "projection_id": projection["id"],
                        "collection": projection["collection"],
                        "status": "not_checked",
                        "source_documents": len(source_hashes),
                        "database_documents": 0,
                        "missing_documents": 0,
                        "changed_documents": 0,
                        "disabled_extras": 0,
                        "enabled_extras": 0,
                        "unknown_extras": 0,
                    }
                )
                continue
            try:
                base = loopback_service_url(projection["service_url"])
            except GovernanceError as exc:
                findings.append(finding("KG-SERVICE-NON-LOOPBACK", str(exc), action_class="A4", root_id=root["id"], projection_id=projection["id"]))
                continue
            should_check = args.service_mode == "required" or projection["service_required"]
            if not should_check:
                continue
            try:
                snapshot = supplied_snapshot or live_snapshot(base, projection["collection"], args.env_file, args.timeout)
                vector_row, vector_findings, vector_repairs = audit_vector(root, projection, source_hashes, snapshot)
                vector_rows.append(vector_row)
                findings.extend(vector_findings)
                repair_plan.extend(vector_repairs)
            except GovernanceError as exc:
                findings.append(finding("KG-VECTOR-EVIDENCE-UNAVAILABLE", str(exc), action_class="A4", root_id=root["id"], projection_id=projection["id"]))
        root_rows.append(
            {
                "id": root["id"],
                "path": root["path"],
                "metadata_records": len(metadata),
                "metadata_complete": sum(1 for row in metadata if row["complete"]),
                "vector_projections": projection_rows,
            }
        )
    findings.sort(key=lambda row: (row["code"], row.get("root_id", ""), row.get("projection_id", "")))
    result = {
        "schema_version": SCHEMA,
        "ok": not findings,
        "audit_mode": "read_only",
        "summary": {
            "roots_discovered": len(roots),
            "metadata_records": len(all_metadata),
            "metadata_complete": sum(1 for row in all_metadata if row["complete"]),
            "publish_records": publish_total,
            "vector_projections": len(vector_rows),
            "finding_count": len(findings),
            "mutations": 0,
        },
        "roots": root_rows,
        "vector_projections": vector_rows,
        "findings": findings,
        "repair_plan": repair_plan,
    }
    result["evidence_digest"] = sha256_bytes(canonical_json(result))
    return result


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    audit_parser = commands.add_parser("audit")
    audit_parser.add_argument("--project-root", type=Path, required=True)
    audit_parser.add_argument("--service-mode", choices=("auto", "required", "off"), default="auto")
    audit_parser.add_argument("--env-file", type=Path)
    audit_parser.add_argument("--vector-snapshot", type=Path)
    audit_parser.add_argument("--timeout", type=float, default=10.0)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        result = audit(args)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0 if result["ok"] else 1
    except (GovernanceError, OSError, UnicodeError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "schema_version": SCHEMA,
                    "ok": False,
                    "audit_mode": "read_only",
                    "summary": {"mutations": 0},
                    "findings": [
                        finding(
                            "KG-AUDIT-ERROR",
                            str(exc),
                            severity="blocker",
                            action_class="A3",
                        )
                    ],
                    "repair_plan": [],
                },
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
