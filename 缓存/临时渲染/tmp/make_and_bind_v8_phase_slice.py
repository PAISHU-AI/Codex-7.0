#!/usr/bin/env python3
import datetime as dt
import importlib.util
import json
import os
import pathlib
import subprocess
import sys

PROJECT_ROOT = pathlib.Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
ENGINE = pathlib.Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RESULTS = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"

FINDINGS = [
    "G08-DURABLE-MEMORY-DRIFT-20260731",
    "G09-PROJECT-MEMORY-EVIDENCE-20260731",
    "G10-KNOWLEDGE-EVIDENCE-FRESHNESS-20260731",
    "G14-RESTORE-NOT-READY-20260731",
    "G15-CURRENT-PACKAGE-STALE-20260731",
]


def load_engine():
    spec = importlib.util.spec_from_file_location("paishu_task_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def private_write(path: pathlib.Path, value: dict) -> None:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in FINDINGS:
        raise SystemExit(f"usage: {sys.argv[0]} <{'|'.join(FINDINGS)}>")
    finding_id = sys.argv[1]
    tq = load_engine()
    queue = json.loads(QUEUE.read_text())
    root = pathlib.Path(queue["project_root"])
    parent_task_id = f"REMEDIATE-FINDING-{finding_id}"
    parent = queue["tasks"][parent_task_id]["definition"]["finding_binding"]
    parent_digest = tq.parent_finding_binding_digest(parent)
    project_targets = [t for t in parent["target_realpaths"] if pathlib.Path(t).is_relative_to(root)]
    external_targets = [t for t in parent["target_realpaths"] if not pathlib.Path(t).is_relative_to(root)]
    slices = []
    if project_targets:
        slices.append({
            "phase": "A3",
            "user_action_class": "A1",
            "target_realpaths": project_targets,
        })
    if external_targets:
        slices.append({
            "phase": "A4",
            "user_action_class": "A2",
            "target_realpaths": external_targets,
        })
    request = {
        "schema_version": "paishu-ceo-agent/phase-slice-request-v1",
        "queue_id": queue["queue_id"],
        "parent_finding_id": finding_id,
        "parent_binding_digest": parent_digest,
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": tq.engine_sha256(),
        "creator": "codex-host",
        "rationale": (
            "Kimi v8 queue-wide A2 total authorization requires immutable phase-slice "
            "bindings for every approval-required Finding before REMEDIATE-APPROVAL-GATE."
        ),
        "issued_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": slices,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    request_path = RESULTS / f"PHASE-SLICE-REQUEST-{finding_id}-REV{queue['revision']}.json"
    private_write(request_path, request)
    cmd = [
        sys.executable,
        "-B",
        str(ENGINE),
        "bind-phase-slices",
        "--queue",
        str(QUEUE),
        "--request",
        str(request_path),
        "--expected-revision",
        str(queue["revision"]),
        "--summary",
    ]
    completed = subprocess.run(cmd, check=True, text=True, capture_output=True)
    receipt = json.loads(completed.stdout)
    receipt_path = RESULTS / f"PHASE-SLICE-BIND-{finding_id}-REV{queue['revision']}-receipt.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "finding_id": finding_id,
        "request": str(request_path),
        "receipt": str(receipt_path),
        "from_revision": queue["revision"],
        "to_revision": receipt["revision"],
        "project_targets": len(project_targets),
        "external_targets": len(external_targets),
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
