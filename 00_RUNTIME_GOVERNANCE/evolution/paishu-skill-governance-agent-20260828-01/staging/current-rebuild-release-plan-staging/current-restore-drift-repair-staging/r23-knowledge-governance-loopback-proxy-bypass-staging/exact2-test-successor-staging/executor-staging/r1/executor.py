#!/usr/bin/env python3
"""R23 R1 authorization-coherent wrapper around the frozen exact2 transaction core."""
import argparse,hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;PARENT=R.parent;BASE=PARENT.parent;PROJECT=BASE.parents[7]
CORE_PATH=PARENT/"executor.py";CORE_SHA="cafc5acb64d6d4af75b9ae8bb6271e85513c6169b004d3a04d0f72226f639827"
PARENT_BINDINGS=BASE/"EXACT2-TARGET-BINDINGS.json";NORMALIZED=R/"NORMALIZED-TARGET-BINDINGS.json";TEST=None
CONTRACT=R/"IMMUTABLE-CONTRACT.json"
spec=importlib.util.spec_from_file_location("r23_core",CORE_PATH);CORE=importlib.util.module_from_spec(spec);spec.loader.exec_module(CORE)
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
def load_bindings():
 safe(PARENT_BINDINGS,0o644);raw=strict(PARENT_BINDINGS);rows=raw["ordered_bindings"]
 if "sha256:"+hashlib.sha256(canon(rows)).hexdigest()!=raw["target_binding_digest"]:raise RuntimeError("parent_binding_digest")
 safe(NORMALIZED,0o644);norm=strict(NORMALIZED);nr=norm["ordered_bindings"]
 if "sha256:"+hashlib.sha256(canon(nr)).hexdigest()!=norm["normalized_target_binding_digest"]:raise RuntimeError("normalized_binding_digest")
 expected=[]
 for row in rows:expected.append({"order":row["order"],"target":row["target"],"kind":row["kind"],"pre_sha256":row["pre_sha256"],"post_sha256":row["post_sha256"],"final_mode":row["final_mode"],"terminal_last":row.get("terminal_last",False)})
 if nr!=expected or [x["terminal_last"] for x in nr]!=[False,True]:raise RuntimeError("normalized_binding_shape")
 return raw,norm,nr
def executor_sha():return sha(__file__)
def load_contract(p=CONTRACT):
 safe(p,0o644);c=strict(p);body={k:v for k,v in c.items() if k!="contract_digest"}
 if c.get("schema_version")!="paishu/r23-exact2-r1-contract-v1" or c.get("contract_digest")!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("contract")
 if c["executor_sha256"]!="sha256:"+executor_sha() or c["core_executor_sha256"]!="sha256:"+sha(CORE_PATH):raise RuntimeError("executor_binding")
 if c["authorization_schema_sha256"]!="sha256:"+sha(R/"schemas/authorization.json") or c["receipt_schema_sha256"]!="sha256:"+sha(R/"schemas/receipt.json"):raise RuntimeError("schema_binding")
 raw,norm,rows=load_bindings()
 if c["parent_target_bindings_sha256"]!="sha256:"+sha(PARENT_BINDINGS) or c["parent_target_binding_digest"]!=raw["target_binding_digest"]:raise RuntimeError("parent_binding")
 if c["normalized_target_bindings_sha256"]!="sha256:"+sha(NORMALIZED) or c["normalized_target_binding_digest"]!=norm["normalized_target_binding_digest"] or c["ordered_bindings"]!=rows:raise RuntimeError("normalized_binding")
 if c["candidate_set_digest"]!="sha256:1eb7cc99031e14c64d6e9a6fca20e95861a86c7e8ecfec2fc218e80b9204348e" or c["exact2_plan_sha256"]!="sha256:eafd0ceaf2cf5f8539892f40be981574361dd6eb61187010dda369249db60ab7" or c["exact2_plan_digest"]!="sha256:ec2adda09ae32d0c58d7d07b3d381f7da248addef8f814b0238fd9f5ddb439a2":raise RuntimeError("plan_binding")
 if c["target_count"]!=2 or c["terminal_order"]!=2 or c["transaction_semantics"]!={"preterminal":"compensate exact prehash and mode","terminal":"T2 after complete postverify","postterminal":"settlement only; zero further target mutation"}:raise RuntimeError("transaction_semantics")
 return c
validate_contract=load_contract
def inspect():
 if sha(CORE_PATH)!=CORE_SHA:raise RuntimeError("core_drift")
 raw,norm,rows=load_bindings();core=CORE.inspect()
 return {"ok":True,"ordered_bindings":rows,"parent_bindings_sha256":"sha256:"+sha(PARENT_BINDINGS),"parent_target_binding_digest":raw["target_binding_digest"],"normalized_bindings_sha256":"sha256:"+sha(NORMALIZED),"normalized_target_binding_digest":norm["normalized_target_binding_digest"],"core_inspect":core,"mutation_performed":False}
def validate_authorization(a,c,q):
 contract=validate_contract(c);safe(a,0o600);auth=strict(a);schema=strict(R/"schemas/authorization.json");required=set(schema["required"])
 if set(auth)!=required or auth["approved"] is not True or auth["platform_permission_verified"] is not True:raise RuntimeError("authorization_shape")
 raw,norm,rows=load_bindings()
 runtime_paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_r1.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json"}
 expected={k:contract[k] for k in required if k not in {"approved","platform_permission_verified","approval_text_path","approval_text_sha256","contract_sha256","ordered_bindings",*runtime_paths}}
 for k,p in runtime_paths.items():safe(p,0o644);expected[k]="sha256:"+sha(p)
 expected.update({"contract_sha256":"sha256:"+sha(c),"ordered_bindings":rows})
 for k,v in expected.items():
  if auth[k]!=v:raise RuntimeError("binding:"+k)
 ap=Path(auth["approval_text_path"]);safe(ap,0o600);b=ap.read_bytes()
 if auth["approval_text_sha256"]!="sha256:"+hashlib.sha256(b).hexdigest():raise RuntimeError("approval_hash")
 literals=["platform_permission_verified=true",repr(rows)]+[str(v) for v in expected.values()]
 if any(x.encode() not in b for x in literals):raise RuntimeError("approval_literal")
 if Path(q).exists() or Path(q).is_symlink():raise RuntimeError("receipt_exists")
 return auth,contract
def apply(a,c,q):
 validate_authorization(a,c,q);old=CORE.validate_auth;CORE.validate_auth=lambda *_:(None,None)
 try:return CORE.apply(a,c,q)
 finally:CORE.validate_auth=old
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:o=inspect() if n.cmd=="inspect" else apply(n.authorization,n.contract,n.receipt)
 except Exception as e:print(json.dumps({"ok":False,"error_class":type(e).__name__},sort_keys=True));return 2
 print(json.dumps(o,sort_keys=True));return 0 if n.cmd=="inspect" or o.get("state")=="COMMITTED" and o.get("durable") else 5
if __name__=="__main__":raise SystemExit(main())
