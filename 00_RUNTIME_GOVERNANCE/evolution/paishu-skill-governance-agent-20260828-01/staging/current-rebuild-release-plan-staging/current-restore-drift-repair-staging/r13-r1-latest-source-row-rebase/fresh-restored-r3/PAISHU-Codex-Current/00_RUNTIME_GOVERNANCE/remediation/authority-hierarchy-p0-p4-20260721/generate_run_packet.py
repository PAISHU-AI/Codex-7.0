#!/usr/bin/env python3
"""Generate the current waiting-approval CEO run packet from bound evidence."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-023003-authority-hierarchy-p0-p4-remediate.json"
AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260721-023003"
OUTPUT = BUNDLE / "RUN-PACKET-WAITING-A3.json"


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def prefixed(value: str | None) -> str | None:
    return f"sha256:{value}" if isinstance(value, str) else value


def file_sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
if queue.get("state") != "WAITING_APPROVAL" or queue.get("current_stage") != "REMEDIATE":
    raise SystemExit("queue must be at REMEDIATE/WAITING_APPROVAL")
status_doc = json.loads((AUDIT / "G01-G15-STATUS.json").read_text(encoding="utf-8"))
findings = [json.loads(line) for line in (AUDIT / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines()]

domain_matrix = {}
for row in status_doc["domains"]:
    value = {"status": row["status"], "evidence": row["summary"]}
    if row["status"] not in {"pass", "fail"}:
        value["reason"] = row["reason"]
    domain_matrix[row["id"]] = value

lineage = queue["audit_lineage"]
finding_ids = [finding["id"] for finding in findings]
audit_lineage = {
    "audit_id": lineage["audit_id"],
    "origin": "validated-source",
    "catalog_hash": prefixed(queue["catalog_sha256"]),
    "artifact_set_hash": prefixed(lineage["artifact_set_sha256"]),
    "artifact_hashes": {name: prefixed(value) for name, value in lineage["artifact_hashes"].items()},
    "finding_snapshot_hash": prefixed(queue["finding_snapshot_sha256"]),
    "finding_ids": finding_ids,
}

authorizations = []
for finding in findings:
    manual = finding["action_class"] == "manual_only"
    authorizations.append({
        "finding_id": finding["id"],
        "action_class": finding["action_class"],
        "decision": "manual_check" if manual else "pending",
    })

next_ids = [
    task_id for task_id, record in queue["tasks"].items()
    if record["status"] in {"READY", "WAITING_APPROVAL"}
]
task_queue = {
    "schema_version": "paishu-ceo-agent/control-plane-queue-summary-v1",
    "queue_id": queue["queue_id"],
    "run_id": queue["run_id"],
    "target_mode": queue["target_mode"],
    "stage_order": ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
    "stage_history": [row["stage"] for row in queue["stage_history"]],
    "current_stage": queue["current_stage"],
    "state": queue["state"],
    "revision": queue["revision"],
    "catalog_path": queue["catalog_path"],
    "catalog_hash": prefixed(queue["catalog_sha256"]),
    "queue_state_hash": "sha256:" + hashlib.sha256(canonical(queue)).hexdigest(),
    "phase_slices_digest": prefixed(queue.get("phase_slices_digest")),
    "status_counts": queue["counts"],
    "next_tasks": next_ids,
    "audit_lineage": audit_lineage,
    "finding_authorizations": authorizations,
    "post_remediation_gates": {},
    "continuation": None,
}

manifest = BUNDLE / "CANDIDATE-MANIFEST.json"
packet = {
    "schema_version": "paishu-ceo-agent/run-v2",
    "agent_name": "paishu-ceo-agent",
    "run_id": queue["run_id"],
    "mode": "REMEDIATE",
    "phase": "PLAN",
    "phase_history": ["EVIDENCE_ONLY", "PLAN"],
    "status": "waiting_approval",
    "active_route": "PAISHU Source Route",
    "read_only_default": True,
    "background_execution": False,
    "runtime_mutation_performed": False,
    "trigger": {
        "route_contract": "CEO_SCOPE_V1",
        "source": "host-semantic-gate",
        "match_reason": "cross_layer_runtime_governance_requires_ceo",
        "scope": "GLOBAL_CONTROL_PLANE",
        "auto_triggered": True,
    },
    "authority_map": {
        "canonical_portable": "highest unique source under controlled A3 evolution",
        "ceo": "bounded execution integrator without source, approval, or platform override",
        "domain_owner": "registered department director",
        "skill": "subordinate capability owned for the active dispatch",
        "live": "A4 execution mirror",
        "current": "A4 delivery derivative",
    },
    "authorization": {
        "action_class": "A2",
        "approved": True,
        "plan_digest": "",
        "pre_hash": "",
        "target_realpaths": [str(BUNDLE)],
        "external_side_effect": False,
        "data_leaves_device": False,
    },
    "task_queue": task_queue,
    "domain_matrix": domain_matrix,
    "findings": findings,
    "capsule": {},
    "skill_candidates": [],
    "evolution": {},
    "governance_master": {},
    "repetition": {},
    "validation_results": [
        {"status": "pass", "evidence": "Fresh seven-artifact G01-G15 audit validated strictly."},
        {"status": "pass", "evidence": "Candidate manifest and isolated focused tests are bound in the bundle."},
        {"status": "blocked", "evidence": "G08 settlement and every A3/A4 apply remain unperformed."},
    ],
    "outputs": [
        {"path": str(AUDIT), "exists": True, "sha256": prefixed(lineage["artifact_set_sha256"])},
        {"path": str(BUNDLE / "A3-PORTABLE-FIRST-PLAN.md"), "exists": True, "sha256": file_sha(BUNDLE / "A3-PORTABLE-FIRST-PLAN.md")},
        {"path": str(manifest), "exists": manifest.is_file(), "sha256": file_sha(manifest)},
    ],
    "residual_risks": [
        {"id": "G08_DURABLE_MEMORY_UNION_BLOCKER", "severity": "blocker", "status": "open"},
        {"id": "A3_AUTHORITY_NOT_GRANTED", "severity": "high", "status": "open"},
        {"id": "A4_LIVE_CURRENT_NOT_GRANTED", "severity": "high", "status": "open"},
    ],
}
temporary = OUTPUT.with_name(f".{OUTPUT.name}.tmp-{os.getpid()}")
temporary.write_text(json.dumps(packet, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
os.chmod(temporary, 0o600)
os.replace(temporary, OUTPUT)
print(json.dumps({"ok": True, "output": str(OUTPUT), "revision": queue["revision"]}, sort_keys=True))
