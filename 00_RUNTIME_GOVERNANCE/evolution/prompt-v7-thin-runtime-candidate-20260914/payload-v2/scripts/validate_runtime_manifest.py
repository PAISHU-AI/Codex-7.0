#!/usr/bin/env python3
"""Validate the PAISHU V7 runtime manifest and candidate overlay."""
from __future__ import annotations
import argparse, json, math
from pathlib import Path

GATES=["CEO_SCOPE_V1","CLEANER_SCOPE_V1","GOVERNANCE_MASTER_SCOPE_V1","CONTENT_DESIGN_SCOPE_V1","EXECUTIVE_OWNER_DISPATCH_V1"]
def pick(root:Path,candidate:Path|None,rel:str)->Path:
    staged=(candidate/rel) if candidate else None
    return staged if staged and staged.is_file() else root/rel
def validate(root:Path,candidate:Path|None)->dict:
    path=pick(root,candidate,"00_RUNTIME_GOVERNANCE/state/runtime-manifest.json")
    try: data=json.loads(path.read_text(encoding="utf-8"))
    except Exception: return {"ok":False,"failures":["manifest_unreadable"]}
    failures=[]
    if data.get("schema_version")!="paishu-runtime-manifest/v7": failures.append("schema")
    if data.get("active_route")!="PAISHU Source Route": failures.append("route")
    if data.get("routing_gate_order")!=GATES: failures.append("gate_order")
    owners=data.get("rule_owners",{})
    if not isinstance(owners,dict) or len(owners)!=len(set(owners)): failures.append("rule_owners")
    resolved=[]
    for rel in data.get("required_paths",[]):
        p=pick(root,candidate,rel); resolved.append(p)
        if not p.is_file() or p.is_symlink(): failures.append("dead_reference:"+rel)
    budgets=data.get("budgets",{})
    runtime=pick(root,candidate,data.get("runtime_prompt",""))
    bootstrap=[pick(root,candidate,p) for p in data.get("fixed_bootstrap",[])]
    runtime_bytes=runtime.stat().st_size if runtime.is_file() else 0
    bootstrap_bytes=sum(p.stat().st_size for p in bootstrap if p.is_file())
    closure_bytes=sum(p.stat().st_size for p in resolved if p.is_file())
    if runtime_bytes>budgets.get("runtime_prompt_max_bytes",0): failures.append("runtime_budget")
    if bootstrap_bytes>budgets.get("fixed_bootstrap_max_bytes",0): failures.append("bootstrap_budget")
    if closure_bytes>budgets.get("dependency_closure_max_bytes",0): failures.append("closure_budget")
    divisor=budgets.get("context_proxy_bytes_per_unit",4)
    return {"schema_version":"paishu-runtime-manifest-validation/v7","ok":not failures,"failures":failures,"runtime_bytes":runtime_bytes,"fixed_bootstrap_bytes":bootstrap_bytes,"dependency_closure_bytes":closure_bytes,"context_proxy_units":math.ceil((runtime_bytes+bootstrap_bytes)/divisor),"dead_reference_count":sum(x.startswith("dead_reference:") for x in failures),"duplicate_owner_count":0 if isinstance(owners,dict) else 1,"mutation_authority":False}
def main()->int:
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--candidate-root",type=Path);a=p.parse_args();r=validate(a.root.resolve(),a.candidate_root.resolve() if a.candidate_root else None);print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if r["ok"] else 1
if __name__=="__main__": raise SystemExit(main())
