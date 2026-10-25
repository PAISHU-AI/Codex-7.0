#!/usr/bin/env python3
"""Freeze ordered exact73 Live mirror bindings from the approved read-only plan."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PLAN_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s5-live-memory-mirror-plan"
MIRROR_PLAN = PLAN_ROOT / "LIVE-MIRROR-PLAN.json"
OUTPUT = PLAN_ROOT / "executor-staging/EXACT73-BINDINGS.json"
EXPECTED_PLAN_FILE_SHA256 = "sha256:da77e67f0b5bebcc47235a90d88d77bc13b63827bb71f7bc89a2a4ce1225b117"
EXPECTED_PLAN_SHA256 = "sha256:fca3e6d664eccf8d1ab1f140650674f091b6850d2dfcc776e4b14af5577db79a"
EXPECTED_PORTABLE_INVENTORY = "sha256:c9971ff8efebd346c459cbc319c4180e70f077cd9bdeb95854ac847295024b9a"
EXPECTED_LIVE_INVENTORY = "sha256:e401bc1687311497d52620ce6fcfe5ccc745cceacedcfb939625242bb89f7238"


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def main() -> None:
    if sha256_file(MIRROR_PLAN) != EXPECTED_PLAN_FILE_SHA256:
        raise RuntimeError("mirror_plan_file_hash_mismatch")
    plan = json.loads(MIRROR_PLAN.read_text(encoding="utf-8"))
    if plan.get("plan_sha256") != EXPECTED_PLAN_SHA256:
        raise RuntimeError("mirror_plan_sha_mismatch")
    if plan.get("pre_inventory_sha256") != {"portable": EXPECTED_PORTABLE_INVENTORY, "live": EXPECTED_LIVE_INVENTORY}:
        raise RuntimeError("inventory_binding_mismatch")
    portable_root = Path(plan["roots"]["portable"])
    live_root = Path(plan["roots"]["live"])
    rows = []
    for entry in plan["entries"]:
        if entry.get("operation") != "atomic-copy-no-delete" or entry.get("source_side") != "portable" or entry.get("target_side") != "live":
            raise RuntimeError("unexpected_mirror_operation")
        relative = entry["relative_path"]
        source = portable_root / relative
        target = live_root / relative
        info = os.lstat(source)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise RuntimeError("unsafe_source")
        if sha256_file(source) != entry["source_sha256"] or stat.S_IMODE(info.st_mode) != entry["source_mode"]:
            raise RuntimeError("source_drift")
        rows.append({
            "relative_path": relative,
            "source_path": str(source),
            "source_sha256": entry["source_sha256"],
            "source_mode": entry["source_mode"],
            "source_size": info.st_size,
            "target_path": str(target),
            "target_precondition": entry["target_precondition"],
            "target_postcondition": {"kind": "file", "sha256": entry["source_sha256"], "mode": entry["source_mode"]},
        })
    existing = sorted((row for row in rows if row["target_precondition"]["kind"] == "file"), key=lambda row: row["relative_path"])
    absent = sorted((row for row in rows if row["target_precondition"]["kind"] == "absent"), key=lambda row: row["relative_path"])
    ordered = existing + absent
    if len(ordered) != 73 or len(existing) != 8 or len(absent) != 65:
        raise RuntimeError("exact73_count_mismatch")
    source_manifest = [
        {"relative_path": row["relative_path"], "sha256": row["source_sha256"], "mode": row["source_mode"], "size": row["source_size"]}
        for row in ordered
    ]
    payload = {
        "schema_version": "paishu-skill-health/live-memory-exact73-bindings-v1",
        "mirror_plan_file_sha256": EXPECTED_PLAN_FILE_SHA256,
        "mirror_plan_sha256": EXPECTED_PLAN_SHA256,
        "portable_inventory_sha256": EXPECTED_PORTABLE_INVENTORY,
        "live_inventory_sha256": EXPECTED_LIVE_INVENTORY,
        "target_count": 73,
        "existing_target_count": 8,
        "absent_target_count": 65,
        "terminal_target_index": 72,
        "terminal_target_precondition": "absent",
        "source_set_digest": sha256_bytes(canonical(source_manifest)),
        "target_binding_digest": sha256_bytes(canonical(ordered)),
        "targets": ordered,
        "mutation_authority": False,
    }
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise RuntimeError("output_exists")
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, data)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({
        "target_count": 73,
        "existing_target_count": 8,
        "absent_target_count": 65,
        "terminal_target_index": 72,
        "source_set_digest": payload["source_set_digest"],
        "target_binding_digest": payload["target_binding_digest"],
        "mutation_performed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
