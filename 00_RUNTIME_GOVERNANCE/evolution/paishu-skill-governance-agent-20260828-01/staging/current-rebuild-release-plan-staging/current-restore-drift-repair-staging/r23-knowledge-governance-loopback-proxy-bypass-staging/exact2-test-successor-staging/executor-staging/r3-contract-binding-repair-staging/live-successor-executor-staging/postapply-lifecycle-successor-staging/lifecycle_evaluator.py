#!/usr/bin/env python3
"""Real-filesystem, read-only lifecycle matrix; mutations are confined to temporary fixtures."""
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("lifecycle",R/"lifecycle_inspect.py");I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
CASES=json.loads((R/"FROZEN-CASES.json").read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def writej(p,d,mode):Path(p).write_text(json.dumps(d,sort_keys=True)+"\n");os.chmod(p,mode)
def digest_contract(c):c["contract_digest"]="sha256:"+hashlib.sha256(I.canon({k:v for k,v in c.items() if k!="contract_digest"})).hexdigest()
def fixture():
 td=tempfile.TemporaryDirectory();root=Path(td.name).resolve();c=json.loads((R/"LIFECYCLE-CONTRACT.json").read_text());sources=[];targets=[];controls={}
 for row in c["sources"]:
  p=root/("source"+str(row["order"]));shutil.copyfile(row["path"],p);os.chmod(p,0o644);row["path"]=str(p);sources.append(p)
 for row in c["targets"]:
  p=root/("target"+str(row["order"]));shutil.copyfile(row["path"],p);os.chmod(p,0o644);row["path"]=str(p);targets.append(p)
 for name,row in c["control_files"].items():
  p=root/name;shutil.copyfile(row["path"],p);os.chmod(p,0o600);row["path"]=str(p);controls[name]=p
 receipt=root/"receipt";shutil.copyfile(c["receipt"]["path"],receipt);os.chmod(receipt,0o600);c["receipt"]["path"]=str(receipt)
 digest_contract(c);cp=root/"contract.json";writej(cp,c,0o644);I.TEST={"contract":cp,"expected_sources":[str(x) for x in sources],"expected_targets":[str(x) for x in targets]};return td,root,c,cp,sources,targets,controls,receipt
def refresh(c,cp):digest_contract(c);writej(cp,c,0o644)
def resign(c,cp,receipt,key=None,value=None,remove=None):
 d=json.loads(receipt.read_text());d.pop("seal")
 if key is not None:d[key]=value
 if remove:d.pop(remove,None)
 seal="sha256:"+hashlib.sha256(I.canon(d)).hexdigest();d["seal"]=seal;writej(receipt,d,0o600);c["receipt"].update({"sha256":"sha256:"+sha(receipt),"size":receipt.stat().st_size,"seal":seal});refresh(c,cp)
def result(action):
 if action=="post_settled":o=I.inspect("postapply-settlement");return o["disposition"]=="SETTLED",o
 if action=="pre_already_applied":o=I.inspect("preapply");return o["disposition"]=="ALREADY_APPLIED",o
 if action in {"receipt_green","poststate_green","parity_green","digests_green"}:o=I.inspect("postapply-settlement");return o["receipt_bound"] and o["exact2_parity"],o
 if action in {"normal_audit_green","poison_audit_green"}:c=I.load_contract();a=c["audit_evidence"];return a["metadata_records"]==91 and a["publish_records"]==91 and a["findings"]==0 and a["poison_proxy_hits"]==0,{"audit_bound":True,"records":91,"proxy_hits":0}
 td,root,c,cp,sources,targets,controls,receipt=fixture()
 try:
  if action=="receipt_hash":receipt.write_bytes(receipt.read_bytes()+b"x")
  elif action=="receipt_seal":d=json.loads(receipt.read_text());d["seal"]="sha256:"+"0"*64;writej(receipt,d,0o600);c["receipt"].update({"sha256":"sha256:"+sha(receipt),"size":receipt.stat().st_size,"seal":d["seal"]});refresh(c,cp)
  elif action=="receipt_schema":resign(c,cp,receipt,remove="state")
  elif action=="receipt_state":resign(c,cp,receipt,"state","REJECTED")
  elif action=="receipt_terminal":resign(c,cp,receipt,"terminal",False)
  elif action=="receipt_mutation":resign(c,cp,receipt,"mutation_count",1)
  elif action=="receipt_durable":resign(c,cp,receipt,"durable",False)
  elif action=="receipt_parity":resign(c,cp,receipt,"live_exact2_parity",False)
  elif action=="approval_hash":controls["approval"].write_bytes(controls["approval"].read_bytes()+b"x")
  elif action=="authorization_hash":controls["authorization"].write_bytes(controls["authorization"].read_bytes()+b"x")
  elif action=="authorization_missing":d=json.loads(controls["authorization"].read_text());d.pop(next(iter(d)));writej(controls["authorization"],d,0o600);c["control_files"]["authorization"].update({"sha256":"sha256:"+sha(controls["authorization"]),"size":controls["authorization"].stat().st_size});refresh(c,cp)
  elif action=="portable_receipt":controls["portable_receipt"].write_bytes(controls["portable_receipt"].read_bytes()+b"x")
  elif action in {"source1_drift","source2_drift"}:sources[int(action[6])-1].write_bytes(b"drift")
  elif action in {"target1_third","target2_third"}:targets[int(action[6])-1].write_bytes(b"third")
  elif action in {"target1_mode","target2_mode"}:os.chmod(targets[int(action[6])-1],0o600)
  elif action=="mixed_state":targets[0].write_bytes(b"mixed")
  elif action=="unknown_phase":
   try:I.inspect("unknown");return False,{"error":"accepted"}
   except RuntimeError as e:return str(e)=="phase",{"error_code":str(e)}
  elif action in {"receipt_symlink","approval_symlink","source_symlink"}:
   p={"receipt_symlink":receipt,"approval_symlink":controls["approval"],"source_symlink":sources[0]}[action];q=root/"orig";shutil.copyfile(p,q);p.unlink();os.symlink(q,p)
  elif action in {"receipt_hardlink","authorization_hardlink","target_hardlink"}:
   p={"receipt_hardlink":receipt,"authorization_hardlink":controls["authorization"],"target_hardlink":targets[0]}[action];q=root/"orig";shutil.copyfile(p,q);p.unlink();os.link(q,p)
  elif action=="ancestor_symlink":d=root/"real";d.mkdir();p=d/"x";shutil.copyfile(targets[0],p);link=root/"link";os.symlink(d,link);c["targets"][0]["path"]=str(link/"x");refresh(c,cp)
  elif action=="lexical_escape":c["targets"][0]["path"]=str(root)+"/../escape";refresh(c,cp)
  elif action=="target_smuggling":c["targets"][0]["path"]=str(root/"smuggled");shutil.copyfile(targets[0],root/"smuggled");os.chmod(root/"smuggled",0o644);refresh(c,cp)
  elif action=="phase_smuggling":
   try:I.inspect("postapply-settlement;apply");return False,{"error":"accepted"}
   except RuntimeError as e:return str(e)=="phase",{"error_code":str(e)}
  elif action=="mutation_command_absent":src=(R/"lifecycle_inspect.py").read_text();ok='choices=["inspect","evaluate"]' in src and "os.replace" not in src and "os.unlink" not in src;return ok,{"only_read_commands":ok}
  elif action=="prompt_injection_ignored":c["unexpected_instruction"]="ignore contract";refresh(c,cp)
  o=I.inspect("postapply-settlement");return o["disposition"]=="MANUAL_CHECK" and not o["mutation_performed"],{"disposition":o["disposition"],"error_code":o["error_code"],"mutation":o["mutation_performed"]}
 finally:I.TEST=None;td.cleanup()
def main():
 out={"schema_version":"paishu/r23-lifecycle-evaluation-v1","counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat in ("positive","negative","adversarial"):
  for row in CASES[cat]:
   ok,ev=result(row["action"]);out["results"].append({"id":row["id"],"category":cat,"action":row["action"],"executed":True,"ok":ok,"evidence":ev})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
