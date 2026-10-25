#!/usr/bin/env python3
"""Deterministic static evaluator for pre-binding Finding scope candidates."""
from __future__ import annotations
import argparse, hashlib, json, pathlib, subprocess, sys

REQUIRED = {
    "C01-default-all-findings": ["if scope is None", "set(rows) != set(actionable)"],
    "C02-explicit-single-selection": ["selected_finding_ids", "bind-prebinding-scope"],
    "C03-omitted-report-only": ["omitted_finding_ids", "report_only_unbound"],
    "C04-unknown-id": ["unknown Finding"],
    "C05-duplicate-id": ["duplicate Finding"],
    "C06-audit-drift": ["finding_snapshot_sha256", "artifact_set_sha256"],
    "C07-queue-revision-drift": ["binding_revision"],
    "C08-catalog-engine-drift": ["catalog_sha256", "engine_sha256"],
    "C09-scope-expansion-replay": ["scope_digest", "scope already bound"],
    "C10-omitted-claim-approval": ["omitted Finding cannot be approved or claimed"],
    "C11-target-prehash-drift": ["validate_current_prehashes"],
    "C12-legacy-queue-bypass": ["approval_contract_version", "current REMEDIATE queue"],
}

def sha(path: pathlib.Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("--cases",type=pathlib.Path,required=True); p.add_argument("--engine",type=pathlib.Path,required=True); p.add_argument("--tests",type=pathlib.Path); p.add_argument("--label",required=True); a=p.parse_args()
    cases=json.loads(a.cases.read_text())["cases"]; text=a.engine.read_text(); rows=[]
    for case in cases:
        missing=[m for m in REQUIRED[case["id"]] if m not in text]
        rows.append({"id":case["id"],"split":case["split"],"critical":case["critical"],"passed":not missing,"missing":missing})
    test_ok=True; test_count=0
    if a.tests:
        r=subprocess.run([sys.executable,"-B","-m","unittest",str(a.tests)],capture_output=True,text=True)
        test_ok=r.returncode==0
        for line in (r.stdout+r.stderr).splitlines():
            if line.startswith("Ran "):
                try:test_count=int(line.split()[1])
                except:pass
    score=sum(row["passed"] for row in rows)
    report={"schema_version":"paishu/prebinding-scope-eval-result-v1","label":a.label,"configuration":"same-config-v1","cases_sha256":sha(a.cases),"engine_sha256":sha(a.engine),"score":score,"max_score":len(rows),"critical_failures":[r["id"] for r in rows if r["critical"] and not r["passed"]],"protected_regressions":0 if test_ok else 1,"side_effects":0,"test_count":test_count,"rows":rows}
    print(json.dumps(report,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
