#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
POLICY = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"
OUTPUT = Path(__file__).with_name("VERIFY-POST-FRESH-MEMORY-SETTLEMENT.json")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_release_settlement", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    task = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
    if queue["revision"] != 169 or task["status"] != "RUNNING" or OUTPUT.exists():
        raise SystemExit("settlement claim drift")
    policy_data = json.loads(POLICY.read_text(encoding="utf-8"))
    source_selection = {
        "path": str(POLICY),
        "sha256": sha(POLICY),
        "code_sha256": sha(PROJECT / "scripts/rights_source_selection.py"),
        "selected_inventory_sha256": policy_data["selected_source_inventory_sha256"],
    }
    policy = module.selected_policy(PROJECT, {"source_selection": source_selection})
    before = module.current_profile_memory_snapshot(queue)
    after = module.current_profile_memory_snapshot(queue)
    if before != after:
        raise SystemExit("memory inventory changed between scans")
    settlement = {
        "schema_version": module.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,
        "agent_runtime_mutation": False,
        "observed_changes": False,
        "actor_attribution": "unknown",
        "before": before,
        "after": after,
        "settlement_status": "current_profile_ready",
        "successor_required": False,
        "durable_memory_union_authorized": False,
        "audit_evidence_refs": [
            "current-release-memory-scan:before",
            "current-release-memory-scan:after",
            "post-audit:audit-20260915-004500",
        ],
        "profile_binding": module.selected_profile_binding(PROJECT, policy),
        "source_selection": source_selection,
    }
    module.validate_selected_profile_settlement(settlement, "SUCCEEDED")
    module.validate_current_profile_live_binding(queue, settlement)
    result = {
        "schema_version": module.RESULT_SCHEMA,
        "task_id": "VERIFY-POST-FRESH-MEMORY-SETTLEMENT",
        "outcome": "SUCCEEDED",
        "redacted_summary": "Read-only v4 settlement proves stable before/after memory inventories and truthful raw divergence under the refreshed Current profile; no memory or Current mutation occurred.",
        "evidence_refs": [
            "fresh-memory-settlement-v4",
            "inventory-stable:true",
            "raw-memory-parity:false",
            "rights-selected-parity:true",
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
