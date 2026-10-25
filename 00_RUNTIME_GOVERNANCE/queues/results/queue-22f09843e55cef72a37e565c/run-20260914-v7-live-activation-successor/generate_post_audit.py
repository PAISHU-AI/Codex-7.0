#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/generate_audit_artifacts.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-live-activation-successor.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-213500"
AUDIT_ID = "audit-20260914-213500"

STATUS = {
    "G01": "pass", "G02": "pass", "G03": "pass", "G04": "pass",
    "G05": "pass", "G06": "fail", "G07": "pass", "G08": "manual_check",
    "G09": "fail", "G10": "pass", "G11": "manual_check", "G12": "fail",
    "G13": "manual_check", "G14": "manual_check", "G15": "fail",
}

FINDINGS = [
    {"id":"G06-PROGRESSIVE-ROUTING-REGISTRY-HASH-DRIFT","domain":"G06","severity":"high","status":"open","scope":"global-runtime","risk":"Progressive routing cannot be fully validated against the changed V7 policy sources.","root_cause":"The progressive-routing registry retains pre-V7 hashes for four gate-policy sources.","recommended_fix":"Create a fresh audited A1 plan for the four registry hashes and rerun the three failing tests.","action_class":"approval_required","owner":"rule-governor","verification":"The full CEO validator reports 889 tests with zero failures and all policy source hashes current."},
    {"id":"G15-V7-CURRENT-WRITER-CONFLICT","domain":"G15","severity":"high","status":"open","scope":"package","risk":"A new V7 Current build could race or invalidate another retained Current writer lineage.","root_cause":"The v5 Queue is still RUNNING in VERIFY and the v8 Queue remains a potential future Current writer.","recommended_fix":"Resolve the competing writer dispositions, rebind all six Current pre-hashes, and obtain a separate exact-target A2 approval.","action_class":"approval_required","owner":"ceo-runtime-asset-governance","verification":"Exactly one Current writer remains eligible and the six pre-hashes match immediately before approval and claim."},
    {"id":"G09-PROJECT-EVIDENCE-KG-FRESHNESS-DRIFT","domain":"G09","severity":"medium","status":"open","scope":"project","risk":"Stale evidence and KG hashes can mislead later project-state decisions.","root_cause":"Several governed project files changed without corresponding evidence and KG source-hash refresh.","recommended_fix":"Run a separately scoped project-evidence refresh after reviewing the reported paths.","action_class":"approval_required","owner":"project-owner","verification":"Project-memory audit reports no metadata, Docs Index, evidence, or KG source-hash errors."},
    {"id":"G08-DURABLE-MEMORY-REPORT-ONLY-DIVERGENCE","domain":"G08","severity":"medium","status":"open","scope":"global-runtime","risk":"Portable and Live memory inventories remain different and cannot be represented as raw parity.","root_cause":"Protected history and host-side durable memory evolved independently under the observe-only boundary.","recommended_fix":"Use the current read-only v4 settlement profile; do not write memory in this Queue.","action_class":"manual_only","owner":"ceo-runtime-asset-governance","verification":"A stable v4 settlement binds unchanged before and after inventories and preserves truthful raw divergence."},
    {"id":"G13-SENSITIVE-NAME-REVIEW","domain":"G13","severity":"medium","status":"open","scope":"system","risk":"Sensitive-name matches require owner review even though no sensitive-content hit was detected.","root_cause":"The bounded name scanner reports twenty-two review signals in governed paths.","recommended_fix":"Retain as manual review evidence; do not expose content or delete any path in this Queue.","action_class":"manual_only","owner":"security-owner","verification":"An authorized bounded review classifies each signal without secret disclosure or mutation."},
    {"id":"G12-PROGRESSIVE-ROUTING-REGRESSION","domain":"G12","severity":"low","status":"open","scope":"project","risk":"The full CEO validation cannot pass while three progressive-routing regression tests fail.","root_cause":"The changed V7 policy sources and progressive-routing registry hashes are not aligned.","recommended_fix":"Repair the registry through a separate audited plan and rerun the complete validator.","action_class":"approval_required","owner":"rule-governor","verification":"The full CEO validator completes with all tests passing."},
]


def main() -> int:
    spec = importlib.util.spec_from_file_location("v7_post_live_audit", BASE)
    if spec is None or spec.loader is None:
        raise SystemExit("generator unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["revision"] != 162 or queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]["status"] != "RUNNING":
        raise SystemExit("generation task is not the exact claimed revision")
    projected = json.loads(json.dumps(queue))
    for domain in module.DOMAINS:
        projected["tasks"][f"AUDIT-{domain}"]["result"] = queue["tasks"][f"VERIFY-POST-AUDIT-{domain}"]["result"]
    fd, temporary = tempfile.mkstemp(prefix="v7-post-audit-", suffix=".json")
    try:
        os.fchmod(fd, 0o600)
        os.write(fd, json.dumps(projected, ensure_ascii=False).encode("utf-8"))
        os.close(fd)
        module.QUEUE = Path(temporary)
        module.OUTPUT = OUTPUT
        module.AUDIT_ID = AUDIT_ID
        module.STATUS = STATUS
        module.FINDINGS = FINDINGS
        result = module.main()
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

    status_path = OUTPUT / "G01-G15-STATUS.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    state_by_layer = {"project":"stale","canonical_portable":"current","live_runtime":"current","system":"current","plugin":"ambiguous","overlay":"current","package":"stale","registry":"drift","app":"ambiguous"}
    for row in status["authority_map"]:
        row["state"] = state_by_layer[row["layer"]]
    status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inventory_path = OUTPUT / "INVENTORY-PARITY.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    for row in inventory["layers"]:
        row["state"] = state_by_layer[row["layer"]]
    for row in inventory["assets"]:
        row["state"] = state_by_layer[row["layer"]]
    inventory["parity_summary"] = {"status":"manual_check","evidence_ids":["EV-G15-15"],"reason":"Non-memory Portable and Live parity passes; raw memory divergence and stale Current remain explicit."}
    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path = OUTPUT / "GLOBAL-AUDIT-REPORT.md"
    report = report_path.read_text(encoding="utf-8")
    report = report.replace("V7 prompt migration is feasible but direct activation is unsafe until all six Findings are plan-bound and verified.", "V7 Live activation is verified for the exact non-memory mirror; release remains risky because six residual Findings are still open.")
    report = report.replace("G01-G15 current evidence coverage is 15/15; four domains remain manual_check.", "G01-G15 post-Live evidence coverage is 15/15; four domains remain manual_check and four domains fail.")
    report = report.replace("Canonical Portable remains the sole runtime source; Live and Current were not changed.", "Canonical Portable remains the sole runtime source; Live is current for non-memory assets, while Current remains a stale delivery derivative.")
    report = report.replace("Six high Findings cover hot-path size, duplicate ownership, missing cold assets, route bypass, measurement gaps, and Skill-only safety risk.", "Six residual Findings cover routing-registry hashes, project evidence freshness, memory divergence, privacy-name review, deferred restore, and Current writer coordination.")
    report = report.replace("Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.", "Current Queue, Live, catalog, registry, project-memory, privacy, and package evidence was re-observed; remote provider execution remains out of scope.")
    report = report.replace("Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.", "Nine authority layers are inventoried; non-memory Live parity passes, while raw memory and Current delivery parity remain incomplete.")
    report = report.replace("Prepare exact project/Portable source targets and stop before apply authorization.", "Stop before Current build; resolve writer coordination, rebind Current6 pre-hashes, and obtain a separate exact-target A2 approval.")
    report_path.write_text(report, encoding="utf-8")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
