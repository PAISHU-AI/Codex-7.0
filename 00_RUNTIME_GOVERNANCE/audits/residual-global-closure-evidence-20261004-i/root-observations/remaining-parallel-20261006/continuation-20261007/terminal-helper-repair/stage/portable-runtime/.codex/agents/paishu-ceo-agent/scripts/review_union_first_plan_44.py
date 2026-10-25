#!/usr/bin/env python3
"""Create a redacted, read-only union-first review for the frozen 44-record plan.

This is deliberately a one-plan A1 evidence surface.  It streams bytes only to
recompute SHA-256 fingerprints, never decodes, retains, or emits memory bodies.
It does not call durable_memory_union.py and cannot reconcile, promote, mirror,
or mutate either memory root.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

from durable_memory_successor_plan import (
    BINDING_SCHEMA,
    canonical_json,
    raw_sha256_file,
    read_json,
    scan_memory_roots,
    sha256_file,
    validate_plan_file,
)


SCHEMA = "paishu-ceo-agent/union-first-plan-review-v1"
PROJECT_ROOT = Path(__file__).resolve().parents[5]
REMEDIATION = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/remediation/fde-live-current-20260807"
SOURCE_PLAN = REMEDIATION / "A1-DURABLE-MEMORY-SUCCESSOR-PLAN-REV156-44-READONLY.json"
PREDECESSOR_PLAN = REMEDIATION / "A1-DURABLE-MEMORY-SUCCESSOR-PLAN-REV156-37-READONLY.json"
OUTPUT = REMEDIATION / "A1-UNION-FIRST-REVIEW-REV156-44.json"
CATALOG = PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
REGISTRY = PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json"

EXPECTED = {
    "queue_id": "queue-958e54fce6ab1baa5a4b6f1d",
    "queue_revision": 156,
    "queue_sha256": "bee403774f6ba7fa2ad79435c44cbb75fcc157f5c9706fd09387fb56ba78d0b5",
    "catalog_sha256": "6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5",
    "registry_sha256": "73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71",
    "plan_digest": "ad64c1d7c9368ad7cd2fcf9b96ba3230e600d7a3b8ba04e10df9f6f1d5f4cac0",
    "source_plan_sha256": "ce53517a57b5507bf92f27e1cedd3a9c5429832ec723e0ca66a421fa56dd05b0",
    "source_plan_self_sha256": "sha256:aee143817ecf901f23b424c4ac0e56ae33c10cd4549f5b4cbea17fa8cadbc9ae",
    "predecessor_plan_sha256": "f12ab3c7b5332e4261c76e267c7c9001b529521e6defe138a343e5e5e785b3d8",
    "original_frozen_plan_sha256": "93515ba895245404388433151e4634d9b68d372960d1f40ae82dbdbd146e95d5",
    "record_count": 44,
    "class_totals": {"portable_only": 22, "live_only": 16, "same_path_conflict": 6},
    "protected_count": 8,
}

AUTHORIZATION = {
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
}

FORBIDDEN_OUTPUT_KEYS = {"relative_path", "body", "prose", "raw_content", "source_text"}


class ReviewError(RuntimeError):
    """Raised when the one-plan review is unsafe or its proof is malformed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReviewError(message)


def raw_sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_bytes(payload: bytes) -> str:
    return "sha256:" + raw_sha256_bytes(payload)


def redacted_path_sha256(relative_path: str) -> str:
    return sha256_bytes(relative_path.encode("utf-8"))


def canonical_regular(path: Path, label: str) -> Path:
    try:
        resolved = path.resolve(strict=True)
        info = os.lstat(path)
    except OSError as exc:
        raise ReviewError(f"{label} is unavailable") from exc
    require(resolved == path, f"{label} realpath drift")
    require(not path.is_symlink() and stat.S_ISREG(info.st_mode), f"{label} is not a regular non-symlink file")
    return path


def self_sha256(document: dict[str, Any]) -> str:
    body = dict(document)
    body.pop("self_sha256", None)
    return sha256_bytes(canonical_json(body))


def audit_binding(lineage: dict[str, Any], label: str) -> dict[str, Any]:
    require(isinstance(lineage, dict), f"{label} audit lineage is invalid")
    return {"audit_id": lineage.get("audit_id"), "artifact_set_sha256": lineage.get("artifact_set_sha256")}


def expected_disposition(kind: str, protected: bool) -> str:
    if protected:
        return "no_action_out_of_scope"
    return {
        "portable_only": "preserve_portable_only_pending_metadata_review",
        "live_only": "preserve_live_only_intake_pending_portable_review",
        "same_path_conflict": "preserve_both_variants_pending_manual_review",
    }[kind]


def expected_resolution(kind: str, protected: bool) -> str:
    if protected:
        return "no_action_out_of_scope"
    if kind == "same_path_conflict":
        return "manual_conflict_review_required"
    return "manual_intake_review_required"


def source_binding(plan: dict[str, Any]) -> dict[str, Any]:
    queue = plan.get("queue_binding")
    audits = plan.get("audit_lineages")
    require(isinstance(queue, dict) and isinstance(audits, dict), "source plan binding is invalid")
    return {
        "schema_version": BINDING_SCHEMA,
        "project_root": str(PROJECT_ROOT),
        "queue_id": queue.get("queue_id"),
        "queue_path": queue.get("queue_path"),
        "queue_revision": queue.get("queue_revision"),
        "queue_sha256": queue.get("queue_sha256"),
        "queue_state": queue.get("queue_state"),
        "queue_current_stage": queue.get("queue_current_stage"),
        "catalog_sha256": queue.get("catalog_sha256"),
        "queue_plan_digest": queue.get("plan_digest"),
        "primary_audit": audit_binding(audits.get("primary"), "primary"),
        "post_audit": audit_binding(audits.get("post"), "post"),
        "memory_snapshot": plan.get("memory_snapshot"),
        "original_frozen_plan": plan.get("original_frozen_plan"),
    }


def assert_exact_source_plan(plan: dict[str, Any]) -> None:
    require(plan.get("schema_version") == "paishu-ceo-agent/durable-memory-successor-plan-v1", "source plan schema drift")
    require(plan.get("self_sha256") == EXPECTED["source_plan_self_sha256"], "source plan self hash drift")
    queue = plan.get("queue_binding")
    require(isinstance(queue, dict), "source plan queue binding is invalid")
    for key in ("queue_id", "queue_revision", "queue_sha256", "catalog_sha256"):
        require(queue.get(key) == EXPECTED[key], f"source plan {key} drift")
    require(queue.get("plan_digest") == EXPECTED["plan_digest"], "source plan digest drift")
    snapshot = plan.get("memory_snapshot")
    require(isinstance(snapshot, dict), "source plan memory snapshot is invalid")
    require(snapshot.get("difference_count") == EXPECTED["record_count"], "source plan record count drift")
    require(snapshot.get("class_totals") == EXPECTED["class_totals"], "source plan class totals drift")
    require(snapshot.get("protected_count") == EXPECTED["protected_count"], "source plan protected count drift")
    frozen = plan.get("original_frozen_plan")
    require(isinstance(frozen, dict), "source plan original frozen plan is invalid")
    require(frozen.get("sha256") == EXPECTED["original_frozen_plan_sha256"], "source plan original frozen plan hash drift")
    authorization = plan.get("authorization")
    require(isinstance(authorization, dict) and all(value is False for value in authorization.values()), "source plan authorization drift")


def current_record_map(inventory: dict[str, Any]) -> dict[str, dict[str, Any]]:
    records = inventory.get("records")
    require(isinstance(records, list), "current inventory records are invalid")
    mapping: dict[str, dict[str, Any]] = {}
    for row in records:
        require(isinstance(row, dict) and isinstance(row.get("relative_path"), str), "current inventory row is invalid")
        relative = row["relative_path"]
        require(relative not in mapping, "current inventory has duplicate paths")
        mapping[relative] = row
    return mapping


def fingerprint(value: dict[str, Any]) -> dict[str, Any]:
    require(isinstance(value, dict), "fingerprint is invalid")
    required = {"presence", "sha256", "mode", "size"}
    require(set(value) == required, "fingerprint fields drift")
    return {key: value[key] for key in ("presence", "sha256", "mode", "size")}


def redact_record(source: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    relative = source.get("relative_path")
    kind = source.get("kind")
    protected = source.get("protected")
    require(isinstance(relative, str) and kind in EXPECTED["class_totals"] and isinstance(protected, bool), "source record is invalid")
    require(source.get("portable") == current.get("portable") and source.get("live") == current.get("live"), "current side fingerprint drift")
    require(source.get("union_first_disposition") == expected_disposition(kind, protected), "source union-first disposition drift")
    authority = source.get("authority")
    freshness = source.get("freshness")
    supersession = source.get("supersession")
    require(isinstance(authority, dict) and isinstance(freshness, dict) and isinstance(supersession, dict), "source review metadata is invalid")
    require(freshness.get("status") == "blocked_review" and supersession.get("status") == "blocked_review", "source review status drift")
    return {
        "record_id": "record-" + raw_sha256_bytes(relative.encode("utf-8"))[:24],
        "path_sha256": redacted_path_sha256(relative),
        "kind": kind,
        "protected": protected,
        "protected_reason": "protected_path" if protected else None,
        "portable": fingerprint(source["portable"]),
        "live": fingerprint(source["live"]),
        "authority": {key: authority.get(key) for key in ("portable", "live", "effective")},
        "freshness": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "supersession": {"status": "blocked_review", "reason": "metadata_not_inspected"},
        "union_first_disposition": source["union_first_disposition"],
        "review_resolution": expected_resolution(kind, protected),
        "metadata_extraction": "not_performed",
    }


def validate_catalog_and_registry() -> None:
    canonical_regular(CATALOG, "catalog")
    canonical_regular(REGISTRY, "internal capability registry")
    require(raw_sha256_file(CATALOG) == EXPECTED["catalog_sha256"], "catalog file hash drift")
    require(raw_sha256_file(REGISTRY) == EXPECTED["registry_sha256"], "internal capability registry hash drift")


def preflight() -> dict[str, Any]:
    canonical_regular(SOURCE_PLAN, "source successor plan")
    canonical_regular(PREDECESSOR_PLAN, "predecessor successor plan")
    require(raw_sha256_file(SOURCE_PLAN) == EXPECTED["source_plan_sha256"], "source successor plan file hash drift")
    require(raw_sha256_file(PREDECESSOR_PLAN) == EXPECTED["predecessor_plan_sha256"], "predecessor successor plan hash drift")
    validate_catalog_and_registry()

    plan = read_json(SOURCE_PLAN, "source successor plan")
    require(isinstance(plan, dict), "source successor plan is invalid")
    assert_exact_source_plan(plan)
    binding = source_binding(plan)
    snapshot = plan["memory_snapshot"]
    inventory = scan_memory_roots(Path(snapshot["portable_root"]), Path(snapshot["live_root"]))
    validated = validate_plan_file(SOURCE_PLAN, Path(binding["queue_path"]), binding, inventory)
    require(validated == plan, "source successor plan validation drift")
    current = current_record_map(inventory)
    source_records = plan.get("records")
    require(isinstance(source_records, list) and len(source_records) == EXPECTED["record_count"], "source record set drift")
    review_records = [redact_record(row, current.get(row.get("relative_path"), {})) for row in source_records]
    require(len({row["record_id"] for row in review_records}) == EXPECTED["record_count"], "review record ID collision")
    totals = {kind: sum(row["kind"] == kind for row in review_records) for kind in EXPECTED["class_totals"]}
    require(totals == EXPECTED["class_totals"], "review class totals drift")
    protected_count = sum(row["protected"] for row in review_records)
    require(protected_count == EXPECTED["protected_count"], "review protected count drift")
    queue = plan["queue_binding"]
    return {
        "source_plan": {
            "file_sha256": "sha256:" + EXPECTED["source_plan_sha256"],
            "self_sha256": plan["self_sha256"],
            "predecessor_file_sha256": "sha256:" + EXPECTED["predecessor_plan_sha256"],
            "original_frozen_plan_sha256": "sha256:" + EXPECTED["original_frozen_plan_sha256"],
        },
        "queue": {
            "queue_id": queue["queue_id"],
            "revision": queue["queue_revision"],
            "sha256": "sha256:" + queue["queue_sha256"],
            "state": queue["queue_state"],
            "stage": queue["queue_current_stage"],
            "catalog_sha256": "sha256:" + queue["catalog_sha256"],
            "plan_digest": "sha256:" + queue["plan_digest"],
        },
        "audit_lineages": {
            label: {"audit_id": lineage["audit_id"], "artifact_set_sha256": "sha256:" + lineage["artifact_set_sha256"]}
            for label, lineage in plan["audit_lineages"].items()
        },
        "finding_ids": plan["finding_ids"],
        "snapshot": {
            key: inventory[key]
            for key in (
                "portable_count", "live_count", "portable_digest", "live_digest",
                "difference_count", "class_totals", "protected_count",
            )
        },
        "registry_sha256": "sha256:" + EXPECTED["registry_sha256"],
        "review_records": review_records,
    }


def preflight_three_times() -> tuple[dict[str, Any], list[str]]:
    snapshots = [preflight() for _ in range(3)]
    hashes = [sha256_bytes(canonical_json(snapshot)) for snapshot in snapshots]
    require(len(set(hashes)) == 1, "three preflight snapshots differ")
    return snapshots[0], hashes


def reject_raw_paths(value: Any) -> None:
    if isinstance(value, dict):
        require(not FORBIDDEN_OUTPUT_KEYS.intersection(value), "artifact exposes a forbidden raw-content key")
        for child in value.values():
            reject_raw_paths(child)
    elif isinstance(value, list):
        for child in value:
            reject_raw_paths(child)


def build_artifact(snapshot: dict[str, Any], preflight_hashes: list[str]) -> dict[str, Any]:
    artifact = {
        "schema_version": SCHEMA,
        "scope": "A1_METADATA_ONLY_UNION_FIRST_REVIEW",
        "operation": "REVIEW",
        "source_binding": {
            **snapshot["source_plan"],
            "queue": snapshot["queue"],
            "audit_lineages": snapshot["audit_lineages"],
            "finding_ids": snapshot["finding_ids"],
            "catalog_registry_sha256": snapshot["registry_sha256"],
        },
        "current_snapshot": snapshot["snapshot"],
        "preflight_snapshot_sha256": preflight_hashes,
        "review_records": snapshot["review_records"],
        "authorization": dict(AUTHORIZATION),
        "next_safe_action": "obtain a separate exact, reviewed, union-first resolution authorization; this artifact permits no apply",
    }
    artifact["self_sha256"] = self_sha256(artifact)
    validate_artifact(artifact)
    return artifact


def validate_artifact(artifact: Any) -> dict[str, Any]:
    require(isinstance(artifact, dict), "artifact is invalid")
    fields = {
        "schema_version", "scope", "operation", "source_binding", "current_snapshot",
        "preflight_snapshot_sha256", "review_records", "authorization", "next_safe_action", "self_sha256",
    }
    require(set(artifact) == fields, "artifact fields drift")
    require(artifact["schema_version"] == SCHEMA, "artifact schema drift")
    require(artifact["scope"] == "A1_METADATA_ONLY_UNION_FIRST_REVIEW", "artifact scope drift")
    require(artifact["operation"] == "REVIEW", "artifact operation drift")
    require(artifact["authorization"] == AUTHORIZATION, "artifact authorization drift")
    require(artifact["self_sha256"] == self_sha256(artifact), "artifact self hash drift")
    snapshots = artifact["preflight_snapshot_sha256"]
    require(isinstance(snapshots, list) and len(snapshots) == 3 and len(set(snapshots)) == 1, "artifact preflight binding drift")
    require(all(isinstance(value, str) and value.startswith("sha256:") and len(value) == 71 for value in snapshots), "artifact preflight hash is invalid")
    records = artifact["review_records"]
    require(isinstance(records, list) and len(records) == EXPECTED["record_count"], "artifact record count drift")
    require(len({row.get("record_id") for row in records if isinstance(row, dict)}) == EXPECTED["record_count"], "artifact record IDs drift")
    totals = {kind: sum(isinstance(row, dict) and row.get("kind") == kind for row in records) for kind in EXPECTED["class_totals"]}
    require(totals == EXPECTED["class_totals"], "artifact class totals drift")
    require(sum(isinstance(row, dict) and row.get("protected") is True for row in records) == EXPECTED["protected_count"], "artifact protected count drift")
    for row in records:
        require(isinstance(row, dict), "artifact review record is invalid")
        protected = row.get("protected")
        require(isinstance(protected, bool), "artifact protected flag is invalid")
        require(row.get("review_resolution") == expected_resolution(row.get("kind"), protected), "artifact review resolution drift")
        require(row.get("metadata_extraction") == "not_performed", "artifact metadata extraction drift")
    reject_raw_paths(artifact)
    return artifact


def write_exclusive(path: Path, artifact: dict[str, Any]) -> None:
    require(path == OUTPUT and path.parent == REMEDIATION, "artifact output path drift")
    require(not path.exists() and not path.is_symlink(), "artifact output already exists")
    payload = canonical_json(artifact)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise ReviewError("artifact output already exists") from exc
    except OSError as exc:
        raise ReviewError("cannot exclusively create artifact output") from exc
    try:
        info = os.fstat(descriptor)
        require(stat.S_ISREG(info.st_mode), "artifact output is not regular")
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fchmod(descriptor, 0o600)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def create() -> dict[str, Any]:
    queue_before = raw_sha256_file(Path(str(PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json")))
    require(queue_before == EXPECTED["queue_sha256"], "queue hash drift before review")
    snapshot, hashes = preflight_three_times()
    artifact = build_artifact(snapshot, hashes)
    write_exclusive(OUTPUT, artifact)
    queue_after = raw_sha256_file(Path(str(PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json")))
    require(queue_after == queue_before, "queue changed during review creation")
    loaded = read_json(OUTPUT, "review artifact")
    validate_artifact(loaded)
    info = os.lstat(OUTPUT)
    require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600, "review artifact mode drift")
    return artifact


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create")
    validate = commands.add_parser("validate")
    validate.add_argument("--artifact", required=True, type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "create":
            artifact = create()
            print(json.dumps({"ok": True, "artifact": str(OUTPUT), "self_sha256": artifact["self_sha256"], "review_count": len(artifact["review_records"])}, sort_keys=True))
        else:
            path = args.artifact.resolve(strict=True)
            require(path == OUTPUT, "only the frozen review artifact is valid")
            artifact = read_json(path, "review artifact")
            validate_artifact(artifact)
            print(json.dumps({"ok": True, "self_sha256": artifact["self_sha256"], "review_count": len(artifact["review_records"])}, sort_keys=True))
        return 0
    except (ReviewError, OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
