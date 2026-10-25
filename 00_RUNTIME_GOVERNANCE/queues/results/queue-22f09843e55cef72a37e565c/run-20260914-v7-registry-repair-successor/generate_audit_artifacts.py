#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/generate_audit_artifacts.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-registry-repair-successor.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-230000"
AUDIT_ID = "audit-20260914-230000"

STATUS = {
    "G01":"pass", "G02":"pass", "G03":"pass", "G04":"pass", "G05":"pass",
    "G06":"fail", "G07":"pass", "G08":"manual_check", "G09":"fail", "G10":"pass",
    "G11":"manual_check", "G12":"fail", "G13":"pass", "G14":"manual_check", "G15":"manual_check",
}

FINDINGS = [
    {"id":"G06-PROGRESSIVE-ROUTING-REGISTRY-HASH-DRIFT","domain":"G06","severity":"high","status":"open","scope":"registry","risk":"The progressive-routing registry cannot prove its four V7 control-gate sources.","root_cause":"Four policy nodes retain routing-core source_sha256 a725a28b while the current Portable routing-core hash is e68aaf0f.","recommended_fix":"Update only the four named source_sha256 fields in the one Portable progressive-routing-registry.json target.","action_class":"approval_required","owner":"rule-governor","verification":"Candidate and applied registry validate 12 nodes and 11 edges; the focused progressive-routing tests and full CEO validator pass."},
    {"id":"G09-PROJECT-EVIDENCE-KG-FRESHNESS-DRIFT","domain":"G09","severity":"medium","status":"open","scope":"project","risk":"Stale project evidence and KG source hashes may mislead future decisions.","root_cause":"Current project-memory audit reports one metadata gap, one Docs Index omission, nine stale evidence hashes, and multiple KG source-hash mismatches.","recommended_fix":"Report for a separately bounded evidence/KG refresh; do not expand this registry repair without an exact reviewed target set.","action_class":"manual_only","owner":"project-owner","verification":"A later bounded project-memory audit reports an exact safe refresh set and receives separate authority."},
    {"id":"G12-PROGRESSIVE-ROUTING-REGRESSION","domain":"G12","severity":"medium","status":"open","scope":"project","risk":"The full CEO validator remains non-green while three progressive-routing regression tests fail.","root_cause":"The three failures are the executable consequence of the same four stale G06 registry hashes.","recommended_fix":"Use the G06 one-file repair as the sole writer; retain this row as diagnostic verification evidence without a second target.","action_class":"manual_only","owner":"rule-governor","verification":"The three focused tests and the complete CEO validation pass after the G06 repair."},
]


def main() -> int:
    spec = importlib.util.spec_from_file_location("registry_repair_audit", BASE)
    if spec is None or spec.loader is None:
        raise SystemExit("base generator unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["revision"] != 87 or queue["tasks"]["AUDIT-GENERATE-ARTIFACTS"]["status"] != "RUNNING":
        raise SystemExit("audit generator task is not the exact claimed revision")
    module.QUEUE = QUEUE
    module.OUTPUT = OUTPUT
    module.AUDIT_ID = AUDIT_ID
    module.STATUS = STATUS
    module.FINDINGS = FINDINGS
    result = module.main()

    states = {"project":"stale","canonical_portable":"drift","live_runtime":"current","system":"current","plugin":"ambiguous","overlay":"current","package":"stale","registry":"drift","app":"ambiguous"}
    status_path = OUTPUT / "G01-G15-STATUS.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    for row in status["authority_map"]:
        row["state"] = states[row["layer"]]
    status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inventory_path = OUTPUT / "INVENTORY-PARITY.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    for row in inventory["layers"]:
        row["state"] = states[row["layer"]]
    for row in inventory["assets"]:
        row["state"] = states[row["layer"]]
    inventory["parity_summary"] = {"status":"manual_check","evidence_ids":["EV-G15-15"],"reason":"Non-memory Live parity passes; Portable registry source hashes and Current delivery remain intentionally unresolved."}
    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_path = OUTPUT / "GLOBAL-AUDIT-REPORT.md"
    report = report_path.read_text(encoding="utf-8")
    report = report.replace("V7 prompt migration is feasible but direct activation is unsafe until all six Findings are plan-bound and verified.", "V7 source repair is bounded to one actionable Portable registry target; G09 remains report-only because its exact safe refresh scope is not proven.")
    report = report.replace("G01-G15 current evidence coverage is 15/15; four domains remain manual_check.", "G01-G15 fresh successor evidence coverage is 15/15; three domains fail and four remain manual_check.")
    report = report.replace("Canonical Portable remains the sole runtime source; Live and Current were not changed.", "Canonical Portable remains the sole runtime source; Live is unchanged and Current is withheld until the source repair and a separate Live1 A2 pass.")
    report = report.replace("Six high Findings cover hot-path size, duplicate ownership, missing cold assets, route bypass, measurement gaps, and Skill-only safety risk.", "Three Findings cover one actionable registry hash repair, its diagnostic test regression, and report-only G09 evidence/KG drift.")
    report = report.replace("Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.", "Current Queue, routing, project-memory, knowledge, privacy, and package evidence was re-observed; remote providers remain out of scope.")
    report = report.replace("Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.", "Nine authority layers are inventoried; one Portable registry file is stale, Live is unchanged, and Current is withheld.")
    report = report.replace("Prepare exact project/Portable source targets and stop before apply authorization.", "Bind only progressive-routing-registry.json to its current pre-hash and validated candidate post-hash; keep G09 report-only.")
    report_path.write_text(report, encoding="utf-8")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
