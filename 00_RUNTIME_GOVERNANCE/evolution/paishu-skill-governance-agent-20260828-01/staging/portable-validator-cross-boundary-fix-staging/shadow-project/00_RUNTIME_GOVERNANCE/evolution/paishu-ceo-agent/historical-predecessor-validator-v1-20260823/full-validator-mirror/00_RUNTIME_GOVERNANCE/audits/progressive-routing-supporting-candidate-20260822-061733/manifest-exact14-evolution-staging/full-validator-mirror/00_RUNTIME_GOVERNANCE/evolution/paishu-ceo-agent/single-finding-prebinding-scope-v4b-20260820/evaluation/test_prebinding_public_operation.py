#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,pathlib,tempfile
from unittest import mock
IDS=("G01-SCOPE-A","G05-SCOPE-B")
def load(p):s=importlib.util.spec_from_file_location("q",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True));p.chmod(0o600)
def base(q):
 tasks={}
 for fid in IDS:
  tid="REMEDIATE-FINDING-"+fid;b={"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"finding_id":fid,"domain":"G01","severity":"medium","owner":"owner","root_cause":"cause","recommended_fix":"fix","finding_action":"approval_required","verification":"verify","target_realpaths":[],"current_pre_hashes":{},"compensation_scope":"scope","targets_bound":False,"finding_plan_digest":"c"*64,"prehash_digest":q.sha256_bytes(q.canonical_json({})),"idempotency_key":"d"*64};tasks[tid]={"definition":{"id":tid,"finding_binding":b,"required":True,"action_class":"A3","kind":"finding-remediation"},"status":"PENDING","lease":None,"approval":None,"result":None,"attempts":0}
 tasks["REMEDIATE-INGEST-FINDINGS"]={"status":"SUCCEEDED"};tasks["REMEDIATE-PLAN"]={"status":"READY"};tasks["REMEDIATE-APPLY-BARRIER"]={"dynamic_depends_on":["REMEDIATE-FINDING-"+x for x in IDS]}
 return {"schema_version":q.QUEUE_SCHEMA,"queue_id":"queue-testscope","run_id":"run-testscope","revision":7,"target_mode":"REMEDIATE","current_stage":"REMEDIATE","state":"RUNNING","approval_contract_version":q.APPROVAL_CONTRACT_CURRENT,"catalog_sha256":"e"*64,"audit_lineage":{"audit_id":"audit-current","artifact_set_sha256":"a"*64},"finding_snapshot_sha256":"b"*64,"plan_digest":None,"target_bindings_digest":None,"prebinding_finding_scope":None,"tasks":tasks,"events":[],"stage_history":[],"counts":{},"project_root":"/tmp","catalog_path":"/tmp/catalog"}
def packet(q,d,path,qsha):return {"schema_version":q.PREBINDING_SCOPE_SCHEMA,"operation":q.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"bounded","queue_id":d["queue_id"],"run_id":d["run_id"],"queue_path":str(path),"binding_revision":d["revision"],"queue_sha256":qsha,"catalog_sha256":d["catalog_sha256"],"engine_sha256":q.engine_sha256(),"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"selected_finding_ids":[IDS[0]],"omitted_finding_ids":[IDS[1]],"issued_at":"2026-08-20T00:00:00+00:00","expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False}
def invoke(q,mutp=None,mutq=None,mode=0o600,symlink=False,second=False):
 with tempfile.TemporaryDirectory() as td:
  root=pathlib.Path(td).resolve();qp=root/"queue.json";pp=root/"packet.json";d=base(q);mutq and mutq(d);dump(qp,d);p=packet(q,d,qp,q.sha256_file(qp));mutp and mutp(p);dump(pp,p);pp.chmod(mode)
  if symlink:(root/"real.json").write_bytes(pp.read_bytes());pp.unlink();pp.symlink_to(root/"real.json")
  before=qp.read_bytes();capt={}
  def aw(path,value,**kw):capt["v"]=value;path.write_bytes(q.canonical_json(value));path.chmod(0o600)
  try:
   with mock.patch.object(q,"validate_queue_data",return_value={}),mock.patch.object(q,"refresh",return_value=None),mock.patch.object(q,"record_stage_progression",return_value=0),mock.patch.object(q,"atomic_write",side_effect=aw):q.bind_prebinding_scope(qp,pp,7)
   if second:q.bind_prebinding_scope(qp,pp,8)
   return True,before,qp.read_bytes(),capt.get("v")
  except Exception:return False,before,qp.read_bytes(),capt.get("v")
def run(engine):
 q=load(engine);o={};has=hasattr(q,"bind_prebinding_scope")
 with tempfile.TemporaryDirectory() as td:
  p=(pathlib.Path(td)/"t");p.write_text("x");p=p.resolve();d=base(q);row={"finding_id":IDS[0],"target_realpaths":[str(p)],"current_pre_hashes":{str(p):q.sha256_path(p)},"compensation_scope":"one"};o["default_all_actionable"]=False
  try:q.apply_target_bindings(d,[row])
  except Exception:o["default_all_actionable"]=True
 if not has:
  for x in json.loads(pathlib.Path(__file__).with_name("cases.json").read_text())["cases"]:o.setdefault(x,False)
  return o
 ok,b,a,v=invoke(q);o["valid_public_bind"]=ok;o["roundtrip_green"]=ok and not bool(_catch(lambda:q.validate_prebinding_finding_scope(json.loads(a))));
 tests={"stale_revision":lambda p:p.update(binding_revision=6),"wrong_queue_sha":lambda p:p.update(queue_sha256="0"*64),"wrong_catalog":lambda p:p.update(catalog_sha256="0"*64),"wrong_engine":lambda p:p.update(engine_sha256="0"*64),"wrong_audit":lambda p:p.update(audit_id="audit-wrong"),"wrong_artifact":lambda p:p.update(artifact_set_sha256="0"*64),"wrong_finding_snapshot":lambda p:p.update(finding_snapshot_sha256="0"*64),"wrong_decision":lambda p:p.update(decision="approved"),"wrong_owner":lambda p:p.update(owner_role="other"),"authority_flags":lambda p:p.update(approval_authority=True),"bad_partition":lambda p:p.update(omitted_finding_ids=[])}
 for name,fn in tests.items():ok,b,a,_=invoke(q,fn);o[name]=(not ok and a==b)
 ok,b,a,_=invoke(q,mode=0o644);o["packet_mode"]=(not ok and a==b);ok,b,a,_=invoke(q,symlink=True);o["packet_symlink"]=(not ok and a==b);ok,b,a,_=invoke(q,second=True);o["replay"]=not ok
 for name,fn in {"wrong_window":lambda d:d.update(plan_digest="0"*64),"legacy_rejected":lambda d:d.update(approval_contract_version=q.APPROVAL_CONTRACT_LEGACY)}.items():ok,b,a,_=invoke(q,mutq=fn);o[name]=(not ok and a==b)
 o["selected_target_binding"]=bool(v and v["prebinding_finding_scope"]["selected_finding_ids"]==[IDS[0]]);om=v["tasks"]["REMEDIATE-FINDING-"+IDS[1]] if v else {};o["omitted_nonactionable"]=om.get("status")=="SKIPPED" and om.get("approval") is None and om.get("lease") is None and "REMEDIATE-FINDING-"+IDS[1] not in v["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
 return o
def _catch(fn):
 try:fn();return None
 except Exception as e:return e
def main():p=argparse.ArgumentParser();p.add_argument("--engine",type=pathlib.Path,required=True);a=p.parse_args();r=run(a.engine);print(json.dumps({"rows":r,"score":sum(r.values()),"max_score":len(r)}))
if __name__=="__main__":main()
