#!/usr/bin/env python3
"""R23 R3 path- and settlement-coherent exact2 wrapper."""
import argparse,hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;R2=R.parent/"r2";CONTRACT=R/"IMMUTABLE-CONTRACT.json";TEST=None
spec=importlib.util.spec_from_file_location("r23_r2",R2/"executor.py");CORE=importlib.util.module_from_spec(spec);spec.loader.exec_module(CORE)
def cfg(k,d):return TEST.get(k,d) if TEST else d
def fault(k):
 if TEST and k in TEST.get("faults",{}):TEST["faults"][k]()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def strict_value(raw):
 def hook(rows):
  d={}
  for k,v in rows:
   if k in d:raise RuntimeError("duplicate_json_key")
   d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=hook)
def strict(p):return strict_value(Path(p).read_text())
def safe(p,mode=None):
 s=os.lstat(p)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_file")
 if mode is not None and stat.S_IMODE(s.st_mode)!=mode:raise RuntimeError("mode")
 return s
def control():return Path(cfg("control",R)).resolve()
def checked_path(value,kind,exists=True,mode=None):
 if not isinstance(value,(str,Path)):raise RuntimeError(kind+"_path_type")
 raw=str(value)
 if "\x00" in raw or not os.path.isabs(raw):raise RuntimeError(kind+"_absolute")
 pieces=raw.split("/")[1:]
 if any(x in {"",".",".."} for x in pieces) or os.path.normpath(raw)!=raw:raise RuntimeError(kind+"_lexical")
 p=Path(raw);root=control()
 try:p.relative_to(root)
 except ValueError:raise RuntimeError(kind+"_control_root")
 cur=root
 for part in p.relative_to(root).parts[:-1]:
  cur=cur/part
  if cur.is_symlink():raise RuntimeError(kind+"_ancestor_symlink")
 if exists:safe(p,mode)
 elif p.exists() or p.is_symlink():raise RuntimeError(kind+"_exists")
 return p
def fsync_dir(p,formal=True):
 if formal:fault("formal_dir_fsync")
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def executor_sha():return sha(__file__)
def artifact_path(key):
 defaults={"old_version_rejection_sha256":R/"OLD-R3-REJECTION.json","mapping_validator_sha256":R/"validate_mapping.py","mapping_result_sha256":R/"MAPPING-VALIDATION.json"}
 return Path(TEST.get("artifact_paths",{}).get(key,defaults[key])) if TEST else defaults[key]
def validate_schema(s,v):
 t=s.get("type")
 if t=="object":
  if not isinstance(v,dict):raise RuntimeError("receipt_schema_type")
  if set(s.get("required",[]))-set(v):raise RuntimeError("receipt_schema_missing")
  if s.get("additionalProperties") is False and set(v)-set(s.get("properties",{})):raise RuntimeError("receipt_schema_extra")
  for k,x in v.items():
   if k in s.get("properties",{}):validate_schema(s["properties"][k],x)
 elif t=="array":
  if not isinstance(v,list) or len(v)<s.get("minItems",0) or len(v)>s.get("maxItems",10**9):raise RuntimeError("receipt_schema_array")
  for x in v:validate_schema(s.get("items",{}),x)
 elif t=="string" and not isinstance(v,str):raise RuntimeError("receipt_schema_type")
 elif t=="boolean" and not isinstance(v,bool):raise RuntimeError("receipt_schema_type")
 elif t=="integer" and (not isinstance(v,int) or isinstance(v,bool)):raise RuntimeError("receipt_schema_type")
 if "const" in s and v!=s["const"]:raise RuntimeError("receipt_schema_const")
 if "enum" in s and v not in s["enum"]:raise RuntimeError("receipt_schema_enum")
 if "pattern" in s:
  import re
  if not re.fullmatch(s["pattern"],v):raise RuntimeError("receipt_schema_pattern")
def load_contract(p=CONTRACT):
 p=checked_path(p,"contract",True,0o644);c=strict(p);body={k:v for k,v in c.items() if k!="contract_digest"}
 if c.get("schema_version")!="paishu/r23-exact2-r3r1-contract-v1" or c.get("contract_digest")!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("contract")
 if c["executor_sha256"]!="sha256:"+executor_sha() or c["r2_executor_sha256"]!="sha256:"+sha(R2/"executor.py"):raise RuntimeError("executor_binding")
 if c["authorization_schema_sha256"]!="sha256:"+sha(R/"schemas/authorization.json") or c["receipt_schema_sha256"]!="sha256:"+sha(R/"schemas/receipt.json"):raise RuntimeError("schema_binding")
 for key in ("old_version_rejection_sha256","mapping_validator_sha256","mapping_result_sha256"):
  p=artifact_path(key);safe(p,0o644)
  if c.get(key)!="sha256:"+sha(p):raise RuntimeError("contract_runtime_binding:"+key)
 return c
def inspect():return {"ok":True,"r2_inspect":CORE.inspect(),"control_root":str(control()),"mutation_performed":False}
def validate_authorization(a,c,q):
 a=checked_path(a,"authorization",True,0o600);c=checked_path(c,"contract",True,0o644);q=checked_path(q,"receipt",False)
 if q.parent!=control():raise RuntimeError("receipt_parent")
 ap=None;cv=load_contract(c);av=strict(a);schema=strict(R/"schemas/authorization.json");required=set(schema["required"])
 if set(av)!=required or av["approved"] is not True or av["platform_permission_verified"] is not True:raise RuntimeError("authorization_shape")
 ap=checked_path(av["approval_text_path"],"approval",True,0o600);raw=ap.read_bytes()
 if av["approval_text_sha256"]!="sha256:"+hashlib.sha256(raw).hexdigest():raise RuntimeError("approval_hash")
 paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_successor.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json","old_version_rejection_sha256":artifact_path("old_version_rejection_sha256"),"mapping_validator_sha256":artifact_path("mapping_validator_sha256"),"mapping_result_sha256":artifact_path("mapping_result_sha256")}
 expected={k:cv[k] for k in required if k not in {"approved","platform_permission_verified","approval_text_path","approval_text_sha256","contract_sha256","ordered_bindings",*paths}}
 for k,p in paths.items():safe(p,0o644);expected[k]="sha256:"+sha(p)
 expected.update({"contract_sha256":"sha256:"+sha(c),"ordered_bindings":cv["ordered_bindings"]})
 for k,v in expected.items():
  if av[k]!=v:raise RuntimeError("binding:"+k)
 literals=["platform_permission_verified=true",repr(cv["ordered_bindings"])]+[str(v) for v in expected.values()]
 if any(x.encode() not in raw for x in literals):raise RuntimeError("approval_literal")
 return av,cv,q
def verify_receipt(d,cv):
 fault("formal_schema_validate");validate_schema(strict(R/"schemas/receipt.json"),d);fault("formal_seal_validate");seal=d["seal"];body={k:v for k,v in d.items() if k!="seal"}
 if seal!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("formal_seal")
 rows=cv["ordered_bindings"]
 for got,row in zip(d["ordered_poststate"],rows):
  if got["order"]!=row["order"] or got["target"]!=row["target"] or got["post_sha256"]!=row["post_sha256"] or got["final_mode"]!=row["final_mode"]:raise RuntimeError("formal_poststate")
 if d["executor_sha256"]!="sha256:"+executor_sha() or d["contract_digest"]!=cv["contract_digest"] or d["receipt_schema_sha256"]!="sha256:"+sha(R/"schemas/receipt.json"):raise RuntimeError("formal_binding")
def cleanup_internal(p,expected_hash):
 p=Path(p);root=control()
 if p.parent!=root or ".r3-r2-" not in p.name:raise RuntimeError("internal_cleanup_path")
 s=safe(p,0o600)
 if "sha256:"+sha(p)!=expected_hash:raise RuntimeError("internal_cleanup_hash")
 fault("internal_unlink");os.unlink(p);fault("internal_dir_fsync");fsync_dir(root,False)
def publish(q,body,cv):
 q=Path(q);body=dict(body);body["seal"]="sha256:"+hashlib.sha256(canon(body)).hexdigest();data=json.dumps(body,sort_keys=True).encode()+b"\n";tmp=q.parent/("."+q.name+f".r3-{os.getpid()}");fault("formal_temp_open");fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  off=0
  while off<len(data):
   fault("formal_write");n=os.write(fd,data[off:]);fault("formal_short_write")
   if n<=0:raise RuntimeError("formal_short_write")
   off+=n
  fault("formal_file_fsync");os.fsync(fd)
 finally:os.close(fd)
 fault("formal_temp_readback");verify_receipt(strict(tmp),cv);fault("formal_link_publish");os.link(tmp,q);fault("formal_temp_cleanup");os.unlink(tmp);fsync_dir(q.parent);fault("formal_final_lstat");safe(q,0o600);fault("formal_final_readback");d=strict(q);verify_receipt(d,cv);return d
def apply(a,c,q):
 av,cv,q=validate_authorization(a,c,q);internal=q.parent/("."+q.name+f".r3-r2-{os.getpid()}");old=CORE.validate_authorization;CORE.validate_authorization=lambda *_:(None,CORE.load_contract(R2/"IMMUTABLE-CONTRACT.json"))
 try:r2=CORE.apply(a,R2/"IMMUTABLE-CONTRACT.json",internal)
 finally:CORE.validate_authorization=old
 terminal=bool(r2.get("terminal"));state=r2.get("state","REJECTED")
 if state!="COMMITTED" or not terminal or r2.get("durable") is not True:return {**r2,"further_target_mutation_allowed":False}
 parent=CORE.strict(internal);parent_hash="sha256:"+sha(internal);post=parent["ordered_poststate"];cleanup_internal(internal,parent_hash)
 body={"schema_version":"paishu/r23-exact2-r2-receipt-v1","state":"COMMITTED","terminal":True,"mutation_count":2,"further_target_mutation_allowed":False,"durable":True,"exact2_parity":True,"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"ordered_poststate":post,"parent_core_receipt_verified":True,"parent_core_receipt_sha256":parent_hash,"executor_sha256":"sha256:"+executor_sha(),"contract_sha256":"sha256:"+sha(c),"contract_digest":cv["contract_digest"],"receipt_schema_sha256":"sha256:"+sha(R/"schemas/receipt.json")}
 try:return publish(q,body,cv)
 except Exception as e:return {"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":2,"durable":False,"exact2_parity":True,"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"further_target_mutation_allowed":False,"error_class":type(e).__name__}
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:o=inspect() if n.cmd=="inspect" else apply(n.authorization,n.contract,n.receipt)
 except Exception as e:print(json.dumps({"ok":False,"error_class":type(e).__name__},sort_keys=True));return 2
 print(json.dumps(o,sort_keys=True));return 0 if n.cmd=="inspect" or o.get("state")=="COMMITTED" and o.get("durable") else 5
if __name__=="__main__":raise SystemExit(main())
