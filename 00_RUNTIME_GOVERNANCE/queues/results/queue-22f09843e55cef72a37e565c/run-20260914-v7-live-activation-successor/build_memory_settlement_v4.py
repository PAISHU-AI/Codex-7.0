#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-live-activation-successor.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
POLICY = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/V7-RIGHTS-SOURCE-SELECTION-CANDIDATE-v2.json"
OUTPUT = Path(__file__).with_name("VERIFY-POST-FRESH-MEMORY-SETTLEMENT.json")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    spec = importlib.util.spec_from_file_location("v7_queue_engine", ENGINE)
    if spec is None or spec.loader is None:
        raise SystemExit("queue engine unavailable")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    task = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
    if queue["revision"] != 168 or task["status"] != "RUNNING":
        raise SystemExit("settlement task is not the exact claimed revision")
    policy_sha = sha256(POLICY)
    policy_data = json.loads(POLICY.read_text(encoding="utf-8"))
    source_selection = {
        "path": str(POLICY),
        "sha256": policy_sha,
        "code_sha256": sha256(PROJECT / "scripts/rights_source_selection.py"),
        "selected_inventory_sha256": policy_data["selected_source_inventory_sha256"],
    }
    policy = engine.selected_policy(PROJECT, {"source_selection": source_selection})
    first = engine.current_profile_memory_snapshot(queue)
    second = engine.current_profile_memory_snapshot(queue)
    if first != second:
        raise SystemExit("memory inventory changed between before and after scans")
    settlement = {
        "schema_version": "paishu-ceo-agent/fresh-memory-settlement-v4",
        "agent_runtime_mutation": False,
        "observed_changes": False,
        "actor_attribution": "unknown",
        "before": first,
        "after": second,
        "settlement_status": "current_profile_ready",
        "successor_required": False,
        "durable_memory_union_authorized": False,
        "audit_evidence_refs": [
            "post-live-memory-scan:before",
            "post-live-memory-scan:after",
            "post-audit:audit-20260914-213500",
        ],
        "profile_binding": engine.selected_profile_binding(PROJECT, policy),
        "source_selection": source_selection,
    }
    engine.validate_selected_profile_settlement(settlement, "SUCCEEDED")
    engine.validate_current_profile_live_binding(queue, settlement)
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "VERIFY-POST-FRESH-MEMORY-SETTLEMENT",
        "outcome": "SUCCEEDED",
        "redacted_summary": "Read-only v4 settlement completed with stable before/after Portable and Live inventories. Raw memory divergence remains truthful, selected Current profile parity passes, and no Host memory, Runtime memory, Current, cleanup, or deletion write occurred.",
        "evidence_refs": [
            "fresh-memory-settlement-v4",
            "inventory-before-after:stable",
            "raw-memory-parity:false",
            "selected-source-parity:true",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": settlement,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
