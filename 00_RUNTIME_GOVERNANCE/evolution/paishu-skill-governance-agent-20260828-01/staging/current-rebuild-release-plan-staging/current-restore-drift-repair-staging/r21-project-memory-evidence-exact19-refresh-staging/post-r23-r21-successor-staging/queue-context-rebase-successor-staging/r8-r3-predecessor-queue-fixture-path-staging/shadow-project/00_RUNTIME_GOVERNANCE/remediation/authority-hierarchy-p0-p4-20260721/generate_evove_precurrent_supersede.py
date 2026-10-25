#!/usr/bin/env python3
"""Authorize superseding the pre-Current queue for a bound engine evolution."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path


def write_once(path: Path, content: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("authorization output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = __import__("argparse").ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("queue_engine", args.engine.resolve(strict=True))
    if spec is None or spec.loader is None:
        raise SystemExit("queue engine unavailable")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    queue_path = args.queue.resolve(strict=True)
    queue, queue_sha = engine.read_private_json_with_sha(queue_path)
    engine.validate_queue_data(queue, path=queue_path)
    current = queue["tasks"].get("VERIFY-BUILD-CURRENT-PACKAGE", {})
    if (
        queue["queue_id"] != "queue-c7d0b808f9dd1cb54846aaf2"
        or queue["revision"] != 176
        or current.get("status") != "WAITING_APPROVAL"
        or any(record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise SystemExit("source queue is not the exact pre-Current, lease-free state")
    summary = (
        "User authorized complete repair and a separate EVOLVE_AGENT transaction. "
        "The current Queue has completed Live convergence, fresh-session discovery, and settlement, "
        "but must not build Current before the Portable queue engine repairs its continued-queue "
        "failure-summary replay defect. Supersede this queue before consuming Current A4 approval; "
        "preserve successful results and create no Runtime mutation."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "A pre-Current engine repair prevents a second Current rebuild and requires a fresh catalog and audit binding.",
        **engine.supersede_authorization_bindings(queue, queue_path),
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
        "issued_at": engine.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(authorization, queue, queue_path)
    write_once(args.output.resolve(), engine.canonical_json(authorization))
    print(json.dumps({"ok": True, "queue_pre_sha256": queue_sha, "revision": queue["revision"], "preserved_results": len(authorization["preserved_successful_result_hashes"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
