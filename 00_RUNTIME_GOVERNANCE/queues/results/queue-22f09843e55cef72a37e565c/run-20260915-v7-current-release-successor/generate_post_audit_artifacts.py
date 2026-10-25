#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/generate_audit_artifacts.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
SOURCE_FINDINGS = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-003000/FINDINGS.jsonl"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-004500"
AUDIT_ID = "audit-20260915-004500"
STATUS = {
    "G01": "pass", "G02": "pass", "G03": "pass", "G04": "pass",
    "G05": "pass", "G06": "pass", "G07": "pass", "G08": "manual_check",
    "G09": "manual_check", "G10": "pass", "G11": "pass", "G12": "pass",
    "G13": "pass", "G14": "pass", "G15": "fail",
}


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_release_post_audit", BASE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["revision"] != 163 or queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]["status"] != "RUNNING":
        raise SystemExit("claim drift")
    projected = json.loads(json.dumps(queue))
    for domain in module.DOMAINS:
        projected["tasks"][f"AUDIT-{domain}"]["result"] = queue["tasks"][f"VERIFY-POST-AUDIT-{domain}"]["result"]
    descriptor, temporary = tempfile.mkstemp(prefix="current-release-post-audit-", suffix=".json")
    os.write(descriptor, json.dumps(projected).encode("utf-8"))
    os.close(descriptor)
    try:
        module.QUEUE = Path(temporary)
        module.OUTPUT = OUTPUT
        module.AUDIT_ID = AUDIT_ID
        module.STATUS = STATUS
        module.FINDINGS = [json.loads(line) for line in SOURCE_FINDINGS.read_text(encoding="utf-8").splitlines() if line]
        result = module.main()
    finally:
        os.unlink(temporary)
    states = {
        "project": "stale", "canonical_portable": "current",
        "live_runtime": "current", "system": "current",
        "plugin": "current", "overlay": "current",
        "package": "stale", "registry": "current", "app": "current",
    }
    status_path = OUTPUT / "G01-G15-STATUS.json"
    status_doc = json.loads(status_path.read_text(encoding="utf-8"))
    for row in status_doc["authority_map"]:
        row["state"] = states[row["layer"]]
    status_path.write_text(json.dumps(status_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inventory_path = OUTPUT / "INVENTORY-PARITY.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    for row in inventory["layers"]:
        row["state"] = states[row["layer"]]
    for row in inventory["assets"]:
        row["state"] = states[row["layer"]]
    inventory["parity_summary"] = {
        "status": "manual_check", "evidence_ids": ["EV-G15-15"],
        "reason": "Portable and Live are current; G15 is deferred to the fixed Current build and Current remains unchanged.",
    }
    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
