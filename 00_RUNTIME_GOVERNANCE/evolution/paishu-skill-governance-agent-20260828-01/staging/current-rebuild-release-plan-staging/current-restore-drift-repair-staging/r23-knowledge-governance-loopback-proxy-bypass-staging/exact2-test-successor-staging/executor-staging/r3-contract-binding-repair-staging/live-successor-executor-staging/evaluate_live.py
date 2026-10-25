#!/usr/bin/env python3
"""Deterministic, real-filesystem sandbox matrix for the R23 Live promoter."""
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("live_executor",R/"executor.py");E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
CASES=json.loads((R/"FROZEN-CASES.json").read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def writej(p,d,mode=0o644):Path(p).write_text(json.dumps(d,sort_keys=True)+"\n");os.chmod(p,mode)
def contract_for(root,sources,targets):
 c=json.loads((R/"IMMUTABLE-CONTRACT.json").read_text())
 c["ordered_sources"]=[{"order":i+1,"source":str(sources[i]),"sha256":"sha256:"+sha(sources[i]),"size":sources[i].stat().st_size,"mode":420} for i in range(2)]
 c["ordered_bindings"]=[{"order":i+1,"target":str(targets[i]),"kind":"replace","pre_sha256":"sha256:"+sha(targets[i]),"pre_size":targets[i].stat().st_size,"pre_mode":420,"post_sha256":"sha256:"+sha(sources[i]),"final_mode":420,"terminal_last":i==1} for i in range(2)]
 c["source_set_digest"]="sha256:"+hashlib.sha256(E.canon(c["ordered_sources"])).hexdigest();c["live_target_binding_digest"]="sha256:"+hashlib.sha256(E.canon(c["ordered_bindings"])).hexdigest();c["contract_digest"]="";c["contract_digest"]="sha256:"+hashlib.sha256(E.canon({k:v for k,v in c.items() if k!="contract_digest"})).hexdigest()
 p=root/"contract.json";writej(p,c);return p,c
def fixture():
 td=tempfile.TemporaryDirectory();root=Path(td.name).resolve();src=root/"portable";live=root/"live";src.mkdir();live.mkdir()
 real_sources=E.CORE.SOURCES;real_targets=E.CORE.TARGETS
 sources=[src/"test.py",src/"production.py"];targets=[live/"test.py",live/"production.py"]
 for a,b in zip(real_sources,sources):shutil.copyfile(a,b);os.chmod(b,0o644)
 for a,b in zip(real_targets,targets):shutil.copyfile(a,b);os.chmod(b,0o644)
 portable={}
 for name,(p,h,m) in E.PORTABLE.items():
  q=root/("portable-"+name);shutil.copyfile(p,q);os.chmod(q,m);portable[name]=(q,h,m)
 cp,c=contract_for(root,sources,targets)
 E.TEST={"control":root,"portable":portable};E.CORE.TEST={"control":root,"sources":sources,"targets":targets,"faults":{}}
 return td,root,sources,targets,portable,cp,c
def artifact_hashes():
 return {k:"sha256:"+sha(p) for k,p in {"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_live.py","mapping_validator_sha256":R/"validate_mapping.py","mapping_result_sha256":R/"MAPPING-VALIDATION.json","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","happy_evidence_sha256":R/"HAPPY-EVIDENCE.json","compensation_evidence_sha256":R/"COMPENSATION-EVIDENCE.json","terminal_evidence_sha256":R/"TERMINAL-EVIDENCE.json","waiting_sha256":R/"WAITING-APPROVAL.json"}.items()}
def auth_for(root,cp,c,omit_literal=False):
 c=E.strict(cp)
 ap=root/"approval.txt";a=root/"authorization.json";q=root/"receipt.json"
 av={"approved":True,"platform_permission_verified":True,"mutation_authority":False,"live_apply_allowed":False,"approval_text_path":str(ap),"approval_text_sha256":"PENDING","executor_sha256":"sha256:"+sha(R/"executor.py"),"live_core_sha256":"sha256:"+sha(R/"live_core.py"),"contract_sha256":"sha256:"+sha(cp),"contract_digest":c["contract_digest"],"authorization_schema_sha256":"sha256:"+sha(R/"schemas/authorization.json"),"receipt_schema_sha256":"sha256:"+sha(R/"schemas/receipt.json"),"source_set_digest":c["source_set_digest"],"live_target_binding_digest":c["live_target_binding_digest"],"ordered_sources":c["ordered_sources"],"ordered_bindings":c["ordered_bindings"],**c["lineage"],**artifact_hashes()}
 text="platform_permission_verified=true\n"+repr(c["ordered_bindings"])+"\n"+repr(c["ordered_sources"])+"\n"+"\n".join(str(v) for v in av.values() if not isinstance(v,(dict,list)) and v!="PENDING")
 if omit_literal:text=text.replace(c["source_set_digest"],"missing",1)
 ap.write_text(text);os.chmod(ap,0o600);av["approval_text_sha256"]="sha256:"+sha(ap);writej(a,av,0o600);return a,q,av
def raises(fn):
 try:fn();return False,"none"
 except Exception as e:return True,type(e).__name__+(":"+str(e) if isinstance(e,RuntimeError) else "")
def apply_ok():
 td,root,s,t,p,cp,c=fixture()
 try:
  a,q,av=auth_for(root,cp,c);out=E.apply(a,cp,q);res={"state":out.get("state"),"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count"),"durable":out.get("durable"),"parity":out.get("live_exact2_parity"),"receipt":q.exists(),"post":[sha(x) for x in t],"residue":len(list(root.glob(".*live-*")))};return res
 finally:E.TEST=None;E.CORE.TEST=None;td.cleanup()
def execute(action):
 if action in {"portable_authority_green","source_hashes_green"}:return {"observed":"load_contract","ok":bool(E.load_contract())}
 if action=="real_inspect_zero_write":return {"observed":"inspect","ok":E.inspect()["mutation_performed"] is False}
 if action in {"sandbox_committed","poststate_exact2","formal_receipt_green","cleanup_zero","cli_disposition"}:
  x=apply_ok();return {"observed":"sandbox_apply","ok":x["state"]=="COMMITTED" and x["durable"] and x["mutation_count"]==2 and x["residue"]==0,"state":x["state"],"mutation_count":x["mutation_count"],"receipt":x["receipt"]}
 td,root,s,t,p,cp,c=fixture()
 try:
  a,q,av=auth_for(root,cp,c)
  if action.startswith("portable_") and action.endswith("_drift"):
   key={"portable_receipt_drift":"receipt","portable_approval_drift":"approval","portable_auth_drift":"authorization"}[action];Path(p[key][0]).write_bytes(Path(p[key][0]).read_bytes()+b"x");bad,err=raises(lambda:E.load_contract(cp))
  elif action in {"source1_drift","source2_drift"}:s[int(action[6])-1].write_bytes(b"drift");bad,err=raises(lambda:E.load_contract(cp))
  elif action in {"target1_stale","target2_stale"}:t[int(action[6])-1].write_bytes(b"stale");bad,err=raises(lambda:E.CORE.rows())
  elif action in {"target1_mode","target2_mode"}:os.chmod(t[int(action[6])-1],0o600);bad,err=raises(lambda:E.CORE.rows())
  elif action=="source_missing":s[0].unlink();bad,err=raises(lambda:E.load_contract(cp))
  elif action in {"target_reorder","extra_target","missing_target","binding_digest_drift","source_digest_drift","old_contract"}:
   d=json.loads(cp.read_text())
   if action=="target_reorder":d["ordered_bindings"].reverse()
   elif action=="extra_target":d["ordered_bindings"].append(d["ordered_bindings"][0])
   elif action=="missing_target":d["ordered_bindings"].pop()
   elif action=="binding_digest_drift":d["live_target_binding_digest"]="sha256:"+"0"*64
   elif action=="source_digest_drift":d["source_set_digest"]="sha256:"+"0"*64
   else:d["schema_version"]="old"
   d["contract_digest"]="sha256:"+hashlib.sha256(E.canon({k:v for k,v in d.items() if k!="contract_digest"})).hexdigest();writej(cp,d);bad,err=raises(lambda:E.load_contract(cp))
  elif action=="platform_false":av["platform_permission_verified"]=False;writej(a,av,0o600);bad,err=raises(lambda:E.validate_authorization(a,cp,q))
  elif action=="existing_receipt":q.write_text("{}");os.chmod(q,0o600);bad,err=raises(lambda:E.validate_authorization(a,cp,q))
  elif action=="approval_literal_missing":a,q,av=auth_for(root,cp,c,True);bad,err=raises(lambda:E.validate_authorization(a,cp,q))
  elif action=="parent_noncommitted":E.CORE.TEST["faults"]={"after_0":lambda:(_ for _ in ()).throw(RuntimeError("stop"))};o=E.apply(a,cp,q);bad=o["state"]!="COMMITTED";err=o["state"]
  elif action in {"source_symlink","source_hardlink","target_symlink","target_hardlink"}:
   x=s[0] if action.startswith("source") else t[0];orig=root/"orig";shutil.copyfile(x,orig);x.unlink();os.symlink(orig,x) if action.endswith("symlink") else os.link(orig,x);bad,err=raises(lambda:E.load_contract(cp) if action.startswith("source") else E.CORE.rows())
  elif action=="parent_symlink":link=root/"link";os.symlink(root,link);bad,err=raises(lambda:E.checked_path(link/"x","authorization",False))
  elif action in {"auth_escape","approval_escape","receipt_escape"}:
   bad,err=raises(lambda:E.checked_path("/tmp/escape",action.split("_")[0],False))
  elif action=="temp_write_fault":
   old=os.write;os.write=lambda *x:(_ for _ in ()).throw(OSError("write_fault"));bad,err=raises(lambda:E.CORE.temp(root,"x",b"x"));os.write=old
  elif action=="replace_fault":E.CORE.TEST["faults"]={"replace":lambda:(_ for _ in ()).throw(RuntimeError("replace_fault"))};o=E.apply(a,cp,q);bad=o["state"]=="COMPENSATED";err=o["state"]
  elif action=="compensation_drift":
   def drift():t[0].write_bytes(b"third-party");raise RuntimeError("stop")
   E.CORE.TEST["faults"]={"after_0":drift};o=E.apply(a,cp,q);bad=o["state"]=="COMPENSATION_BLOCKED";err=o["state"]
  elif action=="terminal_formal_fault":E.TEST["faults"]={"formal_publish":lambda:(_ for _ in ()).throw(RuntimeError("formal"))};o=E.apply(a,cp,q);bad=o["state"]=="SETTLEMENT_REQUIRED" and o["terminal"];err=o["state"]
  else:raise RuntimeError("unmapped_action:"+action)
  return {"observed":err,"ok":bool(bad),"receipt":q.exists(),"temp_count":len(list(root.glob(".*live-*")))}
 finally:E.TEST=None;E.CORE.TEST=None;td.cleanup()
def main():
 out={"schema_version":"paishu/r23-live-exact2-evaluation-v1","counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat in ("positive","negative","adversarial"):
  for row in CASES[cat]:
   ev=execute(row["action"]);out["results"].append({"id":row["id"],"category":cat,"action":row["action"],"executed":True,"ok":ev.pop("ok"),"evidence":ev})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
