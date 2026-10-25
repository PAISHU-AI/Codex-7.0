#!/usr/bin/env python3
"""Strict read-only lifecycle inspector; contains no apply or rollback path."""
import argparse,hashlib,json,os,re,stat
from pathlib import Path
R=Path(__file__).resolve().parent;CONTRACT=R/"LIFECYCLE-CONTRACT.json";TEST=None
SOURCES=["/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py","/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"]
TARGETS=["/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py","/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"]
CONTRACT_KEYS={"allowed_phases","apply_allowed","artifact_hashes","artifact_paths","audit_evidence","contract_digest","control_files","inspector_sha256","mutation_authority","read_only","receipt","receipt_write_allowed","result_schema_sha256","rollback_allowed","schema_version","service_mutation_allowed","source_set_digest","sources","target_binding_digest","target_write_allowed","targets"}
def cfg(k,d):return TEST.get(k,d) if TEST else d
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
def safe(p,mode,size=None):
 raw=str(p)
 if "\x00" in raw or not os.path.isabs(raw) or os.path.normpath(raw)!=raw or any(x in {"",".",".."} for x in raw.split("/")[1:]):raise RuntimeError("path_lexical")
 cur=Path("/")
 for part in Path(raw).parts[1:-1]:
  cur/=part
  if cur.is_symlink():raise RuntimeError("ancestor_symlink")
 s=os.lstat(p)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_file")
 if stat.S_IMODE(s.st_mode)!=mode:raise RuntimeError("mode")
 if size is not None and s.st_size!=size:raise RuntimeError("size")
 return s
def validate_schema(s,v):
 if not isinstance(v,dict) or set(s["required"])-set(v) or set(v)-set(s["properties"]):raise RuntimeError("result_schema_shape")
 for k,x in v.items():
  p=s["properties"][k]
  if p.get("type")=="string" and not isinstance(x,str):raise RuntimeError("result_schema_type")
  if p.get("type")=="boolean" and not isinstance(x,bool):raise RuntimeError("result_schema_type")
  if "const" in p and x!=p["const"]:raise RuntimeError("result_schema_const")
  if "enum" in p and x not in p["enum"]:raise RuntimeError("result_schema_enum")
def load_contract(path=CONTRACT):
 p=Path(cfg("contract",path));safe(p,0o644);c=strict(p);body={k:v for k,v in c.items() if k!="contract_digest"}
 if c.get("schema_version")!="paishu/r23-postapply-lifecycle-contract-v1" or c.get("contract_digest")!="sha256:"+hashlib.sha256(canon(body)).hexdigest():raise RuntimeError("contract_digest")
 if set(c)!=CONTRACT_KEYS:raise RuntimeError("contract_shape")
 if c["inspector_sha256"]!="sha256:"+sha(__file__) or c["result_schema_sha256"]!="sha256:"+sha(R/"schemas/lifecycle-result.json"):raise RuntimeError("contract_runtime_split")
 if [x["path"] for x in c["sources"]]!=cfg("expected_sources",SOURCES) or [x["path"] for x in c["targets"]]!=cfg("expected_targets",TARGETS):raise RuntimeError("contract_path_binding")
 for name,h in c["artifact_hashes"].items():
  p=Path(cfg("artifacts",{}).get(name,c["artifact_paths"][name]));safe(p,0o644)
  if "sha256:"+sha(p)!=h:raise RuntimeError("artifact_drift:"+name)
 for name,row in c["control_files"].items():
  p=Path(cfg("control_files",{}).get(name,row["path"]));safe(p,0o600,row["size"])
  if "sha256:"+sha(p)!=row["sha256"]:raise RuntimeError(name+"_hash")
  if name=="authorization" and len(strict(p))!=36:raise RuntimeError("authorization_shape")
 pp=Path(cfg("control_files",{}).get("portable_receipt",c["control_files"]["portable_receipt"]["path"]));pd=strict(pp);ps=pd.pop("seal")
 if ps!="sha256:"+hashlib.sha256(canon(pd)).hexdigest() or any((pd.get("state")!="COMMITTED",pd.get("terminal") is not True,pd.get("mutation_count")!=2,pd.get("durable") is not True,pd.get("exact2_parity") is not True)):raise RuntimeError("portable_receipt_state")
 return c
def receipt_ok(c):
 p=Path(cfg("receipt",c["receipt"]["path"]));safe(p,0o600,c["receipt"]["size"])
 if "sha256:"+sha(p)!=c["receipt"]["sha256"]:raise RuntimeError("receipt_hash")
 d=strict(p);seal=d.pop("seal")
 if seal!=c["receipt"]["seal"] or seal!="sha256:"+hashlib.sha256(canon(d)).hexdigest():raise RuntimeError("receipt_seal")
 required={"state":"COMMITTED","terminal":True,"mutation_count":2,"durable":True,"live_exact2_parity":True,"further_target_mutation_allowed":False}
 if any(d.get(k)!=v for k,v in required.items()):raise RuntimeError("receipt_state")
 if d.get("source_set_digest")!=c["source_set_digest"] or d.get("live_target_binding_digest")!=c["target_binding_digest"]:raise RuntimeError("receipt_binding")
 return True
def classify(c):
 post=True;pre=True
 for src,tgt in zip(c["sources"],c["targets"]):
  sp=Path(cfg("source_paths",{}).get(str(src["order"]),src["path"]));tp=Path(cfg("target_paths",{}).get(str(tgt["order"]),tgt["path"]));safe(sp,0o644,src["size"]);safe(tp,0o644)
  sh="sha256:"+sha(sp);th="sha256:"+sha(tp)
  if sh!=src["sha256"]:raise RuntimeError("source_drift")
  post=post and th==tgt["post_sha256"] and tp.stat().st_size==tgt["post_size"] and sp.read_bytes()==tp.read_bytes()
  pre=pre and th==tgt["pre_sha256"] and tp.stat().st_size==tgt["pre_size"]
 return pre,post
def inspect(phase):
 if phase not in {"preapply","postapply-settlement"}:raise RuntimeError("phase")
 try:
  c=load_contract();pre,post=classify(c);bound=receipt_ok(c)
  if phase=="preapply" and post and bound:d="ALREADY_APPLIED";ready=False;succ=False
  elif phase=="preapply" and pre and not Path(cfg("receipt",c["receipt"]["path"])).exists():d="PREAPPLY_READY";ready=True;succ=False;bound=False
  elif phase=="postapply-settlement" and post and bound:d="SETTLED";ready=False;succ=False
  else:d="MANUAL_CHECK";ready=False;succ=True
  out={"phase":phase,"disposition":d,"receipt_bound":bound,"exact2_parity":post,"ready_for_separately_authorized_apply":ready,"successor_required":succ,"rollback_required":False,"mutation_performed":False,"error_code":"none"}
 except Exception as e:
  out={"phase":phase,"disposition":"MANUAL_CHECK","receipt_bound":False,"exact2_parity":False,"ready_for_separately_authorized_apply":False,"successor_required":True,"rollback_required":False,"mutation_performed":False,"error_code":str(e).split(":",1)[0]}
 validate_schema(strict(R/"schemas/lifecycle-result.json"),out);return out
def main():
 p=argparse.ArgumentParser();p.add_argument("command",choices=["inspect","evaluate"]);p.add_argument("--phase",required=True,choices=["preapply","postapply-settlement"]);n=p.parse_args();print(json.dumps(inspect(n.phase),sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
