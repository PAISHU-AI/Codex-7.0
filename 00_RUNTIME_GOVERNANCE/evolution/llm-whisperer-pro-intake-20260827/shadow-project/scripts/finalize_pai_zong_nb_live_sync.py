#!/usr/bin/env python3
"""Verify the exact PAI-zong-NB Live mirror and write current sync evidence."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path("/Users/hinchamtsang/.codex/skills")
PLAN = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json"
MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json"
LEDGER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json"


def tree_hash(root: Path) -> str | None:
    if not root.is_dir():
        return None
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if (
            path.is_file()
            and path.name != ".DS_Store"
            and "__pycache__" not in path.parts
            and path.suffix not in {".pyc", ".pyo"}
        ):
            relative = path.relative_to(root).as_posix()
            rows.append((relative, hashlib.sha256(path.read_bytes()).hexdigest()))
    payload = "".join(f"{digest}  ./{relative}\n" for relative, digest in sorted(rows)).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def skill_dirs(root: Path) -> dict[str, Path]:
    return {
        path.name: path
        for path in root.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    }


def name_set_hash(names: set[str]) -> str:
    payload = ("\n".join(sorted(names)) + "\n").encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    plan = read_json(PLAN)
    entries = plan.get("entries", [])
    errors: list[str] = []
    if plan.get("target_count") != 14 or len(entries) != 14:
        errors.append("exact-target-count-mismatch")

    verified_entries: list[dict[str, Any]] = []
    for entry in entries:
        name = entry.get("name")
        portable_hash = tree_hash(PORTABLE / str(name))
        live_hash = tree_hash(LIVE / str(name))
        expected = entry.get("portable_post_tree_sha256")
        if portable_hash != expected:
            errors.append(f"portable-post-hash-drift:{name}")
        if live_hash != expected:
            errors.append(f"live-post-hash-mismatch:{name}")
        verified_entries.append(
            {
                **entry,
                "live_post_tree_sha256": live_hash,
                "status": "applied-and-verified" if live_hash == expected else "verification-failed",
            }
        )

    portable = skill_dirs(PORTABLE)
    live = skill_dirs(LIVE)
    if set(portable) != set(live):
        errors.append("global-skill-name-set-mismatch")
    for name in sorted(set(portable) & set(live)):
        if tree_hash(portable[name]) != tree_hash(live[name]):
            errors.append(f"global-skill-content-drift:{name}")

    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False, indent=2))
        return 1

    now = datetime.now().astimezone().isoformat(timespec="seconds")
    manifest = {
        "schema_version": "paishu-ceo-agent/exact-live-sync-manifest-v2",
        "plan_id": plan.get("plan_id"),
        "plan_digest": plan.get("plan_digest"),
        "route_contract": plan.get("route_contract"),
        "mode": plan.get("mode"),
        "approval_basis": plan.get("approval_basis"),
        "source_snapshot_sha256": plan.get("source_snapshot_sha256"),
        "status": "applied-and-verified",
        "applied_at": now,
        "verified_at": now,
        "target_count": len(verified_entries),
        "new_target_count": sum(row.get("operation") == "create-exact-mirror" for row in verified_entries),
        "existing_target_count": sum(row.get("operation") == "replace-exact-mirror" for row in verified_entries),
        "entries": verified_entries,
        "verification": {
            "errors": [],
            "portable_skill_count": len(portable),
            "live_skill_count": len(live),
            "name_diff": sorted(set(portable) ^ set(live)),
            "content_diff_count": 0,
            "portable_skill_name_set_sha256": name_set_hash(set(portable)),
            "live_skill_name_set_sha256": name_set_hash(set(live)),
        },
        "current_package_pre_hashes": plan.get("current_package_pre_hashes"),
        "next_gate": "update current governance state, run closeout, rebuild Current, then run checksum/restore/freshness/final-release gates",
    }
    write_json(MANIFEST, manifest)

    ledger = read_json(LEDGER)
    ledger["transaction_status"] = "live-applied-current-rebuild-pending"
    ledger.setdefault("promotion", {}).update(
        {
            "approval_packet_status": "A3 Portable and exact A4 Live applied and verified; Current rebuild pending",
            "exact_live_target_count": 14,
            "live_sync_performed": True,
            "live_sync_verified": True,
            "live_sync_verified_at": now,
            "live_sync_plan_digest": plan.get("plan_digest"),
            "live_skill_count": len(live),
            "current_rebuild_performed": False,
            "current_rebuild_verified": False,
            "package_freshness_all_current": False,
            "full_release_gate_passed": False,
        }
    )
    ledger.setdefault("closeout", {}).update(
        {
            "status": "live-applied-current-rebuild-pending",
            "portable_skill_count": len(portable),
            "live_skill_count": len(live),
            "current_skill_count": 287,
            "checksum": "pending-current-rebuild",
            "restore": "pending-current-rebuild",
            "package_freshness": "pending-current-rebuild",
            "full_gate": "pending-current-rebuild",
        }
    )
    for row in ledger.get("entries", []):
        target = row.get("target")
        if not isinstance(target, str) or not target.startswith("portable-runtime/.codex/skills/"):
            continue
        relative = target.removeprefix("portable-runtime/.codex/skills/").strip("/")
        owner = relative.split("/", 1)[0]
        portable_hash = tree_hash(PORTABLE / owner)
        live_hash = tree_hash(LIVE / owner)
        if portable_hash is not None and portable_hash == live_hash:
            row["portable_post_tree_sha256"] = portable_hash
            row["live_post_tree_sha256"] = live_hash
            row["live_sync_status"] = "current-live-mirror-verified"
    write_json(LEDGER, ledger)

    print(
        json.dumps(
            {
                "ok": True,
                "manifest": str(MANIFEST),
                "plan_digest": plan.get("plan_digest"),
                "target_count": len(verified_entries),
                "portable_skill_count": len(portable),
                "live_skill_count": len(live),
                "content_diffs": 0,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
