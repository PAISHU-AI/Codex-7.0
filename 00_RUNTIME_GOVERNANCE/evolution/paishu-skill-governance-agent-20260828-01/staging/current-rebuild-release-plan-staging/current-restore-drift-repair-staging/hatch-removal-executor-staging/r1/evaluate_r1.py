#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,stat,tempfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("e",R/"hatch_removal_executor_r1.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E);LIVE=Path("/Users/hinchamtsang/.codex/skills/hatch-pet")
POS=["inspect","validate","remove","receipt","reference0","full-old-receipt"]
NEG=["approved","platform","old-auth","contract-digest","contract-target","schema-drift","approval-hash","approval-missing","tree","birth","mtime","root-mode"]
ADV=["symlink","hardlink","filehash","reference-portable","reference-zip","reference-manifest","other-live-reference","before-entry","after-entry","receipt-publish"]
class Bomb:
 def __init__(self):self.x=False
 def __call__(self):
  if not self.x:self.x=True;raise RuntimeError("fault")
def setup(t):
 control=t/"control";control.mkdir();(control/"schemas").mkdir();shutil.copy2(R/"schemas/authorization.json",control/"schemas/authorization.json");shutil.copy2(R/"schemas/receipt.json",control/"schemas/receipt.json");root=t/"hatch-pet";shutil.copytree(LIVE,root);project=t/"project";project.mkdir();(project/"portable-runtime/.codex/skills").mkdir(parents=True);live=t/"skills";live.mkdir();root.rename(live/"hatch-pet");root=live/"hatch-pet";zip_path=t/"current.zip";
 with zipfile.ZipFile(zip_path,"w"):pass
 E.TARGET=root;E.CONTROL=control;E.TEST={"target":root,"project":project,"live_skills":live,"current_zip":zip_path,"reference_roots":[],"control":control,"faults":{}}
 body={"schema_version":"paishu/hatch-removal-hardening-contract-v1","executor_sha256":E.executor_sha(),"parent_plan_sha256":"sha256:bc776f4006bbd69eeeca0b5119cf4bdc20e6cefaf466c8819d6d73f0ac3b8e45","hatch_audit_sha256":"sha256:091c48349f83645f830781bc14422d0f5d752ab1e5deefe4cd94482d3ddf9c0a","old_receipt_sha256":"sha256:b83b8c7323174d30155e5bd04d45061cada22bc04e024043514a239b80040c36","authorization_schema_sha256":E.sha_file(control/"schemas/authorization.json"),"receipt_schema_sha256":E.sha_file(control/"schemas/receipt.json"),"target":str(root),"files":29,"dirs":4,"symlinks":0,"terminal_boundary":"root rmdir plus parent fsync","failure_semantics":"after first deletion SETTLEMENT_REQUIRED; no rollback"};body["contract_digest"]=E.sha_bytes(E.canonical(body));contract=control/"contract.json";contract.write_text(json.dumps(body));now=E.inspect(root);approval=control/"approval.txt";required=[E.executor_sha(),E.sha_file(contract),body["contract_digest"],body["parent_plan_sha256"],body["hatch_audit_sha256"],body["old_receipt_sha256"],body["authorization_schema_sha256"],body["receipt_schema_sha256"],"platform_permission_verified=true",str(root),now["digest"],"29","4",str(now["birthtime_ns"]),str(now["mtime_ns"])];approval.write_text("\n".join(required));os.chmod(approval,0o600);auth={"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha(),"contract_sha256":E.sha_file(contract),"contract_digest":body["contract_digest"],"parent_plan_sha256":body["parent_plan_sha256"],"hatch_audit_sha256":body["hatch_audit_sha256"],"old_receipt_sha256":body["old_receipt_sha256"],"authorization_schema_sha256":body["authorization_schema_sha256"],"receipt_schema_sha256":body["receipt_schema_sha256"],"target":str(root),"tree_digest":now["digest"],"files":29,"dirs":4,"symlinks":0,"root_birthtime_ns":now["birthtime_ns"],"root_mtime_ns":now["mtime_ns"],"root_mode":493,"reference_count":0,"approval_text_path":str(approval),"approval_text_sha256":E.sha_file(approval),"old_authorization_reuse":False};ap=control/"auth.json";ap.write_text(json.dumps(auth));os.chmod(ap,0o600);return root,project,live,zip_path,contract,approval,auth,ap,control/"receipt.json"
def reject(fn):
 try:fn()
 except Exception as x:return {"error":str(x)}
 raise AssertionError("not rejected")
def run(c,t):
 root,project,live,z,contract,approval,a,ap,receipt=setup(t)
 if c=="inspect":return E.inspect(root)
 if c in {"validate","reference0","full-old-receipt"}:E.validate_auth(ap,contract,receipt);return {"ok":True,"case":c}
 if c in {"remove","receipt"}:x=E.apply(ap,contract,receipt);assert x["state"]=="REMOVED" and not root.exists();return x
 if c=="approved":a["approved"]=False
 elif c=="platform":a["platform_permission_verified"]=False
 elif c=="old-auth":a["old_authorization_reuse"]=True
 elif c=="contract-digest":d=json.loads(contract.read_text());d["contract_digest"]="x";contract.write_text(json.dumps(d));a["contract_sha256"]=E.sha_file(contract)
 elif c=="contract-target":d=json.loads(contract.read_text());d["target"]="/other";d["contract_digest"]=E.sha_bytes(E.canonical({k:v for k,v in d.items() if k!="contract_digest"}));contract.write_text(json.dumps(d));a["contract_sha256"]=E.sha_file(contract);a["contract_digest"]=d["contract_digest"]
 elif c=="schema-drift":(E.CONTROL/"schemas/authorization.json").write_text("{}")
 elif c=="approval-hash":a["approval_text_sha256"]="x"
 elif c=="approval-missing":approval.write_text("missing");a["approval_text_sha256"]=E.sha_file(approval)
 elif c=="tree":a["tree_digest"]="x"
 elif c=="birth":a["root_birthtime_ns"]+=1
 elif c=="mtime":a["root_mtime_ns"]+=1
 elif c=="root-mode":os.chmod(root,0o700)
 elif c=="symlink":os.symlink("LICENSE.txt",root/"link")
 elif c=="hardlink":os.link(root/"LICENSE.txt",root/"hard")
 elif c=="filehash":(root/"LICENSE.txt").write_text("drift")
 elif c=="reference-portable":(project/"portable-runtime/.codex/skills/hatch-pet").mkdir()
 elif c=="reference-zip":
  with zipfile.ZipFile(z,"w") as q:q.writestr("x/hatch-pet/SKILL.md","x")
 elif c in {"reference-manifest","other-live-reference"}:p=t/"refs";p.mkdir();(p/"x").write_text("hatch-pet");E.TEST["reference_roots"]=[p]
 elif c=="before-entry":E.TEST["faults"]={"before_entry":Bomb()};x=E.apply(ap,contract,receipt);assert x["state"]=="REJECTED" and x["mutation_count"]==0;return x
 elif c=="after-entry":E.TEST["faults"]={"after_entry":Bomb()};x=E.apply(ap,contract,receipt);assert x["state"]=="SETTLEMENT_REQUIRED" and x["mutation_count"]==1;return x
 elif c=="receipt-publish":E.TEST["faults"]={"receipt_publish":Bomb()};return reject(lambda:E.apply(ap,contract,receipt))
 ap.write_text(json.dumps(a));os.chmod(ap,0o600);return reject(lambda:E.validate_auth(ap,contract,receipt))
def evaluate():
 rows=[]
 for cl,cs in (("positive",POS),("negative",NEG),("adversarial",ADV)):
  for c in cs:
   try:
    with tempfile.TemporaryDirectory(dir=R,prefix="eval-") as td:e=run(c,Path(td))
    if isinstance(e,dict):e={k:("<sandbox>" if k=="target" else v) for k,v in e.items() if k not in {"birthtime_ns","mtime_ns","rows"}}
    rows.append({"id":c,"class":cl,"ok":True,"executed":True,"evidence":e})
   except Exception as x:rows.append({"id":c,"class":cl,"ok":False,"executed":True,"evidence":{"error":type(x).__name__,"message":str(x)}})
 E.TEST=None;return {"counts":{"positive":6,"negative":12,"adversarial":10},"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
