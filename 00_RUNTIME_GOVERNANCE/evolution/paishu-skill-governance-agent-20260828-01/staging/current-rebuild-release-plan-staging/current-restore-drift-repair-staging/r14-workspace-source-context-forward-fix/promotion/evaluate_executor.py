#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("e",R/"exact1_restore_executor.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E);CONTRACT=R/"IMMUTABLE-CONTRACT.json"
CASES=[*( (f"P{i:02}","positive","success" if i in {1,3,5} else "inspect") for i in range(1,7)),
 ("N01","negative","stale_pre"),("N02","negative","source"),("N03","negative","auth_mode"),("N04","negative","platform"),("N05","negative","contract"),("N06","negative","approval"),("N07","negative","schema"),("N08","negative","receipt_exists"),("N09","negative","binding"),("N10","negative","extra_binding"),("N11","negative","wrong_mode"),("N12","negative","missing_source"),
 ("A01","adversarial","target_symlink"),("A02","adversarial","target_hardlink"),("A03","adversarial","auth_symlink"),("A04","adversarial","auth_hardlink"),("A05","adversarial","dotdot"),("A06","adversarial","smuggle"),("A07","adversarial","replace_fault"),("A08","adversarial","verify_fault"),("A09","adversarial","terminal_fault"),("A10","adversarial","receipt_fault")]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def setup(td):
 root=Path(td);c=root/"control";c.mkdir();(c/"schemas").mkdir()
 for n in ("authorization.json","receipt.json"):shutil.copy2(R/"schemas"/n,c/"schemas"/n)
 src=root/"source";src.write_bytes(E.SOURCES[0].read_bytes());os.chmod(src,0o755);target=root/"target";target.write_bytes(E.TARGETS[0].read_bytes());os.chmod(target,0o755);E.TEST={"control":c,"sources":[src],"targets":[target],"faults":{}};return root,c,src,target
def mk(c,contract,approval):
 cv=json.loads(contract.read_text());req={"executor_sha256":E.executor_sha(),"contract_sha256":h(contract),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],"plan_sha256":cv["plan_sha256"],"evaluation_sha256":cv["evaluation_sha256"],"shadow_sha256":cv["shadow_sha256"],"target_binding_digest":E.DIGEST,"bindings":E.rows()};approval.write_bytes(b"platform_permission_verified=true\n"+b"\n".join(str(v).encode() for v in req.values()));os.chmod(approval,0o600);a=c/"auth.json";v={"approved":True,"platform_permission_verified":True,**req,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+h(approval)};a.write_text(json.dumps(v));os.chmod(a,0o600);return a,v
def run(cid,kind,action):
 with tempfile.TemporaryDirectory(prefix="r14-exec-") as td:
  root,c,src,target=setup(td);contract=c/"contract.json";shutil.copy2(CONTRACT,contract);approval=c/"approval";receipt=c/"receipt";a,av=mk(c,contract,approval);state="REJECTED"
  try:
   if action=="inspect":out=E.inspect();state="PASS"
   else:
    if action=="stale_pre":target.write_bytes(b"drift")
    elif action=="source":src.write_bytes(b"drift")
    elif action=="auth_mode":os.chmod(a,0o644)
    elif action=="platform":av["platform_permission_verified"]=False;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="contract":contract.write_text(contract.read_text()+" ")
    elif action=="approval":approval.write_bytes(b"drift")
    elif action=="schema":(c/"schemas/authorization.json").write_text("{}")
    elif action=="receipt_exists":receipt.write_text("{}")
    elif action=="binding":av["bindings"]=[];a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="extra_binding":av["bindings"]+=av["bindings"];a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="wrong_mode":os.chmod(src,0o644)
    elif action=="missing_source":src.unlink()
    elif action=="target_symlink":target.unlink();target.symlink_to(src)
    elif action=="target_hardlink":target.unlink();os.link(src,target)
    elif action=="auth_symlink":a.unlink();a.symlink_to(approval)
    elif action=="auth_hardlink":a.unlink();os.link(approval,a)
    elif action=="dotdot":av["approval_text_path"]=str(c/"x/../approval");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="smuggle":E.TEST["targets"]=[root/"Live/evil"]
    elif action=="replace_fault":E.TEST["faults"]["replace"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="verify_fault":E.TEST["faults"]["postverify"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="terminal_fault":E.TEST["faults"]["after_terminal"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="receipt_fault":E.TEST["faults"]["receipt_publish"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    out=E.apply(a,contract,receipt);state=out.get("state","REJECTED")
   ok=kind=="positive" and state in {"PASS","COMMITTED"} or kind!="positive" and state!="COMMITTED"
  except Exception as e:ok=kind!="positive";out={"error":type(e).__name__};state="REJECTED"
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"state":state,"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count"),"durable":out.get("durable")}}
def main():
 rows=[run(*x) for x in CASES];print(json.dumps({"counts":{"positive":6,"negative":12,"adversarial":10,"total":28},"all_passed":all(x["ok"] for x in rows),"cases":rows},sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
