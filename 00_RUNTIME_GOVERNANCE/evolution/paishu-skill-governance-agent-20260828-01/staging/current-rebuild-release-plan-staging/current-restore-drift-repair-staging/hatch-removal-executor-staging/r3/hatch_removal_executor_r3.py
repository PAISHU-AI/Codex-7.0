#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,zipfile
from pathlib import Path
CONTROL=Path(__file__).resolve().parent;TARGET=Path("/Users/hinchamtsang/.codex/skills/hatch-pet");EXPECTED="sha256:63365aa2c61847edd32d7c23faeb1d6478ba35f9341892ace0a3f8a504473067";TEST=None
def cfg(k,d):return TEST.get(k,d) if TEST else d
def fault(k):
 if TEST and k in TEST.get("faults",{}):TEST["faults"][k]()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha_bytes(b):return "sha256:"+hashlib.sha256(b).hexdigest()
def sha_file(p):return sha_bytes(p.read_bytes())
def executor_sha():return sha_file(Path(__file__))
def safe_file(p,mode=None):
 s=os.lstat(p)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_file")
 if mode is not None and stat.S_IMODE(s.st_mode)!=mode:raise RuntimeError("mode")
 return s
def tree_state(root):
 s=os.lstat(root)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISDIR(s.st_mode) or stat.S_IMODE(s.st_mode)!=0o755:raise RuntimeError("unsafe_root")
 rows=[];dirs=0
 for p in sorted(root.rglob("*")):
  x=os.lstat(p);rel=p.relative_to(root).as_posix()
  if stat.S_ISLNK(x.st_mode):raise RuntimeError("entry_link")
  if stat.S_ISDIR(x.st_mode):dirs+=1
  elif stat.S_ISREG(x.st_mode):
   if x.st_nlink!=1:raise RuntimeError("entry_hardlink")
   fd=os.open(p,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0));data=b""
   try:
    while True:
     b=os.read(fd,1<<20)
     if not b:break
     data+=b
   finally:os.close(fd)
   rows.append({"relative_path":rel,"sha256":sha_bytes(data),"mode":stat.S_IMODE(x.st_mode),"size":len(data)})
  else:raise RuntimeError("entry_type")
 return {"digest":sha_bytes(canonical(rows)),"files":len(rows),"dirs":dirs,"symlinks":0,"birthtime_ns":getattr(s,"st_birthtime_ns",int(s.st_birthtime*1e9)),"mtime_ns":s.st_mtime_ns,"root_mode":stat.S_IMODE(s.st_mode),"rows":rows}
def reference_audit():
 project=Path(cfg("project",Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")));live=Path(cfg("live_skills",Path("/Users/hinchamtsang/.codex/skills")));target=Path(cfg("target",TARGET));refs=[]
 if (project/"portable-runtime/.codex/skills/hatch-pet").exists():refs.append("portable_target")
 zip_path=Path(cfg("current_zip",project/"输出/资产包工作区/Current/PAISHU-Codex-Current.zip"))
 if zip_path.exists():
  with zipfile.ZipFile(zip_path) as z:
   if any("hatch-pet" in n.split("/") for n in z.namelist()):refs.append("current_zip")
 roots=cfg("reference_roots",[project/"portable-runtime",project/"00_RUNTIME_GOVERNANCE/manifests",project/"scripts"])+[x for x in live.iterdir() if x!=target]
 for root in roots:
  if not root.exists():continue
  for p in root.rglob("*"):
   x=os.lstat(p)
   if stat.S_ISLNK(x.st_mode):raise RuntimeError("reference_symlink")
   if stat.S_ISREG(x.st_mode) and x.st_size<=2_000_000:
    if b"hatch-pet" in p.read_bytes():refs.append(str(p))
 return {"count":len(refs),"references":refs}
def inspect(root=None):
 root=Path(root or cfg("target",TARGET));t=tree_state(root);r=reference_audit();return {**t,"reference_count":r["count"],"target":str(root),"mutation":False}
def validate_auth(auth_path,contract_path,receipt_path):
 auth_path=Path(auth_path);contract_path=Path(contract_path);receipt_path=Path(receipt_path);control=Path(cfg("control",CONTROL))
 for p in (auth_path,contract_path,Path(auth_path and json.loads(auth_path.read_text())["approval_text_path"])):
  if not p.is_absolute() or control not in p.parents:raise RuntimeError("control_path")
 safe_file(auth_path,0o600);safe_file(contract_path);auth=json.loads(auth_path.read_text());contract=json.loads(contract_path.read_text());safe_file(Path(auth["approval_text_path"]),0o600)
 allowed={"approved","platform_permission_verified","executor_sha256","contract_sha256","contract_digest","parent_plan_sha256","hatch_audit_sha256","old_receipt_sha256","authorization_schema_sha256","receipt_schema_sha256","target","tree_digest","files","dirs","symlinks","root_birthtime_ns","root_mtime_ns","root_mode","reference_count","approval_text_path","approval_text_sha256","old_authorization_reuse"}
 if set(auth)!=allowed:raise RuntimeError("auth_fields")
 body={k:v for k,v in contract.items() if k!="contract_digest"}
 if contract.get("contract_digest")!=sha_bytes(canonical(body)):raise RuntimeError("contract_digest")
 if contract.get("schema_version")!="paishu/hatch-removal-hardening-contract-v1" or contract.get("target")!=str(TARGET) or contract.get("files")!=29 or contract.get("dirs")!=4 or contract.get("symlinks")!=0:raise RuntimeError("contract_shape")
 for name,key in (("authorization.json","authorization_schema_sha256"),("receipt.json","receipt_schema_sha256")):
  p=control/"schemas"/name;safe_file(p)
  if sha_file(p)!=contract[key]:raise RuntimeError("schema_drift")
 if receipt_path.exists() or receipt_path.is_symlink() or receipt_path.parent!=control:raise RuntimeError("receipt_path")
 required={"executor_sha256":executor_sha(),"contract_sha256":sha_file(contract_path),"contract_digest":contract["contract_digest"],"parent_plan_sha256":"sha256:bc776f4006bbd69eeeca0b5119cf4bdc20e6cefaf466c8819d6d73f0ac3b8e45","hatch_audit_sha256":"sha256:091c48349f83645f830781bc14422d0f5d752ab1e5deefe4cd94482d3ddf9c0a","old_receipt_sha256":"sha256:b83b8c7323174d30155e5bd04d45061cada22bc04e024043514a239b80040c36","authorization_schema_sha256":contract["authorization_schema_sha256"],"receipt_schema_sha256":contract["receipt_schema_sha256"]}
 if auth.get("approved") is not True or auth.get("platform_permission_verified") is not True or auth.get("old_authorization_reuse") is not False:raise RuntimeError("auth_gate")
 for k,v in required.items():
  if auth.get(k)!=v:raise RuntimeError("auth_binding:"+k)
 approval=Path(auth["approval_text_path"]);text=approval.read_bytes()
 if sha_bytes(text)!=auth["approval_text_sha256"]:raise RuntimeError("approval_hash")
 for v in [*required.values(),"platform_permission_verified=true",auth["target"],auth["tree_digest"],str(auth["files"]),str(auth["dirs"]),str(auth["root_birthtime_ns"]),str(auth["root_mtime_ns"])]:
  if str(v).encode() not in text:raise RuntimeError("approval_missing")
 now=inspect(auth["target"])
 for k in ("tree_digest","files","dirs","symlinks","root_birthtime_ns","root_mtime_ns","root_mode","reference_count"):
  a={"tree_digest":"digest","root_birthtime_ns":"birthtime_ns","root_mtime_ns":"mtime_ns"}.get(k,k)
  if auth[k]!=now[a]:raise RuntimeError("preflight:"+k)
 if (now["digest"],now["files"],now["dirs"],now["symlinks"])!=(EXPECTED,29,4,0):raise RuntimeError("frozen_tree")
 return auth,contract,now
def fsync_dir(p):fault("dir_fsync");fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
def emit_receipt(path,payload):
 payload={**payload,"durable":True};payload["seal"]=sha_bytes(canonical(payload));data=json.dumps(payload,sort_keys=True).encode()+b"\n";tmp=path.parent/("."+path.name+".tmp");fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,data);os.fsync(fd);os.close(fd);fault("receipt_publish");os.link(tmp,path);os.unlink(tmp);fsync_dir(path.parent);fault("receipt_finalization");fault("receipt_readback");parsed=json.loads(path.read_text());seal=parsed.pop("seal");
 if seal!=sha_bytes(canonical(parsed)):raise RuntimeError("receipt_readback")
 return payload
def apply(auth,contract,receipt):
 a,c,now=validate_auth(auth,contract,receipt);root=Path(a["target"]);mut=0;terminal=False
 try:
  for p in sorted(root.rglob("*"),key=lambda x:len(x.parts),reverse=True):
   x=os.lstat(p);fault("before_entry")
   if stat.S_ISREG(x.st_mode) and not stat.S_ISLNK(x.st_mode):os.unlink(p)
   elif stat.S_ISDIR(x.st_mode) and not stat.S_ISLNK(x.st_mode):os.rmdir(p)
   else:raise RuntimeError("entry_drift")
   mut+=1;fsync_dir(p.parent);fault("after_entry")
  os.rmdir(root);mut+=1;fsync_dir(root.parent);terminal=True;fault("after_terminal");state="REMOVED"
 except Exception as e:state="SETTLEMENT_REQUIRED" if mut else "REJECTED"
 payload={"state":state,"terminal":terminal,"mutation_count":mut,"tree_digest":now["digest"]}
 try:return emit_receipt(Path(receipt),payload)
 except Exception as e:
  return {**payload,"state":"SETTLEMENT_REQUIRED" if mut or terminal else "REJECTED","durable":False,"further_target_mutation_allowed":False,"error_class":type(e).__name__}
def disposition(result):
 if result.get("state")=="REMOVED" and result.get("terminal") is True and result.get("durable") is True:return 0
 return 3 if result.get("state")=="REJECTED" else 5
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 if n.cmd=="inspect":
  try:out=inspect()
  except Exception as e:out={"ok":False,"mutation":False,"error_class":type(e).__name__};print(json.dumps(out,sort_keys=True));return 2
  print(json.dumps(out,sort_keys=True,default=lambda _:None));return 0
 try:out=apply(n.authorization,n.contract,n.receipt)
 except Exception as e:out={"state":"REJECTED","terminal":False,"mutation_count":0,"durable":False,"further_target_mutation_allowed":False,"error_class":type(e).__name__}
 print(json.dumps(out,sort_keys=True));return disposition(out)
if __name__=="__main__":raise SystemExit(main())
