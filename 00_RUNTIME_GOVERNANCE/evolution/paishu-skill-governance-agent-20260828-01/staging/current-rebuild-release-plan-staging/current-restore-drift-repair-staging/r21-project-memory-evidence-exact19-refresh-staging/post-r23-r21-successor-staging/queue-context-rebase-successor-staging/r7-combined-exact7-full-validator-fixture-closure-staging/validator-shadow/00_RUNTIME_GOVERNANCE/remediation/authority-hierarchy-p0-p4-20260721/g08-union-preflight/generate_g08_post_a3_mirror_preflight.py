#!/usr/bin/env python3
"""Freeze a fresh no-write G08 Portable-to-Live mirror plan after exact A3.

The original G08 preflight correctly fails closed on a same-path difference
before a Portable candidate exists.  Once a separately approved exact A3
receipt proves the lossless candidate was promoted, those same-path differences
must be re-baselined as Portable-source A4 mirror targets, not sent back through
candidate compilation.  This helper verifies that receipt against the current
Portable root and emits only a privacy-gated, exact-plan A4 proposal.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


AUDIT_SCHEMA = "paishu-ceo-agent/g08-post-a3-mirror-preflight-audit-v1"
ALLOWLIST_SCHEMA = "paishu-ceo-agent/durable-memory-union-allowlist-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/a3-exact-execution-receipt-v2"
G08_FINDING = "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"


class PreflightError(RuntimeError):
    """The current Portable authority state cannot support an A4 proposal."""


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


def load_union(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if not path.is_absolute() or path.is_symlink() or not resolved.is_file():
        raise PreflightError("durable-memory union engine must be a canonical regular file")
    spec = importlib.util.spec_from_file_location("g08_post_a3_union", resolved)
    if spec is None or spec.loader is None:
        raise PreflightError("cannot load durable-memory union engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def safe_root(path: Path, label: str) -> Path:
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


def safe_new_output(path: Path, label: str, roots: tuple[Path, Path]) -> Path:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise PreflightError(f"{label} must be a new absolute path under an existing directory")
    parent = path.parent.resolve(strict=True)
    if any(parent == root or parent.is_relative_to(root) for root in roots):
        raise PreflightError(f"{label} must be outside both Runtime memory roots")
    return path


def write_new(path: Path, value: Any) -> None:
    payload = canonical_json(value)
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def content_class(relative: str) -> str:
    if relative.startswith("rollout_summaries/"):
        return "redacted-rollout-summary"
    if relative in {"MEMORY.md", "memory_summary.md", "raw_memories.md"}:
        return "redacted-user-preference"
    return "durable-runtime-governance"


def receipt_targets(receipt_path: Path, portable_root: Path) -> tuple[str, int]:
    try:
        resolved = receipt_path.resolve(strict=True)
        mode = stat.S_IMODE(receipt_path.stat(follow_symlinks=False).st_mode)
        raw = json.loads(resolved.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PreflightError("A3 receipt is unavailable") from exc
    if (
        not receipt_path.is_absolute()
        or receipt_path.is_symlink()
        or not resolved.is_file()
        or mode != 0o600
        or not isinstance(raw, dict)
        or raw.get("schema_version") != RECEIPT_SCHEMA
        or raw.get("finding_id") != G08_FINDING
        or raw.get("outcome") != "SUCCEEDED"
        or raw.get("runtime_mutation") is not True
        or raw.get("target_count") != len(raw.get("targets", []))
        or raw.get("target_count", 0) < 1
    ):
        raise PreflightError("A3 receipt does not prove a completed exact G08 promotion")
    scope = raw.get("scope")
    if not isinstance(scope, dict) or scope.get("live") is not False or scope.get("current") is not False:
        raise PreflightError("A3 receipt scope is not Portable-only")
    seen: set[Path] = set()
    for row in raw["targets"]:
        if not isinstance(row, dict):
            raise PreflightError("A3 receipt target is malformed")
        raw_target, post_sha256 = row.get("target_realpath"), row.get("post_sha256")
        if not isinstance(raw_target, str) or not isinstance(post_sha256, str):
            raise PreflightError("A3 receipt target proof is missing")
        target = Path(raw_target)
        try:
            relative = target.relative_to(portable_root)
        except ValueError as exc:
            raise PreflightError("A3 receipt contains a non-memory Portable target") from exc
        if not relative.parts or target in seen or target.is_symlink() or not target.is_file():
            raise PreflightError("A3 receipt target is not a unique regular Portable file")
        if sha256_file(target) != post_sha256:
            raise PreflightError("Portable target drifted after exact A3 receipt")
        seen.add(target)
    return sha256_file(resolved), len(seen)


def classify_entries(plan: dict[str, Any]) -> dict[str, int]:
    entries = plan.get("entries")
    if not isinstance(entries, list):
        raise PreflightError("durable-memory plan entries are unavailable")
    counts = {
        "portable_to_live_a4": 0,
        "live_only_candidate_intake": 0,
        "preserved_noop": 0,
    }
    for row in entries:
        operation = row.get("operation") if isinstance(row, dict) else None
        if operation == "atomic-copy-no-delete":
            counts["portable_to_live_a4"] += 1
        elif operation == "live-only-intake-noop":
            counts["live_only_candidate_intake"] += 1
        elif operation == "preserve-target-noop":
            counts["preserved_noop"] += 1
        else:
            raise PreflightError("durable-memory plan contains an unexpected operation")
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--union-script", type=Path, required=True)
    parser.add_argument("--live-root", type=Path, required=True)
    parser.add_argument("--portable-root", type=Path, required=True)
    parser.add_argument("--a3-receipt", type=Path, required=True)
    parser.add_argument("--allowlist-output", type=Path, required=True)
    parser.add_argument("--plan-output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args(argv)

    live_root = safe_root(args.live_root, "Live memory root")
    portable_root = safe_root(args.portable_root, "Portable memory root")
    roots = (live_root, portable_root)
    allowlist_output = safe_new_output(args.allowlist_output, "allowlist output", roots)
    plan_output = safe_new_output(args.plan_output, "plan output", roots)
    audit_output = safe_new_output(args.audit_output, "audit output", roots)
    if len({allowlist_output, plan_output, audit_output}) != 3:
        raise PreflightError("preflight outputs must be distinct")

    union = load_union(args.union_script)
    receipt_sha256, receipt_target_count = receipt_targets(args.a3_receipt, portable_root)
    live_inventory, portable_inventory = union.inventory(live_root), union.inventory(portable_root)
    differences = sorted(union._difference_paths(live_inventory, portable_inventory))
    if not differences:
        raise PreflightError("no durable-memory differences require a new mirror plan")
    allowlist = {
        "schema_version": ALLOWLIST_SCHEMA,
        "entries": [
            {
                "relative_path": relative,
                "content_class": content_class(relative),
                "durable": True,
                "non_secret": True,
            }
            for relative in differences
        ],
    }
    write_new(allowlist_output, allowlist)
    try:
        plan = union.build_plan(
            live_root,
            portable_root,
            allowlist_output,
            "mirror-portable-to-live",
        )
        union._validate_plan(plan)
        counts = classify_entries(plan)
        if counts["portable_to_live_a4"] < 1 or plan.get("mutation_contract", {}).get("action_class") != "A4":
            raise PreflightError("post-A3 plan contains no exact Portable-to-Live A4 target")
        write_new(plan_output, plan)
        audit_body = {
            "schema_version": AUDIT_SCHEMA,
            "operation": "read_only_post_a3_rebind",
            "finding_id": G08_FINDING,
            "a3_receipt_sha256": receipt_sha256,
            "a3_receipt_target_count": receipt_target_count,
            "roots": {"live": str(live_root), "portable": str(portable_root)},
            "inventories": {
                "live_count": len(live_inventory),
                "portable_count": len(portable_inventory),
                "live_sha256": union.inventory_digest(live_inventory),
                "portable_sha256": union.inventory_digest(portable_inventory),
            },
            "difference_count": len(differences),
            "plan_sha256": plan["plan_sha256"],
            "entry_counts": counts,
            "next_gate": "fresh exact A4 approval plus host platform permission",
            "memory_mutation_performed": False,
            "raw_content_persisted": False,
            "delete_allowed": False,
        }
        audit = {**audit_body, "audit_sha256": sha256_bytes(canonical_json(audit_body))}
        write_new(audit_output, audit)
    except Exception as exc:
        plan_output.unlink(missing_ok=True)
        allowlist_output.unlink(missing_ok=True)
        raise PreflightError("fresh durable-memory plan generation failed") from exc

    print(json.dumps({
        "ok": True,
        "audit_sha256": audit["audit_sha256"],
        "plan_sha256": plan["plan_sha256"],
        "a4_target_count": counts["portable_to_live_a4"],
        "live_only_candidate_intake_count": counts["live_only_candidate_intake"],
        "mutation_performed": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (PreflightError, OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True))
        raise SystemExit(1)
