#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,sys,tempfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("e",R/"hatch_removal_executor_r3.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E);LIVE=Path("/Users/hinchamtsang/.codex/skills/hatch-pet")
class Bomb:
 def __init__(self):self.x=False
 def __call__(self):
  if not self.x:self.x=True;raise RuntimeError("fault")
def main(scenario):
 t=Path(tempfile.mkdtemp(dir=R,prefix="cli-")).resolve();control=t/"control";control.mkdir();(control/"schemas").mkdir();shutil.copy2(R/"schemas/authorization.json",control/"schemas/authorization.json");shutil.copy2(R/"schemas/receipt.json",control/"schemas/receipt.json");skills=t/"skills";skills.mkdir();root=skills/"hatch-pet";shutil.copytree(LIVE,root);project=t/"project";(project/"portable-runtime/.codex/skills").mkdir(parents=True);z=t/"current.zip";zipfile.ZipFile(z,"w").close();E.TARGET=root;E.CONTROL=control;E.TEST={"target":root,"project":project,"live_skills":skills,"current_zip":z,"reference_roots":[],"control":control,"faults":{}}
 body={"schema_version":"paishu/hatch-removal-hardening-contract-v1","executor_sha256":E.executor_sha(),"parent_plan_sha256":"sha256:bc776f4006bbd69eeeca0b5119cf4bdc20e6cefaf466c8819d6d73f0ac3b8e45","hatch_audit_sha256":"sha256:091c48349f83645f830781bc14422d0f5d752ab1e5deefe4cd94482d3ddf9c0a","old_receipt_sha256":"sha256:b83b8c7323174d30155e5bd04d45061cada22bc04e024043514a239b80040c36","authorization_schema_sha256":E.sha_file(control/"schemas/authorization.json"),"receipt_schema_sha256":E.sha_file(control/"schemas/receipt.json"),"target":str(root),"files":29,"dirs":4,"symlinks":0,"terminal_boundary":"root rmdir plus parent fsync","failure_semantics":"after first deletion SETTLEMENT_REQUIRED; no rollback"};body["contract_digest"]=E.sha_bytes(E.canonical(body));contract=control/"contract.json";contract.write_text(json.dumps(body));now=E.inspect(root);approval=control/"approval.txt";req=[E.executor_sha(),E.sha_file(contract),body["contract_digest"],body["parent_plan_sha256"],body["hatch_audit_sha256"],body["old_receipt_sha256"],body["authorization_schema_sha256"],body["receipt_schema_sha256"],"platform_permission_verified=true",str(root),now["digest"],"29","4",str(now["birthtime_ns"]),str(now["mtime_ns"])];approval.write_text("\n".join(req));os.chmod(approval,0o600);auth={"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha(),"contract_sha256":E.sha_file(contract),"contract_digest":body["contract_digest"],"parent_plan_sha256":body["parent_plan_sha256"],"hatch_audit_sha256":body["hatch_audit_sha256"],"old_receipt_sha256":body["old_receipt_sha256"],"authorization_schema_sha256":body["authorization_schema_sha256"],"receipt_schema_sha256":body["receipt_schema_sha256"],"target":str(root),"tree_digest":now["digest"],"files":29,"dirs":4,"symlinks":0,"root_birthtime_ns":now["birthtime_ns"],"root_mtime_ns":now["mtime_ns"],"root_mode":493,"reference_count":0,"approval_text_path":str(approval),"approval_text_sha256":E.sha_file(approval),"old_authorization_reuse":False};ap=control/"auth.json";receipt=control/"receipt.json"
 if scenario=="platform":auth["platform_permission_verified"]=False
 elif scenario=="approval":auth["approval_text_sha256"]="x"
 elif scenario=="contract":body["contract_digest"]="x";contract.write_text(json.dumps(body));auth["contract_sha256"]=E.sha_file(contract);auth["contract_digest"]="x"
 elif scenario=="schema":(control/"schemas/authorization.json").write_text("{}")
 elif scenario=="tree":auth["tree_digest"]="x"
 elif scenario=="symlink":os.symlink("LICENSE.txt",root/"link")
 elif scenario=="hardlink":os.link(root/"LICENSE.txt",root/"hard")
 elif scenario=="reference":p=t/"refs";p.mkdir();(p/"x").write_text("hatch-pet");E.TEST["reference_roots"]=[p]
 elif scenario in {"pre-first","post-first","postterminal","receipt-publish","receipt-finalization","receipt-readback"}:E.TEST["faults"]={{"pre-first":"before_entry","post-first":"after_entry","postterminal":"after_terminal","receipt-publish":"receipt_publish","receipt-finalization":"receipt_finalization","receipt-readback":"receipt_readback"}[scenario]:Bomb()}
 ap.write_text(json.dumps(auth));os.chmod(ap,0o600)
 if scenario=="inspect":sys.argv=["x","inspect"]
 else:sys.argv=["x","apply","--contract",str(contract),"--authorization",str(ap),"--receipt",str(receipt)]
 code=E.main();shutil.rmtree(t,ignore_errors=True);return code
if __name__=="__main__":raise SystemExit(main(sys.argv[1]))
