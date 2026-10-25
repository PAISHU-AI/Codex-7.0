#!/usr/bin/env python3
"""Create one hash-bound, Portable-only A1 review of same-path conflicts.

This intentionally does not import ``durable_memory_successor_plan`` or
``durable_memory_union``.  It has a separate schema and a narrow evidence-only
surface so it cannot become an alternate reconcile, promotion, or Queue path.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import stat
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA = "paishu-ceo-agent/same-path-conflict-a1-review-v1"
SOURCE_PLAN_SCHEMA = "paishu-ceo-agent/durable-memory-successor-plan-v1"
QUEUE_SCHEMA = "paishu-ceo-agent/control-plane-queue-v1"
CATALOG_SCHEMA = "paishu-ceo-agent/control-plane-task-catalog-v1"
REGISTRY_SCHEMA = "paishu-ceo-agent/internal-capability-registry-v1"
EXPECTED_RECORD_COUNT = 37
EXPECTED_CONFLICT_COUNT = 7
HEADER_WINDOW = 16 * 1024
TAIL_WINDOW = 16 * 1024
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
RAW_SHA256 = re.compile(r"[0-9a-f]{64}")
TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)?")
META_KEYS = (
    "created_at",
    "updated_at",
    "last_verified_at",
    "source_hash",
    "authority_scope",
    "freshness_status",
    "supersedes",
    "superseded_by",
)
FRESHNESS = {
    "current",
    "intake-candidate",
    "stale",
    "superseded",
    "historical-evidence",
    "blocked-review",
    "blocked_review",
}
AUTHORITY = {
    "portable",
    "canonical-portable",
    "live-intake",
    "live-intake-candidate",
    "project",
    "global-user-skill",
    "platform-memory",
    "external-source",
}
META_COMMENT = re.compile(br"<!--\s*PAISHU_META\s+([^<>]{1,8192})\s*-->")


class ReviewError(RuntimeError):
    """Raised when this narrowly-bound review cannot prove a safe input."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReviewError(message)


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def raw_sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def no_duplicate_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for key, value in pairs:
        if key in output:
            raise ReviewError("duplicate JSON key")
        output[key] = value
    return output


def parse_json_bytes(value: bytes, label: str) -> Any:
    try:
        return json.loads(value.decode("utf-8"), object_pairs_hook=no_duplicate_object)
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ReviewError(f"{label} is not valid JSON") from exc


def _open_readonly_nofollow(path: Path) -> int:
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        return os.open(path, flags)
    except OSError as exc:
        raise ReviewError(f"{path.name} is unavailable") from exc


def regular_stat(path: Path, label: str) -> os.stat_result:
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise ReviewError(f"{label} is unavailable") from exc
    require(stat.S_ISREG(info.st_mode), f"{label} must be a regular file")
    require(not path.is_symlink(), f"{label} must not be a symlink")
    return info


def same_stat(left: os.stat_result, right: os.stat_result) -> bool:
    return (
        left.st_dev,
        left.st_ino,
        left.st_mode,
        left.st_size,
        left.st_mtime_ns,
    ) == (
        right.st_dev,
        right.st_ino,
        right.st_mode,
        right.st_size,
        right.st_mtime_ns,
    )


def read_regular_bytes(path: Path, label: str) -> tuple[bytes, os.stat_result]:
    before = regular_stat(path, label)
    fd = _open_readonly_nofollow(path)
    try:
        opened = os.fstat(fd)
        require(stat.S_ISREG(opened.st_mode), f"{label} must be a regular file")
        require(same_stat(before, opened), f"{label} changed while opening")
        chunks: list[bytes] = []
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after_fd = os.fstat(fd)
    finally:
        os.close(fd)
    after = regular_stat(path, label)
    require(same_stat(before, after_fd) and same_stat(before, after), f"{label} changed while reading")
    return b"".join(chunks), before


def hash_regular_file(path: Path, label: str) -> tuple[str, os.stat_result]:
    """Hash a non-protected file without decoding or retaining its body."""
    before = regular_stat(path, label)
    fd = _open_readonly_nofollow(path)
    try:
        opened = os.fstat(fd)
        require(stat.S_ISREG(opened.st_mode), f"{label} must be a regular file")
        require(same_stat(before, opened), f"{label} changed while opening")
        digest = hashlib.sha256()
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            digest.update(block)
        after_fd = os.fstat(fd)
    finally:
        os.close(fd)
    after = regular_stat(path, label)
    require(same_stat(before, after_fd) and same_stat(before, after), f"{label} changed while reading")
    return "sha256:" + digest.hexdigest(), before


def read_metadata_windows(path: Path, label: str) -> tuple[bytes, bytes]:
    """Read only bounded windows; callers must not return these body bytes."""
    before = regular_stat(path, label)
    fd = _open_readonly_nofollow(path)
    try:
        opened = os.fstat(fd)
        require(same_stat(before, opened), f"{label} changed while opening")
        head = os.read(fd, min(HEADER_WINDOW, before.st_size))
        if before.st_size <= TAIL_WINDOW:
            tail = head
        else:
            os.lseek(fd, -TAIL_WINDOW, os.SEEK_END)
            tail = os.read(fd, TAIL_WINDOW)
        after_fd = os.fstat(fd)
    finally:
        os.close(fd)
    after = regular_stat(path, label)
    require(same_stat(before, after_fd) and same_stat(before, after), f"{label} changed while reading")
    return head, tail


def canonical_path(path: Path, label: str, *, directory: bool = False) -> Path:
    require(path.is_absolute(), f"{label} must be absolute")
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise ReviewError(f"{label} is unavailable") from exc
    require(resolved == path, f"{label} must be canonical")
    require(not path.is_symlink(), f"{label} must not be a symlink")
    if directory:
        require(path.is_dir(), f"{label} must be a directory")
    else:
        regular_stat(path, label)
    return path


def safe_relative(value: Any) -> str:
    require(isinstance(value, str) and value, "relative_path is invalid")
    path = PurePosixPath(value)
    require(not path.is_absolute() and path.as_posix() == value, "relative_path is invalid")
    require(all(part not in {"", ".", "..", ".git"} for part in path.parts), "relative_path is invalid")
    return value


def require_sha256(value: Any, label: str, *, raw: bool = False) -> str:
    pattern = RAW_SHA256 if raw else SHA256
    require(isinstance(value, str) and pattern.fullmatch(value) is not None, f"{label} must be a SHA-256")
    return value


def require_side(value: Any, label: str) -> dict[str, Any]:
    fields = {"presence", "sha256", "mode", "size"}
    require(isinstance(value, dict) and set(value) == fields, f"{label} fields mismatch")
    require(value.get("presence") == "present", f"{label} must be present")
    require_sha256(value.get("sha256"), f"{label}.sha256")
    require(isinstance(value.get("mode"), str) and re.fullmatch(r"0[0-7]{3}", value["mode"]) is not None, f"{label}.mode is invalid")
    require(isinstance(value.get("size"), int) and not isinstance(value["size"], bool) and value["size"] >= 0, f"{label}.size is invalid")
    return value


def self_sha256(document: dict[str, Any]) -> str:
    payload = copy.deepcopy(document)
    payload.pop("self_sha256", None)
    return sha256_bytes(canonical_json(payload))


@dataclass(frozen=True)
class ExpectedBinding:
    queue_id: str
    queue_revision: int
    queue_sha256: str
    catalog_sha256: str
    plan_digest: str
    plan_file_sha256: str
    plan_self_sha256: str
    original_plan_sha256: str


@dataclass(frozen=True)
class ReviewPaths:
    project_root: Path
    queue: Path
    plan: Path
    catalog: Path
    registry: Path
    output: Path


def project_root_from_script() -> Path:
    return Path(__file__).resolve().parents[5]


def default_paths(project_root: Path | None = None) -> ReviewPaths:
    project = (project_root or project_root_from_script()).resolve(strict=True)
    remediation = project / "00_RUNTIME_GOVERNANCE/remediation/fde-live-current-20260807"
    return ReviewPaths(
        project_root=project,
        queue=project / "00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json",
        plan=remediation / "A1-DURABLE-MEMORY-SUCCESSOR-PLAN-REV156-37-READONLY.json",
        catalog=project / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json",
        registry=project / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json",
        output=remediation / "A1-SAME-PATH-CONFLICT-REVIEW-REV156-37.json",
    )


DEFAULT_EXPECTED = ExpectedBinding(
    queue_id="queue-958e54fce6ab1baa5a4b6f1d",
    queue_revision=156,
    queue_sha256="bee403774f6ba7fa2ad79435c44cbb75fcc157f5c9706fd09387fb56ba78d0b5",
    catalog_sha256="6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5",
    plan_digest="ad64c1d7c9368ad7cd2fcf9b96ba3230e600d7a3b8ba04e10df9f6f1d5f4cac0",
    plan_file_sha256="f12ab3c7b5332e4261c76e267c7c9001b529521e6defe138a343e5e5e785b3d8",
    plan_self_sha256="sha256:941e7f5970e52a721b668ae7bc4dcb3b26b55494098b3eca8477f665820c7f29",
    original_plan_sha256="93515ba895245404388433151e4634d9b68d372960d1f40ae82dbdbd146e95d5",
)


def validate_metadata_value(key: str, raw_value: str) -> Any:
    value = raw_value.strip()
    require(value and "\n" not in value and "\r" not in value, "metadata value is invalid")
    if key in {"created_at", "updated_at", "last_verified_at"}:
        require(TIMESTAMP.fullmatch(value) is not None, "metadata timestamp is invalid")
        return value
    if key == "source_hash":
        require(value == "unknown" or SHA256.fullmatch(value) is not None, "metadata source_hash is invalid")
        return value
    if key == "authority_scope":
        require(value in AUTHORITY, "metadata authority_scope is invalid")
        return value
    if key == "freshness_status":
        require(value in FRESHNESS, "metadata freshness_status is invalid")
        return value
    if key in {"supersedes", "superseded_by"}:
        if value == "none":
            return [] if key == "supersedes" else None
        values = [item.strip() for item in value.split(",")]
        require(values and len(values) == len(set(values)), "metadata supersession is invalid")
        for item in values:
            require(
                SHA256.fullmatch(item) is not None or re.fullmatch(r"id:[a-z0-9][a-z0-9._-]{0,95}", item) is not None,
                "metadata supersession is invalid",
            )
        return values if key == "supersedes" else values[0] if len(values) == 1 else (_ for _ in ()).throw(ReviewError("metadata superseded_by is ambiguous"))
    raise ReviewError("metadata key is invalid")


def parse_metadata_pairs(pairs: list[tuple[bytes, bytes]], label: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for raw_key, raw_value in pairs:
        try:
            key = raw_key.decode("ascii")
        except UnicodeDecodeError as exc:
            raise ReviewError(f"{label} metadata key is invalid") from exc
        require(key in META_KEYS, f"{label} metadata key is unsupported")
        require(key not in parsed, f"{label} metadata key is duplicated")
        try:
            value = raw_value.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ReviewError(f"{label} metadata value is invalid") from exc
        parsed[key] = validate_metadata_value(key, value)
    require(parsed, f"{label} metadata is empty")
    return parsed


def parse_frontmatter(head: bytes) -> dict[str, Any] | None:
    if not (head.startswith(b"---\n") or head.startswith(b"---\r\n")):
        return None
    lines = head.splitlines()
    require(lines and lines[0] == b"---", "frontmatter delimiter is invalid")
    pairs: list[tuple[bytes, bytes]] = []
    closed = False
    for line in lines[1:]:
        if line in {b"---", b"..."}:
            closed = True
            break
        require(b":" in line, "frontmatter line is invalid")
        key, value = line.split(b":", 1)
        pairs.append((key.strip(), value.strip()))
    require(closed, "frontmatter exceeds metadata window")
    return parse_metadata_pairs(pairs, "frontmatter")


def parse_paishu_meta(tail: bytes) -> dict[str, Any] | None:
    matches = list(META_COMMENT.finditer(tail))
    if not matches:
        return None
    require(len(matches) == 1, "PAISHU_META is ambiguous")
    content = matches[0].group(1)
    pairs: list[tuple[bytes, bytes]] = []
    for token in content.split():
        require(b"=" in token, "PAISHU_META token is invalid")
        key, value = token.split(b"=", 1)
        pairs.append((key.strip(), value.strip()))
    return parse_metadata_pairs(pairs, "PAISHU_META")


def extract_temporal_metadata(path: Path, label: str) -> dict[str, Any]:
    """Return only whitelisted metadata or a fail-closed review disposition."""
    try:
        head, tail = read_metadata_windows(path, label)
        front = parse_frontmatter(head)
        meta = parse_paishu_meta(tail)
        candidates = [value for value in (front, meta) if value is not None]
        if not candidates:
            return {"status": "blocked_review", "reason": "metadata_missing"}
        merged: dict[str, Any] = {}
        for candidate in candidates:
            for key, value in candidate.items():
                if key in merged and merged[key] != value:
                    return {"status": "blocked_review", "reason": "metadata_ambiguous"}
                merged[key] = value
        require("freshness_status" in merged, "freshness_status is missing")
        if "supersedes" not in merged:
            merged["supersedes"] = []
        if "superseded_by" not in merged:
            merged["superseded_by"] = None
        return {"status": "observed", "fields": {key: merged[key] for key in META_KEYS if key in merged}}
    except ReviewError:
        return {"status": "blocked_review", "reason": "metadata_malformed_or_ambiguous"}


def validate_lineage(value: Any, root: Path, label: str) -> dict[str, Any]:
    require(isinstance(value, dict) and set(value) == {"audit_id", "artifact_set_sha256", "artifact_hashes"}, f"{label} lineage fields mismatch")
    require(isinstance(value["audit_id"], str) and value["audit_id"], f"{label} audit ID is invalid")
    require_sha256(value["artifact_set_sha256"], f"{label} artifact set", raw=True)
    hashes = value["artifact_hashes"]
    require(isinstance(hashes, dict) and len(hashes) == 7, f"{label} must have seven artifacts")
    for name, expected in hashes.items():
        require(isinstance(name, str) and name and "/" not in name and ".." not in name, f"{label} artifact name is invalid")
        require_sha256(expected, f"{label} artifact hash", raw=True)
        actual, _ = hash_regular_file(root / name, f"{label} artifact")
        require(actual.removeprefix("sha256:") == expected, f"{label} artifact hash drift")
    ordered = {name: hashes[name] for name in sorted(hashes)}
    require(raw_sha256_bytes(canonical_json(ordered)) == value["artifact_set_sha256"], f"{label} artifact set drift")
    return value


def validate_source_plan(plan: Any, paths: ReviewPaths, expected: ExpectedBinding) -> list[dict[str, Any]]:
    require(isinstance(plan, dict), "source plan root is invalid")
    require(plan.get("schema_version") == SOURCE_PLAN_SCHEMA, "source plan schema mismatch")
    require(plan.get("operation") == "PLAN" and plan.get("phase") == "PLAN", "source plan phase mismatch")
    require(plan.get("route_contract") == "CEO_SCOPE_V1" and plan.get("scope") == "GLOBAL_CONTROL_PLANE", "source plan scope mismatch")
    require(plan.get("self_sha256") == expected.plan_self_sha256, "source plan self hash drift")
    require(plan["self_sha256"] == self_sha256(plan), "source plan self hash mismatch")
    authorization = plan.get("authorization")
    required_authorization = {
        "mutation_authority": False,
        "direct_queue_mutation": False,
        "runtime_memory_mutation": False,
        "live_sync_authorized": False,
        "current_rebuild_authorized": False,
        "deletion_allowed": False,
        "provider_action_authorized": False,
    }
    require(authorization == required_authorization, "source plan mutation boundary drift")
    binding = plan.get("queue_binding")
    require(isinstance(binding, dict), "source plan queue binding is invalid")
    expected_queue_binding = {
        "queue_id": expected.queue_id,
        "queue_path": str(paths.queue),
        "queue_revision": expected.queue_revision,
        "queue_sha256": expected.queue_sha256,
        "catalog_sha256": expected.catalog_sha256,
        "plan_digest": expected.plan_digest,
        "queue_state": "PARTIAL",
        "queue_current_stage": "CLOSEOUT",
    }
    require(binding == expected_queue_binding, "source plan queue binding drift")
    frozen = plan.get("original_frozen_plan")
    require(isinstance(frozen, dict) and set(frozen) == {"path", "sha256"}, "source plan frozen plan binding is invalid")
    frozen_path = Path(frozen["path"])
    require(frozen_path == paths.plan.parent / "A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV156.json", "source plan frozen plan path drift")
    require(frozen.get("sha256") == expected.original_plan_sha256, "source plan frozen plan hash drift")
    frozen_bytes, _ = read_regular_bytes(frozen_path, "original frozen plan")
    require(raw_sha256_bytes(frozen_bytes) == expected.original_plan_sha256, "original frozen plan file hash drift")
    records = plan.get("records")
    require(isinstance(records, list) and len(records) == EXPECTED_RECORD_COUNT, "source plan record count drift")
    conflicts = [row for row in records if isinstance(row, dict) and row.get("kind") == "same_path_conflict"]
    require(len(conflicts) == EXPECTED_CONFLICT_COUNT, "same_path conflict coverage drift")
    seen: set[str] = set()
    for index, row in enumerate(conflicts):
        fields = {
            "relative_path", "kind", "portable", "live", "protected", "protected_reason", "authority",
            "freshness", "supersession", "union_first_disposition", "action_disposition",
        }
        require(set(row) == fields, f"same_path conflict {index} fields mismatch")
        relative = safe_relative(row["relative_path"])
        require(relative not in seen, "same_path conflict records must be unique")
        seen.add(relative)
        require_side(row["portable"], f"same_path conflict {index}.portable")
        require_side(row["live"], f"same_path conflict {index}.live")
        require(row["portable"] != row["live"], f"same_path conflict {index} is not a conflict")
        require(isinstance(row["protected"], bool), f"same_path conflict {index}.protected is invalid")
        if row["protected"]:
            require(row["action_disposition"] == "no_action_out_of_scope", "protected conflict became actionable")
            require(row["union_first_disposition"] == "no_action_out_of_scope", "protected conflict disposition drift")
        else:
            require(row["action_disposition"] == "metadata_only_review", "conflict action disposition drift")
        authority = row["authority"]
        require(isinstance(authority, dict) and authority.get("portable") == "canonical_portable" and authority.get("live") == "live_execution_mirror" and authority.get("effective") == "canonical_portable_conflict_unadjudicated", "conflict authority drift")
        for label in ("freshness", "supersession"):
            value = row[label]
            require(isinstance(value, dict) and value.get("status") == "blocked_review" and value.get("reason") == "metadata_not_inspected", f"conflict {label} drift")
    return conflicts


def validate_queue_and_audits(plan: dict[str, Any], paths: ReviewPaths, expected: ExpectedBinding) -> dict[str, Any]:
    queue_bytes, queue_stat = read_regular_bytes(paths.queue, "Queue")
    require(stat.S_IMODE(queue_stat.st_mode) == 0o600, "Queue mode drift")
    require(raw_sha256_bytes(queue_bytes) == expected.queue_sha256, "Queue file hash drift")
    queue = parse_json_bytes(queue_bytes, "Queue")
    require(isinstance(queue, dict) and queue.get("schema_version") == QUEUE_SCHEMA, "Queue schema mismatch")
    for key, value in (
        ("queue_id", expected.queue_id),
        ("revision", expected.queue_revision),
        ("state", "PARTIAL"),
        ("current_stage", "CLOSEOUT"),
        ("catalog_sha256", expected.catalog_sha256),
        ("plan_digest", expected.plan_digest),
        ("catalog_path", str(paths.catalog)),
    ):
        require(queue.get(key) == value, f"Queue {key} drift")
    lineages = plan.get("audit_lineages")
    require(isinstance(lineages, dict) and set(lineages) == {"primary", "post"}, "source plan audit lineages drift")
    primary_root = canonical_path(Path(queue.get("audit_directory", "")), "primary audit directory", directory=True)
    post_root = canonical_path(Path(queue.get("post_audit_directory", "")), "post audit directory", directory=True)
    primary = validate_lineage(queue.get("audit_lineage"), primary_root, "primary audit")
    post = validate_lineage(queue.get("post_audit_lineage"), post_root, "post audit")
    require(primary == lineages["primary"] and post == lineages["post"], "Queue audit lineage drift")
    findings_hash, _ = hash_regular_file(primary_root / "FINDINGS.jsonl", "primary findings")
    require(findings_hash.removeprefix("sha256:") == queue.get("finding_snapshot_sha256"), "Queue finding snapshot drift")
    return {
        "queue_sha256": "sha256:" + expected.queue_sha256,
        "primary_audit_id": primary["audit_id"],
        "primary_artifact_set_sha256": "sha256:" + primary["artifact_set_sha256"],
        "post_audit_id": post["audit_id"],
        "post_artifact_set_sha256": "sha256:" + post["artifact_set_sha256"],
    }


def validate_catalog_and_registry(paths: ReviewPaths, expected: ExpectedBinding) -> dict[str, str]:
    catalog_bytes, _ = read_regular_bytes(paths.catalog, "catalog")
    require(raw_sha256_bytes(catalog_bytes) == expected.catalog_sha256, "catalog file hash drift")
    catalog = parse_json_bytes(catalog_bytes, "catalog")
    require(isinstance(catalog, dict) and catalog.get("schema_version") == CATALOG_SCHEMA, "catalog schema mismatch")
    registry_bytes, _ = read_regular_bytes(paths.registry, "capability registry")
    registry = parse_json_bytes(registry_bytes, "capability registry")
    require(isinstance(registry, dict) and registry.get("schema_version") == REGISTRY_SCHEMA, "capability registry schema mismatch")
    binding = catalog.get("capability_registry")
    require(isinstance(binding, dict) and set(binding) == {"path", "sha256"}, "catalog capability registry binding is invalid")
    require(binding["path"] == "contracts/internal-capability-registry.json", "catalog capability registry path drift")
    require(binding["sha256"] == "sha256:" + raw_sha256_bytes(registry_bytes), "catalog capability registry hash drift")
    return {
        "catalog_sha256": "sha256:" + expected.catalog_sha256,
        "registry_sha256": "sha256:" + raw_sha256_bytes(registry_bytes),
    }


def inspect_side(root: Path, relative: str, expected_side: dict[str, Any], label: str) -> dict[str, Any]:
    path = root / PurePosixPath(relative)
    actual_hash, info = hash_regular_file(path, label)
    actual = {
        "presence": "present",
        "sha256": actual_hash,
        "mode": format(stat.S_IMODE(info.st_mode), "04o"),
        "size": info.st_size,
    }
    require(actual == expected_side, f"{label} side snapshot drift")
    metadata = extract_temporal_metadata(path, label) if path.suffix == ".md" else {"status": "blocked_review", "reason": "metadata_extension_ineligible"}
    return {"fingerprint": copy.deepcopy(expected_side), "metadata": metadata}


def review_record(row: dict[str, Any], source_index: int, portable_root: Path, live_root: Path) -> dict[str, Any]:
    relative = row["relative_path"]
    protected = row["protected"]
    record = {
        "source_record_index": source_index,
        "relative_path": relative,
        "action_class": "A1",
        "protected": protected,
        "authority": copy.deepcopy(row["authority"]),
        "plan_freshness": copy.deepcopy(row["freshness"]),
        "plan_supersession": copy.deepcopy(row["supersession"]),
        "action_disposition": "no_action_out_of_scope" if protected else "metadata_only_review",
        "mutation_authority": False,
        "side_evidence": {},
        "review_status": "blocked_review",
        "review_reason": "",
    }
    if protected:
        record["side_evidence"] = {
            "portable": {"fingerprint": copy.deepcopy(row["portable"]), "metadata": {"status": "not_read_protected"}},
            "live": {"fingerprint": copy.deepcopy(row["live"]), "metadata": {"status": "not_read_protected"}},
        }
        record["review_reason"] = "protected_metadata_only"
        return record
    portable = inspect_side(portable_root, relative, row["portable"], f"portable {relative}")
    live = inspect_side(live_root, relative, row["live"], f"live {relative}")
    record["side_evidence"] = {"portable": portable, "live": live}
    statuses = [portable["metadata"]["status"], live["metadata"]["status"]]
    if statuses == ["observed", "observed"]:
        record["review_status"] = "metadata_review_required"
        record["review_reason"] = "temporal_metadata_observed_no_resolution_authority"
    else:
        record["review_reason"] = "metadata_unavailable_or_invalid"
    return record


def preflight(paths: ReviewPaths, expected: ExpectedBinding) -> dict[str, Any]:
    project = canonical_path(paths.project_root, "project root", directory=True)
    for path, label in ((paths.queue, "Queue"), (paths.plan, "source plan"), (paths.catalog, "catalog"), (paths.registry, "capability registry")):
        canonical_path(path, label)
        require(path.is_relative_to(project), f"{label} escapes project root")
    require(paths.plan.parent == paths.output.parent, "output directory drift")
    plan_bytes, plan_stat = read_regular_bytes(paths.plan, "source plan")
    require(stat.S_IMODE(plan_stat.st_mode) == 0o600, "source plan mode drift")
    require(raw_sha256_bytes(plan_bytes) == expected.plan_file_sha256, "source plan file hash drift")
    plan = parse_json_bytes(plan_bytes, "source plan")
    conflicts = validate_source_plan(plan, paths, expected)
    queue_evidence = validate_queue_and_audits(plan, paths, expected)
    catalog_evidence = validate_catalog_and_registry(paths, expected)
    snapshot = plan.get("memory_snapshot")
    require(isinstance(snapshot, dict), "source plan memory snapshot is invalid")
    portable_root = canonical_path(Path(snapshot.get("portable_root", "")), "portable memory root", directory=True)
    live_root = canonical_path(Path(snapshot.get("live_root", "")), "live memory root", directory=True)
    records = []
    source_rows = plan["records"]
    for row in conflicts:
        records.append(review_record(row, source_rows.index(row), portable_root, live_root))
    require(len(records) == EXPECTED_CONFLICT_COUNT, "review record coverage drift")
    return {
        "source_bindings": {
            "queue_id": expected.queue_id,
            "queue_revision": expected.queue_revision,
            "queue_sha256": "sha256:" + expected.queue_sha256,
            "catalog_sha256": "sha256:" + expected.catalog_sha256,
            "plan_digest": expected.plan_digest,
            "source_plan_path": str(paths.plan),
            "source_plan_file_sha256": "sha256:" + expected.plan_file_sha256,
            "source_plan_self_sha256": expected.plan_self_sha256,
            "original_frozen_plan_sha256": "sha256:" + expected.original_plan_sha256,
            **queue_evidence,
            **catalog_evidence,
        },
        "records": records,
    }


def preflight_three_times(paths: ReviewPaths, expected: ExpectedBinding) -> tuple[dict[str, Any], list[str]]:
    snapshots: list[dict[str, Any]] = []
    digests: list[str] = []
    for _ in range(3):
        snapshot = preflight(paths, expected)
        snapshots.append(snapshot)
        digests.append(sha256_bytes(canonical_json(snapshot)))
    require(len(set(digests)) == 1, "preflight snapshot drift")
    return snapshots[0], digests


def build_artifact(snapshot: dict[str, Any], snapshot_hashes: list[str]) -> dict[str, Any]:
    document = {
        "schema_version": SCHEMA,
        "operation": "A1_READ_ONLY_SAME_PATH_CONFLICT_REVIEW",
        "route_contract": "CEO_SCOPE_V1",
        "scope": "GLOBAL_CONTROL_PLANE",
        "phase": "EVIDENCE_ONLY",
        "action_class": "A1",
        "source_bindings": snapshot["source_bindings"],
        "preflight_snapshot_sha256": snapshot_hashes,
        "review_records": snapshot["records"],
        "authorization": {
            "mutation_authority": False,
            "queue_mutation": False,
            "memory_write": False,
            "live_sync": False,
            "current_rebuild": False,
            "deletion": False,
            "restore": False,
            "routing_change": False,
            "skill_action": False,
            "provider_action": False,
        },
        "next_safe_action": "new_bounded_review_or_audit_after_current_drift_is_resolved",
        "self_sha256": "",
    }
    document["self_sha256"] = self_sha256(document)
    validate_artifact_data(document)
    return document


def validate_artifact_data(value: Any) -> dict[str, Any]:
    fields = {
        "schema_version", "operation", "route_contract", "scope", "phase", "action_class", "source_bindings",
        "preflight_snapshot_sha256", "review_records", "authorization", "next_safe_action", "self_sha256",
    }
    require(isinstance(value, dict) and set(value) == fields, "artifact fields mismatch")
    require(value.get("schema_version") == SCHEMA, "artifact schema mismatch")
    require(value.get("operation") == "A1_READ_ONLY_SAME_PATH_CONFLICT_REVIEW", "artifact operation mismatch")
    require(value.get("route_contract") == "CEO_SCOPE_V1" and value.get("scope") == "GLOBAL_CONTROL_PLANE", "artifact scope mismatch")
    require(value.get("phase") == "EVIDENCE_ONLY" and value.get("action_class") == "A1", "artifact action class mismatch")
    snapshots = value.get("preflight_snapshot_sha256")
    require(isinstance(snapshots, list) and len(snapshots) == 3 and len(set(snapshots)) == 1, "artifact preflight snapshot binding is invalid")
    require(all(isinstance(item, str) and SHA256.fullmatch(item) is not None for item in snapshots), "artifact preflight snapshot hash is invalid")
    records = value.get("review_records")
    require(isinstance(records, list) and len(records) == EXPECTED_CONFLICT_COUNT, "artifact review coverage mismatch")
    paths: set[str] = set()
    for index, row in enumerate(records):
        required = {
            "source_record_index", "relative_path", "action_class", "protected", "authority", "plan_freshness",
            "plan_supersession", "action_disposition", "mutation_authority", "side_evidence", "review_status", "review_reason",
        }
        require(isinstance(row, dict) and set(row) == required, f"artifact review record {index} fields mismatch")
        relative = safe_relative(row["relative_path"])
        require(relative not in paths, "artifact review records must be unique")
        paths.add(relative)
        require(row["action_class"] == "A1" and row["mutation_authority"] is False, "artifact review action drift")
        require(row["review_status"] in {"blocked_review", "metadata_review_required"}, "artifact review status is invalid")
        if row["protected"]:
            require(row["action_disposition"] == "no_action_out_of_scope", "protected artifact record became actionable")
            for side in row["side_evidence"].values():
                require(side.get("metadata") == {"status": "not_read_protected"}, "protected artifact record read metadata")
        else:
            require(row["action_disposition"] == "metadata_only_review", "artifact record disposition drift")
    expected_authorization = {
        "mutation_authority": False, "queue_mutation": False, "memory_write": False, "live_sync": False,
        "current_rebuild": False, "deletion": False, "restore": False, "routing_change": False,
        "skill_action": False, "provider_action": False,
    }
    require(value.get("authorization") == expected_authorization, "artifact authorization boundary drift")
    require(value.get("next_safe_action") == "new_bounded_review_or_audit_after_current_drift_is_resolved", "artifact next action drift")
    require_sha256(value.get("self_sha256"), "artifact self hash")
    require(value["self_sha256"] == self_sha256(value), "artifact self hash mismatch")
    return value


def write_exclusive_artifact(path: Path, document: dict[str, Any]) -> None:
    require(path.suffix == ".json" and path.name.startswith("A1-SAME-PATH-CONFLICT-REVIEW-"), "artifact output name is invalid")
    parent = canonical_path(path.parent, "artifact output directory", directory=True)
    require(path.parent == parent and not path.exists(), "refusing to overwrite review artifact")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise ReviewError("refusing to overwrite review artifact") from exc
    except OSError as exc:
        raise ReviewError("cannot exclusively create review artifact") from exc
    payload = canonical_json(document)
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600, "review artifact mode is invalid")
        written = 0
        while written < len(payload):
            written += os.write(fd, payload[written:])
        os.fsync(fd)
    finally:
        os.close(fd)
    final = regular_stat(path, "review artifact")
    require(stat.S_IMODE(final.st_mode) == 0o600 and final.st_size == len(payload), "review artifact write drift")


def create(paths: ReviewPaths, expected: ExpectedBinding = DEFAULT_EXPECTED) -> dict[str, Any]:
    require(paths.output.parent == paths.plan.parent, "review artifact must use the existing remediation directory")
    snapshot, hashes = preflight_three_times(paths, expected)
    document = build_artifact(snapshot, hashes)
    write_exclusive_artifact(paths.output, document)
    loaded, mode = read_regular_bytes(paths.output, "review artifact")
    require(stat.S_IMODE(mode.st_mode) == 0o600, "review artifact mode drift")
    require(parse_json_bytes(loaded, "review artifact") == document, "review artifact content drift")
    validate_artifact_data(document)
    return document


def validate_file(path: Path) -> dict[str, Any]:
    data, info = read_regular_bytes(path, "review artifact")
    require(stat.S_IMODE(info.st_mode) == 0o600, "review artifact mode drift")
    document = parse_json_bytes(data, "review artifact")
    return validate_artifact_data(document)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create_parser = sub.add_parser("create")
    create_parser.add_argument("--project-root", type=Path, default=project_root_from_script())
    create_parser.add_argument("--output", type=Path)
    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("--artifact", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "create":
            project = args.project_root.resolve(strict=True)
            require(project == project_root_from_script(), "review is bound to the canonical Portable workspace")
            paths = default_paths(project)
            if args.output is not None:
                require(args.output.resolve(strict=False) == paths.output, "review artifact output is frozen")
            document = create(paths)
            print(json.dumps({"ok": True, "artifact": str(paths.output), "self_sha256": document["self_sha256"], "review_count": len(document["review_records"])}, sort_keys=True))
        else:
            document = validate_file(args.artifact.resolve(strict=True))
            print(json.dumps({"ok": True, "self_sha256": document["self_sha256"], "review_count": len(document["review_records"])}, sort_keys=True))
        return 0
    except (ReviewError, OSError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
