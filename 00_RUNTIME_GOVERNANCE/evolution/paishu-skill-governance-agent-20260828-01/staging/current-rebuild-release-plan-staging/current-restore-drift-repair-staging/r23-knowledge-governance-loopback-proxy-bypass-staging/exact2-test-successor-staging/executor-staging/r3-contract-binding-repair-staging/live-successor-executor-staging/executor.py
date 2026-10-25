#!/usr/bin/env python3
"""One-time R23 ordered exact2 Live successor promoter."""
import argparse,hashlib,importlib.util,json,os,re,stat
from pathlib import Path
R=Path(__file__).resolve().parent;CONTRACT=R/"IMMUTABLE-CONTRACT.json";CORE_PATH=R/"live_core.py";TEST=None
spec=importlib.util.spec_from_file_location("r23_live_core",CORE_PATH);CORE=importlib.util.module_from_spec(spec);spec.loader.exec_module(CORE)
PORTABLE={"approval":(R.parent/"R23-R3R1-EXACT2-APPLY-APPROVAL.txt","9bdc3241ebd828ce22618c26370e9526eee46c520f25e913316ba5355d797d8b",0o600),"authorization":(R.parent/"R23-R3R1-EXACT2-APPLY-AUTHORIZATION.json","f1181fefeea12ecaaf767515f1fa830c2db201c9b67b8b9e317342632b93fc46",0o600),"receipt":(R.parent/"R23-R3R1-EXACT2-APPLY-RECEIPT.json","bce5914397dfd8bcfc6cb103a630f3f8852e397575b55b70477797d31640e804",0o600)}
SCHEMA_VERSION="paishu/r23-live-exact2-contract-v1";RECEIPT_VERSION="paishu/r23-live-exact2-receipt-v1"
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
 raw=str(value)
 if "\x00" in raw or not os.path.isabs(raw):raise RuntimeError(kind+"_absolute")
 if any(x in {"",".",".."} for x in raw.split("/")[1:]) or os.path.normpath(raw)!=raw:raise RuntimeError(kind+"_lexical")
 p=Path(raw);root=control()
 try:p.relative_to(root)
 except ValueError:raise RuntimeError(kind+"_control_root")
 cur=root
 for part in p.relative_to(root).parts[:-1]:
  cur/=part
  if cur.is_symlink():raise RuntimeError(kind+"_ancestor_symlink")
 if exists:safe(p,mode)
 elif p.exists() or p.is_symlink():raise RuntimeError(kind+"_exists")
 return p
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def validate_schema(s,v):
 t=s.get("type")
 if t=="object":
  if not isinstance(v,dict):raise RuntimeError("schema_type")
  if set(s.get("required",[]))-set(v):raise RuntimeError("schema_missing")
  if s.get("additionalProperties") is False and set(v)-set(s.get("properties",{})):raise RuntimeError("schema_extra")
  for k,x in v.items():
   if k in s.get("properties",{}):validate_schema(s["properties"][k],x)
 elif t=="array":
  if not isinstance(v,list) or not s.get("minItems",0)<=len(v)<=s.get("maxItems",10**9):raise RuntimeError("schema_array")
  for x in v:validate_schema(s.get("items",{}),x)
 elif t=="string" and not isinstance(v,str):raise RuntimeError("schema_type")
 elif t=="boolean" and not isinstance(v,bool):raise RuntimeError("schema_type")
 elif t=="integer" and (not isinstance(v,int) or isinstance(v,bool)):raise RuntimeError("schema_type")
 if "const" in s and v!=s["const"]:raise RuntimeError("schema_const")
 if "enum" in s and v not in s["enum"]:raise RuntimeError("schema_enum")
 if "pattern" in s and not re.fullmatch(s["pattern"],v):raise RuntimeError("schema_pattern")
def portable_paths():return cfg("portable",PORTABLE)
def load_contract(path=CONTRACT):
 p=checked_path(path,"contract",True,0o644);c=strict(p);body={k:v for k,v in c.items() if k!="contract_digest"}
 if c.get("schema_version")!=SCHEMA_VERSION or c.get("contract_digest")!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("contract_digest")
 expected={"executor_sha256":"sha256:"+sha(__file__),"live_core_sha256":"sha256:"+sha(CORE_PATH),"authorization_schema_sha256":"sha256:"+sha(R/"schemas/authorization.json"),"receipt_schema_sha256":"sha256:"+sha(R/"schemas/receipt.json")}
 for k,v in expected.items():
  if c.get(k)!=v:raise RuntimeError("contract_runtime_binding:"+k)
 for name,(p0,h,m) in portable_paths().items():
  p0=Path(p0);safe(p0,m)
  if sha(p0)!=h or c["portable_authority"][name+"_sha256"]!="sha256:"+h:raise RuntimeError("portable_authority:"+name)
 receipt=strict(Path(portable_paths()["receipt"][0]));seal=receipt.pop("seal")
 if seal!="sha256:"+hashlib.sha256(canon(receipt)).hexdigest() or any((receipt.get("state")!="COMMITTED",receipt.get("terminal") is not True,receipt.get("mutation_count")!=2,receipt.get("durable") is not True,receipt.get("exact2_parity") is not True)):raise RuntimeError("portable_receipt_state")
 for row in c["ordered_sources"]:
  p0=Path(row["source"]);safe(p0,row["mode"])
  if "sha256:"+sha(p0)!=row["sha256"]:raise RuntimeError("source_drift")
 if c["source_set_digest"]!="sha256:"+hashlib.sha256(canon(c["ordered_sources"])).hexdigest():raise RuntimeError("source_set_digest")
 if c["live_target_binding_digest"]!="sha256:"+hashlib.sha256(canon(c["ordered_bindings"])).hexdigest():raise RuntimeError("target_binding_digest")
 return c
def inspect():
 c=load_contract();core=CORE.inspect()
 if core["bindings"]!=c["ordered_bindings"] or core["target_binding_digest"]!=c["live_target_binding_digest"] or core["source_set_digest"]!=c["source_set_digest"]:raise RuntimeError("inspect_binding_split")
 return {"ok":True,"target_count":2,"prestate_verified":len(core["bindings"]),"ordered_bindings":c["ordered_bindings"],"source_set_digest":c["source_set_digest"],"live_target_binding_digest":c["live_target_binding_digest"],"portable_authority_verified":True,"terminal_index":1,"mutation_performed":False}
def validate_authorization(a,c,q):
 a=checked_path(a,"authorization",True,0o600);c=checked_path(c,"contract",True,0o644);q=checked_path(q,"receipt",False)
 cv=load_contract(c);av=strict(a);schema=strict(R/"schemas/authorization.json");validate_schema(schema,av)
 if set(av)!=set(schema["required"]) or av["approved"] is not True or av["platform_permission_verified"] is not True:raise RuntimeError("authorization_shape")
 ap=checked_path(av["approval_text_path"],"approval",True,0o600);raw=ap.read_bytes()
 if av["approval_text_sha256"]!="sha256:"+hashlib.sha256(raw).hexdigest():raise RuntimeError("approval_hash")
 expected={"executor_sha256":"sha256:"+sha(__file__),"live_core_sha256":"sha256:"+sha(CORE_PATH),"contract_sha256":"sha256:"+sha(c),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":"sha256:"+sha(R/"schemas/authorization.json"),"receipt_schema_sha256":"sha256:"+sha(R/"schemas/receipt.json"),"source_set_digest":cv["source_set_digest"],"live_target_binding_digest":cv["live_target_binding_digest"],"ordered_sources":cv["ordered_sources"],"ordered_bindings":cv["ordered_bindings"]}
 paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_live.py","mapping_validator_sha256":R/"validate_mapping.py","mapping_result_sha256":R/"MAPPING-VALIDATION.json","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","happy_evidence_sha256":R/"HAPPY-EVIDENCE.json","compensation_evidence_sha256":R/"COMPENSATION-EVIDENCE.json","terminal_evidence_sha256":R/"TERMINAL-EVIDENCE.json","waiting_sha256":R/"WAITING-APPROVAL.json"}
 for k,p in paths.items():safe(p,0o644);expected[k]="sha256:"+sha(p)
 expected.update(cv["lineage"])
 for k,v in expected.items():
  if av.get(k)!=v:raise RuntimeError("binding:"+k)
 literals=["platform_permission_verified=true",repr(cv["ordered_bindings"]),repr(cv["ordered_sources"])]+[str(v) for v in expected.values() if not isinstance(v,(dict,list))]
 if any(x.encode() not in raw for x in literals):raise RuntimeError("approval_literal")
 return av,cv,q
def verify_formal(d,cv):
 validate_schema(strict(R/"schemas/receipt.json"),d);seal=d["seal"];body={k:v for k,v in d.items() if k!="seal"}
 if seal!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("formal_seal")
 expected=[{"order":r["order"],"target":r["target"],"post_sha256":r["post_sha256"],"final_mode":r["final_mode"]} for r in cv["ordered_bindings"]]
 if d["ordered_poststate"]!=expected:raise RuntimeError("formal_poststate")
def cleanup_internal(p,expected_hash):
 p=Path(p)
 if p.parent!=control() or ".live-core-" not in p.name:raise RuntimeError("internal_cleanup_path")
 safe(p,0o600)
 if "sha256:"+sha(p)!=expected_hash:raise RuntimeError("internal_cleanup_hash")
 fault("internal_cleanup");os.unlink(p);fsync_dir(p.parent)
def publish(q,body,cv):
 body=dict(body);body["seal"]="sha256:"+hashlib.sha256(canon(body)).hexdigest();data=json.dumps(body,sort_keys=True).encode()+b"\n";tmp=q.parent/("."+q.name+f".live-formal-{os.getpid()}")
 try:
  fault("formal_open");fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  try:
   off=0
   while off<len(data):
    fault("formal_write");n=os.write(fd,data[off:])
    if n<=0:raise RuntimeError("short_write")
    off+=n
   fault("formal_file_fsync");os.fsync(fd)
  finally:os.close(fd)
  fault("formal_temp_readback");verify_formal(strict(tmp),cv);fault("formal_publish");os.link(tmp,q);os.unlink(tmp);fault("formal_dir_fsync");fsync_dir(q.parent);fault("formal_final_readback");safe(q,0o600);d=strict(q);verify_formal(d,cv);return d
 except Exception:
  if tmp.exists() or tmp.is_symlink():
   s=safe(tmp,0o600)
   if ".live-formal-" not in tmp.name:raise RuntimeError("formal_temp_cleanup_blocked")
   os.unlink(tmp);fsync_dir(tmp.parent)
  raise
def apply(a,c,q):
 av,cv,q=validate_authorization(a,c,q);internal=q.parent/("."+q.name+f".live-core-{os.getpid()}")
 old=CORE.validate_auth;CORE.validate_auth=lambda *_:(None,{})
 try:parent=CORE.apply(a,c,internal)
 finally:CORE.validate_auth=old
 state=parent.get("state","REJECTED");terminal=bool(parent.get("terminal"));mut=parent.get("mutation_count",0)
 if state!="COMMITTED" or not terminal or parent.get("durable") is not True:
  if internal.exists():
   try:cleanup_internal(internal,"sha256:"+sha(internal))
   except Exception:return {**parent,"state":"COMPENSATION_BLOCKED" if not terminal else "SETTLEMENT_REQUIRED","durable":False,"further_target_mutation_allowed":False}
  return {**parent,"further_target_mutation_allowed":False}
 parent_hash="sha256:"+sha(internal);pdata=strict(internal);seal=pdata.pop("seal")
 if seal!="sha256:"+hashlib.sha256(canon(pdata)).hexdigest():return {"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":mut,"durable":False,"further_target_mutation_allowed":False,"error_class":"parent_receipt_seal"}
 post=[]
 for row in cv["ordered_bindings"]:
  p=Path(row["target"]);safe(p,row["final_mode"])
  if "sha256:"+sha(p)!=row["post_sha256"]:return {"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":mut,"durable":False,"further_target_mutation_allowed":False,"error_class":"postterminal_drift"}
  post.append({"order":row["order"],"target":row["target"],"post_sha256":row["post_sha256"],"final_mode":row["final_mode"]})
 try:cleanup_internal(internal,parent_hash)
 except Exception:return {"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":mut,"durable":False,"further_target_mutation_allowed":False,"error_class":"internal_cleanup_blocked"}
 body={"schema_version":RECEIPT_VERSION,"state":"COMMITTED","terminal":True,"mutation_count":2,"further_target_mutation_allowed":False,"durable":True,"live_exact2_parity":True,"portable_source_receipt_sha256":cv["portable_authority"]["receipt_sha256"],"source_set_digest":cv["source_set_digest"],"live_target_binding_digest":cv["live_target_binding_digest"],"ordered_poststate":post,"parent_core_receipt_verified":True,"parent_core_receipt_sha256":parent_hash,"executor_sha256":"sha256:"+sha(__file__),"contract_sha256":"sha256:"+sha(c),"contract_digest":cv["contract_digest"],"receipt_schema_sha256":"sha256:"+sha(R/"schemas/receipt.json")}
 try:return publish(q,body,cv)
 except Exception as e:return {"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":2,"durable":False,"live_exact2_parity":True,"further_target_mutation_allowed":False,"error_class":type(e).__name__}
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:o=inspect() if n.cmd=="inspect" else apply(n.authorization,n.contract,n.receipt)
 except Exception as e:print(json.dumps({"ok":False,"error_class":type(e).__name__},sort_keys=True));return 2
 print(json.dumps(o,sort_keys=True));return 0 if n.cmd=="inspect" or o.get("state")=="COMMITTED" and o.get("durable") else 5
if __name__=="__main__":raise SystemExit(main())
