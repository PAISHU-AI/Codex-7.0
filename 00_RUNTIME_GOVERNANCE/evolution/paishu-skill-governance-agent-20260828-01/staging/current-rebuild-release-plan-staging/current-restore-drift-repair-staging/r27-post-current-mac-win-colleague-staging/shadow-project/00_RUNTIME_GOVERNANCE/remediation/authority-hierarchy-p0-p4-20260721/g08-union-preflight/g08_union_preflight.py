#!/usr/bin/env python3
"""Create a no-authority G08 Portable/Live memory reconciliation preflight.

The helper is deliberately isolated from the runtime executor.  It inventories
two exact roots through the canonical privacy gate, publishes metadata and
hashes only, and fails closed on same-path conflicts.  It never writes either
Runtime root, selects a conflict winner, or emits source contents.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


AUDIT_SCHEMA = "paishu-ceo-agent/g08-memory-union-preflight-audit-v1"
PLAN_SCHEMA = "paishu-ceo-agent/g08-memory-union-preflight-plan-v1"


class PreflightError(RuntimeError):
    """The bounded preflight cannot create a safe, content-free record."""


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def digest(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def load_union(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if not resolved.is_file() or resolved.is_symlink():
        raise PreflightError("durable-memory executor must be a regular file")
    spec = importlib.util.spec_from_file_location("paishu_g08_union", resolved)
    if spec is None or spec.loader is None:
        raise PreflightError("cannot load durable-memory executor")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def safe_root(path: Path, label: str) -> Path:
    resolved = path.resolve(strict=True)
    if not path.is_absolute() or path.is_symlink() or not resolved.is_dir() or resolved.is_symlink():
        raise PreflightError(f"{label} must be an absolute non-symlink directory")
    return resolved


def safe_new_output(path: Path) -> Path:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise PreflightError("output must be a new absolute path beneath an existing directory")
    return path


def write_new_json(path: Path, value: dict[str, Any]) -> None:
    payload = canonical_json(value)
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, 0o600)
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def content_class(relative: str) -> str:
    if relative.startswith("rollout_summaries/"):
        return "redacted-rollout-summary"
    if relative in {"MEMORY.md", "memory_summary.md", "raw_memories.md"}:
        return "redacted-user-preference"
    return "durable-runtime-governance"


def line_metrics(left: Path, right: Path) -> dict[str, Any]:
    """Return proof-only comparison metrics without retaining a single line."""
    try:
        left_lines = left.read_text(encoding="utf-8").splitlines(keepends=True)
        right_lines = right.read_text(encoding="utf-8").splitlines(keepends=True)
    except UnicodeDecodeError:
        return {"utf8": False, "owner_review_required": True}
    left_hashes = [hashlib.sha256(line.encode("utf-8")).hexdigest() for line in left_lines]
    right_hashes = [hashlib.sha256(line.encode("utf-8")).hexdigest() for line in right_lines]
    left_counter, right_counter = Counter(left_hashes), Counter(right_hashes)
    return {
        "utf8": True,
        "live_line_count": len(left_hashes),
        "portable_line_count": len(right_hashes),
        "live_unique_line_instances": sum((left_counter - right_counter).values()),
        "portable_unique_line_instances": sum((right_counter - left_counter).values()),
        "owner_review_required": True,
    }


def path_meta(value: dict[str, Any] | None) -> dict[str, Any]:
    return {"kind": "absent"} if value is None else {"kind": "file", **value}


def classify(
    union: Any, live_root: Path, portable_root: Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    live, portable = union.inventory(live_root), union.inventory(portable_root)
    differences = sorted(union._difference_paths(live, portable))
    items: list[dict[str, Any]] = []
    counts = {"live_only": 0, "portable_only": 0, "same_path_conflict": 0, "privacy_rejected": 0}
    for index, relative in enumerate(differences, start=1):
        live_meta, portable_meta = live.get(relative), portable.get(relative)
        classification = (
            "live_only" if portable_meta is None else "portable_only" if live_meta is None else "same_path_conflict"
        )
        counts[classification] += 1
        item: dict[str, Any] = {
            "id": f"G08-MEM-{index:03d}",
            "relative_path": relative,
            "classification": classification,
            "content_class": content_class(relative),
            "before": {"live": path_meta(live_meta), "portable": path_meta(portable_meta)},
        }
        privacy: dict[str, str] = {}
        for side, root, meta in (("live", live_root, live_meta), ("portable", portable_root, portable_meta)):
            if meta is None:
                continue
            try:
                union._privacy_check(root / relative, relative, item["content_class"])
                privacy[side] = "pass"
            except Exception:
                privacy[side] = "rejected"
                counts["privacy_rejected"] += 1
        item["privacy"] = privacy
        if classification == "portable_only":
            item["next_phase"] = {
                "action_class": "A4",
                "source": "portable",
                "target": "live",
                "target_realpath": str((live_root / relative).resolve(strict=False)),
                "target_precondition": path_meta(live_meta),
            }
        elif classification == "live_only":
            item["next_phase"] = {
                "action_class": "A3",
                "operation": "portable_candidate_required",
                "candidate_target_realpath": str((portable_root / relative).resolve(strict=False)),
                "target_precondition": path_meta(portable_meta),
            }
        else:
            item["conflict_metrics"] = line_metrics(live_root / relative, portable_root / relative)
            item["next_phase"] = {
                "action_class": "A3",
                "operation": "reviewed_lossless_union_candidate_required",
                "candidate_target_realpath": str((portable_root / relative).resolve(strict=False)),
                "target_precondition": path_meta(portable_meta),
            }
        items.append(item)
    audit_body = {
        "schema_version": AUDIT_SCHEMA,
        "operation": "read_only_preflight",
        "roots": {"live": str(live_root), "portable": str(portable_root)},
        "inventories": {
            "live_count": len(live),
            "portable_count": len(portable),
            "live_sha256": union.inventory_digest(live),
            "portable_sha256": union.inventory_digest(portable),
        },
        "difference_count": len(differences),
        "classification_counts": counts,
        "items": items,
        "memory_mutation_performed": False,
        "raw_content_persisted": False,
    }
    audit = {**audit_body, "audit_sha256": digest(audit_body)}
    unresolved = [item["id"] for item in items if item["classification"] == "same_path_conflict" or "rejected" in item["privacy"].values()]
    plan_body = {
        "schema_version": PLAN_SCHEMA,
        "source_audit_sha256": audit["audit_sha256"],
        "status": "manual_check" if unresolved else "candidate_compilation_required",
        "mutation_authority": False,
        "delete_allowed": False,
        "current_package_authority": False,
        "same_path_conflicts": unresolved,
        "portable_a3_targets": sorted({item["next_phase"].get("candidate_target_realpath") for item in items if item["next_phase"]["action_class"] == "A3"}),
        "live_a4_targets": sorted({item["next_phase"].get("target_realpath") for item in items if item["next_phase"]["action_class"] == "A4"}),
        "rollback_scope": "Only exact, plan-bound targets written in the same later transaction; no deletion and no cross-stage rollback authority.",
        "required_gates": [
            "fresh-inventory-and-prehash-recheck",
            "privacy-and-symlink-recheck",
            "reviewed-lossless-candidate-for-every-same-path-conflict",
            "exact-A3-Portable-promotion",
            "fresh-A4-Portable-to-Live-mirror-with-platform-permission",
            "fresh-session-settlement-before-Current-or-release",
        ],
        "memory_mutation_performed": False,
        "raw_content_persisted": False,
    }
    return audit, {**plan_body, "plan_sha256": digest(plan_body)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--union-script", type=Path, required=True)
    parser.add_argument("--live-root", type=Path, required=True)
    parser.add_argument("--portable-root", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    parser.add_argument("--plan-output", type=Path, required=True)
    args = parser.parse_args(argv)
    audit_output, plan_output = safe_new_output(args.audit_output), safe_new_output(args.plan_output)
    union = load_union(args.union_script)
    audit, plan = classify(union, safe_root(args.live_root, "live root"), safe_root(args.portable_root, "portable root"))
    write_new_json(audit_output, audit)
    try:
        write_new_json(plan_output, plan)
    except Exception:
        audit_output.unlink(missing_ok=True)
        raise
    print(json.dumps({
        "ok": True,
        "audit_sha256": audit["audit_sha256"],
        "plan_sha256": plan["plan_sha256"],
        "difference_count": audit["difference_count"],
        "status": plan["status"],
        "same_path_conflict_count": len(plan["same_path_conflicts"]),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
