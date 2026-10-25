#!/usr/bin/env python3
"""Create one no-authority A4 phase-slice request from a frozen Finding.

This helper is intentionally narrow: it reads only the canonical Queue and
writes one previously absent, private request file.  The Queue engine remains
the only component allowed to bind the request into a Queue.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


FINDINGS = {
    "G01-LIVE-RUNTIME-PARITY-DRIFT",
    "G15-CURRENT-PACKAGE-FRESHNESS",
}


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_queue_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_private_absent(path: Path, value: dict) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink():
        raise RuntimeError("output request must be an absent absolute regular path")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise RuntimeError("output request parent is invalid")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--finding-id", choices=sorted(FINDINGS), required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.resolve(strict=True))
    queue_path = args.queue.resolve(strict=True)
    queue = engine.load_queue(queue_path)
    if queue["revision"] != args.expected_revision:
        raise RuntimeError("Queue revision drifted")
    if queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"] != "WAITING_APPROVAL":
        raise RuntimeError("remediation gate is no longer awaiting phase bindings")
    parent = queue["tasks"].get(f"REMEDIATE-FINDING-{args.finding_id}")
    binding = parent.get("definition", {}).get("finding_binding") if isinstance(parent, dict) else None
    if (
        not isinstance(binding, dict)
        or parent.get("status") not in {"PENDING", "WAITING_APPROVAL"}
        or binding.get("finding_action") != "approval_required"
        or binding.get("targets_bound") is not True
    ):
        raise RuntimeError("Finding is not an unapproved frozen approval-required parent")
    targets = binding.get("target_realpaths")
    if not isinstance(targets, list) or not targets:
        raise RuntimeError("Finding has no frozen targets")
    value = {
        "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "parent_finding_id": args.finding_id,
        "parent_binding_digest": engine.parent_finding_binding_digest(binding),
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": engine.engine_sha256(),
        "creator": "paishu-owner",
        "rationale": (
            "Bind only this frozen A2/legacy-A4 target partition. "
            "No remediation authority is granted by this request."
        ),
        "issued_at": engine.now(),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": [{"user_action_class": "A2", "target_realpaths": targets}],
    }
    write_private_absent(args.output.resolve(strict=False), value)
    print(json.dumps({
        "ok": True,
        "finding_id": args.finding_id,
        "binding_revision": queue["revision"],
        "target_count": len(targets),
        "output": str(args.output.resolve(strict=False)),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
