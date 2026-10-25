#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/generate_audit_artifacts.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-runtime-manifest-repair-successor.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-234500"
AUDIT_ID = "audit-20260914-234500"
STATUS = {
    "G01": "pass", "G02": "pass", "G03": "pass", "G04": "pass",
    "G05": "pass", "G06": "pass", "G07": "pass", "G08": "manual_check",
    "G09": "manual_check", "G10": "pass", "G11": "manual_check",
    "G12": "pass", "G13": "pass", "G14": "manual_check",
    "G15": "manual_check",
}
FINDINGS = [{
    "id": "G09-PROJECT-EVIDENCE-KG-FRESHNESS-DRIFT",
    "domain": "G09",
    "severity": "medium",
    "status": "manual_check",
    "scope": "project",
    "risk": "Unbounded evidence refresh could expand the repair.",
    "root_cause": "Exact safe G09 target set remains unproven.",
    "recommended_fix": "Retain report-only for a later bounded audit.",
    "action_class": "manual_only",
    "owner": "project-owner",
    "verification": "A later audit binds an exact non-expanding target set.",
}]


def main() -> int:
    spec = importlib.util.spec_from_file_location("post_audit", BASE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["revision"] != 166:
        raise SystemExit("claim drift")
    if queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]["status"] != "RUNNING":
        raise SystemExit("task is not RUNNING")
    projected = json.loads(json.dumps(queue))
    for domain in module.DOMAINS:
        projected["tasks"][f"AUDIT-{domain}"]["result"] = queue["tasks"][f"VERIFY-POST-AUDIT-{domain}"]["result"]
    fd, temporary = tempfile.mkstemp(prefix="v7-post-live2-audit-", suffix=".json")
    os.write(fd, json.dumps(projected).encode("utf-8"))
    os.close(fd)
    try:
        module.QUEUE = Path(temporary)
        module.OUTPUT = OUTPUT
        module.AUDIT_ID = AUDIT_ID
        module.STATUS = STATUS
        module.FINDINGS = FINDINGS
        result = module.main()
    finally:
        os.unlink(temporary)
    states = {
        "project": "stale", "canonical_portable": "current",
        "live_runtime": "current", "system": "current",
        "plugin": "ambiguous", "overlay": "current",
        "package": "stale", "registry": "current", "app": "ambiguous",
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
        "status": "manual_check",
        "evidence_ids": ["EV-G15-15"],
        "reason": "Canonical Portable and Live runtime repairs pass; Current remains behind the exact-six A2 build gate.",
    }
    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path = OUTPUT / "GLOBAL-AUDIT-REPORT.md"
    report = report_path.read_text(encoding="utf-8")
    replacements = {
        "V7 prompt migration is feasible but direct activation is unsafe until all six Findings are plan-bound and verified.":
            "The bounded V7 Portable and exact-two Live repairs pass; Current remains intentionally withheld behind fresh discovery, v4 settlement, and exact-six A2.",
        "G01-G15 current evidence coverage is 15/15; four domains remain manual_check.":
            "G01-G15 post-remediation evidence coverage is 15/15; five domains remain manual_check.",
        "Canonical Portable remains the sole runtime source; Live and Current were not changed.":
            "Canonical Portable remains the sole runtime source; Live mirrors match the repaired registry and runtime manifest, while Current remains unchanged.",
        "Six high Findings cover hot-path size, duplicate ownership, missing cold assets, route bypass, measurement gaps, and Skill-only safety risk.":
            "One report-only G09 Finding remains; repaired G01 and G06 Findings are closed by current evidence.",
        "Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.":
            "Runtime-manifest, routing, source-only audit, exact14, knowledge, privacy, and Queue evidence are current; fresh registry discovery and v4 settlement remain downstream.",
        "Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.":
            "Nine authority layers are inventoried; Canonical Portable and Live runtime are current, while Current delivery parity remains pending.",
        "Prepare exact project/Portable source targets and stop before apply authorization.":
            "Preserve G09 as report-only, complete fresh registry discovery and read-only v4 settlement, then stop at the exact-six Current A2 gate.",
    }
    for old, new in replacements.items():
        report = report.replace(old, new)
    report_path.write_text(report, encoding="utf-8")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
