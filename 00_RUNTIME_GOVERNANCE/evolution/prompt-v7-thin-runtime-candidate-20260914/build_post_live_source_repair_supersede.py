#!/usr/bin/env python3
"""Build the exact supersede authorization before V7 source-hash repair."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import argparse
from datetime import datetime, timezone
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--approver", required=True)
    parser.add_argument("--rationale", required=True)
    parser.add_argument("--summary", required=True)
    args = parser.parse_args()
    queue_path = args.queue.resolve(strict=True)
    output = args.output
    if not output.is_absolute() or output.parent.resolve(strict=True) != (
        PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations"
    ).resolve(strict=True):
        raise SystemExit("authorization output path is outside the fixed root")
    if output.exists() or output.is_symlink():
        raise SystemExit("authorization output must be absent")
    spec = importlib.util.spec_from_file_location("source_repair_supersede", ENGINE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load canonical Queue engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    queue = engine.load_queue(queue_path)
    if (
        queue["revision"] != args.expected_revision
        or engine.sha256_file(queue_path) != args.expected_sha256
    ):
        raise SystemExit("Queue revision or SHA-256 drift")
    bindings = engine.supersede_authorization_bindings(queue, queue_path)
    packet = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": args.approver,
        "rationale": args.rationale,
        **bindings,
        "approval_evidence_summary": args.summary,
        "approval_evidence_sha256": hashlib.sha256(args.summary.encode()).hexdigest(),
        "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(packet, queue, queue_path)
    body = json.dumps(packet, ensure_ascii=False, indent=2).encode() + b"\n"
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, body)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({"authorization": str(output), "sha256": engine.sha256_file(output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
