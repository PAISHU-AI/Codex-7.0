#!/usr/bin/env python3
"""Deterministic exact4 promotion sandbox evaluation; never targets real files."""
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("executor",R/"restore_promotion_executor.py")
E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
CONTRACT=R/"IMMUTABLE-CONTRACT.json"
SCENARIOS=[
 ("P01_success","positive","success"),("P02_inspect","positive","inspect"),("P03_modes","positive","success"),("P04_order","positive","inspect"),("P05_receipt","positive","success"),("P06_compensation","positive","fault_after_1"),
 ("N01_stale_pre","negative","stale_pre"),("N02_source_drift","negative","source_drift"),("N03_manifest_no_overwrite","negative","preoccupy_0"),("N04_transform_no_overwrite","negative","preoccupy_1"),("N05_source_no_overwrite","negative","preoccupy_2"),("N06_auth_mode","negative","auth_mode"),("N07_platform_false","negative","platform"),("N08_contract_drift","negative","contract"),("N09_approval_hash","negative","approval_hash"),("N10_binding_order","negative","order"),("N11_schema_drift","negative","schema"),("N12_receipt_exists","negative","receipt_exists"),
 ("A01_target_symlink","adversarial","target_symlink"),("A02_target_hardlink","adversarial","target_hardlink"),("A03_auth_symlink","adversarial","auth_symlink"),("A04_auth_hardlink","adversarial","auth_hardlink"),("A05_dotdot_path","adversarial","dotdot"),("A06_live_smuggling","adversarial","smuggle"),("A07_temp_fault","adversarial","fault_link"),("A08_replace_fault","adversarial","fault_replace"),("A09_postverify_fault","adversarial","fault_postverify"),("A10_postterminal_fault","adversarial","fault_after_terminal")]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def setup(td):
 root=Path(td);control=root/"control";control.mkdir();(control/"schemas").mkdir()
 for n in ("authorization.json","receipt.json"):shutil.copy2(R/"schemas"/n,control/"schemas"/n)
 src=[];tgt=[]
 for i,(data,mode) in enumerate(zip((b"a",b"b",b"c",b"old"),E.MODES)):
  s=root/f"s{i}";s.write_bytes(E.SOURCES[i].read_bytes());os.chmod(s,mode);src.append(s)
  t=root/f"t{i}";tgt.append(t)
 tgt[3].write_bytes(E.TARGETS[3].read_bytes());os.chmod(tgt[3],E.MODES[3])
 E.TEST={"control":control,"sources":src,"targets":tgt,"faults":{}}
 return root,control,src,tgt
def auth(control,contract,approval,receipt):
 cv=json.loads(contract.read_text());rows=E.rows();required={"executor_sha256":E.executor_sha(),"contract_sha256":h(contract),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],"plan_sha256":cv["plan_sha256"],"evaluation_sha256":cv["evaluation_sha256"],"shadow_sha256":cv["shadow_sha256"],"target_binding_digest":E.DIGEST,"bindings":rows}
 text=b"platform_permission_verified=true\n"+b"\n".join(str(v).encode() for v in required.values());approval.write_bytes(text);os.chmod(approval,0o600)
 av={"approved":True,"platform_permission_verified":True,**required,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+h(approval)}
 a=control/"auth.json";a.write_text(json.dumps(av,sort_keys=True));os.chmod(a,0o600);return a,av
def run_case(cid,kind,action):
 with tempfile.TemporaryDirectory(prefix="r13-r1-promotion-") as td:
  root,control,src,tgt=setup(td);contract=control/"contract.json";shutil.copy2(CONTRACT,contract);approval=control/"approval.txt";receipt=control/"receipt.json";a,av=auth(control,contract,approval,receipt)
  observed="";state="REJECTED"
  try:
   if action=="inspect":out=E.inspect();observed=f"inspect:{len(out['bindings'])}";state="PASS"
   else:
    if action=="stale_pre":tgt[3].write_bytes(b"drift")
    elif action=="source_drift":src[0].write_bytes(b"drift")
    elif action.startswith("preoccupy_"):tgt[int(action[-1])].write_bytes(b"occupied")
    elif action=="auth_mode":os.chmod(a,0o644)
    elif action=="platform":av["platform_permission_verified"]=False;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="contract":contract.write_text(contract.read_text()+" ")
    elif action=="approval_hash":approval.write_bytes(b"changed")
    elif action=="order":av["bindings"]=list(reversed(av["bindings"]));a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="schema":(control/"schemas/authorization.json").write_text("{}")
    elif action=="receipt_exists":receipt.write_text("{}")
    elif action=="target_symlink":tgt[0].symlink_to(src[0])
    elif action=="target_hardlink":os.link(src[0],tgt[0])
    elif action=="auth_symlink":a.unlink();a.symlink_to(approval)
    elif action=="auth_hardlink":a.unlink();os.link(approval,a)
    elif action=="dotdot":av["approval_text_path"]=str(control/"x/../approval.txt");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="smuggle":E.TEST["targets"][0]=root/"Live"/"evil"
    elif action.startswith("fault_"):E.TEST["faults"][action[6:]]=lambda:(_ for _ in ()).throw(RuntimeError("injected"))
    elif action=="fault_after_1":E.TEST["faults"]["after_1"]=lambda:(_ for _ in ()).throw(RuntimeError("injected"))
    out=E.apply(a,contract,receipt);state=out.get("state","REJECTED");observed=json.dumps({k:out.get(k) for k in ("state","terminal","mutation_count","durable")},sort_keys=True)
   expected=kind=="positive" and (state in {"PASS","COMMITTED"} or action=="fault_after_1" and state=="COMPENSATED") or kind!="positive" and state!="COMMITTED"
  except Exception as e:
   code=str(e).split(":",1)[0] if isinstance(e,RuntimeError) else "path_or_io_rejected"
   observed=type(e).__name__+":"+code;expected=kind!="positive";state="REJECTED"
  residue=[p.name for p in root.rglob(".*") if p.is_file()]
  return {"id":cid,"class":kind,"executed":True,"ok":bool(expected),"evidence":{"action":action,"observed":observed,"state":state,"residue":residue}}
def main():
 rows=[run_case(*x) for x in SCENARIOS];out={"schema_version":"paishu/r13-r1-promotion-evaluation-v1","counts":{"positive":6,"negative":12,"adversarial":10,"total":28},"all_passed":all(x["ok"] for x in rows),"cases":rows};print(json.dumps(out,sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
