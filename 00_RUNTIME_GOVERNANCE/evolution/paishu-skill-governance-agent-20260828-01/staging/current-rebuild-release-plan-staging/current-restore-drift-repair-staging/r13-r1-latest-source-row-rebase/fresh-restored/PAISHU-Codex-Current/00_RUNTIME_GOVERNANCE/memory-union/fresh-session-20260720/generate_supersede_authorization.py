#!/usr/bin/env python3
"""Generate an exact, drift-expiring queue supersede authorization."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def load_task_queue(engine_path: Path):
    spec = importlib.util.spec_from_file_location("paishu_task_queue", engine_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load task queue engine: {engine_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approver", required=True)
    parser.add_argument("--rationale", required=True)
    parser.add_argument("--approval-evidence-summary", required=True)
    args = parser.parse_args()

    engine = args.engine.expanduser().resolve(strict=True)
    queue_path = args.queue.expanduser().resolve(strict=True)
    output = args.output.expanduser().resolve()
    task_queue = load_task_queue(engine)
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    bindings = task_queue.supersede_authorization_bindings(queue, queue_path)
    summary = args.approval_evidence_summary
    authorization = {
        "schema_version": "paishu-ceo-agent/queue-supersede-authorization-v2",
        "operation": "supersede",
        "decision": "approved",
        "approver": args.approver,
        "rationale": args.rationale,
        **bindings,
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
        "issued_at": datetime.now(timezone.utc).isoformat(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    task_queue.validate_supersede_authorization(authorization, queue, queue_path)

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
                "queue_id": authorization["queue_id"],
                "binding_revision": authorization["binding_revision"],
                "queue_pre_sha256": authorization["queue_pre_sha256"],
                "preserved_successful_result_count": len(
                    authorization["preserved_successful_result_hashes"]
                ),
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
