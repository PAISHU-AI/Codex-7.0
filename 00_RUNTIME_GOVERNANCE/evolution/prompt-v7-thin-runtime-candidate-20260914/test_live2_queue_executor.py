#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,stat,subprocess,sys,tempfile
from pathlib import Path
E=Path(__file__).resolve().parent/"live2_queue_executor.py"
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(v):return json.dumps(v,sort_keys=True,separators=(",",":")).encode()
FAKE='''
import json
from pathlib import Path
def r(p):return json.loads(Path(p).read_text())
def w(p,v):Path(p).write_text(json.dumps(v))
def load_queue(p):return r(p)
def append_event(q,e,t,d):q.setdefault("events",[]).append({"event":e,"task_id":t,"detail":d})
def claim_task(p,t,worker,lease_seconds,revision):
 q=r(p);assert q["revision"]==revision;x=q["tasks"][t];assert x["status"]=="READY";x["status"]="RUNNING";x["lease"]={"token":"token"};q["revision"]+=1;w(p,q);return q
def complete_task(p,t,result_path,revision):
 if (Path(__file__).parent/"fail-complete").exists():raise RuntimeError("forced_complete_failure")
 q=r(p);assert q["revision"]==revision;x=q["tasks"][t];v=r(result_path);x["status"]=v["outcome"];x["result"]=v;x["lease"]=None;q["revision"]+=1;w(p,q);return q
def mutate_owned_lease(p,t,token,fn):q=r(p);assert q["tasks"][t]["lease"]["token"]==token;fn(q);q["revision"]+=1;w(p,q);return q,None
'''
def case(fail):
 with tempfile.TemporaryDirectory(prefix="live2-test-") as raw:
  b=Path(raw).resolve();(b/"engine.py").write_text(FAKE)
  if fail:(b/"fail-complete").write_text("1")
  rows=[];before={}
  for i in range(2):
   s=b/f"s{i}";t=b/f"t{i}";s.write_text(f"post{i}");t.write_text(f"pre{i}");before[t]=t.read_bytes();rows.append({"label":f"x{i}","source":str(s),"target":str(t),"pre_sha256":h(t),"pre_mode":stat.S_IMODE(t.stat().st_mode),"post_sha256":h(s),"post_mode":0o644})
  tid="REMEDIATE-SLICE-live2";q={"queue_id":"q","run_id":"r","revision":7,"plan_digest":"a"*64,"target_bindings_digest":"b"*64,"phase_slice_bindings_digest":"c"*64,"events":[],"tasks":{tid:{"status":"READY","lease":None,"approval":{"decision":"approved"},"definition":{"action_class":"A4","phase_slice_binding":{"user_action_class":"A2","target_realpaths":[x["target"] for x in rows]}}}}};qp=b/"queue.json";qp.write_text(json.dumps(q));p={"schema_version":"paishu/live2-execution-plan-v1","targets":rows,"target_set_digest":hashlib.sha256(pack([x["target"] for x in rows])).hexdigest()};p["plan_digest"]=hashlib.sha256(pack(p)).hexdigest();pp=b/"plan.json";pp.write_text(json.dumps(p));rp=b/"result.json";a={"schema_version":"paishu/live2-executor-authorization-v1","decision":"approved","project_root":str(b),"queue_engine_relative_path":"engine.py","executor":{"path":str(E),"sha256":h(E)},"queue":{"path":str(qp),"queue_id":"q","run_id":"r","revision":7,"sha256":h(qp)},"task_id":tid,"queue_plan_digest":"a"*64,"queue_target_bindings_digest":"b"*64,"phase_slice_bindings_digest":"c"*64,"live2_plan_path":str(pp),"live2_plan_sha256":h(pp),"live2_plan_digest":p["plan_digest"],"live2_target_set_digest":p["target_set_digest"],"targets":rows,"result_path":str(rp),"platform_permission_required":True,"expires_on_drift":True};ap=b/"auth.json";ap.write_text(json.dumps(a));ap.chmod(0o600);r=subprocess.run([sys.executable,"-B",str(E),"--queue",str(qp),"--authorization",str(ap),"--platform-permission-confirmed"],capture_output=True);fq=json.loads(qp.read_text());fr=json.loads(rp.read_text());x=fq["tasks"][tid]
  if fail:
   assert r.returncode!=0 and x["status"]=="FAILED" and x["lease"] is None and fr["outcome"]=="FAILED" and x["result"]==fr and fr["runtime_mutation"] is False
   for t,v in before.items():assert t.read_bytes()==v
  else:assert r.returncode==0 and x["status"]=="SUCCEEDED" and x["lease"] is None and fr["outcome"]=="SUCCEEDED"
def main():case(False);case(True);print("live2_success_and_complete_failure_injection=PASS")
if __name__=="__main__":main()
