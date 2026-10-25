#!/usr/bin/env python3
"""Authorize one fresh re-audit after the exact G08 A3 promotion."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
G15_PLAN = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/g08-union-preflight/run-20260721-085800/G15-LIVE-MIRROR-PREFLIGHT.json"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-f4f3143d4ab7af3da9f560e8-supersede-rev117-g08-a3-fresh-rebind.json"


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_post_a3_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_once(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("supersede authorization output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    engine = load_engine()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    g15_plan = json.loads(G15_PLAN.read_text(encoding="utf-8"))
    cache_targets = [
        row.get("relative_path", "")
        for row in g15_plan.get("entries", [])
        if "__pycache__" in row.get("relative_path", "")
        or row.get("relative_path", "").endswith((".pyc", ".pyo"))
    ]
    g08 = queue.get("tasks", {}).get(
        "REMEDIATE-SLICE-e66e3dcab95a7f69619d35b8df5742a8", {}
    )
    g15 = queue.get("tasks", {}).get(
        "REMEDIATE-SLICE-8bdb004d3a2d7b4fc8a79b6648e2cc16", {}
    )
    if (
        queue.get("queue_id") != "queue-f4f3143d4ab7af3da9f560e8"
        or queue.get("revision") != 117
        or queue.get("state") != "RUNNING"
        or queue.get("current_stage") != "REMEDIATE"
        or g08.get("status") != "SUCCEEDED"
        or g15.get("status") != "READY"
        or len(cache_targets) != 2
        or any(record.get("lease") is not None for record in queue.get("tasks", {}).values())
    ):
        raise SystemExit("Queue or stale G15 binding is not the expected lease-free source")

    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "User authorized complete repair. The exact G08 A3 lossless Portable-memory promotion "
        "succeeded with fourteen target receipts, which makes the remaining memory A4 binding stale. "
        "The pre-A3 G15 plan also includes two derived __pycache__ targets, which are now excluded by "
        "a tested preflight rule. Supersede only this lease-free queue and create one unique fresh "
        "AUDIT to REMEDIATE successor. This grants no Live, Current, cleanup, or additional durable-memory mutation."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "The post-A3 state and cache-exclusion repair require fresh audit lineage and exact replacement bindings before any A4 claim.",
        **bindings,
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
        "issued_at": engine.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(authorization, queue, QUEUE_PATH)
    write_once(OUTPUT, engine.canonical_json(authorization))
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "binding_revision": authorization["binding_revision"],
        "queue_pre_sha256": authorization["queue_pre_sha256"],
        "preserved_result_count": len(authorization["preserved_successful_result_hashes"]),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
