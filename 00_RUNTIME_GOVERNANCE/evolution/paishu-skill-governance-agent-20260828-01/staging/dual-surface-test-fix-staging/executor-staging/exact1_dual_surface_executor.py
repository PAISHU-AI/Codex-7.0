#!/usr/bin/env python3
"""One-time exact1 existing-file Canonical Portable dual-surface test-fix executor."""
from __future__ import annotations
import argparse, hashlib, json, os, stat
from pathlib import Path
from typing import Any, Callable

PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/dual-surface-test-fix-staging"
CONTROL=STAGING/"executor-staging"
PORTABLE=PROJECT/"portable-runtime/.codex/agents"
TARGET=PORTABLE/"paishu-skill-governance-agent/tests/test_frozen_evaluation.py"
SOURCE=STAGING/"candidate/test_frozen_evaluation.py"
FILES={"manifest":STAGING/"CANDIDATE-MANIFEST.json","bindings":STAGING/"TARGET-BINDINGS.json","diff":STAGING/"DIFF-CONTRACT.json","evaluation":STAGING/"EVALUATION-RESULTS.json","shadow":STAGING/"SHADOW-RESULTS.json","portable_plan":STAGING/"PORTABLE-PROMOTION-PLAN.json","live_plan":STAGING/"LIVE-SUCCESSOR-PLAN.json","waiting":STAGING/"WAITING-APPROVAL.json"}
EXPECTED={
"candidate_tree_digest":"sha256:1c7d7fe0cc120aa627a36e464314010d55011fc9bbd4eac8c3005f8f4c26b090",
"candidate_manifest_sha256":"sha256:be81aeed2f72527358b33782bb3d3bb1d1bfd02ef3ce9530166140e81acb57ac",
"target_bindings_sha256":"sha256:97a436e0b30c3a45d7b684243f5c3e13e45721097da935d5d1f758bc075bea7e",
"portable_binding_digest":"sha256:6d5156281442ce7c1f57cb22de70ef9401680bece20959b15eb95a14b404879e",
"live_successor_binding_digest":"sha256:8b93a5b888282a37894df03e88fec9b05299e958aacae33d9bce0faac39b05f2",
"diff_sha256":"sha256:30c703095ff7b02c9e70c9d52e904adfae0a31dcfeddd516847b167f66cf6f26",
"evaluation_sha256":"sha256:27f6f081ddbe4b41e0737ff50946e2da9aabb239b9e3ea58cd9e8ce068f0fea5",
"evaluation_run_sha256":"sha256:e648218f32cccd88fcd5efa365f7ffbce26836bd965a46548b3a58e98e19e250",
"shadow_sha256":"sha256:1ffe18ee3c8dbcfa043645eb093a02acdeb953b272a899888c311cba28e8eb2b",
"portable_plan_sha256":"sha256:22efb3de301d67998d96d6fa86a6ee01c1b7dd57fbc0e5071276b953b8dc6eb2",
"portable_plan_digest":"sha256:6706d074ffb2e8cc043dc382e257e2e7ada7ef220c2fd73c0bed4db63c3e43b8",
"live_plan_sha256":"sha256:6d7745736406257685e09c4a5adf2673361a64f6a41f673589386496db46a603",
"live_plan_digest":"sha256:bd9abccbb8203db603ba8c0cca3cadd263616bb3aa16df1048de03dc50da7a0b",
"parent_waiting_sha256":"sha256:5cad4818b36154e30f554e62e741ceead97b79011c7a08ad40f902ad9002b847",
"authorization_schema_sha256":"sha256:d73850b9a1616c2ca7957deda93240fd714d017fa7319db44ede297cfe2423e1",
"receipt_schema_sha256":"sha256:0a5e0684f15fac941ba579d60f46686ad0a13bf77ad96333c3565e18a6aadb44"}
AUTH_SCHEMA="paishu-skill-governance-agent/exact1-dual-surface-portable-authorization-v1"
RECEIPT_SCHEMA="paishu-skill-governance-agent/exact1-dual-surface-portable-receipt-v1"
CONTRACT_SCHEMA="paishu-skill-governance-agent/exact1-dual-surface-portable-contract-v1"
TEST:dict[str,Any]|None=None
class PromoterError(RuntimeError):pass
def configure_for_test(v):
 global TEST;TEST=v
def reset_test():
 global TEST;TEST=None
def cfg(k,d):return TEST.get(k,d) if TEST else d
def fault(k):
 f:Callable[[],None]|None=cfg("faults",{}).get(k)
 if f:f()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def sha_bytes(v):return "sha256:"+hashlib.sha256(v).hexdigest()
def sha_file(p):return sha_bytes(Path(p).read_bytes())
def executor_sha256():return sha_file(Path(__file__))
def strict_pairs(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise PromoterError("duplicate_json_key")
  d[k]=v
 return d
def lexical(p):
 s=str(p)
 if "\x00" in s or any(x in {".",".."} for x in s.split("/")):raise PromoterError("unsafe_lexical_path")
def chain(p,root,allow_missing=False):
 p=Path(p);root=Path(root);lexical(p);lexical(root)
 if not p.is_absolute() or not root.is_absolute():raise PromoterError("path_not_absolute")
 rr=root.resolve(strict=True)
 try:rel=p.relative_to(rr)
 except ValueError as e:raise PromoterError("path_outside_root") from e
 cur=rr
 for i,part in enumerate(rel.parts):
  cur/=part
  if allow_missing and not cur.exists() and not cur.is_symlink():return
  s=os.lstat(cur)
  if stat.S_ISLNK(s.st_mode):raise PromoterError("symlink_component")
  if i<len(rel.parts)-1 and not stat.S_ISDIR(s.st_mode):raise PromoterError("non_directory_parent")
def read_regular(p,mode=None,root=None):
 p=Path(p)
 if root:chain(p,Path(root))
 s=os.lstat(p)
 if not stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode):raise PromoterError("not_regular")
 if s.st_nlink!=1:raise PromoterError("nlink_not_one")
 if mode is not None and stat.S_IMODE(s.st_mode)!=mode:raise PromoterError("mode_mismatch")
 fd=os.open(p,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0));raw=b""
 try:
  opened=os.fstat(fd)
  while True:
   part=os.read(fd,1<<20)
   if not part:break
   raw+=part
  after=os.fstat(fd)
 finally:os.close(fd)
 if (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)!=(opened.st_dev,opened.st_ino,opened.st_size,opened.st_mtime_ns,opened.st_nlink):raise PromoterError("identity_race")
 if (opened.st_size,opened.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise PromoterError("read_race")
 return raw,s
def load_json(p,mode=None,root=None):
 raw,_=read_regular(p,mode,root)
 try:v=json.loads(raw,object_pairs_hook=strict_pairs,parse_constant=lambda _:(_ for _ in()).throw(PromoterError("nonfinite_json")))
 except Exception as e:raise PromoterError("invalid_json") from e
 if not isinstance(v,dict):raise PromoterError("json_not_object")
 return v,raw
def verify_schemas():
 control=Path(cfg("control",CONTROL));expected=cfg("expected",EXPECTED)
 for name,key in (("authorization-v1.json","authorization_schema_sha256"),("receipt-v1.json","receipt_schema_sha256")):
  p=control/"schemas"/name;raw,s=read_regular(p,root=control)
  if stat.S_IMODE(s.st_mode)!=0o644:raise PromoterError("schema_mode")
  if sha_bytes(raw)!=expected[key]:raise PromoterError("schema_file_drift:"+key)
  load_json(p,root=control)
def fsync_dir(p):
 fault("dir_fsync");fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|getattr(os,"O_NOFOLLOW",0))
 try:os.fsync(fd)
 finally:os.close(fd)
def cleanup_temp(tmp,parent,name):
 if not tmp.exists() and not tmp.is_symlink():return
 try:
  s=os.lstat(tmp);prefix="."+name+".exact1-dual-";suffix=tmp.name[len(prefix):] if tmp.name.startswith(prefix) else ""
  if tmp.parent!=parent or not stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode) or s.st_nlink!=1 or not suffix.isdigit():raise PromoterError("temp_cleanup_unsafe")
  fault("temp_unlink");os.unlink(tmp);fsync_dir(parent)
 except Exception as e:raise PromoterError("temp_cleanup_blocked") from e
def temp_write(parent,name,data):
 fault("temp_open");tmp=parent/("."+name+f".exact1-dual-{os.getpid()}");fd=None
 try:
  fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600);off=0;limit=cfg("partial_write",len(data) or 1)
  while off<len(data):
   fault("write");n=os.write(fd,data[off:off+limit])
   if cfg("short_write",False):n=0
   if n<=0:raise PromoterError("short_write")
   off+=n
  fault("file_fsync");os.fsync(fd);os.close(fd);fd=None;fault("temp_parent_fsync");fsync_dir(parent);return tmp
 except Exception:
  if fd is not None:os.close(fd)
  cleanup_temp(tmp,parent,name);raise
def replace(target,data,mode):
 tmp=temp_write(target.parent,target.name,data)
 try:fault("replace");os.replace(tmp,target)
 except Exception:cleanup_temp(tmp,target.parent,target.name);raise
 os.chmod(target,mode,follow_symlinks=False);fsync_dir(target.parent)
def verify_post(row):
 fault("postverify");raw,s=read_regular(row["target_path"],root=Path(cfg("portable",PORTABLE)))
 if hashlib.sha256(raw).hexdigest()!=row["post_sha256"]:raise PromoterError("posthash_verify")
 if stat.S_IMODE(s.st_mode)!=row["final_mode"]:raise PromoterError("postmode_verify")
def artifact_rows():
 verify_schemas();root=Path(cfg("staging",STAGING));paths=cfg("files",FILES);exp=cfg("expected",EXPECTED);values={}
 keymap={"manifest":"candidate_manifest_sha256","bindings":"target_bindings_sha256","diff":"diff_sha256","evaluation":"evaluation_sha256","shadow":"shadow_sha256","portable_plan":"portable_plan_sha256","live_plan":"live_plan_sha256","waiting":"parent_waiting_sha256"}
 for k,p in paths.items():
  p=Path(p);values[k],_=load_json(p,root=root)
  if sha_file(p)!=exp[keymap[k]]:raise PromoterError("artifact_hash_drift:"+k)
 if values["manifest"].get("candidate_tree_digest")!=exp["candidate_tree_digest"]:raise PromoterError("candidate_tree_drift")
 rows=values["bindings"].get("portable")
 if not isinstance(rows,list) or len(rows)!=1 or rows[0].get("target")!=str(Path(cfg("target",TARGET))):raise PromoterError("binding_set")
 if sha_bytes(canonical(rows))!=exp["portable_binding_digest"] or values["bindings"].get("portable_binding_digest")!=exp["portable_binding_digest"]:raise PromoterError("portable_binding_drift")
 live=values["bindings"].get("live_successor")
 if sha_bytes(canonical(live))!=exp["live_successor_binding_digest"] or values["bindings"].get("live_successor_binding_digest")!=exp["live_successor_binding_digest"]:raise PromoterError("live_successor_lineage_drift")
 for key,dig in (("portable_plan","portable_plan_digest"),("live_plan","live_plan_digest")):
  if sha_bytes(canonical(values[key].get("plan")))!=exp[dig] or values[key].get("plan_digest")!=exp[dig]:raise PromoterError("plan_digest_drift:"+key)
 if values["evaluation"].get("status")!="PASS" or values["evaluation"].get("passed")!=20 or values["shadow"].get("status")!="PASS" or values["waiting"].get("status")!="WAITING_APPROVAL":raise PromoterError("lineage_status")
 return rows
def prepared():
 row=artifact_rows()[0];portable=Path(cfg("portable",PORTABLE));target=Path(cfg("target",TARGET));source=Path(cfg("source",SOURCE));staging=Path(cfg("staging",STAGING));chain(target,portable);pre,s=read_regular(target,root=portable)
 if hashlib.sha256(pre).hexdigest()!=row["pre_sha256"] or stat.S_IMODE(s.st_mode)!=0o644:raise PromoterError("stale_prestate")
 post,ss=read_regular(source,root=staging)
 if hashlib.sha256(post).hexdigest()!=row["post_sha256"] or stat.S_IMODE(ss.st_mode)!=0o644:raise PromoterError("source_drift")
 return {**row,"target_path":target,"source_path":source,"pre":pre,"post":post}
def inspect():
 r=prepared();return {"schema_version":"paishu-skill-governance-agent/exact1-dual-surface-inspect-v1","ok":True,"target_count":1,"targets":[{k:r[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}],"live_successor_lineage_only":True,"platform_permission_verified":False,"mutation_performed":False}
def validate_authorization(auth_path,contract_path,receipt_path):
 control=Path(cfg("control",CONTROL));chain(auth_path,control);chain(contract_path,control);chain(receipt_path.parent,control)
 if not Path(receipt_path).is_absolute():raise PromoterError("receipt_path_not_absolute")
 if Path(receipt_path).exists() or Path(receipt_path).is_symlink():raise PromoterError("receipt_exists")
 auth,_=load_json(auth_path,0o600,control);contract,craw=load_json(contract_path,root=control)
 allowed={"schema_version","approved","platform_permission_verified","executor_sha256","apply_contract_sha256","apply_contract_digest","authorization_schema_sha256","receipt_schema_sha256","candidate_tree_digest","candidate_manifest_sha256","target_bindings_sha256","portable_binding_digest","live_successor_binding_digest","diff_sha256","evaluation_sha256","evaluation_run_sha256","shadow_sha256","portable_plan_sha256","portable_plan_digest","live_plan_sha256","live_plan_digest","parent_waiting_sha256","bindings","approval_text_path","approval_text_sha256"}
 if set(auth)!=allowed:raise PromoterError("authorization_fields")
 if auth.get("schema_version")!=AUTH_SCHEMA or auth.get("approved") is not True or auth.get("platform_permission_verified") is not True:raise PromoterError("authorization_gate")
 if contract.get("schema_version")!=CONTRACT_SCHEMA or contract.get("target_count")!=1:raise PromoterError("contract_shape")
 body={k:v for k,v in contract.items() if k!="contract_digest"}
 if contract.get("contract_digest")!=sha_bytes(canonical(body)):raise PromoterError("contract_digest")
 exp=cfg("expected",EXPECTED);required={"executor_sha256":executor_sha256(),"apply_contract_sha256":sha_bytes(craw),"apply_contract_digest":contract["contract_digest"],**exp}
 for k,v in required.items():
  if auth.get(k)!=v:raise PromoterError("authorization_binding:"+k)
 r=prepared();binding=[{k:r[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}]
 if auth.get("bindings")!=binding:raise PromoterError("authorization_binding_order")
 text_path=auth.get("approval_text_path")
 if not isinstance(text_path,str):raise PromoterError("approval_text_path")
 text,_=read_regular(Path(text_path),0o600,control)
 if sha_bytes(text)!=auth.get("approval_text_sha256"):raise PromoterError("approval_text_hash")
 required_text=[*required.values(),"platform_permission_verified=true"]
 for b in binding:required_text.extend([b["target"],b["pre_sha256"],b["post_sha256"],b["kind"],str(b["final_mode"])])
 for v in required_text:
  if str(v).encode() not in text:raise PromoterError("approval_text_missing_binding")
 return auth,contract
def receipt(path,body):
 control=Path(cfg("control",CONTROL));payload={**body,"schema_version":RECEIPT_SCHEMA,"durable_receipt_written":True,"further_target_mutation_allowed":False};payload["seal"]=sha_bytes(canonical(payload));data=json.dumps(payload,sort_keys=True,indent=2).encode()+b"\n";tmp=temp_write(path.parent,path.name,data)
 try:
  raw,_=read_regular(tmp,0o600,control);parsed=json.loads(raw);seal=parsed.pop("seal")
  if seal!=sha_bytes(canonical(parsed)):raise PromoterError("receipt_temp_readback")
  fault("receipt_publish");os.link(tmp,path,follow_symlinks=False);os.unlink(tmp);fsync_dir(path.parent)
 finally:cleanup_temp(tmp,path.parent,path.name)
 fault("receipt_finalization");fsync_dir(path.parent);fault("receipt_readback");raw,_=read_regular(path,0o600,control);parsed=json.loads(raw);seal=parsed.pop("seal")
 if seal!=sha_bytes(canonical(parsed)):raise PromoterError("receipt_readback_verify")
 return payload
def compensate(r):
 try:
  raw,s=read_regular(r["target_path"],root=Path(cfg("portable",PORTABLE)))
  if hashlib.sha256(raw).hexdigest()==r["pre_sha256"] and stat.S_IMODE(s.st_mode)==0o644:return True
  if hashlib.sha256(raw).hexdigest()!=r["post_sha256"] or stat.S_IMODE(s.st_mode)!=r["final_mode"]:return False
  replace(r["target_path"],r["pre"],0o644);return True
 except Exception:return False
def apply(contract,authorization,receipt_path):
 auth,ct=validate_authorization(authorization,contract,receipt_path);r=prepared();fault("after_preflight");touched=False;complete=False;terminal=False
 try:
  touched=True;replace(r["target_path"],r["post"],r["final_mode"]);fault("after_replace");verify_post(r);complete=True;terminal=True;fault("after_terminal");state="COMMITTED"
 except Exception as e:
  state="SETTLEMENT_REQUIRED" if terminal else ("COMPENSATION_BLOCKED" if "temp_cleanup_blocked" in str(e) else ("COMPENSATED" if compensate(r) else "COMPENSATION_BLOCKED"))
  body={"state":state,"terminal_commit_reached":terminal,"mutation_performed":touched,"mutation_count":1 if complete else 0,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"portable_binding_digest":cfg("expected",EXPECTED)["portable_binding_digest"],"error_class":type(e).__name__}
  try:return receipt(receipt_path,body)
  except Exception as re:return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED" if terminal else state,"durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(re).__name__}
 body={"state":state,"terminal_commit_reached":True,"mutation_performed":True,"mutation_count":1,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"portable_binding_digest":cfg("expected",EXPECTED)["portable_binding_digest"]}
 try:return receipt(receipt_path,body)
 except Exception as e:return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(e).__name__}
def disposition(cmd,out):
 if cmd=="inspect":return 0 if out.get("ok") and out.get("mutation_performed") is False else 2
 return 0 if out.get("state")=="COMMITTED" and out.get("durable_receipt_written") is True else {"COMPENSATED":3,"COMPENSATION_BLOCKED":4,"SETTLEMENT_REQUIRED":5}.get(out.get("state"),2)
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:
  out=inspect() if n.cmd=="inspect" else apply(Path(n.contract),Path(n.authorization),Path(n.receipt))
 except Exception as e:print(json.dumps({"ok":False,"error":str(e)},sort_keys=True));return 2
 print(json.dumps(out,sort_keys=True,indent=2));return disposition(n.cmd,out)
if __name__=="__main__":raise SystemExit(main())
