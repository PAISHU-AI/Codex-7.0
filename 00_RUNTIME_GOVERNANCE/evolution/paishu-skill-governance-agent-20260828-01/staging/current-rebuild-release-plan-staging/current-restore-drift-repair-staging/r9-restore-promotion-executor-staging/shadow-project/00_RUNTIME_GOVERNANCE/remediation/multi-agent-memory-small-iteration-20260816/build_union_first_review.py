#!/usr/bin/env python3
"""Build a redacted, no-mutation union-first review from a source review."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


SOURCE_SCHEMA = "paishu-governance/generic-memory-source-review-v1"
OUTPUT_SCHEMA = "paishu-governance/union-first-memory-review-candidate-v1"
SHA256 = re.compile(r"[0-9a-f]{64}")
DISPOSITIONS = {
    "portable_only": "preserve_portable_pending_a2_mirror",
    "live_only": "preserve_live_intake_pending_a1_portable_review",
    "same_path_conflict": "preserve_both_variants_pending_manual_merge",
}


class ReviewError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReviewError(message)


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    require(path.is_absolute() and path.is_file() and not path.is_symlink(), "input must be an absolute regular file")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "input must be an object")
    return value


def side(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "memory side is invalid")
    allowed = {"present", "sha256", "size", "mode", "secret_signal_types"}
    require(set(value).issubset(allowed), "memory side exposes an unexpected field")
    signals = value.get("secret_signal_types", [])
    require(isinstance(signals, list) and not signals, "privacy signal blocks the candidate")
    result = {"present": value.get("present") is True}
    if result["present"]:
        require(SHA256.fullmatch(value.get("sha256", "")) is not None, "memory side SHA-256 is invalid")
        result.update({"sha256": value["sha256"], "size": value.get("size"), "mode": value.get("mode")})
    return result


def build(source_path: Path, rejected_plan_path: Path) -> dict[str, Any]:
    source = read_json(source_path)
    require(source.get("schema") == SOURCE_SCHEMA, "source-review schema mismatch")
    gate = source.get("closure_gate")
    require(isinstance(gate, dict) and gate.get("portable_or_live_write_authorized") is False, "source review unexpectedly authorizes mutation")
    require(gate.get("blocked_by_privacy_signal") is False, "source review contains a privacy blocker")
    targets = source.get("targets")
    require(isinstance(targets, list) and targets, "source review has no targets")
    records = []
    counts = {kind: 0 for kind in DISPOSITIONS}
    for row in targets:
        require(isinstance(row, dict), "source-review target is invalid")
        kind = row.get("difference_class")
        require(kind in DISPOSITIONS, "source-review difference class is invalid")
        target_id = row.get("target_id")
        require(SHA256.fullmatch(target_id or "") is not None, "target ID is invalid")
        protected = row.get("protected_category") is True
        disposition = "protected_exact_binding_no_action" if protected else DISPOSITIONS[kind]
        records.append({
            "target_id": target_id,
            "difference_class": kind,
            "protected_category": protected,
            "portable": side(row.get("portable")),
            "live": side(row.get("live")),
            "union_first_disposition": disposition,
            "review_required": "manual_merge" if kind == "same_path_conflict" else "owner_metadata_review",
            "mutation_authority": False,
        })
        counts[kind] += 1
    records.sort(key=lambda item: item["target_id"])
    summary = source.get("difference_summary", {})
    require(summary.get("total") == len(records), "source-review count mismatch")
    require(summary.get("classes") == counts, "source-review class totals mismatch")
    rejected = read_json(rejected_plan_path)
    rejected_counts = rejected.get("summary", {}).get("action_counts", {})
    require(rejected_counts.get("PORTABLE_TO_LIVE_OVERWRITE") == counts["same_path_conflict"], "rejected plan conflict count mismatch")
    document = {
        "schema_version": OUTPUT_SCHEMA,
        "source_review_sha256": sha256_file(source_path),
        "rejected_legacy_plan": {
            "sha256": sha256_file(rejected_plan_path),
            "status": "non_executable_candidate",
            "reason": "same_path_conflicts_must_preserve_both_variants_pending_manual_merge",
        },
        "summary": {
            "target_count": len(records),
            "class_totals": counts,
            "protected_count": sum(row["protected_category"] for row in records),
            "conflicts_blocked_from_overwrite": counts["same_path_conflict"],
        },
        "records": records,
        "authorization": {
            "mutation_authority": False,
            "queue_write": False,
            "portable_write": False,
            "live_write": False,
            "current_write": False,
            "deletion": False,
        },
        "next_safe_action": "bind this review to one fresh non-parallel STATUS-AUDIT successor after exact A1 confirmation",
    }
    document["self_sha256"] = sha256_bytes(canonical(document))
    return document


def write_exclusive(path: Path, value: dict[str, Any]) -> str:
    require(path.is_absolute() and not path.exists() and not path.is_symlink(), "output must be an absent absolute path")
    require(path.parent.is_dir() and not path.parent.is_symlink(), "output parent is invalid")
    payload = json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True).encode() + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_bytes(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-review", type=Path, required=True)
    parser.add_argument("--rejected-plan", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        document = build(args.source_review.resolve(strict=True), args.rejected_plan.resolve(strict=True))
        digest = write_exclusive(args.output.resolve(strict=False), document)
    except (OSError, ValueError, json.JSONDecodeError, ReviewError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "output_sha256": digest, **document["summary"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
