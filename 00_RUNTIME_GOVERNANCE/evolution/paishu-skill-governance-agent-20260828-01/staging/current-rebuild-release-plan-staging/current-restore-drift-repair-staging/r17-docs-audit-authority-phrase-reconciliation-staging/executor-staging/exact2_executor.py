#!/usr/bin/env python3
import argparse,hashlib,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;BASE=R.parent;PROJECT=BASE.parents[6];CONTROL=R;TEST=None
TARGETS=[PROJECT/"00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",PROJECT/"docs/CURRENT_OPERATING_STATE.md"]
SOURCES=[BASE/"candidate/00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",BASE/"candidate/docs/CURRENT_OPERATING_STATE.md"]
POST=["7b41bcee7160ea288f11a146b85c172d1a2501a79245d2cb093fde3b46275ddf","457861562c43226382126285e665030010acba1eb7f4ba18f44891f931dbecc2"];PRE=["a8178aac1dc765a0811d625f7055a73c466227b2f2ee5212cc2e61f93266755c","d1d334b861ac4ecd198a838b47da5279bd798eb51503b31645783373f03ec9cf"];MODES=[0o644,0o644];DIGEST="sha256:0ee3d7df26bf29ca6a176c1d39c0524e20e8c7a9cca9459ef6650011542e1a8e"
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
def inspect():return {"ok":True,"bindings":rows(),"target_binding_digest":DIGEST,"terminal_index":1,"mutation":False}
def cleanup_temp(p):
 try:
  s=os.lstat(p)
  if stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_nlink in (1,2) and p.name.startswith(".") and ".r17-" in p.name:
   os.unlink(p);fsync_dir(p.parent);return
  raise RuntimeError("temp_cleanup_blocked")
 except FileNotFoundError:return
def temp(parent,name,data):
 p=parent/("."+name+f".r17-{os.getpid()}");fd=None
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
 safe(a,0o600);safe(c);av=json.loads(a.read_text());cv=json.loads(c.read_text());allowed={"approved","platform_permission_verified","executor_sha256","contract_sha256","contract_digest","authorization_schema_sha256","receipt_schema_sha256","plan_sha256","evaluation_sha256","shadow_sha256","target_binding_digest","bindings","approval_text_path","approval_text_sha256"}
 if set(av)!=allowed or av["approved"] is not True or av["platform_permission_verified"] is not True:raise RuntimeError("auth")
 body={k:v for k,v in cv.items() if k!="contract_digest"}
 if cv.get("schema_version")!="paishu/docs-audit-promotion-exact2-r17-contract-v1" or cv.get("target_count")!=2 or cv.get("terminal_index")!=1 or cv["contract_digest"]!="sha256:"+hashlib.sha256(canonical(body)).hexdigest():raise RuntimeError("contract")
 for name,key in (("authorization.json","authorization_schema_sha256"),("receipt.json","receipt_schema_sha256")):
  p=control/"schemas"/name;safe(p,0o644)
  if "sha256:"+sha(p)!=cv[key]:raise RuntimeError("schema_drift")
 required={"executor_sha256":executor_sha(),"contract_sha256":sha(c),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],"plan_sha256":cv["plan_sha256"],"evaluation_sha256":cv["evaluation_sha256"],"shadow_sha256":cv["shadow_sha256"],"target_binding_digest":DIGEST,"bindings":rows()}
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
