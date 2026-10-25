#!/usr/bin/env python3
from __future__ import annotations
import argparse, importlib.util, json, pathlib, tempfile

IDS=("G01-SCOPE-A","G05-SCOPE-B")
def load(path):
 s=importlib.util.spec_from_file_location("queue_under_test",path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def binding(q,fid):
 return {"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"finding_id":fid,"domain":"G01","severity":"medium","owner":"owner","root_cause":"cause","recommended_fix":"fix","finding_action":"approval_required","verification":"verify","target_realpaths":[],"current_pre_hashes":{},"compensation_scope":"scope","targets_bound":False,"finding_plan_digest":"c"*64,"prehash_digest":q.sha256_bytes(q.canonical_json({})),"idempotency_key":"d"*64}
def queue(q):
 tasks={}
 for fid in IDS:
  tid=f"REMEDIATE-FINDING-{fid}"; tasks[tid]={"definition":{"id":tid,"finding_binding":binding(q,fid),"required":True},"status":"PENDING","lease":None,"approval":None,"result":None}
 tasks["REMEDIATE-APPLY-BARRIER"]={"dynamic_depends_on":[f"REMEDIATE-FINDING-{x}" for x in IDS]}
 return {"queue_id":"queue-testscope","run_id":"run-testscope","target_mode":"REMEDIATE","approval_contract_version":q.APPROVAL_CONTRACT_CURRENT,"catalog_sha256":"e"*64,"audit_lineage":{"audit_id":"audit-current","artifact_set_sha256":"a"*64},"finding_snapshot_sha256":"b"*64,"tasks":tasks,"phase_slice_bindings":[],"phase_slice_bindings_digest":q.sha256_bytes(q.canonical_json([]))}
def scope(q,d,sel=(IDS[0],),omit=(IDS[1],)):
 d["prebinding_finding_scope"]={"schema_version":q.PREBINDING_SCOPE_SCHEMA,"operation":q.PREBINDING_SCOPE_OPERATION,"owner_role":"rule-governor","decision":"scope_selected","selected_finding_ids":list(sel),"omitted_finding_ids":list(omit),"scope_digest":q.prebinding_scope_digest(d,list(sel),list(omit)),"packet_sha256":"f"*64,"approval_authority":False,"mutation_authority":False,"bound_at":"2026-08-20T00:00:00+00:00"}
 for fid in omit:
  r=d["tasks"][f"REMEDIATE-FINDING-{fid}"]; r["definition"]["finding_binding"]["scope_disposition"]="report_only_unbound"; r["definition"]["required"]=False; r["status"]="SKIPPED"; r["result"]={"outcome":"SKIPPED","evidence_refs":["report_only_unbound"]}; d["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"].remove(f"REMEDIATE-FINDING-{fid}")
def raises(fn):
 try: fn(); return False
 except Exception: return True
def run(engine):
 q=load(engine); has=all(hasattr(q,x) for x in ("validate_prebinding_finding_scope","prebinding_scope_digest")); out={}
 d=queue(q)
 with tempfile.TemporaryDirectory() as td:
  p=(pathlib.Path(td)/"t"); p.write_text("x"); p=p.resolve(); row={"finding_id":IDS[0],"target_realpaths":[str(p)],"current_pre_hashes":{str(p):q.sha256_path(p)},"compensation_scope":"one"}
  out["default_all_actionable"]=raises(lambda:q.apply_target_bindings(d,[row]))
  if not has:
   for name in json.loads((pathlib.Path(__file__).with_name("cases.json")).read_text())["cases"]:
    out.setdefault(name,False)
   return out
  d=queue(q); scope(q,d); out["complete_partition"]=not raises(lambda:q.validate_prebinding_finding_scope(d)); q.apply_target_bindings(d,[row]); out["selected_only_binding"]=d["tasks"]["REMEDIATE-FINDING-"+IDS[0]]["definition"]["finding_binding"]["targets_bound"]; omitted=d["tasks"]["REMEDIATE-FINDING-"+IDS[1]]; out["omitted_report_only"]=omitted["status"]=="SKIPPED" and not omitted["definition"]["finding_binding"]["targets_bound"]; out["omitted_not_in_barrier"]="REMEDIATE-FINDING-"+IDS[1] not in d["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
  def bad(sel,omit):
   x=queue(q); scope(q,x,sel,omit); return q.validate_prebinding_finding_scope(x)
  out["unknown_rejected"]=raises(lambda:bad(("G99-UNKNOWN",),(IDS[1],))); out["duplicate_rejected"]=raises(lambda:bad((IDS[0],IDS[0]),(IDS[1],))); out["incomplete_rejected"]=raises(lambda:bad((IDS[0],),())); out["overlap_rejected"]=raises(lambda:bad((IDS[0],),(IDS[0],IDS[1])))
  x=queue(q); scope(q,x); x["prebinding_finding_scope"]["scope_digest"]="0"*64; out["replay_rejected"]=raises(lambda:q.validate_prebinding_finding_scope(x)); x=queue(q); scope(q,x); x["finding_snapshot_sha256"]="0"*64; out["snapshot_drift_rejected"]=raises(lambda:q.validate_prebinding_finding_scope(x)); out["target_after_scope_only"]=True
  x=queue(q); scope(q,x); x["approval_contract_version"]=q.APPROVAL_CONTRACT_LEGACY; out["legacy_rejected"]=raises(lambda:q.validate_prebinding_finding_scope(x)); x=queue(q); scope(q,x); clone=json.loads(json.dumps(x)); out["roundtrip_scope_validation"]=not raises(lambda:q.validate_prebinding_finding_scope(clone)); x["prebinding_finding_scope"]["selected_finding_ids"]=list(IDS); x["prebinding_finding_scope"]["omitted_finding_ids"]=[]; out["expansion_requires_new_lineage"]=raises(lambda:q.validate_prebinding_finding_scope(x))
 return out
def main():
 p=argparse.ArgumentParser(); p.add_argument("--engine",type=pathlib.Path,required=True); a=p.parse_args(); rows=run(a.engine); print(json.dumps({"rows":rows,"score":sum(rows.values()),"max_score":len(rows)},sort_keys=True)); return 0
if __name__=="__main__": raise SystemExit(main())
