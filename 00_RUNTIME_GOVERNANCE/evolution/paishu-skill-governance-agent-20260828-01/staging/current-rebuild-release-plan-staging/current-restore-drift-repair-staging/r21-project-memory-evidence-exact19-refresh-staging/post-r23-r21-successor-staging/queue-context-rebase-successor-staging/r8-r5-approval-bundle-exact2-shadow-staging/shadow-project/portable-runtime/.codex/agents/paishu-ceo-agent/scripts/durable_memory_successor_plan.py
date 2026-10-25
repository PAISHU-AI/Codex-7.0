#!/usr/bin/env python3
"""Create and validate one read-only, hash-bound durable-memory successor plan.

This deliberately sits beside, rather than inside, ``durable_memory_union.py``.
It never reconciles memory, changes a Queue, synchronizes Live, rebuilds Current,
or reads memory bodies while constructing a plan.  The optional ``scan`` command
performs only chunked SHA-256 inventory collection; ``build`` consumes that
already-collected ledger and is therefore safe for protected path records.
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
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA = "paishu-ceo-agent/durable-memory-successor-plan-v1"
INVENTORY_SCHEMA = "paishu-ceo-agent/durable-memory-successor-inventory-v1"
BINDING_SCHEMA = "paishu-ceo-agent/durable-memory-successor-binding-v1"
RESULT_SCHEMA = "paishu-ceo-agent/durable-memory-successor-plan-result-v1"
OUTPUT_RELATIVE = Path("00_RUNTIME_GOVERNANCE/remediation/fde-live-current-20260807")
PROTECTED_TOKENS = ("skill", "route", "current")
KINDS = ("portable_only", "live_only", "same_path_conflict")
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
RAW_SHA256 = re.compile(r"[0-9a-f]{64}")
FINDING_ID = re.compile(r"G(?:0[1-9]|1[0-5])-[A-Z0-9-]+")


class SuccessorPlanError(RuntimeError):
    """The narrow successor-plan precondition or schema is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SuccessorPlanError(message)


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return "sha256:" + digest.hexdigest()


def raw_sha256_file(path: Path) -> str:
    """Return a canonical raw 64-hex digest for legacy Queue/audit fields."""
    return sha256_file(path).removeprefix("sha256:")


def memory_content_sha256(path: Path) -> str:
    """Hash bytes only; never decode, parse, or retain a memory file body."""
    return sha256_file(path)


def no_duplicate_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise SuccessorPlanError("duplicate JSON key")
        value[key] = item
    return value


def parse_json_text(text: str, label: str) -> Any:
    try:
        return json.loads(text, object_pairs_hook=no_duplicate_object)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise SuccessorPlanError(f"{label} is not valid JSON") from exc


def read_json(path: Path, label: str) -> Any:
    try:
        before = os.lstat(path)
    except OSError as exc:
        raise SuccessorPlanError(f"{label} is unavailable") from exc
    require(stat.S_ISREG(before.st_mode), f"{label} must be a regular file")
    require(not path.is_symlink(), f"{label} must not be a symlink")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise SuccessorPlanError(f"{label} cannot be read") from exc
    return parse_json_text(text, label)


def absolute_directory(value: Any, label: str) -> Path:
    require(isinstance(value, str), f"{label} must be a path string")
    path = Path(value)
    require(path.is_absolute(), f"{label} must be absolute")
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise SuccessorPlanError(f"{label} is unavailable") from exc
    require(resolved == path, f"{label} must be canonical")
    require(not path.is_symlink() and path.is_dir(), f"{label} must be a non-symlink directory")
    return path


def absolute_regular_file(value: Any, label: str) -> Path:
    require(isinstance(value, str), f"{label} must be a path string")
    path = Path(value)
    require(path.is_absolute(), f"{label} must be absolute")
    try:
        resolved = path.resolve(strict=True)
        info = os.lstat(path)
    except OSError as exc:
        raise SuccessorPlanError(f"{label} is unavailable") from exc
    require(resolved == path, f"{label} must be canonical")
    require(stat.S_ISREG(info.st_mode) and not path.is_symlink(), f"{label} must be a regular non-symlink file")
    return path


def safe_relative(value: Any) -> str:
    require(isinstance(value, str) and bool(value), "relative_path is invalid")
    path = PurePosixPath(value)
    require(not path.is_absolute() and path.as_posix() == value, "relative_path is invalid")
    require(all(part not in {"", ".", ".."} for part in path.parts), "relative_path is invalid")
    require(".git" not in path.parts, "relative_path is invalid")
    return value


def side_record(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"presence": "missing", "sha256": None, "mode": None, "size": None}
    info = os.lstat(path)
    require(stat.S_ISREG(info.st_mode) and not path.is_symlink(), "memory inventory contains an unsafe entry")
    return {
        "presence": "present",
        "sha256": memory_content_sha256(path),
        "mode": format(stat.S_IMODE(info.st_mode), "04o"),
        "size": info.st_size,
    }


def inventory_digest(rows: dict[str, dict[str, Any]]) -> str:
    redacted = []
    for relative, row in rows.items():
        redacted.append({
            "path_sha256": sha256_bytes(relative.encode("utf-8")),
            "content_sha256": row["sha256"],
            "mode": int(row["mode"], 8),
            "size": row["size"],
        })
    redacted.sort(key=lambda item: item["path_sha256"])
    return sha256_bytes(canonical_json(redacted))


def scan_root(root: Path) -> dict[str, dict[str, Any]]:
    root = absolute_directory(str(root), "memory root")
    rows: dict[str, dict[str, Any]] = {}

    def walk(directory: Path, relative: Path) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            raise SuccessorPlanError("memory inventory is unavailable") from exc
        for entry in entries:
            child = relative / entry.name
            if ".git" in child.parts:
                continue
            path = Path(entry.path)
            if entry.is_symlink():
                raise SuccessorPlanError("memory inventory contains a symlink")
            if entry.is_dir(follow_symlinks=False):
                walk(path, child)
                continue
            if not entry.is_file(follow_symlinks=False):
                raise SuccessorPlanError("memory inventory contains a non-regular entry")
            rows[child.as_posix()] = side_record(path)

    walk(root, Path())
    return rows


def protected_tokens(relative_path: str) -> list[str]:
    folded = relative_path.casefold()
    return [token for token in PROTECTED_TOKENS if token in folded]


def scan_memory_roots(portable_root: Path, live_root: Path) -> dict[str, Any]:
    portable_root = absolute_directory(str(portable_root), "portable_root")
    live_root = absolute_directory(str(live_root), "live_root")
    portable = scan_root(portable_root)
    live = scan_root(live_root)
    records: list[dict[str, Any]] = []
    for relative in sorted(set(portable) | set(live)):
        portable_side = portable.get(relative, side_record(None))
        live_side = live.get(relative, side_record(None))
        if portable_side == live_side:
            continue
        kind = (
            "portable_only" if portable_side["presence"] == "present" and live_side["presence"] == "missing"
            else "live_only" if live_side["presence"] == "present" and portable_side["presence"] == "missing"
            else "same_path_conflict"
        )
        records.append({
            "relative_path": relative,
            "kind": kind,
            "portable": portable_side,
            "live": live_side,
        })
    totals = {kind: sum(row["kind"] == kind for row in records) for kind in KINDS}
    return {
        "schema_version": INVENTORY_SCHEMA,
        "portable_root": str(portable_root),
        "live_root": str(live_root),
        "portable_count": len(portable),
        "live_count": len(live),
        "portable_digest": inventory_digest(portable),
        "live_digest": inventory_digest(live),
        "difference_count": len(records),
        "class_totals": totals,
        "protected_count": sum(bool(protected_tokens(row["relative_path"])) for row in records),
        "records": records,
    }


def require_sha256(value: Any, label: str) -> str:
    require(isinstance(value, str) and SHA256.fullmatch(value) is not None, f"{label} must be a SHA-256")
    return value


def require_raw_sha256(value: Any, label: str) -> str:
    require(isinstance(value, str) and RAW_SHA256.fullmatch(value) is not None, f"{label} must be a raw SHA-256")
    return value


def require_nonnegative_integer(value: Any, label: str) -> int:
    require(isinstance(value, int) and not isinstance(value, bool) and value >= 0, f"{label} must be a non-negative integer")
    return value


def validate_side(value: Any, label: str) -> dict[str, Any]:
    fields = {"presence", "sha256", "mode", "size"}
    require(isinstance(value, dict) and set(value) == fields, f"{label} fields mismatch")
    presence = value.get("presence")
    require(presence in {"present", "missing"}, f"{label}.presence is invalid")
    if presence == "missing":
        require(value["sha256"] is None and value["mode"] is None and value["size"] is None, f"{label} missing state is invalid")
    else:
        require_sha256(value["sha256"], f"{label}.sha256")
        require(isinstance(value["mode"], str) and re.fullmatch(r"0[0-7]{3}", value["mode"]) is not None, f"{label}.mode is invalid")
        require_nonnegative_integer(value["size"], f"{label}.size")
    return value


def validate_inventory(value: Any) -> dict[str, Any]:
    fields = {
        "schema_version", "portable_root", "live_root", "portable_count", "live_count",
        "portable_digest", "live_digest", "difference_count", "class_totals", "protected_count", "records",
    }
    require(isinstance(value, dict) and set(value) == fields, "inventory fields mismatch")
    require(value.get("schema_version") == INVENTORY_SCHEMA, "inventory schema mismatch")
    absolute_directory(value.get("portable_root"), "inventory portable_root")
    absolute_directory(value.get("live_root"), "inventory live_root")
    require_nonnegative_integer(value.get("portable_count"), "inventory portable_count")
    require_nonnegative_integer(value.get("live_count"), "inventory live_count")
    require_sha256(value.get("portable_digest"), "inventory portable_digest")
    require_sha256(value.get("live_digest"), "inventory live_digest")
    require_nonnegative_integer(value.get("difference_count"), "inventory difference_count")
    require_nonnegative_integer(value.get("protected_count"), "inventory protected_count")
    totals = value.get("class_totals")
    require(isinstance(totals, dict) and set(totals) == set(KINDS), "inventory class_totals mismatch")
    for kind in KINDS:
        require_nonnegative_integer(totals[kind], f"inventory class_totals.{kind}")
    records = value.get("records")
    require(isinstance(records, list), "inventory records must be an array")
    previous = ""
    actual_totals = {kind: 0 for kind in KINDS}
    actual_protected = 0
    for index, row in enumerate(records):
        require(isinstance(row, dict) and set(row) == {"relative_path", "kind", "portable", "live"}, f"inventory record {index} fields mismatch")
        relative = safe_relative(row.get("relative_path"))
        require(relative > previous, "inventory records must be sorted and unique")
        previous = relative
        portable = validate_side(row.get("portable"), f"inventory record {index}.portable")
        live = validate_side(row.get("live"), f"inventory record {index}.live")
        kind = row.get("kind")
        expected_kind = (
            "portable_only" if portable["presence"] == "present" and live["presence"] == "missing"
            else "live_only" if live["presence"] == "present" and portable["presence"] == "missing"
            else "same_path_conflict"
        )
        require(kind == expected_kind, f"inventory record {index} kind mismatch")
        require(portable != live, f"inventory record {index} is not a difference")
        actual_totals[kind] += 1
        actual_protected += bool(protected_tokens(relative))
    require(value["difference_count"] == len(records), "inventory difference_count mismatch")
    require(totals == actual_totals, "inventory class_totals mismatch")
    require(value["protected_count"] == actual_protected, "inventory protected_count mismatch")
    return value


def validate_binding(value: Any) -> dict[str, Any]:
    fields = {
        "schema_version", "project_root", "queue_id", "queue_path", "queue_revision", "queue_sha256",
        "queue_state", "queue_current_stage", "catalog_sha256", "queue_plan_digest", "primary_audit",
        "post_audit", "memory_snapshot", "original_frozen_plan",
    }
    require(isinstance(value, dict) and set(value) == fields, "binding fields mismatch")
    require(value.get("schema_version") == BINDING_SCHEMA, "binding schema mismatch")
    project_root = absolute_directory(value.get("project_root"), "binding project_root")
    require(isinstance(value.get("queue_id"), str) and bool(value["queue_id"]), "binding queue_id is invalid")
    queue_path = absolute_regular_file(value.get("queue_path"), "binding queue_path")
    require(queue_path.is_relative_to(project_root), "binding queue_path escapes project root")
    require_nonnegative_integer(value.get("queue_revision"), "binding queue_revision")
    require_raw_sha256(value.get("queue_sha256"), "binding queue_sha256")
    require(value.get("queue_state") == "PARTIAL", "binding queue_state must be PARTIAL")
    require(value.get("queue_current_stage") == "CLOSEOUT", "binding queue_current_stage must be CLOSEOUT")
    require_raw_sha256(value.get("catalog_sha256"), "binding catalog_sha256")
    require_raw_sha256(value.get("queue_plan_digest"), "binding queue_plan_digest")
    for label in ("primary_audit", "post_audit"):
        audit = value.get(label)
        require(isinstance(audit, dict) and set(audit) == {"audit_id", "artifact_set_sha256"}, f"binding {label} fields mismatch")
        require(isinstance(audit["audit_id"], str) and bool(audit["audit_id"]), f"binding {label}.audit_id is invalid")
        require_raw_sha256(audit["artifact_set_sha256"], f"binding {label}.artifact_set_sha256")
    memory = value.get("memory_snapshot")
    memory_fields = {
        "portable_root", "live_root", "portable_count", "live_count", "portable_digest", "live_digest",
        "difference_count", "class_totals", "protected_count",
    }
    require(isinstance(memory, dict) and set(memory) == memory_fields, "binding memory_snapshot fields mismatch")
    absolute_directory(memory.get("portable_root"), "binding portable_root")
    absolute_directory(memory.get("live_root"), "binding live_root")
    for field in ("portable_count", "live_count", "difference_count", "protected_count"):
        require_nonnegative_integer(memory.get(field), f"binding memory_snapshot.{field}")
    require_sha256(memory.get("portable_digest"), "binding memory_snapshot.portable_digest")
    require_sha256(memory.get("live_digest"), "binding memory_snapshot.live_digest")
    require(isinstance(memory.get("class_totals"), dict) and set(memory["class_totals"]) == set(KINDS), "binding memory_snapshot.class_totals mismatch")
    for kind in KINDS:
        require_nonnegative_integer(memory["class_totals"][kind], f"binding memory_snapshot.class_totals.{kind}")
    frozen = value.get("original_frozen_plan")
    require(isinstance(frozen, dict) and set(frozen) == {"path", "sha256"}, "binding original_frozen_plan fields mismatch")
    frozen_path = absolute_regular_file(frozen.get("path"), "binding original_frozen_plan.path")
    output_dir = project_root / OUTPUT_RELATIVE
    require(frozen_path.parent == output_dir, "binding original_frozen_plan must be in the canonical remediation directory")
    require_raw_sha256(frozen.get("sha256"), "binding original_frozen_plan.sha256")
    return value


def validate_snapshot_against_binding(inventory: dict[str, Any], binding: dict[str, Any]) -> None:
    expected = binding["memory_snapshot"]
    for field in (
        "portable_root", "live_root", "portable_count", "live_count", "portable_digest", "live_digest",
        "difference_count", "class_totals", "protected_count",
    ):
        require(inventory[field] == expected[field], f"memory snapshot drift: {field}")


def safe_lineage(value: Any, label: str) -> dict[str, Any]:
    require(isinstance(value, dict), f"{label} is invalid")
    fields = {"audit_id", "artifact_set_sha256", "artifact_hashes"}
    require(set(value) == fields, f"{label} fields mismatch")
    require(isinstance(value["audit_id"], str) and bool(value["audit_id"]), f"{label}.audit_id is invalid")
    require_raw_sha256(value["artifact_set_sha256"], f"{label}.artifact_set_sha256")
    hashes = value["artifact_hashes"]
    require(isinstance(hashes, dict) and len(hashes) == 7, f"{label}.artifact_hashes must contain the seven canonical artifacts")
    for name, digest in hashes.items():
        require(isinstance(name, str) and bool(name) and "/" not in name and ".." not in name, f"{label}.artifact name is invalid")
        require_raw_sha256(digest, f"{label}.artifact_hashes.{name}")
    return value


def verify_lineage_files(directory: Any, lineage: dict[str, Any], label: str) -> list[str]:
    root = absolute_directory(directory, f"{label} directory")
    for name, expected in lineage["artifact_hashes"].items():
        path = root / name
        absolute_regular_file(str(path), f"{label} artifact")
        require(raw_sha256_file(path) == expected, f"{label} artifact hash drift")
    return read_finding_ids(root / "FINDINGS.jsonl", label)


def read_finding_ids(path: Path, label: str) -> list[str]:
    absolute_regular_file(str(path), f"{label} findings")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise SuccessorPlanError(f"{label} findings cannot be read") from exc
    ids = []
    for number, line in enumerate(lines, start=1):
        require(bool(line.strip()), f"{label} findings contains a blank line")
        row = parse_json_text(line, f"{label} findings line {number}")
        require(isinstance(row, dict), f"{label} findings line {number} is invalid")
        finding_id = row.get("finding_id", row.get("id"))
        require(isinstance(finding_id, str) and FINDING_ID.fullmatch(finding_id) is not None, f"{label} finding ID is invalid")
        ids.append(finding_id)
    require(len(ids) == len(set(ids)), f"{label} finding IDs must be unique")
    return ids


def validate_queue_binding(queue_path: Path, binding: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], list[str], list[str]]:
    expected_path = Path(binding["queue_path"])
    require(queue_path == expected_path, "queue path drift")
    actual_path = absolute_regular_file(str(queue_path), "queue")
    require(raw_sha256_file(actual_path) == binding["queue_sha256"], "queue hash drift")
    queue = read_json(actual_path, "queue")
    require(isinstance(queue, dict), "queue root is invalid")
    for field, expected in (
        ("queue_id", binding["queue_id"]),
        ("revision", binding["queue_revision"]),
        ("state", binding["queue_state"]),
        ("current_stage", binding["queue_current_stage"]),
        ("catalog_sha256", binding["catalog_sha256"]),
        ("plan_digest", binding["queue_plan_digest"]),
    ):
        require(queue.get(field) == expected, f"queue {field} drift")
    primary = safe_lineage(queue.get("audit_lineage"), "queue primary audit lineage")
    post = safe_lineage(queue.get("post_audit_lineage"), "queue post audit lineage")
    for actual, expected, label in (
        (primary, binding["primary_audit"], "primary"),
        (post, binding["post_audit"], "post"),
    ):
        require(actual["audit_id"] == expected["audit_id"], f"{label} audit ID drift")
        require(actual["artifact_set_sha256"] == expected["artifact_set_sha256"], f"{label} audit artifact-set drift")
    require(isinstance(queue.get("audit_directory"), str), "queue audit_directory is invalid")
    require(isinstance(queue.get("post_audit_directory"), str), "queue post_audit_directory is invalid")
    primary_ids = verify_lineage_files(queue["audit_directory"], primary, "primary")
    post_ids = verify_lineage_files(queue["post_audit_directory"], post, "post")
    primary_findings = Path(queue["audit_directory"]) / "FINDINGS.jsonl"
    require(raw_sha256_file(primary_findings) == queue.get("finding_snapshot_sha256"), "queue primary finding snapshot drift")
    return queue, {"primary": primary, "post": post}, primary_ids, post_ids


def classify_record(row: dict[str, Any]) -> dict[str, Any]:
    tokens = protected_tokens(row["relative_path"])
    kind = row["kind"]
    effective_authority = {
        "portable_only": "canonical_portable",
        "live_only": "live_intake_candidate",
        "same_path_conflict": "canonical_portable_conflict_unadjudicated",
    }[kind]
    union_first = {
        "portable_only": "preserve_portable_only_pending_metadata_review",
        "live_only": "preserve_live_only_intake_pending_portable_review",
        "same_path_conflict": "preserve_both_variants_pending_manual_review",
    }[kind]
    protected = bool(tokens)
    return {
        "relative_path": row["relative_path"],
        "kind": kind,
        "portable": copy.deepcopy(row["portable"]),
        "live": copy.deepcopy(row["live"]),
        "protected": protected,
        "protected_reason": "path_token:" + ",".join(tokens) if protected else None,
        "authority": {
            "portable": "canonical_portable" if row["portable"]["presence"] == "present" else "absent",
            "live": "live_execution_mirror" if row["live"]["presence"] == "present" else "absent",
            "effective": effective_authority,
        },
        "freshness": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "supersession": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "union_first_disposition": "no_action_out_of_scope" if protected else union_first,
        "action_disposition": "no_action_out_of_scope" if protected else "metadata_only_review",
    }


def self_sha256(document: dict[str, Any]) -> str:
    payload = copy.deepcopy(document)
    payload.pop("self_sha256", None)
    return sha256_bytes(canonical_json(payload))


def build_plan_document(queue_path: Path, binding: dict[str, Any], inventory: dict[str, Any]) -> dict[str, Any]:
    binding = validate_binding(binding)
    inventory = validate_inventory(inventory)
    validate_snapshot_against_binding(inventory, binding)
    queue, lineages, primary_ids, post_ids = validate_queue_binding(queue_path, binding)
    frozen_path = Path(binding["original_frozen_plan"]["path"])
    require(raw_sha256_file(frozen_path) == binding["original_frozen_plan"]["sha256"], "original frozen plan preservation drift")
    records = [classify_record(row) for row in inventory["records"]]
    all_ids = sorted(set(primary_ids) | set(post_ids))
    plan_seed = {
        "queue_binding": {
            "queue_id": binding["queue_id"],
            "queue_path": binding["queue_path"],
            "queue_revision": binding["queue_revision"],
            "queue_sha256": binding["queue_sha256"],
            "catalog_sha256": binding["catalog_sha256"],
            "queue_plan_digest": binding["queue_plan_digest"],
        },
        "memory_snapshot": inventory,
        "finding_ids": all_ids,
    }
    document = {
        "schema_version": SCHEMA,
        "operation": "PLAN",
        "route_contract": "CEO_SCOPE_V1",
        "scope": "GLOBAL_CONTROL_PLANE",
        "phase": "PLAN",
        "plan_id": "memory-successor-" + hashlib.sha256(canonical_json(plan_seed)).hexdigest()[:16],
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "queue_binding": {
            "queue_id": binding["queue_id"],
            "queue_path": binding["queue_path"],
            "queue_revision": binding["queue_revision"],
            "queue_sha256": binding["queue_sha256"],
            "queue_state": binding["queue_state"],
            "queue_current_stage": binding["queue_current_stage"],
            "catalog_sha256": binding["catalog_sha256"],
            "plan_digest": binding["queue_plan_digest"],
        },
        "audit_lineages": lineages,
        "finding_ids": {"primary": primary_ids, "post": post_ids, "all": all_ids},
        "original_frozen_plan": copy.deepcopy(binding["original_frozen_plan"]),
        "memory_snapshot": {
            key: copy.deepcopy(inventory[key])
            for key in (
                "portable_root", "live_root", "portable_count", "live_count", "portable_digest", "live_digest",
                "difference_count", "class_totals", "protected_count",
            )
        },
        "records": records,
        "authorization": {
            "mutation_authority": False,
            "direct_queue_mutation": False,
            "runtime_memory_mutation": False,
            "live_sync_authorized": False,
            "current_rebuild_authorized": False,
            "deletion_allowed": False,
            "provider_action_authorized": False,
        },
        "self_sha256": "",
    }
    document["self_sha256"] = self_sha256(document)
    validate_plan_document(document, binding, inventory)
    require(document["audit_lineages"] == lineages, "plan audit lineage construction drift")
    require(document["finding_ids"]["primary"] == primary_ids, "plan primary finding construction drift")
    require(document["finding_ids"]["post"] == post_ids, "plan post finding construction drift")
    return document


def validate_plan_record(value: Any, inventory_row: dict[str, Any], index: int) -> None:
    fields = {
        "relative_path", "kind", "portable", "live", "protected", "protected_reason", "authority",
        "freshness", "supersession", "union_first_disposition", "action_disposition",
    }
    require(isinstance(value, dict) and set(value) == fields, f"plan record {index} fields mismatch")
    expected = classify_record(inventory_row)
    for field in ("relative_path", "kind", "portable", "live", "protected", "protected_reason", "authority", "freshness", "supersession"):
        require(value[field] == expected[field], f"plan record {index} {field} drift")
    if expected["protected"]:
        require(value["union_first_disposition"] == "no_action_out_of_scope", f"protected record {index} cannot become actionable")
        require(value["action_disposition"] == "no_action_out_of_scope", f"protected record {index} cannot become actionable")
    else:
        require(value["union_first_disposition"] == expected["union_first_disposition"], f"plan record {index} union disposition drift")
        require(value["action_disposition"] == "metadata_only_review", f"plan record {index} action disposition drift")


def validate_plan_document(plan: Any, binding: dict[str, Any], inventory: dict[str, Any]) -> dict[str, Any]:
    fields = {
        "schema_version", "operation", "route_contract", "scope", "phase", "plan_id", "generated_at", "queue_binding",
        "audit_lineages", "finding_ids", "original_frozen_plan", "memory_snapshot", "records", "authorization", "self_sha256",
    }
    require(isinstance(plan, dict) and set(plan) == fields, "plan fields mismatch")
    require(plan.get("schema_version") == SCHEMA, "plan schema mismatch")
    require(plan.get("operation") == "PLAN", "plan operation mismatch")
    require(plan.get("route_contract") == "CEO_SCOPE_V1", "plan route contract mismatch")
    require(plan.get("scope") == "GLOBAL_CONTROL_PLANE", "plan scope mismatch")
    require(plan.get("phase") == "PLAN", "plan phase mismatch")
    require(isinstance(plan.get("plan_id"), str) and re.fullmatch(r"memory-successor-[0-9a-f]{16}", plan["plan_id"]) is not None, "plan ID is invalid")
    require(isinstance(plan.get("generated_at"), str) and bool(plan["generated_at"]), "plan generated_at is invalid")
    expected_binding = {
        "queue_id": binding["queue_id"], "queue_path": binding["queue_path"], "queue_revision": binding["queue_revision"],
        "queue_sha256": binding["queue_sha256"], "queue_state": binding["queue_state"],
        "queue_current_stage": binding["queue_current_stage"], "catalog_sha256": binding["catalog_sha256"],
        "plan_digest": binding["queue_plan_digest"],
    }
    require(plan.get("queue_binding") == expected_binding, "plan queue binding drift")
    expected_snapshot = {
        key: inventory[key]
        for key in (
            "portable_root", "live_root", "portable_count", "live_count", "portable_digest", "live_digest",
            "difference_count", "class_totals", "protected_count",
        )
    }
    require(plan.get("memory_snapshot") == expected_snapshot, "plan memory snapshot drift")
    require(plan.get("original_frozen_plan") == binding["original_frozen_plan"], "plan original frozen plan binding drift")
    require(isinstance(plan.get("audit_lineages"), dict) and set(plan["audit_lineages"]) == {"primary", "post"}, "plan audit lineages mismatch")
    for name, expected in (("primary", binding["primary_audit"]), ("post", binding["post_audit"])):
        lineage = safe_lineage(plan["audit_lineages"].get(name), f"plan {name} lineage")
        require(lineage["audit_id"] == expected["audit_id"] and lineage["artifact_set_sha256"] == expected["artifact_set_sha256"], f"plan {name} audit lineage drift")
    finding_ids = plan.get("finding_ids")
    require(isinstance(finding_ids, dict) and set(finding_ids) == {"primary", "post", "all"}, "plan finding_ids mismatch")
    for label in ("primary", "post", "all"):
        rows = finding_ids[label]
        require(isinstance(rows, list) and len(rows) == len(set(rows)), f"plan {label} finding IDs mismatch")
        require(all(isinstance(item, str) and FINDING_ID.fullmatch(item) is not None for item in rows), f"plan {label} finding ID is invalid")
    require(finding_ids["all"] == sorted(finding_ids["all"]), "plan all finding IDs must be sorted")
    require(finding_ids["all"] == sorted(set(finding_ids["primary"]) | set(finding_ids["post"])), "plan all finding IDs mismatch")
    records = plan.get("records")
    require(isinstance(records, list) and len(records) == len(inventory["records"]), "plan records mismatch")
    for index, (row, source) in enumerate(zip(records, inventory["records"])):
        validate_plan_record(row, source, index)
    expected_authorization = {
        "mutation_authority": False, "direct_queue_mutation": False, "runtime_memory_mutation": False,
        "live_sync_authorized": False, "current_rebuild_authorized": False, "deletion_allowed": False,
        "provider_action_authorized": False,
    }
    require(plan.get("authorization") == expected_authorization, "plan mutation boundary drift")
    require_sha256(plan.get("self_sha256"), "plan self_sha256")
    require(plan["self_sha256"] == self_sha256(plan), "plan self hash mismatch")
    return plan


def validate_plan_file(plan_path: Path, queue_path: Path, binding: dict[str, Any], inventory: dict[str, Any]) -> dict[str, Any]:
    binding = validate_binding(binding)
    inventory = validate_inventory(inventory)
    validate_snapshot_against_binding(inventory, binding)
    _, lineages, primary_ids, post_ids = validate_queue_binding(queue_path, binding)
    frozen_path = Path(binding["original_frozen_plan"]["path"])
    require(raw_sha256_file(frozen_path) == binding["original_frozen_plan"]["sha256"], "original frozen plan preservation drift")
    plan = read_json(plan_path, "plan")
    validated = validate_plan_document(plan, binding, inventory)
    require(validated["audit_lineages"] == lineages, "plan audit lineage drift")
    require(validated["finding_ids"]["primary"] == primary_ids, "plan primary finding IDs drift")
    require(validated["finding_ids"]["post"] == post_ids, "plan post finding IDs drift")
    return validated


def output_path_for(project_root: Path, output: Path) -> Path:
    project_root = absolute_directory(str(project_root), "project_root")
    require(output.is_absolute(), "output must be absolute")
    output_dir = project_root / OUTPUT_RELATIVE
    absolute_directory(str(output_dir), "canonical remediation output directory")
    require(output.parent == output_dir, "output must be inside the canonical remediation output directory")
    require(output.name.endswith(".json") and output.name.startswith("A1-DURABLE-MEMORY-SUCCESSOR-PLAN-"), "output name is invalid")
    return output


def write_exclusive(path: Path, document: dict[str, Any]) -> None:
    require(not path.exists() and not path.is_symlink(), "output already exists; refusing to overwrite")
    data = canonical_json(document)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise SuccessorPlanError("output already exists; refusing to overwrite") from exc
    except OSError as exc:
        raise SuccessorPlanError("cannot exclusively create plan output") from exc
    try:
        info = os.fstat(descriptor)
        require(stat.S_ISREG(info.st_mode), "plan output is not regular")
        offset = 0
        while offset < len(data):
            offset += os.write(descriptor, data[offset:])
        os.fchmod(descriptor, 0o600)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def build_successor_plan(queue_path: Path, output: Path, binding: dict[str, Any], inventory: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    binding = validate_binding(binding)
    output = output_path_for(Path(binding["project_root"]), output)
    queue_before = raw_sha256_file(queue_path)
    require(queue_before == binding["queue_sha256"], "queue hash drift")
    document = build_plan_document(queue_path, binding, inventory)
    write_exclusive(output, document)
    queue_after = raw_sha256_file(queue_path)
    require(queue_after == queue_before, "queue changed while plan was built")
    receipt = {
        "schema_version": RESULT_SCHEMA,
        "plan_path": str(output),
        "plan_file_sha256": sha256_file(output),
        "plan_self_sha256": document["self_sha256"],
        "queue_sha256_before": queue_before,
        "queue_sha256_after": queue_after,
        "memory_snapshot": document["memory_snapshot"],
        "class_totals": document["memory_snapshot"]["class_totals"],
        "protected_count": document["memory_snapshot"]["protected_count"],
        "writes": {
            "plan_artifact_created": True,
            "queue": False,
            "portable_memory": False,
            "live_memory": False,
            "live_sync": False,
            "current": False,
        },
    }
    return document, receipt


def binding_from_json(value: str) -> dict[str, Any]:
    parsed = parse_json_text(value, "binding JSON")
    require(isinstance(parsed, dict), "binding JSON must be an object")
    return parsed


def inventory_from_json(value: str) -> dict[str, Any]:
    parsed = parse_json_text(value, "inventory JSON")
    require(isinstance(parsed, dict), "inventory JSON must be an object")
    return parsed


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="hash memory bytes into a metadata-only inventory ledger")
    scan.add_argument("--portable-root", required=True, type=Path)
    scan.add_argument("--live-root", required=True, type=Path)
    build = commands.add_parser("build", help="exclusively create a successor plan from a verified inventory ledger")
    build.add_argument("--queue", required=True, type=Path)
    build.add_argument("--output", required=True, type=Path)
    build.add_argument("--binding-json", required=True)
    build.add_argument("--inventory-json", required=True)
    validate = commands.add_parser("validate", help="validate one existing successor plan without mutation")
    validate.add_argument("--queue", required=True, type=Path)
    validate.add_argument("--plan", required=True, type=Path)
    validate.add_argument("--binding-json", required=True)
    validate.add_argument("--inventory-json", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "scan":
            result = scan_memory_roots(args.portable_root, args.live_root)
        else:
            binding = binding_from_json(args.binding_json)
            inventory = inventory_from_json(args.inventory_json)
            if args.command == "build":
                _, result = build_successor_plan(args.queue, args.output, binding, inventory)
            else:
                plan = validate_plan_file(args.plan, args.queue, binding, inventory)
                result = {
                    "schema_version": RESULT_SCHEMA,
                    "ok": True,
                    "plan_path": str(args.plan),
                    "plan_file_sha256": sha256_file(args.plan),
                    "plan_self_sha256": plan["self_sha256"],
                }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (SuccessorPlanError, OSError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
