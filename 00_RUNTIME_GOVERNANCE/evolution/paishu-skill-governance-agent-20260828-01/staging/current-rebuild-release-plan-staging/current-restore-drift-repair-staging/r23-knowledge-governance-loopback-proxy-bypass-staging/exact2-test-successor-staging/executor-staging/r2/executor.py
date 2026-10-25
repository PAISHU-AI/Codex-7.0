#!/usr/bin/env python3
"""R23 R2 authorization and formal-receipt coherent exact2 wrapper."""
import argparse,hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;R1=R.parent/"r1";CONTRACT=R/"IMMUTABLE-CONTRACT.json"
spec=importlib.util.spec_from_file_location("r23_r1",R1/"executor.py");CORE=importlib.util.module_from_spec(spec);spec.loader.exec_module(CORE)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def strict(p):
 def hook(rows):
  d={}
  for k,v in rows:
   if k in d:raise RuntimeError("duplicate_json_key")
   d[k]=v
  return d
 return json.loads(Path(p).read_text(),object_pairs_hook=hook)
def safe(p,mode=None):
 s=os.lstat(p)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_file")
 if mode is not None and stat.S_IMODE(s.st_mode)!=mode:raise RuntimeError("mode")
 return s
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def executor_sha():return sha(__file__)
def load_contract(p=CONTRACT):
 safe(p,0o644);c=strict(p);body={k:v for k,v in c.items() if k!="contract_digest"}
 if c.get("schema_version")!="paishu/r23-exact2-r2-contract-v1" or c.get("contract_digest")!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("contract")
 if c["executor_sha256"]!="sha256:"+executor_sha() or c["r1_executor_sha256"]!="sha256:"+sha(R1/"executor.py"):raise RuntimeError("executor_binding")
 if c["authorization_schema_sha256"]!="sha256:"+sha(R/"schemas/authorization.json") or c["receipt_schema_sha256"]!="sha256:"+sha(R/"schemas/receipt.json"):raise RuntimeError("schema_binding")
 if c["normalized_target_binding_digest"]!="sha256:57df9d8f9f492b830aae21b7d992c5415c6a050b92e35d004139e2063f5eedb3":raise RuntimeError("normalized_binding")
 return c
def inspect():
 c=load_contract();base=CORE.inspect();return {"ok":True,"r1_inspect":base,"r2_contract_digest":c["contract_digest"],"receipt_schema_sha256":c["receipt_schema_sha256"],"mutation_performed":False}
def validate_authorization(a,c,q):
 cv=load_contract(c);safe(a,0o600);av=strict(a);schema=strict(R/"schemas/authorization.json");required=set(schema["required"])
 if set(av)!=required or av["approved"] is not True or av["platform_permission_verified"] is not True:raise RuntimeError("authorization_shape")
 paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_r2.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json","old_version_rejection_sha256":R1/"OLD-VERSION-REJECTION.json","mapping_validator_sha256":R1/"validate_mapping.py","mapping_result_sha256":R1/"MAPPING-VALIDATION.json"}
 expected={k:cv[k] for k in required if k not in {"approved","platform_permission_verified","approval_text_path","approval_text_sha256","contract_sha256","ordered_bindings",*paths}}
 for k,p in paths.items():safe(p,0o644);expected[k]="sha256:"+sha(p)
 expected.update({"contract_sha256":"sha256:"+sha(c),"ordered_bindings":cv["ordered_bindings"]})
 for k,v in expected.items():
  if av[k]!=v:raise RuntimeError("binding:"+k)
 ap=Path(av["approval_text_path"]);safe(ap,0o600);raw=ap.read_bytes()
 if av["approval_text_sha256"]!="sha256:"+hashlib.sha256(raw).hexdigest():raise RuntimeError("approval_hash")
 literals=["platform_permission_verified=true",repr(cv["ordered_bindings"])]+[str(v) for v in expected.values()]
 if any(x.encode() not in raw for x in literals):raise RuntimeError("approval_literal")
 q=Path(q)
 if q.exists() or q.is_symlink():raise RuntimeError("receipt_exists")
 return av,cv
def verify_parent_receipt(p):
 safe(p,0o600);d=strict(p);seal=d.pop("seal",None)
 if seal!="sha256:"+hashlib.sha256(canon(d)).hexdigest() or d.get("state")!="COMMITTED" or d.get("terminal") is not True or d.get("mutation_count")!=2 or d.get("durable") is not True:raise RuntimeError("parent_receipt")
 return d,"sha256:"+sha(p)
def ordered_poststate(rows):
 targets=CORE.CORE.cfg("targets",CORE.CORE.TARGETS);out=[]
 for row,t in zip(rows,targets):
  s=safe(t,row["final_mode"]);actual="sha256:"+sha(t)
  if actual!=row["post_sha256"]:raise RuntimeError("poststate")
  out.append({"order":row["order"],"target":row["target"],"post_sha256":actual,"final_mode":row["final_mode"],"regular":True,"symlink":False,"nlink":s.st_nlink,"verified":True})
 return out
def validate_receipt(d):
 schema=strict(R/"schemas/receipt.json");required=set(schema["required"])
 if not required<=set(d) or set(d)-set(schema["properties"]):raise RuntimeError("receipt_schema")
 if d["schema_version"]!="paishu/r23-exact2-r2-receipt-v1" or d["exact2_parity"] is not True or d["normalized_target_binding_digest"]!="sha256:57df9d8f9f492b830aae21b7d992c5415c6a050b92e35d004139e2063f5eedb3":raise RuntimeError("receipt_schema")
 if len(d["ordered_poststate"])!=2 or not all(x["verified"] and x["nlink"]==1 for x in d["ordered_poststate"]):raise RuntimeError("receipt_schema")
 seal=d["seal"];body={k:v for k,v in d.items() if k!="seal"}
 if seal!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("receipt_seal")
def publish_receipt(q,body):
 q=Path(q);data_body=dict(body);data_body["seal"]="sha256:"+hashlib.sha256(canon(data_body)).hexdigest();data=json.dumps(data_body,sort_keys=True).encode()+b"\n";tmp=q.parent/("."+q.name+f".r2-{os.getpid()}");fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  off=0
  while off<len(data):off+=os.write(fd,data[off:])
  os.fsync(fd)
 finally:os.close(fd)
 os.link(tmp,q);os.unlink(tmp);fsync_dir(q.parent);safe(q,0o600);parsed=strict(q);validate_receipt(parsed);return parsed
def apply(a,c,q):
 av,cv=validate_authorization(a,c,q);q=Path(q);internal=q.parent/("."+q.name+f".r2-core-{os.getpid()}")
 old=CORE.validate_authorization;CORE.validate_authorization=lambda *_:(None,None)
 try:result=CORE.apply(a,R1/"IMMUTABLE-CONTRACT.json",internal)
 finally:CORE.validate_authorization=old
 parent,parent_hash=verify_parent_receipt(internal);post=ordered_poststate(cv["ordered_bindings"]);os.unlink(internal);fsync_dir(internal.parent)
 body={"schema_version":"paishu/r23-exact2-r2-receipt-v1","state":"COMMITTED","terminal":True,"mutation_count":2,"further_target_mutation_allowed":False,"durable":True,"exact2_parity":True,"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"ordered_poststate":post,"parent_core_receipt_verified":True,"parent_core_receipt_sha256":parent_hash,"executor_sha256":"sha256:"+executor_sha(),"contract_sha256":"sha256:"+sha(c),"contract_digest":cv["contract_digest"],"receipt_schema_sha256":cv["receipt_schema_sha256"]}
 return publish_receipt(q,body)
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:o=inspect() if n.cmd=="inspect" else apply(n.authorization,n.contract,n.receipt)
 except Exception as e:print(json.dumps({"ok":False,"error_class":type(e).__name__},sort_keys=True));return 2
 print(json.dumps(o,sort_keys=True));return 0 if n.cmd=="inspect" or o.get("state")=="COMMITTED" and o.get("durable") else 5
if __name__=="__main__":raise SystemExit(main())
