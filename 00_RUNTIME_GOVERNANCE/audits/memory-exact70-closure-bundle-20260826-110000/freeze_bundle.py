#!/usr/bin/env python3
"""Freeze the current exact70 proposal, inventory, quiescence and A2 template."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import stat
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
BUNDLE = Path(__file__).resolve().parent
ENTRY = BUNDLE / "apply_exact70_live_memory.py"
EXPECTED = {
    "portable_only": "2fc4b7a595e0b983db6077b7c21896c5eeefae7b3221bf85e312b8240ef8dfc9",
    "conflicts": "0e2cc1f53e37ca453efe03d23bb32a6ffa895135fae69d58597fb6608e4b7843",
    "combined_lineage": "b14da461754ada9623d556caa2302198c9bb416d3f039c24ab1ff646bf48a3d7",
}


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_private(path: Path, value: object) -> None:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def inv(root: Path) -> dict[str, dict]:
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink() and ".git" not in path.parts:
            result[path.relative_to(root).as_posix()] = {"sha256": sha_file(path), "mode": format(stat.S_IMODE(path.stat().st_mode), "04o"), "size": path.stat().st_size}
    return result


def main() -> None:
    if BUNDLE.is_symlink() or stat.S_IMODE(BUNDLE.stat().st_mode) != 0o700:
        raise SystemExit("bundle directory boundary invalid")
    portable, live = inv(PORTABLE), inv(LIVE)
    portable_only = sorted(set(portable) - set(live))
    live_only = sorted(set(live) - set(portable))
    conflicts = sorted(key for key in portable.keys() & live.keys() if portable[key]["sha256"] != live[key]["sha256"])
    if (len(portable), len(live), len(portable_only), len(live_only), len(conflicts)) != (324, 261, 63, 0, 7):
        raise SystemExit("exact70 baseline drift")
    if sha_bytes(canonical(portable_only)) != EXPECTED["portable_only"] or sha_bytes(canonical(conflicts)) != EXPECTED["conflicts"]:
        raise SystemExit("component path digest drift")
    if any(not path.startswith("rollout_summaries/") for path in portable_only):
        raise SystemExit("create path outside rollout summaries")

    records = []
    for relative in sorted(portable_only + conflicts):
        source = portable[relative]
        row = {
            "relative_path": relative,
            "source_path": str((PORTABLE / relative).resolve()),
            "source_sha256": source["sha256"],
            "source_mode": source["mode"],
            "source_size": source["size"],
            "target_path": str((LIVE / relative).resolve()),
        }
        if relative in portable_only:
            row.update({"operation": "no_overwrite_create", "target_prestate": "absent"})
        else:
            target = live[relative]
            row.update({"operation": "preimage_bound_replace", "target_pre_sha256": target["sha256"], "target_pre_mode": target["mode"], "target_pre_size": target["size"]})
        records.append(row)
    target_digest = sha_bytes(canonical([row["target_path"] for row in records]))
    apply_digest = sha_bytes(canonical(records))
    closure = {
        "target_count": 70,
        "create_count": 63,
        "replace_count": 7,
        "expected_final_portable_count": 324,
        "expected_final_live_count": 324,
        "expected_final_difference_count": 0,
        "rollback": "remove only transaction-created 63 files and restore seven Live preimages with original modes",
        "delete": False,
        "create_parent_directories": False,
        "portable_write": False,
        "current_write": False,
        "queue_write": False,
        "raw_memory_output": False,
    }
    closure_digest = sha_bytes(canonical(closure))
    lineage = {
        "portable_only_set_digest": EXPECTED["portable_only"],
        "conflict_set_digest": EXPECTED["conflicts"],
        "combined_path_digest": EXPECTED["combined_lineage"],
        "computed_sorted_json_combined_digest": sha_bytes(canonical(sorted(portable_only + conflicts))),
        "new_host_app_server": {"pid": 60547, "started_at": "2026-08-26T10:28:27+08:00"},
        "new_code_mode_host": {"pid": 60703, "started_at": "2026-08-26T10:29:19+08:00"},
        "s1": {"observed_at": "2026-08-26T10:29:19+08:00", "live_count": 261, "path_set_digest": "4284c99ff2b2640c58f1f00ea9fc14a432630f66145c6464796021b5a3eb5480", "inventory_digest": "1ae5c147e456e4b7b551f89f15ed7145d780d70f1f1ea0bc31523dbd0722d819", "active_jobs": 0, "stage1_count": 143},
        "s2": {"observed_at": "2026-08-26T10:29:53+08:00", "live_count": 261, "path_set_digest": "4284c99ff2b2640c58f1f00ea9fc14a432630f66145c6464796021b5a3eb5480", "inventory_digest": "1ae5c147e456e4b7b551f89f15ed7145d780d70f1f1ea0bc31523dbd0722d819", "active_jobs": 0, "stage1_count": 143},
        "latest_consolidate": {"started_at": "2026-08-26T10:19:37+08:00", "finished_at": "2026-08-26T10:23:54+08:00", "before_new_host": True},
    }
    plan = {"target_digest": target_digest, "apply_digest": apply_digest, "closure_digest": closure_digest, "lineage": lineage}
    plan_digest = sha_bytes(canonical(plan))
    proposal = {
        "schema_version": "paishu-memory/exact70-live-closure-proposal-v1",
        "status": "waiting_independent_A2_consumption",
        "mutation_authority": False,
        "action_class": "A2",
        "operation": "63_no_overwrite_creates_plus_7_preimage_bound_replacements",
        "target_count": 70,
        "create_count": 63,
        "replace_count": 7,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "lineage": lineage,
        "closure_contract": closure,
        "targets": records,
        "forbidden": ["other HOME files", "Portable write", "Current", "Queue", "delete", "install", "provider", "publish", "permission change", "restore apply"],
    }
    inventory = {
        "schema_version": "paishu-memory/exact70-target-prehash-inventory-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "baseline": {"portable": 324, "live": 261, "portable_only": 63, "live_only": 0, "same_path_conflict": 7, "difference_count": 70},
        "digests": {"portable_only": EXPECTED["portable_only"], "conflicts": EXPECTED["conflicts"], "combined_lineage": EXPECTED["combined_lineage"], "target": target_digest, "apply": apply_digest, "closure": closure_digest, "plan": plan_digest},
        "targets": records,
    }

    config_path = Path("/Users/hinchamtsang/.codex/config.toml")
    import tomllib
    config = tomllib.loads(config_path.read_text())
    db = sqlite3.connect("file:/Users/hinchamtsang/.codex/memories_1.sqlite?mode=ro", uri=True)
    active_jobs = db.execute("select count(*) from jobs where status in ('pending','running') or lease_until is not null").fetchone()[0]
    stage1_count = db.execute("select count(*) from stage1_outputs").fetchone()[0]
    latest = db.execute("select started_at,finished_at,status from jobs where kind='memory_consolidate_global' order by finished_at desc limit 1").fetchone()
    db.close()
    quiescence = {
        "schema_version": "paishu-memory/exact70-quiescence-receipt-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "new_host_app_server": lineage["new_host_app_server"],
        "new_code_mode_host": lineage["new_code_mode_host"],
        "config": {"sha256": sha_file(config_path), "features_memories": config.get("features", {}).get("memories"), "generate_memories": config.get("memories", {}).get("generate_memories"), "use_memories": config.get("memories", {}).get("use_memories")},
        "s1": lineage["s1"],
        "s2": lineage["s2"],
        "current_revalidation": {"active_jobs": active_jobs, "stage1_count": stage1_count, "latest_consolidate_status": latest[2] if latest else None, "latest_consolidate_before_new_host": bool(latest and latest[1] < 1787711307)},
        "status": "quiescent_bundle_freeze_ready" if active_jobs == 0 and stage1_count == 143 and config.get("memories", {}).get("generate_memories") is False else "blocked",
    }
    if quiescence["status"] != "quiescent_bundle_freeze_ready":
        raise SystemExit("quiescence drift")

    write_private(BUNDLE / "EXACT70-PROPOSAL.json", proposal)
    write_private(BUNDLE / "EXACT70-TARGET-PREHASH-INVENTORY.json", inventory)
    write_private(BUNDLE / "QUIESCENCE-RECEIPT.json", quiescence)
    entry_sha = sha_file(ENTRY)
    proposal_sha = sha_file(BUNDLE / "EXACT70-PROPOSAL.json")
    authorization = {
        "schema_version": "paishu-memory/exact70-live-closure-authorization-v1",
        "approved": False,
        "mutation_authority": False,
        "action_class": "A2",
        "operation": "exact70_portable_to_live_closure",
        "proposal_path": str(BUNDLE / "EXACT70-PROPOSAL.json"),
        "proposal_sha256": proposal_sha,
        "entry_path": str(ENTRY),
        "entry_sha256": entry_sha,
        "target_count": 70,
        "create_count": 63,
        "replace_count": 7,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "portable_write": False,
        "live_write": True,
        "delete": False,
        "current_write": False,
        "queue_write": False,
        "provider_action": False,
        "permission_change": False,
        "restore_apply": False,
        "raw_memory_output": False,
    }
    write_private(BUNDLE / "A2-AUTHORIZATION-TEMPLATE.json", authorization)
    print(json.dumps({"ok": True, "targets": 70, "creates": 63, "replacements": 7, "proposal_sha256": proposal_sha, "entry_sha256": entry_sha, "target_digest": target_digest, "apply_digest": apply_digest, "closure_digest": closure_digest, "plan_digest": plan_digest}, sort_keys=True))


if __name__ == "__main__":
    main()
