#!/usr/bin/env python3
"""Create one exact, private rev-bound supersede authorization for the stale queue."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--engine-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    engine_root = args.engine_root.resolve()
    queue_path = args.queue.resolve()
    output_path = args.output.resolve()
    if output_path.exists():
        raise SystemExit("refusing to overwrite existing authorization")
    sys.path.insert(0, str(engine_root / "scripts"))
    import task_queue  # pylint: disable=import-error,import-outside-toplevel

    queue, _ = task_queue.read_private_json_with_sha(queue_path)
    bindings = task_queue.supersede_authorization_bindings(queue, queue_path)
    summary = (
        "The user and root coordinator authorized retiring the exact stale rev98 "
        "A3 candidate binding and creating one fresh AUDIT to REMEDIATE successor; "
        "this authorization grants no runtime, Live, Current, or memory mutation."
    )
    authorization = {
        "schema_version": task_queue.SUPERSEDE_AUTH_SCHEMA,
        "operation": task_queue.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": (
            "Independent semantic audit rejected the 31-target candidate because "
            "active consumers and tests were omitted; all old bindings therefore expire."
        ),
        **bindings,
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
        "issued_at": task_queue.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    task_queue.validate_supersede_authorization(
        authorization, queue, queue_path,
    )
    task_queue.atomic_write(output_path, authorization, create=True)
    print(json.dumps({
        "ok": True,
        "output": str(output_path),
        "binding_revision": authorization["binding_revision"],
        "queue_pre_sha256": authorization["queue_pre_sha256"],
        "preserved_result_count": len(
            authorization["preserved_successful_result_hashes"]
        ),
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
