#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/generate_audit_artifacts.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-003000"
AUDIT_ID = "audit-20260915-003000"
STATUS = {
    "G01": "pass", "G02": "pass", "G03": "pass", "G04": "pass",
    "G05": "pass", "G06": "pass", "G07": "pass", "G08": "manual_check",
    "G09": "manual_check", "G10": "pass", "G11": "pass", "G12": "pass",
    "G13": "pass", "G14": "pass", "G15": "fail",
}
FINDINGS = [
    {
        "id": "G15-CURRENT-PACKAGE-FRESHNESS",
        "domain": "G15", "severity": "high", "status": "open",
        "scope": "package",
        "risk": "The sole Current delivery derivative does not include the verified V7 source and manifest state.",
        "root_cause": "Current still reflects the v11 prestate while the fresh rights-selected exact6 projection has new ZIP, checksum, and runtime-prompt hashes.",
        "recommended_fix": "Bind and apply exactly the six Current delivery targets through one delegated A4/A2 phase slice after all A1 prerequisites pass.",
        "action_class": "approval_required",
        "owner": "ceo-runtime-asset-governance",
        "verification": "Exact-six posthashes, Current ZIP profile, restore, freshness, checksum, and release gates pass.",
    },
    {
        "id": "G08-DURABLE-MEMORY-PARITY",
        "domain": "G08", "severity": "medium", "status": "manual_check",
        "scope": "global-runtime",
        "risk": "Raw Portable and Live memory inventories remain different.",
        "root_cause": "Protected history and platform-owned memory are intentionally not overlaid by this Current-only release.",
        "recommended_fix": "Retain report-only under the stable v4 Current profile; do not target memory in this Queue.",
        "action_class": "manual_only",
        "owner": "project-owner",
        "verification": "Read-only v4 settlement proves stable before/after inventories and truthful raw divergence.",
    },
    {
        "id": "G09-PROJECT-EVIDENCE-KG-FRESHNESS-DRIFT",
        "domain": "G09", "severity": "medium", "status": "manual_check",
        "scope": "project",
        "risk": "Unbounded evidence refresh could expand the Current-only repair.",
        "root_cause": "No exact non-expanding G09 target set is bound.",
        "recommended_fix": "Retain report-only for a later bounded audit.",
        "action_class": "manual_only",
        "owner": "project-owner",
        "verification": "A later audit binds an exact G09 target set.",
    },
]


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_release_audit", BASE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["revision"] != 87 or queue["tasks"]["AUDIT-GENERATE-ARTIFACTS"]["status"] != "RUNNING":
        raise SystemExit("claim drift")
    module.QUEUE = QUEUE
    module.OUTPUT = OUTPUT
    module.AUDIT_ID = AUDIT_ID
    module.STATUS = STATUS
    module.FINDINGS = FINDINGS
    result = module.main()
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
        "status": "manual_check",
        "evidence_ids": ["EV-G15-15"],
        "reason": "Portable and Live are current; the exact-six Current derivative remains stale and unmodified.",
    }
    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path = OUTPUT / "GLOBAL-AUDIT-REPORT.md"
    report = report_path.read_text(encoding="utf-8")
    replacements = {
        "V7 prompt migration is feasible but direct activation is unsafe until all six Findings are plan-bound and verified.":
            "Portable and Live V7 runtime are current; the sole remaining actionable release gap is the exact-six Current derivative.",
        "G01-G15 current evidence coverage is 15/15; four domains remain manual_check.":
            "G01-G15 fresh Current-release coverage is 15/15; G15 fails and G08/G09 remain report-only manual checks.",
        "Canonical Portable remains the sole runtime source; Live and Current were not changed.":
            "Canonical Portable remains the sole runtime source; Live is current and Current remains the separately gated derivative.",
        "Six high Findings cover hot-path size, duplicate ownership, missing cold assets, route bypass, measurement gaps, and Skill-only safety risk.":
            "One actionable G15 Finding and two report-only G08/G09 observations are recorded.",
        "Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.":
            "Fresh Queue, terminal writer, v11 prestate, Runtime, knowledge, privacy, restore, and package evidence was re-observed.",
        "Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.":
            "Nine authority layers are inventoried; only Current delivery parity is intentionally incomplete.",
        "Prepare exact project/Portable source targets and stop before apply authorization.":
            "Select only G15, bind the exact-six Current targets and delegated A4/A2 prerequisite, then stop before Current write.",
    }
    for old, new in replacements.items():
        report = report.replace(old, new)
    report_path.write_text(report, encoding="utf-8")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
