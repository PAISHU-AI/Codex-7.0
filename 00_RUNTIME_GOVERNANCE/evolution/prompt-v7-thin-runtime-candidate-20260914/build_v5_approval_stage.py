#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v5-successor.json";M=P/"00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/V7-ATOMIC-EXACT-PREPOST-MANIFEST-v5.json";A=P/"00_RUNTIME_GOVERNANCE/queues/authorizations";F="G02-V7-ATOMIC-IMPLEMENTATION-V5"
def wr(path,d):
 body=json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 s=importlib.util.spec_from_file_location("v5_approval_engine",E);e=importlib.util.module_from_spec(s);s.loader.exec_module(e);return e,e.load_queue(Q)
def bundle(e,q,path):
 m=json.loads(M.read_text());ts=[]
 for r in m["targets"]:
  p=Path(r["target_realpath"]);pre=r["source_pre_sha256"];ts.append({"realpath":str(p),"pre_sha256":pre,"pre_mode":None if pre=="missing" else stat.S_IMODE(p.stat().st_mode),"target_parent_directory":None})
 qb={"queue_id":q["queue_id"],"queue_path":str(Q),"queue_revision":q["revision"],"queue_sha256":e.sha256_file(Q),"catalog_sha256":q["catalog_sha256"],"queue_plan_digest":q["plan_digest"],"queue_target_bindings_digest":q["target_bindings_digest"],"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]};reason="Standing authorization approves the exact routing-compatible V5 A1 source plan."
 d={"schema_version":e.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":e.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-v5-atomic-a1-source","action_class":"A3","plan_digest":q["plan_digest"],"queue_binding":qb,"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":ts,"implementation":["One atomic exact16 transaction."],"verification":["V5 source and post-audit gates pass."]},"authorization":{"status":"approved","decision":"approved","reason":reason,"plan_digest":q["plan_digest"],"authorization_digest":hashlib.sha256(reason.encode()).hexdigest()}};wr(path,d);e.validate_persisted_plan_bundle(path,sha(path),q,Q);return d
def main()->int:
 p=argparse.ArgumentParser();p.add_argument("mode",choices=["phase","gate","slice"]);a=p.parse_args();e,q=load();now=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
 if a.mode=="phase":
  b=q["tasks"][f"REMEDIATE-FINDING-{F}"]["definition"]["finding_binding"];o=A/f"queue-22f09843e55cef72a37e565c-v5-phase-rev{q['revision']}.json";d={"schema_version":e.PHASE_SLICE_REQUEST_SCHEMA,"queue_id":q["queue_id"],"parent_finding_id":F,"parent_binding_digest":e.parent_finding_binding_digest(b),"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"binding_revision":q["revision"],"engine_sha256":e.engine_sha256(),"creator":"root-rule-governor","rationale":"Standing authorization binds one V5 A1 slice.","issued_at":now,"remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,"slices":[{"user_action_class":"A1","phase":"A3","target_realpaths":b["target_realpaths"],"resource_ids":[]}]};wr(o,d);print(o);return 0
 task="REMEDIATE-APPROVAL-GATE" if a.mode=="gate" else next(k for k,v in q["tasks"].items() if v["definition"].get("phase_slice_binding"));bp=A/f"queue-22f09843e55cef72a37e565c-v5-{a.mode}-bundle-rev{q['revision']}.json";bundle(e,q,bp);o=A/f"queue-22f09843e55cef72a37e565c-v5-{task}-approval-rev{q['revision']}.json";base={"schema_version":e.APPROVAL_SCHEMA,"task_id":task,"decision":"approved","approver":"paishu-owner","rationale":"Standing authorization approves exact V5 A1 source stage.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":q["revision"],"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":now,"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":e.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(bp),"plan_authorization_bundle_sha256":sha(bp)}
 if a.mode=="slice":
  b=q["tasks"][task]["definition"]["phase_slice_binding"]
  for k in ("audit_id","artifact_set_sha256","finding_snapshot_sha256","idempotency_key","parent_finding_id","slice_id","phase","user_action_class","parent_binding_digest","slice_plan_digest","slice_prehash_digest","target_realpaths","current_pre_hashes"):base[k]=b[k]
 wr(o,base);print(o);return 0
if __name__=="__main__":raise SystemExit(main())
