#!/usr/bin/env python3
"""Verify frozen agent-parity targets and emit one redacted A1 result.

No runtime path is modified.  Only SHA-256 and mode metadata are examined;
the emitted result contains aggregate evidence references, never file bodies.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def private_write_absent(path: Path, value: dict) -> str:
    if not path.is_absolute() or path.exists() or path.is_symlink():
        raise RuntimeError("result target must be absent and absolute")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise RuntimeError("result parent is invalid")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def verify_target(path: Path, expected: str) -> None:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise RuntimeError("frozen target is noncanonical or a symlink")
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or sha256_file(path) != expected:
        raise RuntimeError("frozen target prehash drifted")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    queue_path = args.queue.resolve(strict=True)
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    if queue.get("revision") != args.expected_revision:
        raise RuntimeError("Queue revision drifted")
    record = queue.get("tasks", {}).get("REMEDIATE-PREHASH-CHECK")
    if not isinstance(record, dict) or record.get("status") != "RUNNING":
        raise RuntimeError("prehash task was not claimed")
    bindings = queue.get("phase_slice_bindings")
    if not isinstance(bindings, list) or len(bindings) != 2:
        raise RuntimeError("expected exactly the G01 and conditional G15 slice bindings")
    expected_groups = {
        "G01-LIVE-RUNTIME-PARITY-DRIFT": 3,
        "G15-CURRENT-PACKAGE-FRESHNESS": 6,
    }
    seen = set()
    total = 0
    for binding in bindings:
        finding = binding.get("parent_finding_id")
        targets = binding.get("target_realpaths")
        prehashes = binding.get("current_pre_hashes")
        if finding not in expected_groups or finding in seen or not isinstance(targets, list) or not isinstance(prehashes, dict):
            raise RuntimeError("phase-slice binding set is invalid")
        if len(targets) != expected_groups[finding] or set(targets) != set(prehashes):
            raise RuntimeError("phase-slice binding targets are invalid")
        for target in targets:
            verify_target(Path(target), prehashes[target])
        seen.add(finding)
        total += len(targets)
    if seen != set(expected_groups) or total != 9:
        raise RuntimeError("expected frozen target partition was not verified")

    project_root = Path(queue["project_root"]).resolve(strict=True)
    portable_root = (project_root / "portable-runtime/.codex/agents/paishu-ceo-agent").resolve(strict=True)
    gate = queue["tasks"].get("REMEDIATE-APPROVAL-GATE", {})
    approval = gate.get("approval") if isinstance(gate, dict) else None
    bundle_path = Path(approval.get("plan_authorization_bundle_path", "")) if isinstance(approval, dict) else None
    if bundle_path is None or not bundle_path.is_absolute() or bundle_path.resolve(strict=True) != bundle_path:
        raise RuntimeError("approved Portable gate bundle is unavailable")
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    portable_targets = bundle.get("plan", {}).get("targets") if isinstance(bundle, dict) else None
    if not isinstance(portable_targets, list) or len(portable_targets) != 3:
        raise RuntimeError("Portable gate bundle targets are unavailable")
    for target in portable_targets:
        path = Path(target.get("realpath", ""))
        if not path.is_relative_to(portable_root):
            raise RuntimeError("Portable gate bundle escapes the canonical Agent root")
        verify_target(path, target.get("pre_sha256", ""))
        if stat.S_IMODE(path.stat().st_mode) != target.get("pre_mode"):
            raise RuntimeError("Portable gate bundle mode drifted")

    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-PREHASH-CHECK",
        "outcome": "SUCCEEDED",
        "redacted_summary": "All nine frozen G01/G15 target pre-hashes and the three bound Portable source hashes remain current; G15 remains conditional and unclaimed.",
        "evidence_refs": [
            f"queue-revision:{queue['revision']}",
            f"phase-slices-sha256:{queue['phase_slice_bindings_digest']}",
            f"portable-gate-bundle:{sha256_file(bundle_path)}",
            "target-prehash-groups:2; targets:9; portable-sources:3",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    output = args.output.resolve(strict=False)
    digest = private_write_absent(output, result)
    print(json.dumps({"ok": True, "output": str(output), "sha256": digest, "targets": total, "portable_sources": 3}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
