#!/usr/bin/env python3
"""One-shot atomic executor for an approved exact-two Live mirror."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path

class Live2Error(RuntimeError):pass
def digest(b):return hashlib.sha256(b).hexdigest()
def fhash(p):return digest(Path(p).read_bytes())
def packed(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def load(p):
 v=json.loads(Path(p).read_text());
 if not isinstance(v,dict):raise Live2Error("json_object_required")
 return v
def atomic(path,data,mode):
 fd,tmp=tempfile.mkstemp(prefix="."+path.name+".live2-",dir=path.parent)
 try:
  with os.fdopen(fd,"wb") as h:h.write(data);h.flush();os.fsync(h.fileno())
  os.chmod(tmp,mode);os.replace(tmp,path);d=os.open(path.parent,os.O_RDONLY);os.fsync(d);os.close(d)
 except Exception:
  try:os.unlink(tmp)
  except FileNotFoundError:pass
  raise
def engine(path):
 s=importlib.util.spec_from_file_location("live2_queue_engine",path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def validate(queue_path,auth_path,executor_path):
 if auth_path.is_symlink() or stat.S_IMODE(auth_path.stat().st_mode)!=0o600:raise Live2Error("authorization_mode")
 a=load(auth_path);root=Path(a["project_root"]);m=engine(root/a["queue_engine_relative_path"]);q=m.load_queue(queue_path);t=q["tasks"].get(a["task_id"]);eq=a["queue"]
 if a.get("schema_version")!="paishu/live2-executor-authorization-v1" or a.get("decision")!="approved" or a.get("platform_permission_required") is not True or a.get("expires_on_drift") is not True:raise Live2Error("authorization_contract")
 if executor_path!=Path(a["executor"]["path"]) or fhash(executor_path)!=a["executor"]["sha256"]:raise Live2Error("executor_drift")
 if queue_path!=Path(eq["path"]) or q["queue_id"]!=eq["queue_id"] or q["run_id"]!=eq["run_id"] or q["revision"]!=eq["revision"] or fhash(queue_path)!=eq["sha256"]:raise Live2Error("queue_drift")
 b=(t or {}).get("definition",{}).get("phase_slice_binding",{})
 if not isinstance(t,dict) or t.get("status")!="READY" or t.get("lease") is not None or t.get("approval",{}).get("decision")!="approved" or t.get("definition",{}).get("action_class")!="A4" or b.get("user_action_class")!="A2":raise Live2Error("slice_state")
 if q.get("plan_digest")!=a["queue_plan_digest"] or q.get("target_bindings_digest")!=a["queue_target_bindings_digest"] or q.get("phase_slice_bindings_digest")!=a["phase_slice_bindings_digest"]:raise Live2Error("queue_binding")
 pp=Path(a["live2_plan_path"]).resolve(strict=True);p=load(pp);rows=p.get("targets")
 if fhash(pp)!=a["live2_plan_sha256"] or p.get("schema_version")!="paishu/live2-execution-plan-v1" or p.get("target_set_digest")!=a["live2_target_set_digest"] or p.get("plan_digest")!=a["live2_plan_digest"] or rows!=a.get("targets") or digest(packed([x["target"] for x in rows]))!=p["target_set_digest"]:raise Live2Error("plan_drift")
 if not isinstance(rows,list) or len(rows)!=2 or [x["target"] for x in rows]!=b.get("target_realpaths"):raise Live2Error("target_set")
 prepared=[];pre={}
 for row in rows:
  src=Path(row["source"]);dst=Path(row["target"])
  if src.is_symlink() or not src.is_file() or fhash(src)!=row["post_sha256"]:raise Live2Error("source_drift")
  if dst.is_symlink() or not dst.is_file() or fhash(dst)!=row["pre_sha256"] or stat.S_IMODE(dst.stat().st_mode)!=row["pre_mode"]:raise Live2Error("target_drift")
  if dst.parent.is_symlink() or not dst.parent.is_dir():raise Live2Error("target_parent")
  pre[dst]=(dst.read_bytes(),stat.S_IMODE(dst.stat().st_mode));prepared.append((row,dst,src.read_bytes()))
 rp=Path(a["result_path"])
 if rp.exists() or rp.is_symlink() or not rp.parent.is_dir():raise Live2Error("result_path")
 return a,m,q,t,prepared,pre,rp

def execute(queue_path,auth_path):
 ep=Path(__file__).resolve(strict=True);a,m,q,t,rows,pre,rp=validate(queue_path,auth_path,ep);task=a["task_id"];changed=[];token=None;queue_completed=False
 try:
  claimed=m.claim_task(queue_path,task,"paishu-ceo-agent",900,q["revision"]);token=claimed["tasks"][task]["lease"]["token"]
  for row,dst,data in rows:atomic(dst,data,row["post_mode"]);changed.append(dst)
  posts={}
  for row,dst,_ in rows:
   if fhash(dst)!=row["post_sha256"] or stat.S_IMODE(dst.stat().st_mode)!=row["post_mode"]:raise Live2Error("poststate")
   posts[str(dst)]=fhash(dst)
  result={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":task,"outcome":"SUCCEEDED","redacted_summary":"Applied the approved exact-two Live mirror atomically; both post-hashes pass and Current/Host-memory remained untouched.","evidence_refs":["live2-plan:"+a["live2_plan_digest"],"posthash:2/2","compensation:false","platform-permission:host-escalation"],"verification_evidence":["two Live post-hashes and modes verified"],"runtime_mutation":True,"sensitive_data_included":False,"raw_session_content_included":False}
  atomic(rp,(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode(),0o600)
  latest=m.load_queue(queue_path);done=m.complete_task(queue_path,task,rp,latest["revision"]);queue_completed=True;final=done["tasks"][task]
  if final.get("status")!="SUCCEEDED" or final.get("lease") is not None or final.get("result")!=result:raise Live2Error("completion_postcondition")
  print(json.dumps({"schema_version":"paishu/live2-executor-receipt-v1","status":"applied","task_id":task,"target_count":2,"post_hashes":posts,"compensation_performed":False,"queue_revision":done["revision"],"queue_sha256":fhash(queue_path),"result_sha256":fhash(rp)},sort_keys=True));return 0
 except Exception as err:
  if queue_completed:raise
  failures=[]
  for dst in reversed(changed):
   try:atomic(dst,pre[dst][0],pre[dst][1])
   except Exception as e:failures.append(type(e).__name__)
  if token is not None:
   compensated=not failures;failure={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":task,"outcome":"FAILED","redacted_summary":"Live2 execution failed and all transaction changes were compensated." if compensated else "Live2 execution failed and compensation was incomplete.","evidence_refs":["error:"+type(err).__name__,"compensation:performed" if compensated else "compensation:incomplete"],"runtime_mutation":not compensated,"sensitive_data_included":False,"raw_session_content_included":False};result_written=True
   try:atomic(rp,(json.dumps(failure,ensure_ascii=False,indent=2)+"\n").encode(),0o600)
   except Exception:result_written=False
   latest=m.load_queue(queue_path);cur=latest["tasks"][task]
   if cur["status"]=="RUNNING" and result_written:
    try:m.complete_task(queue_path,task,rp,latest["revision"])
    except Exception:pass
   latest=m.load_queue(queue_path);cur=latest["tasks"][task]
   if cur["status"]=="RUNNING":
    def finalize(v):
     rec=v["tasks"][task];rec["status"]="FAILED";rec["result"]=failure;rec["lease"]=None;m.append_event(v,"LIVE2_FAILURE_FINALIZED",task,"compensation=complete" if compensated else "compensation=incomplete")
    m.mutate_owned_lease(queue_path,task,token,finalize)
  raise

def main():
 p=argparse.ArgumentParser();p.add_argument("--queue",type=Path,required=True);p.add_argument("--authorization",type=Path,required=True);p.add_argument("--platform-permission-confirmed",action="store_true");p.add_argument("--validate-only",action="store_true");a=p.parse_args();q=a.queue.resolve(strict=True);u=a.authorization.resolve(strict=True)
 if a.validate_only:
  validate(q,u,Path(__file__).resolve(strict=True));print(json.dumps({"status":"ready","mutation_authority":False}));return 0
 if not a.platform_permission_confirmed:raise Live2Error("host_platform_permission_required")
 return execute(q,u)
if __name__=="__main__":raise SystemExit(main())
