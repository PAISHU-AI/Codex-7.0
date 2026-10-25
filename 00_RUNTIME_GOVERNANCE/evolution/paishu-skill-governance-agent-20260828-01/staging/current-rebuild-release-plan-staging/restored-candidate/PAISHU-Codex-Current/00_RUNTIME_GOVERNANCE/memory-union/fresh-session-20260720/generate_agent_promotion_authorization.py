#!/usr/bin/env python3
"""Freeze exact A3 Portable bindings for one reviewed Agent candidate."""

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
            raise RuntimeError(f"candidate inventory forbids symlink: {path}")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix in IGNORED_SUFFIXES:
            raise RuntimeError(f"candidate inventory requires regular files: {path}")
        result[relative.as_posix()] = {
            "sha256": file_sha256(path),
            "mode": path.stat().st_mode & 0o777,
        }
    return result


def canonical_sha256(value: object) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--portable", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--source-queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--review-summary", required=True)
    args = parser.parse_args()

    portable = args.portable.expanduser().resolve(strict=True)
    candidate = args.candidate.expanduser().resolve(strict=True)
    source_queue_path = args.source_queue.expanduser().resolve(strict=True)
    output = args.output.expanduser().resolve()
    portable_inventory = inventory(portable)
    candidate_inventory = inventory(candidate)
    removed = sorted(set(portable_inventory) - set(candidate_inventory))
    if removed:
        raise RuntimeError(f"A3 candidate unexpectedly removes files: {removed}")
    changed = sorted(
        path
        for path, metadata in candidate_inventory.items()
        if portable_inventory.get(path) != metadata
    )
    if not changed:
        raise RuntimeError("A3 candidate contains no changed targets")

    queue = json.loads(source_queue_path.read_text(encoding="utf-8"))
    termination = queue.get("termination") or {}
    if termination.get("disposition") != "superseded":
        raise RuntimeError("source queue is not safely superseded")
    bindings = [
        {
            "relative_target": path,
            "pre_sha256": portable_inventory.get(path, {}).get("sha256"),
            "post_sha256": candidate_inventory[path]["sha256"],
            "post_mode": candidate_inventory[path]["mode"],
        }
        for path in changed
    ]
    authorization = {
        "schema_version": "paishu-ceo-agent/evolution-rule-governor-authorization-v1",
        "candidate_id": args.candidate_id,
        "decision": "approved",
        "approver": "rule-governor",
        "action_class": "A3",
        "scope": "canonical-portable-agent-only",
        "rationale": args.review_summary,
        "user_authorization_summary": (
            "The user explicitly authorized the independent EVOLVE_AGENT transaction, "
            "state-machine and validator repair, frozen regressions, safe superseded "
            "recovery, A3 Portable, A4 Live and Current, fresh-session verification, "
            "release verification, VERIFY, and CLOSEOUT."
        ),
        "bindings": {
            "candidate_inventory_sha256": "sha256:" + canonical_sha256(candidate_inventory),
            "portable_pre_inventory_sha256": "sha256:" + canonical_sha256(portable_inventory),
            "changed_target_bindings_sha256": "sha256:" + canonical_sha256(bindings),
        },
        "source_queue_termination": {
            "queue_id": queue["queue_id"],
            "source_revision": termination["source_revision"],
            "termination_revision": termination["termination_revision"],
            "source_pre_sha256": "sha256:" + termination["source_queue_pre_sha256"],
            "terminal_queue_sha256": "sha256:" + file_sha256(source_queue_path),
            "disposition": termination["disposition"],
            "successor_required": termination["successor_required"],
        },
        "portable_target_bindings": bindings,
        "portable_promotion_authority": True,
        "live_sync_authority": False,
        "current_rebuild_authority": False,
        "fresh_queue_init_authority": True,
        "expires_on_any_binding_drift": True,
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
                "candidate_inventory_sha256": authorization["bindings"]["candidate_inventory_sha256"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
