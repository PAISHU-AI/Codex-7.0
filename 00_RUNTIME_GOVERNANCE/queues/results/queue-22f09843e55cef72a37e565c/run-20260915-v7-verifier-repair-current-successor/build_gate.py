#!/usr/bin/env python3
import hashlib,importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[5];Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-verifier-repair-current-successor.json";E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";T=E;D=P/"00_RUNTIME_GOVERNANCE/queues/authorizations";B=D/"queue-22f09843e55cef72a37e565c-verifier-repair-gate-bundle-rev110.json";A=D/"queue-22f09843e55cef72a37e565c-verifier-repair-gate-approval-rev110.json"
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(v):return json.dumps(v,sort_keys=True,separators=(",",":")).encode()
def w(p,v):fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,(json.dumps(v)+"\n").encode());os.close(fd)
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q)
 if q["revision"]!=110 or m.sha256_file(Q)!="75828ad8a98505bf73b77fc6a352fc80ad8237ce794ab4743271b703c8918926" or B.exists() or A.exists():raise SystemExit("drift")
 plan={"schema_version":m.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-verifier-current-ledger-no-write","action_class":"A3","plan_digest":q["plan_digest"],"queue_binding":{"queue_id":q["queue_id"],"queue_path":str(Q),"queue_revision":110,"queue_sha256":m.sha256_file(Q),"catalog_sha256":q["catalog_sha256"],"queue_plan_digest":q["plan_digest"],"queue_target_bindings_digest":q["target_bindings_digest"],"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]},"scope":{"portable_only":True,"live":False,"current":False,"memory":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":[{"realpath":str(T),"pre_sha256":h(T),"pre_mode":420,"target_parent_directory":None}],"implementation":["Approve plan structure only."],"verification":["Current slice remains deferred/no-write."]}
 core={"status":"approved","decision":"approved","reason":"Authorize only A1 plan gate for deferred G15 delegation.","plan_digest":q["plan_digest"]};bundle={"schema_version":m.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":plan,"authorization":{**core,"authorization_digest":hashlib.sha256(c(core)).hexdigest()}};w(B,bundle);m.validate_persisted_plan_bundle(B,h(B),q,Q)
 ap={"schema_version":m.APPROVAL_SCHEMA,"task_id":"REMEDIATE-APPROVAL-GATE","decision":"approved","approver":"root-host","rationale":"Approve only the A1 plan gate.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":110,"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":m.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(B),"plan_authorization_bundle_sha256":h(B)};w(A,ap)
if __name__=="__main__":main()
