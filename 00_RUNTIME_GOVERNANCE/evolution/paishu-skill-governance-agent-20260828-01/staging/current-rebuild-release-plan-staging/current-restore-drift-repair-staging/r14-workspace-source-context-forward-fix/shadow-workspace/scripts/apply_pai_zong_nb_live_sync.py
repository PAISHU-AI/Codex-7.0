#!/usr/bin/env python3
"""Apply or verify the plan-bound 14-target PAI-zong-NB Live mirror sync.

The default mode is a read-only preflight. Live mutation requires both --apply
and the exact --plan-digest. Each target must be at its bound pre-hash or its
already-applied post-hash, which makes an interrupted transaction resumable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

PROJECT = Path(__file__).resolve().parents[1]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path("/Users/hinchamtsang/.codex/skills")
PLAN = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json"
MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json"
SOURCE_HASH = "sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63"
TARGETS = (
    "agent-product-delivery-lead", "auto-video-editing", "cloud-foundation-workbench",
    "gpt-image-2-brand-identity-studio", "gpt-image-2-collage-editor",
    "gpt-image-2-frontend-mobile", "gpt-image-2-frontend-web",
    "gpt-image-2-typography-studio", "latency-critical-systems",
    "llm-training-workbench", "multimodal-architecture-analyst",
    "structured-output-workbench", "vector-retrieval-workbench", "yonghu-preferences",
)


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def is_junk(path: Path) -> bool:
    return path.name == ".DS_Store" or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}


def tree_hash(root: Path) -> str | None:
    if not root.exists():
        return None
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"unsafe-target:{root}")
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"symlink-not-allowed:{path}")
        if path.is_file() and not is_junk(path):
            relative = path.relative_to(root).as_posix()
            rows.append((relative, f"{hashlib.sha256(path.read_bytes()).hexdigest()}  ./{relative}\n"))
    payload = "".join(line for _, line in sorted(rows)).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def junk_paths(root: Path) -> list[str]:
    if not root.is_dir():
        return []
    return sorted(str(path) for path in root.rglob("*") if is_junk(path))


def validate_plan(plan: dict[str, Any], supplied_digest: str) -> None:
    if supplied_digest != plan.get("plan_digest"):
        raise ValueError("supplied-plan-digest-mismatch")
    if plan.get("source_snapshot_sha256") != SOURCE_HASH:
        raise ValueError("source-snapshot-mismatch")
    entries = plan.get("entries", [])
    if plan.get("target_count") != 14 or [entry.get("name") for entry in entries] != list(TARGETS):
        raise ValueError("target-set-mismatch")
    subject = {
        "route_contract": plan.get("route_contract"),
        "mode": plan.get("mode"),
        "source_snapshot_sha256": plan.get("source_snapshot_sha256"),
        "entries": entries,
    }
    expected = "sha256:" + hashlib.sha256(canonical_json(subject)).hexdigest()
    if expected != supplied_digest:
        raise ValueError("plan-digest-invalid")
    for entry in entries:
        name = entry["name"]
        if entry.get("portable_source") != f"portable-runtime/.codex/skills/{name}":
            raise ValueError(f"portable-path-mismatch:{name}")
        if entry.get("live_target") != str(LIVE / name):
            raise ValueError(f"live-path-mismatch:{name}")


def preflight(plan: dict[str, Any]) -> list[dict[str, Any]]:
    states: list[dict[str, Any]] = []
    for entry in plan["entries"]:
        name = entry["name"]
        source = PORTABLE / name
        target = LIVE / name
        junk = junk_paths(source)
        if junk:
            raise ValueError(f"portable-junk:{name}:{junk[0]}")
        source_hash = tree_hash(source)
        if source_hash != entry.get("portable_post_tree_sha256"):
            raise ValueError(f"portable-post-hash-drift:{name}")
        live_hash = tree_hash(target)
        if live_hash == entry.get("portable_post_tree_sha256"):
            state = "already_applied"
        elif live_hash == entry.get("live_pre_tree_sha256"):
            state = "waiting_apply"
        else:
            raise ValueError(f"live-hash-drift:{name}:{live_hash}")
        states.append({"name": name, "state": state, "observed_live_tree_sha256": live_hash})
    return states


def sync_one(name: str) -> None:
    source = PORTABLE / name
    target = LIVE / name
    command = [
        "rsync", "-a", "--delete", "--delete-excluded",
        "--exclude=.DS_Store", "--exclude=__pycache__/", "--exclude=*.pyc", "--exclude=*.pyo",
        f"{source}/", f"{target}/",
    ]
    subprocess.run(command, check=True)


def atomic_write(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-digest", required=True)
    parser.add_argument("--apply", action="store_true", help="perform the A4 Live mutation")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    validate_plan(plan, args.plan_digest)
    before = preflight(plan)
    if args.apply:
        for state in before:
            if state["state"] == "waiting_apply" or junk_paths(LIVE / state["name"]):
                sync_one(state["name"])
        after = preflight(plan)
        errors = [state["name"] for state in after if state["state"] != "already_applied" or junk_paths(LIVE / state["name"])]
        if errors:
            raise ValueError(f"post-sync-parity-failed:{','.join(errors)}")
        manifest = {
            "schema_version": "paishu-ceo-agent/exact-live-sync-manifest-v2",
            "plan_id": plan["plan_id"],
            "plan_digest": plan["plan_digest"],
            "source_snapshot_sha256": SOURCE_HASH,
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "status": "verified",
            "target_count": 14,
            "entries": [
                {
                    **entry,
                    "status": "verified",
                    "observed_live_tree_sha256": tree_hash(LIVE / entry["name"]),
                    "live_junk_count": len(junk_paths(LIVE / entry["name"])),
                }
                for entry in plan["entries"]
            ],
        }
        atomic_write(MANIFEST, manifest)
        result = {"ok": True, "mode": "apply", "target_count": 14, "plan_digest": plan["plan_digest"], "manifest": str(MANIFEST)}
    else:
        result = {"ok": True, "mode": "preflight", "target_count": 14, "plan_digest": plan["plan_digest"], "states": before}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
