#!/usr/bin/env python3
"""One-time R23 ordered exact2 Canonical Portable promoter."""
import argparse,hashlib,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;BASE=R.parent;PROJECT=BASE.parents[7];CONTROL=R;TEST=None
TARGETS=[PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py",PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"]
SOURCES=[BASE/"candidate/test_knowledge_governance.py",BASE.parent/"candidate/knowledge_governance.py"]
POST=["5873dac57f80903cec329ef161259d24145a248aca5832efbfa2b7ca2061f010","c34c90056f1205846057b901cb6cbb02c38f5302d8966890327b5f3f4fcdf117"];PRE=["237a6fb8ed495cef77b122e97fcc3f16ee0c73e05e20a0d2e782364ea9d63feb","287a693bfffc79eaecc94857fa288fbf48a446d0579a3029a1c57a8d8bb03d1b"];MODES=[0o644,0o644];DIGEST="sha256:5ddf936edd6f040dc00eda78ea31321bbf977fd8d8bc4dd0afa9057fe578221d"
ARTIFACTS={
 "r22_result":(BASE.parents[0].parent/"r22-knowledge-service-diagnosis/POOL-WORKER-DIAGNOSIS-RESULT.json","3ca9e5589c8e0dcd4a7a1eb243ab0c4fa19a081b602d9fe95344b26337b9a55c"),
 "r23_waiting":(BASE.parent/"WAITING-APPROVAL.json","636f14892e754eee0f441bc33068534520306ff434e6f97d74054910350fd3a8"),
 "manifest":(BASE/"EXACT2-CANDIDATE-MANIFEST.json","52c511df5552bc55134a3f62bbc5640be3d5ab2266b6cb2e9310ba27ead9b3d5"),
 "bindings":(BASE/"EXACT2-TARGET-BINDINGS.json","9c23f53ee3773597d7b7ea13edf29a714e1b751cf0e751cc3a90668ebd0e525a"),
 "evaluation":(BASE/"EVALUATION-SUMMARY.json","5b5490079a9d70fc1692a1fd2647333bf189cdbe6918f87a0d26ae946af769e3"),
 "shadow":(BASE/"POISON-PROXY-SHADOW.json","04422dac652fcf28b7894eab49193d7228ff1cca780e2ac3d0cbdec3fd9aa247"),
 "plan":(BASE/"PLAN.json","eafd0ceaf2cf5f8539892f40be981574361dd6eb61187010dda369249db60ab7"),
 "waiting":(BASE/"WAITING-APPROVAL.json","01b3ea321c8b5318e72c68b2456baedc51573ac4164d337767866b7f998c9170")}
def cfg(k,d):return TEST.get(k,d) if TEST else d
def fault(k):
 if TEST and k in TEST.get("faults",{}):TEST["faults"][k]()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def executor_sha():return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
def safe(p,mode=None):
 s=os.lstat(p)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_file")
 if mode is not None and stat.S_IMODE(s.st_mode)!=mode:raise RuntimeError("mode")
 return s
def fsync_dir(p):fault("dir_fsync");fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
def rows():
 ts=cfg("targets",TARGETS);ss=cfg("sources",SOURCES);out=[]
 for i,(t,s) in enumerate(zip(ts,ss)):
  safe(s,MODES[i]);
  if sha(s)!=POST[i]:raise RuntimeError("source_drift")
  if PRE[i]=="absent":
   if t.exists() or t.is_symlink():raise RuntimeError("no_overwrite")
  else:
   safe(t,MODES[i]);
   if sha(t)!=PRE[i]:raise RuntimeError("prehash")
  out.append({"target":str(t),"kind":"replace","prestate":PRE[i],"post_sha256":POST[i],"final_mode":MODES[i]})
 return out
def verify_artifacts():
 out={}
 for name,(p,h) in ARTIFACTS.items():
  safe(p)
  if sha(p)!=h:raise RuntimeError("artifact_drift:"+name)
  out[name]="sha256:"+h
 return out
def inspect():return {"ok":True,"bindings":rows(),"artifacts":verify_artifacts(),"target_binding_digest":DIGEST,"candidate_set_digest":"sha256:1eb7cc99031e14c64d6e9a6fca20e95861a86c7e8ecfec2fc218e80b9204348e","plan_digest":"sha256:ec2adda09ae32d0c58d7d07b3d381f7da248addef8f814b0238fd9f5ddb439a2","terminal_index":1,"mutation_performed":False}
def cleanup_temp(p):
 try:
  s=os.lstat(p)
  if stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_nlink in (1,2) and p.name.startswith(".") and ".r23-" in p.name:
   os.unlink(p);fsync_dir(p.parent);return
  raise RuntimeError("temp_cleanup_blocked")
 except FileNotFoundError:return
def temp(parent,name,data):
 p=parent/("."+name+f".r23-{os.getpid()}");fd=None
 try:
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);off=0
  while off<len(data):
   n=os.write(fd,data[off:])
   if n<=0:raise RuntimeError("short_write")
   off+=n
  os.fsync(fd);os.close(fd);fd=None;return p
 except Exception:
  if fd is not None:os.close(fd)
  cleanup_temp(p);raise
def create(t,data,mode):
 p=temp(t.parent,t.name,data)
 try:fault("link");os.link(p,t)
 finally:cleanup_temp(p)
 os.chmod(t,mode);fsync_dir(t.parent);verify(t,data,mode)
def replace(t,data,mode):
 p=temp(t.parent,t.name,data)
 try:fault("replace");os.replace(p,t)
 except Exception:cleanup_temp(p);raise
 os.chmod(t,mode);fsync_dir(t.parent);verify(t,data,mode)
def verify(t,data,mode):
 fault("postverify");s=safe(t,mode)
 if sha(t)!=hashlib.sha256(data).hexdigest():raise RuntimeError("posthash")
def validate_auth(a,c,q):
 control=Path(cfg("control",CONTROL));a=Path(a);c=Path(c);q=Path(q)
 for p in (a,c):
  if not p.is_absolute() or control not in p.parents:safe(p);raise RuntimeError("control_path")
 safe(a,0o600);safe(c);av=json.loads(a.read_text());cv=json.loads(c.read_text());allowed={"approved","platform_permission_verified","executor_sha256","contract_sha256","contract_digest","authorization_schema_sha256","receipt_schema_sha256","plan_sha256","plan_digest","evaluation_sha256","shadow_sha256","waiting_sha256","candidate_set_digest","target_binding_digest","artifact_hashes","bindings","approval_text_path","approval_text_sha256"}
 if set(av)!=allowed or av["approved"] is not True or av["platform_permission_verified"] is not True:raise RuntimeError("auth")
 body={k:v for k,v in cv.items() if k!="contract_digest"}
 if cv.get("schema_version")!="paishu/r23-knowledge-governance-exact2-contract-v1" or cv.get("target_count")!=2 or cv.get("terminal_index")!=1 or cv["contract_digest"]!="sha256:"+hashlib.sha256(canonical(body)).hexdigest():raise RuntimeError("contract")
 for name,key in (("authorization.json","authorization_schema_sha256"),("receipt.json","receipt_schema_sha256")):
  p=control/"schemas"/name;safe(p,0o644)
  if "sha256:"+sha(p)!=cv[key]:raise RuntimeError("schema_drift")
 required={"executor_sha256":executor_sha(),"contract_sha256":sha(c),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],"plan_sha256":cv["plan_sha256"],"plan_digest":cv["plan_digest"],"evaluation_sha256":cv["evaluation_sha256"],"shadow_sha256":cv["shadow_sha256"],"waiting_sha256":cv["waiting_sha256"],"candidate_set_digest":cv["candidate_set_digest"],"target_binding_digest":DIGEST,"artifact_hashes":verify_artifacts(),"bindings":rows()}
 for k,v in required.items():
  if av[k]!=v:raise RuntimeError("binding:"+k)
 p=Path(av["approval_text_path"]);safe(p,0o600);text=p.read_bytes()
 if "sha256:"+hashlib.sha256(text).hexdigest()!=av["approval_text_sha256"]:raise RuntimeError("approval")
 for v in [*required.values(),"platform_permission_verified=true"]:
  if str(v).encode() not in text:raise RuntimeError("approval_missing")
 if q.exists() or q.is_symlink() or q.parent!=control:raise RuntimeError("receipt")
 return av,cv
def receipt(q,payload):
 payload={**payload,"durable":True};payload["seal"]="sha256:"+hashlib.sha256(canonical(payload)).hexdigest();data=json.dumps(payload,sort_keys=True).encode()+b"\n";p=temp(q.parent,q.name,data)
 try:fault("receipt_publish");os.link(p,q)
 finally:cleanup_temp(p)
 fsync_dir(q.parent);fault("receipt_finalization");parsed=json.loads(q.read_text());seal=parsed.pop("seal");
 if seal!="sha256:"+hashlib.sha256(canonical(parsed)).hexdigest():raise RuntimeError("receipt_readback")
 return payload
def apply(a,c,q):
 validate_auth(a,c,q);rs=rows();ts=cfg("targets",TARGETS);ss=cfg("sources",SOURCES);old=[t.read_bytes() for t in ts];terminal=False;mut=0;touched=[]
 try:
  for i in range(2):
   replace(ts[i],ss[i].read_bytes(),MODES[i]);touched.append(i);mut+=1
   if sha(ts[i])!=POST[i]:raise RuntimeError("posthash")
   fault(f"after_{i}")
  terminal=True;fault("after_terminal");state="COMMITTED"
 except Exception:
  if terminal:state="SETTLEMENT_REQUIRED"
  else:
   ok=True
   for i in reversed(touched):
    if ts[i].exists() and sha(ts[i])==POST[i]:
     try:replace(ts[i],old[i],MODES[i])
     except Exception:ok=False
    elif sha(ts[i])!=PRE[i]:ok=False
   state="COMPENSATED" if ok else "COMPENSATION_BLOCKED"
 payload={"state":state,"terminal":terminal,"mutation_count":mut,"further_target_mutation_allowed":False}
 try:return receipt(Path(q),payload)
 except Exception as e:return {**payload,"state":"SETTLEMENT_REQUIRED" if terminal else state,"durable":False,"further_target_mutation_allowed":False,"error_class":type(e).__name__}
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:out=inspect() if n.cmd=="inspect" else apply(n.authorization,n.contract,n.receipt)
 except Exception as e:print(json.dumps({"ok":False,"error_class":type(e).__name__},sort_keys=True));return 2
 print(json.dumps(out,sort_keys=True));return 0 if n.cmd=="inspect" or out["state"]=="COMMITTED" and out["durable"] else 5
if __name__=="__main__":raise SystemExit(main())
