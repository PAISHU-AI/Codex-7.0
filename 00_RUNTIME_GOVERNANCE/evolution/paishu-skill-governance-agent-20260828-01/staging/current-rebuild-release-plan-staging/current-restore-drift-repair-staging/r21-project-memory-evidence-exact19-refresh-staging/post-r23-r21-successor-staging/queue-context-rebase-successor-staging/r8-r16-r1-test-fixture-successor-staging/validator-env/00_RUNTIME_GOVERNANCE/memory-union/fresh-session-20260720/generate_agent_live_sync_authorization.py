#!/usr/bin/env python3
"""Freeze exact A4 bindings for one Portable-to-Live Agent resource sync."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


IGNORED_PARTS = {"__pycache__", ".pytest_cache"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED_PARTS for part in relative.parts):
            continue
        if path.is_symlink():
            raise RuntimeError(f"Agent sync forbids symlink: {path}")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix in IGNORED_SUFFIXES:
            raise RuntimeError(f"Agent sync requires regular files: {path}")
        result[relative.as_posix()] = {
            "sha256": file_sha256(path),
            "mode": path.stat().st_mode & 0o777,
        }
    return result


def canonical_sha256(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--portable", type=Path, required=True)
    parser.add_argument("--live", type=Path, required=True)
    parser.add_argument("--a3-authorization", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-id", required=True)
    args = parser.parse_args()

    portable = args.portable.expanduser().resolve(strict=True)
    live = args.live.expanduser().resolve(strict=True)
    a3_path = args.a3_authorization.expanduser().resolve(strict=True)
    output = args.output.expanduser().resolve()
    portable_inventory = inventory(portable)
    live_inventory = inventory(live)
    removed = sorted(set(live_inventory) - set(portable_inventory))
    if removed:
        raise RuntimeError(f"Live contains target-only Agent files: {removed}")
    changed = sorted(
        path
        for path, metadata in portable_inventory.items()
        if live_inventory.get(path) != metadata
    )
    if not changed:
        raise RuntimeError("Live Agent resource already matches Portable")

    bindings = [
        {
            "relative_target": path,
            "live_pre_sha256": live_inventory.get(path, {}).get("sha256"),
            "portable_source_sha256": portable_inventory[path]["sha256"],
            "portable_source_mode": portable_inventory[path]["mode"],
        }
        for path in changed
    ]
    authorization = {
        "schema_version": "paishu-ceo-agent/evolution-rule-governor-authorization-v1",
        "candidate_id": args.candidate_id,
        "decision": "approved",
        "approver": "rule-governor",
        "action_class": "A4",
        "scope": "exact-live-agent-resource-mirror",
        "rationale": (
            "Mirror the independently validated A3 Portable Agent resource to the "
            "single Live execution target before any fresh-session verification."
        ),
        "user_authorization_summary": (
            "The user explicitly authorized the independent EVOLVE_AGENT A4 Live "
            "synchronization and downstream verification."
        ),
        "bindings": {
            "a3_authorization_sha256": "sha256:" + file_sha256(a3_path),
            "portable_inventory_sha256": "sha256:" + canonical_sha256(portable_inventory),
            "live_pre_inventory_sha256": "sha256:" + canonical_sha256(live_inventory),
            "changed_target_bindings_sha256": "sha256:" + canonical_sha256(bindings),
            "portable_realpath": str(portable),
            "live_realpath": str(live),
        },
        "live_target_bindings": bindings,
        "portable_promotion_authority": False,
        "live_sync_authority": True,
        "current_rebuild_authority": False,
        "fresh_session_authority": False,
        "expires_on_any_binding_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "issued_at": datetime.now(timezone.utc).isoformat(),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(
        json.dumps(authorization, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(
        json.dumps(
            {
                "ok": True,
                "output": str(output),
                "changed_target_count": len(bindings),
                "live_pre_inventory_sha256": authorization["bindings"]["live_pre_inventory_sha256"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
