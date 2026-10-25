#!/usr/bin/env python3
"""Build an exact, no-prose memory-remediation plan from a redacted review.

The plan is a restricted project governance artifact.  It may bind exact file
paths, hashes, sizes, and modes needed by the durable Queue; it never decodes,
prints, or stores memory prose, excerpts, or token values.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from generic_memory_source_review import (  # local project-owned A1 helper
        ReviewError,
        _canonical_directory,
        _path_digest,
        review,
    )
except ModuleNotFoundError:  # supports isolated test loading without a sys.path edit
    _review_path = Path(__file__).with_name("generic_memory_source_review.py")
    _review_spec = importlib.util.spec_from_file_location("generic_memory_source_review", _review_path)
    assert _review_spec and _review_spec.loader
    _review_module = importlib.util.module_from_spec(_review_spec)
    _review_spec.loader.exec_module(_review_module)
    ReviewError = _review_module.ReviewError
    _canonical_directory = _review_module._canonical_directory
    _path_digest = _review_module._path_digest
    review = _review_module.review


SCHEMA = "paishu-governance/exact-memory-remediation-plan-v1"
REVIEW_SCHEMA = "paishu-governance/generic-memory-source-review-v1"
ALLOWLIST_SCHEMA = "paishu-ceo-agent/durable-memory-union-allowlist-v1"
ALLOWED_SUFFIXES = frozenset({".json", ".jsonl", ".md", ".toml", ".txt"})
MAX_BYTES = 2 * 1024 * 1024


class PlanError(RuntimeError):
    """Raised when exact target bindings cannot safely be prepared."""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_review(path: Path) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise PlanError("review path must be an absolute regular file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PlanError("review cannot be parsed") from exc
    if not isinstance(value, dict) or value.get("schema") != REVIEW_SCHEMA:
        raise PlanError("review schema mismatch")
    return value


def _record(root: Path, relative_path: str) -> dict[str, Any] | None:
    path = root / relative_path
    if not path.exists():
        return None
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode) or stat.S_ISLNK(before.st_mode):
        raise PlanError("memory entry must be a regular non-symlink file")
    if path.suffix.lower() not in ALLOWED_SUFFIXES or before.st_size > MAX_BYTES:
        raise PlanError("memory entry is outside the durable-plan eligibility boundary")
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags)
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or opened.st_dev != before.st_dev or opened.st_ino != before.st_ino:
            raise PlanError("memory entry changed before protected metadata read")
    finally:
        os.close(descriptor)
    return {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "size": before.st_size,
        "mode": f"{stat.S_IMODE(before.st_mode):04o}",
    }


def _binding(root_name: str, root: Path, relative_path: str, record: dict[str, Any] | None) -> dict[str, Any]:
    realpath = root / relative_path
    return {
        "root": root_name,
        "realpath": str(realpath),
        "pre_hash": "missing" if record is None else record["sha256"],
        "pre_mode": "missing" if record is None else record["mode"],
        "pre_size": 0 if record is None else record["size"],
    }


def _operation(difference_class: str) -> tuple[str, str, str, str]:
    if difference_class == "portable_only":
        return "PORTABLE_TO_LIVE_ADDITIVE_MIRROR", "A4", "portable", "live"
    if difference_class == "live_only":
        return "PROMOTE_LIVE_CANDIDATE_TO_PORTABLE", "A3", "live", "portable"
    if difference_class == "same_path_conflict":
        return "PORTABLE_TO_LIVE_OVERWRITE", "A4", "portable", "live"
    raise PlanError("unknown difference class")


def _group_name(difference_class: str, protected: bool) -> str:
    prefix = "protected_" if protected else ""
    return {
        "portable_only": f"{prefix}live_additive_mirrors",
        "live_only": f"{prefix}portable_promotions",
        "same_path_conflict": f"{prefix}live_overwrites",
    }[difference_class]


def _verify_same_redacted_review(stored: dict[str, Any], fresh: dict[str, Any]) -> None:
    fields = ("snapshots", "difference_summary", "targets")
    if any(stored.get(field) != fresh.get(field) for field in fields):
        raise PlanError("memory source review is stale")
    if stored.get("closure_gate", {}).get("blocked_by_privacy_signal") is not False:
        raise PlanError("source review contains a privacy blocker")


def build_plan(portable_root_raw: str, live_root_raw: str, review_path: Path) -> dict[str, Any]:
    portable_root = _canonical_directory(portable_root_raw)
    live_root = _canonical_directory(live_root_raw)
    stored = _read_review(review_path)
    # This re-scan uses the same bounded hash-and-signal pass as the redacted
    # review.  It compares only metadata and refuses any drift before binding.
    fresh = review(str(portable_root), str(live_root))
    _verify_same_redacted_review(stored, fresh)

    rows: list[dict[str, Any]] = []
    group_rows: dict[str, list[str]] = {}
    portable_records = {str((portable_root / relative).relative_to(portable_root)): relative
                        for relative in _difference_paths(portable_root, live_root)}
    # `_difference_paths` returns normalized relative paths; retain it only in
    # process memory until this restricted target-binding plan is emitted.
    for relative_path in sorted(portable_records.values()):
        expected = next((row for row in fresh["targets"] if row["target_id"] == _path_digest(relative_path)), None)
        if expected is None:
            raise PlanError("review target mapping failed")
        portable_record = _record(portable_root, relative_path)
        live_record = _record(live_root, relative_path)
        difference_class = expected["difference_class"]
        protected = expected["protected_category"]
        signals = set((expected.get("portable") or {}).get("secret_signal_types", [])) | set(
            (expected.get("live") or {}).get("secret_signal_types", [])
        )
        if signals:
            raise PlanError("memory target has a bounded privacy signal")
        operation, action_class, source_root, target_root = _operation(difference_class)
        source_record = portable_record if source_root == "portable" else live_record
        target_record = portable_record if target_root == "portable" else live_record
        if source_record is None:
            raise PlanError("operation source is missing")
        group = _group_name(difference_class, protected)
        target = {
            "target_id": expected["target_id"],
            "relative_path": relative_path,
            "protected_category": protected,
            "content_class": "durable-runtime-governance",
            "durable": True,
            "non_secret": True,
            "difference_class": difference_class,
            "operation": operation,
            "action_class": action_class,
            "slice_group": group,
            "source": _binding(source_root, portable_root if source_root == "portable" else live_root, relative_path, source_record),
            "target": _binding(target_root, portable_root if target_root == "portable" else live_root, relative_path, target_record),
        }
        rows.append(target)
        group_rows.setdefault(group, []).append(target["target_id"])

    if len(rows) != stored["difference_summary"]["total"]:
        raise PlanError("exact target count mismatch")
    action_counts: dict[str, int] = {}
    for row in rows:
        action_counts[row["operation"]] = action_counts.get(row["operation"], 0) + 1
    groups = [
        {
            "slice_group": name,
            "action_class": next(row["action_class"] for row in rows if row["slice_group"] == name),
            "target_ids": sorted(target_ids),
            "target_count": len(target_ids),
        }
        for name, target_ids in sorted(group_rows.items())
    ]
    return {
        "schema": SCHEMA,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_review_sha256": _sha256_file(review_path),
        "privacy": {
            "memory_prose_persisted": False,
            "memory_prose_output": False,
            "token_values_persisted": False,
            "exact_paths_persisted_for_queue_binding": True,
        },
        "root_bindings": {
            "portable_root": str(portable_root),
            "live_root": str(live_root),
            "portable_inventory_sha256": fresh["snapshots"]["portable"]["inventory_sha256"],
            "live_inventory_sha256": fresh["snapshots"]["live"]["inventory_sha256"],
        },
        "summary": {
            "target_count": len(rows),
            "protected_target_count": sum(row["protected_category"] for row in rows),
            "action_counts": action_counts,
        },
        "targets": rows,
        "phase_slice_groups": groups,
    }


def _difference_paths(portable_root: Path, live_root: Path) -> set[str]:
    def records(root: Path) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for path in root.rglob("*"):
            if not path.is_file() or ".git" in path.parts:
                continue
            relative = str(path.relative_to(root))
            record = _record(root, relative)
            if record is None:
                raise PlanError("memory entry disappeared while preparing bindings")
            result[relative] = record
        return result
    portable = records(portable_root)
    live = records(live_root)
    return {
        relative
        for relative in set(portable) | set(live)
        if relative not in portable
        or relative not in live
        or portable[relative]["sha256"] != live[relative]["sha256"]
    }


def write_exclusive(document: dict[str, Any], output: Path) -> str:
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise PlanError("plan output must be an absent absolute path")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise PlanError("plan output parent must be an existing non-symlink directory")
    payload = (json.dumps(document, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode("utf-8")
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def _read_plan(path: Path) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise PlanError("exact plan path must be an absolute regular file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PlanError("exact plan cannot be parsed") from exc
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise PlanError("exact plan schema mismatch")
    return value


def build_target_bindings_result(plan_path: Path) -> dict[str, Any]:
    """Project the frozen target plan to the Queue's result schema.

    The Queue itself repeats the current pre-hash check under its lock.  This
    helper only projects the already-frozen restricted metadata; it never opens
    a memory root or emits its paths to stdout.
    """
    plan = _read_plan(plan_path)
    rows = plan.get("targets")
    if not isinstance(rows, list) or not rows:
        raise PlanError("exact plan has no targets")
    targets = [row.get("target", {}).get("realpath") for row in rows]
    if any(not isinstance(target, str) or not Path(target).is_absolute() for target in targets):
        raise PlanError("exact plan target realpaths are invalid")
    if len(targets) != len(set(targets)):
        raise PlanError("exact plan target realpaths are not unique")
    hashes = {
        row["target"]["realpath"]: row["target"]["pre_hash"]
        for row in rows
    }
    if any(value != "missing" and not isinstance(value, str) for value in hashes.values()):
        raise PlanError("exact plan target pre-hashes are invalid")
    plan_sha256 = _sha256_file(plan_path)
    return {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            f"Frozen exact target bindings cover {len(rows)} Portable/Live memory targets; "
            f"{plan['summary']['protected_target_count']} protected targets remain in distinct slices."
        ),
        "evidence_refs": [
            f"exact-memory-remediation-plan-sha256:{plan_sha256}",
            f"target-count:{len(rows)}",
            f"protected-target-count:{plan['summary']['protected_target_count']}",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "finding_bindings": [{
            "finding_id": "G01-LIVE-RUNTIME-PARITY-DRIFT",
            "target_realpaths": targets,
            "current_pre_hashes": hashes,
            "compensation_scope": "atomic-per-slice; abort-and-fresh-audit-on-prehash-drift",
        }],
    }


def write_target_bindings_result(plan_path: Path, output: Path) -> str:
    return write_exclusive(build_target_bindings_result(plan_path), output)


def build_a4_mirror_allowlist(plan_path: Path, source_review_path: Path) -> dict[str, Any]:
    """Project only current Portable-to-Live targets into the union allowlist.

    The source review carries no path names.  Its opaque target IDs must match
    the exact A4 rows from the restricted plan before a path-bearing allowlist
    can be emitted for the canonical A4 union executor.
    """
    plan = _read_plan(plan_path)
    review = _read_review(source_review_path)
    review_rows = review.get("targets")
    if not isinstance(review_rows, list):
        raise PlanError("post-A3 source review targets are unavailable")
    review_by_id = {
        row.get("target_id"): row
        for row in review_rows
        if isinstance(row, dict) and isinstance(row.get("target_id"), str)
    }
    if len(review_by_id) != len(review_rows):
        raise PlanError("post-A3 source review target IDs are invalid")
    entries: list[dict[str, Any]] = []
    expected_ids: set[str] = set()
    for row in plan.get("targets", []):
        if not isinstance(row, dict) or row.get("action_class") != "A4":
            continue
        source, target = row.get("source"), row.get("target")
        if (
            row.get("operation") not in {
                "PORTABLE_TO_LIVE_ADDITIVE_MIRROR", "PORTABLE_TO_LIVE_OVERWRITE",
            }
            or not isinstance(source, dict) or not isinstance(target, dict)
            or source.get("root") != "portable" or target.get("root") != "live"
            or not isinstance(row.get("relative_path"), str)
            or row.get("content_class") not in {
                "durable-project-governance", "durable-runtime-governance",
                "redacted-rollout-summary", "redacted-user-preference",
            }
            or row.get("durable") is not True or row.get("non_secret") is not True
            or not isinstance(row.get("target_id"), str)
        ):
            raise PlanError("exact A4 target is outside the durable-union boundary")
        target_id = row["target_id"]
        review_row = review_by_id.get(target_id)
        if (
            not isinstance(review_row, dict)
            or review_row.get("difference_class") != row.get("difference_class")
            or review_row.get("difference_class") not in {"portable_only", "same_path_conflict"}
            or review_row.get("protected_category") is not row.get("protected_category")
        ):
            raise PlanError("post-A3 source review does not match frozen A4 target")
        expected_ids.add(target_id)
        entries.append({
            "relative_path": row["relative_path"],
            "content_class": row["content_class"],
            "durable": True,
            "non_secret": True,
        })
    observed_ids = {
        row["target_id"]
        for row in review_rows
        if row.get("difference_class") in {"portable_only", "same_path_conflict"}
    }
    if not entries or expected_ids != observed_ids:
        raise PlanError("A4 allowlist does not exactly cover post-A3 mirror differences")
    if len({entry["relative_path"] for entry in entries}) != len(entries):
        raise PlanError("A4 allowlist has duplicate paths")
    return {"schema_version": ALLOWLIST_SCHEMA, "entries": sorted(entries, key=lambda item: item["relative_path"])}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable-root")
    parser.add_argument("--live-root")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--binding-result", type=Path)
    parser.add_argument("--a4-allowlist-plan", type=Path)
    parser.add_argument("--a4-source-review", type=Path)
    parser.add_argument("--allowlist-output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    try:
        if all((args.portable_root, args.live_root, args.review, args.output)) and not any((args.plan, args.binding_result)):
            document = build_plan(args.portable_root, args.live_root, args.review.resolve(strict=True))
            digest = write_exclusive(document, args.output)
            summary = {
                "output_sha256": digest,
                "target_count": document["summary"]["target_count"],
                "protected_target_count": document["summary"]["protected_target_count"],
                "action_counts": document["summary"]["action_counts"],
                "phase_slice_groups": {
                    row["slice_group"]: row["target_count"] for row in document["phase_slice_groups"]
                },
            }
        elif args.plan and args.binding_result and not any((args.portable_root, args.live_root, args.review, args.output)):
            digest = write_target_bindings_result(args.plan.resolve(strict=True), args.binding_result)
            document = _read_plan(args.plan.resolve(strict=True))
            summary = {
                "output_sha256": digest,
                "target_count": document["summary"]["target_count"],
                "protected_target_count": document["summary"]["protected_target_count"],
                "action_counts": document["summary"]["action_counts"],
            }
        elif args.a4_allowlist_plan and args.a4_source_review and args.allowlist_output and not any((args.portable_root, args.live_root, args.review, args.output, args.plan, args.binding_result)):
            document = build_a4_mirror_allowlist(
                args.a4_allowlist_plan.resolve(strict=True),
                args.a4_source_review.resolve(strict=True),
            )
            digest = write_exclusive(document, args.allowlist_output)
            summary = {"output_sha256": digest, "target_count": len(document["entries"])}
        else:
            raise PlanError("supply a supported exact-plan operation")
    except (OSError, ReviewError, PlanError, ValueError) as exc:
        print(f"memory-remediation-plan failed: {exc}", file=sys.stderr)
        return 2
    summary["memory_prose_output"] = False
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
