#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PORTABLE = (ROOT / "portable-runtime/.codex/memories").resolve()
LIVE = Path("/Users/hinchamtsang/.codex/memories").resolve()
OUTPUT = Path(__file__).resolve().parent / "MEMORY-RECONCILIATION-DRY-RUN.json"
SCANNER_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_successor_plan.py"
CONFLICT_PATH = ROOT / "00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/memory-drift/lane2_conflict_settlement.py"
EXCLUDED = {"skills/paishu-content-file-design/SKILL.md"}


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


scanner = load("current_memory_scanner", SCANNER_PATH)
conflict = load("current_memory_conflict", CONFLICT_PATH)


def raw_sha(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def side_entry(relative: str, source_side: str, source: dict, target: dict) -> dict:
    return {
        "relative_path": relative,
        "strategy": "copy_unique_no_delete",
        "source_side": source_side,
        "target_side": "live" if source_side == "portable" else "portable",
        "source_sha256": source["sha256"],
        "source_mode": source["mode"],
        "source_size": source["size"],
        "target_precondition": target,
        "target_sha256": source["sha256"],
        "target_mode": source["mode"],
        "target_size": source["size"],
        "operation": "atomic-copy-no-delete",
    }


inventory = scanner.scan_memory_roots(PORTABLE, LIVE)
entries: list[dict] = []
excluded: list[dict] = []
for row in inventory["records"]:
    relative = row["relative_path"]
    if relative in EXCLUDED:
        excluded.append({"relative_path": relative, "reason": "route_to_independent_skill_drift"})
        continue
    if row["kind"] == "portable_only":
        entries.append(side_entry(relative, "portable", row["portable"], row["live"]))
        continue
    if row["kind"] == "live_only":
        entries.append(side_entry(relative, "live", row["live"], row["portable"]))
        continue
    portable_path = PORTABLE / relative
    live_path = LIVE / relative
    portable_bytes = conflict.read_bound_file(portable_path, row["portable"]["sha256"], row["portable"]["size"])
    live_bytes = conflict.read_bound_file(live_path, row["live"]["sha256"], row["live"]["size"])
    candidate, strategy = conflict.build_candidate(relative, portable_bytes, live_bytes)
    if any(pattern.search(candidate) for pattern in conflict.SECRET_PATTERNS):
        raise SystemExit(f"secret-pattern rejected: {relative}")
    writes = []
    if candidate != portable_bytes:
        writes.append("portable")
    if candidate != live_bytes:
        writes.append("live")
    entries.append({
        "relative_path": relative,
        "strategy": strategy,
        "source_side": "derived-union",
        "target_sides": writes,
        "portable_precondition": row["portable"],
        "live_precondition": row["live"],
        "target_sha256": "sha256:" + raw_sha(candidate),
        "target_mode": row["live"]["mode"],
        "target_size": len(candidate),
        "operation": "atomic-replace-no-delete",
        "candidate_body_emitted": False,
    })

body = {
    "schema_version": "paishu/memory-reconciliation-dry-run-v1",
    "operation": "PLAN",
    "portable_root": str(PORTABLE),
    "live_root": str(LIVE),
    "inventory": {
        "portable_count": inventory["portable_count"],
        "live_count": inventory["live_count"],
        "difference_count": inventory["difference_count"],
        "class_totals": inventory["class_totals"],
        "portable_digest": inventory["portable_digest"],
        "live_digest": inventory["live_digest"],
    },
    "entry_count": len(entries),
    "entries": entries,
    "excluded": excluded,
    "predicted_post_state": {
        "portable_count": 313,
        "live_count": 313,
        "remaining_difference_count": len(excluded),
        "remaining_blockers": [row["relative_path"] for row in excluded],
    },
    "mutation_contract": {
        "mutation_authority": False,
        "delete_allowed": False,
        "current_rebuild_allowed": False,
        "provider_action_allowed": False,
        "memory_bodies_emitted": False,
        "apply_requires_exact_a2_and_platform_permission": True,
    },
}
plan = {**body, "plan_sha256": "sha256:" + raw_sha(canonical(body))}
payload = canonical(plan)
descriptor = os.open(OUTPUT, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
with os.fdopen(descriptor, "wb") as handle:
    handle.write(payload)
    handle.flush()
    os.fsync(handle.fileno())
print(json.dumps({
    "ok": True,
    "output": str(OUTPUT),
    "file_sha256": raw_sha(payload),
    "plan_sha256": plan["plan_sha256"],
    "entry_count": len(entries),
    "excluded_count": len(excluded),
    "mutation_performed": False,
}, sort_keys=True))
