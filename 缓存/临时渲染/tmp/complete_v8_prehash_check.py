#!/usr/bin/env python3
import importlib.util
import json
import pathlib

PROJECT_ROOT = pathlib.Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
ENGINE = pathlib.Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RESULTS = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"
REPORT = PROJECT_ROOT / "tmp/remediate-v8-prehash-check-20260731.json"
RESULT = RESULTS / "REMEDIATE-PREHASH-CHECK-KIMI-V8-result.json"


def load_engine():
    spec = importlib.util.spec_from_file_location("paishu_task_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main() -> int:
    tq = load_engine()
    queue = json.loads(QUEUE.read_text())
    drifts = []
    checked = 0
    for binding in queue.get("phase_slice_bindings", []):
        hashes = binding.get("current_pre_hashes") or {}
        for target, expected in hashes.items():
            checked += 1
            actual = tq.sha256_path(pathlib.Path(target))
            if actual != expected:
                drifts.append({
                    "parent_finding_id": binding.get("parent_finding_id"),
                    "slice_id": binding.get("slice_id"),
                    "target": target,
                    "expected": expected,
                    "actual": actual,
                })
    gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
    approval = gate.get("approval") or {}
    binding_ok = (
        approval.get("queue_id") == queue["queue_id"]
        and approval.get("catalog_sha256") == queue["catalog_sha256"]
        and approval.get("plan_digest") == queue["plan_digest"]
        and approval.get("target_bindings_digest") == queue["target_bindings_digest"]
        and approval.get("phase_slice_bindings_digest") == queue["phase_slice_bindings_digest"]
    )
    report = {
        "schema_version": "paishu-codex/remediate-prehash-check-v1",
        "queue_id": queue["queue_id"],
        "queue_revision": queue["revision"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "checked_targets": checked,
        "drift_count": len(drifts),
        "approval_binding_ok": binding_ok,
        "drifts": drifts,
        "mutation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    outcome = "SUCCEEDED" if not drifts and binding_ok else "FAILED"
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-PREHASH-CHECK",
        "outcome": outcome,
        "redacted_summary": (
            f"Checked {checked} phase-slice targets; drift_count={len(drifts)}; "
            f"approval_binding_ok={binding_ok}."
        ),
        "evidence_refs": [
            f"file:{REPORT}",
            f"phase-slice-digest:{queue['phase_slice_bindings_digest']}",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    RESULT.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "report": str(REPORT),
        "result": str(RESULT),
        "outcome": outcome,
        "checked_targets": checked,
        "drift_count": len(drifts),
        "approval_binding_ok": binding_ok,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
