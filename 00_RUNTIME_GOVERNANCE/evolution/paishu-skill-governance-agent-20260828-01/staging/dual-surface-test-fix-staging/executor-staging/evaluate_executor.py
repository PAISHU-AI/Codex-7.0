#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,stat,sys,tempfile
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent;EP=HERE/"exact1_dual_surface_executor.py";S=importlib.util.spec_from_file_location("dual_exact1",EP);E=importlib.util.module_from_spec(S);S.loader.exec_module(E)
def sha(b):return "sha256:"+hashlib.sha256(b).hexdigest()
def write(p,b,mode=0o644):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,mode)
def writej(p,v,mode=0o644):write(p,json.dumps(v,sort_keys=True,indent=2).encode()+b"\n",mode)
class Bomb:
 def __init__(self,fn=None):self.done=False;self.fn=fn
 def __call__(self):
  if not self.done:self.done=True;self.fn and self.fn();raise RuntimeError("fault")
class Env:
 def __init__(self,root):
  self.root=root;self.control=root/"control";self.staging=root/"staging";self.portable=root/"portable";self.live=root/"live";self.control.mkdir();self.staging.mkdir();self.portable.mkdir();self.live.mkdir();(self.control/"schemas").mkdir()
  for n in ("authorization-v1.json","receipt-v1.json"):write(self.control/"schemas"/n,(HERE/"schemas"/n).read_bytes())
  self.target=self.portable/"target.py";self.source=self.staging/"candidate.py";self.pre=b"pre\n";self.post=b"post\n";write(self.target,self.pre);write(self.source,self.post)
  row={"target":str(self.target),"pre_sha256":hashlib.sha256(self.pre).hexdigest(),"post_sha256":hashlib.sha256(self.post).hexdigest(),"kind":"replace","final_mode":420,"source":"candidate.py"};live={**row,"target":str(self.live/"target.py")}
  tree=sha(E.canonical([{"mode":420,"path":"candidate.py","sha256":hashlib.sha256(self.post).hexdigest()}]));self.files={}
  self.files["manifest"]=self.staging/"manifest.json";writej(self.files["manifest"],{"candidate_tree_digest":tree})
  self.files["bindings"]=self.staging/"bindings.json";pd=sha(E.canonical([row]));ld=sha(E.canonical([live]));writej(self.files["bindings"],{"portable":[row],"live_successor":[live],"portable_binding_digest":pd,"live_successor_binding_digest":ld})
  self.files["diff"]=self.staging/"diff.json";writej(self.files["diff"],{"ok":True})
  self.files["evaluation"]=self.staging/"evaluation.json";writej(self.files["evaluation"],{"status":"PASS","passed":20})
  self.files["shadow"]=self.staging/"shadow.json";writej(self.files["shadow"],{"status":"PASS"})
  pp={"phase":"portable"};lp={"phase":"live"};self.files["portable_plan"]=self.staging/"portable-plan.json";self.files["live_plan"]=self.staging/"live-plan.json";ppd=sha(E.canonical(pp));lpd=sha(E.canonical(lp));writej(self.files["portable_plan"],{"plan":pp,"plan_digest":ppd});writej(self.files["live_plan"],{"plan":lp,"plan_digest":lpd})
  self.files["waiting"]=self.staging/"waiting.json";writej(self.files["waiting"],{"status":"WAITING_APPROVAL"})
  self.expected={"candidate_tree_digest":tree,"candidate_manifest_sha256":sha(self.files["manifest"].read_bytes()),"target_bindings_sha256":sha(self.files["bindings"].read_bytes()),"portable_binding_digest":pd,"live_successor_binding_digest":ld,"diff_sha256":sha(self.files["diff"].read_bytes()),"evaluation_sha256":sha(self.files["evaluation"].read_bytes()),"evaluation_run_sha256":sha(b"run"),"shadow_sha256":sha(self.files["shadow"].read_bytes()),"portable_plan_sha256":sha(self.files["portable_plan"].read_bytes()),"portable_plan_digest":ppd,"live_plan_sha256":sha(self.files["live_plan"].read_bytes()),"live_plan_digest":lpd,"parent_waiting_sha256":sha(self.files["waiting"].read_bytes()),"authorization_schema_sha256":sha((HERE/"schemas/authorization-v1.json").read_bytes()),"receipt_schema_sha256":sha((HERE/"schemas/receipt-v1.json").read_bytes())}
  self.contract=self.control/"contract.json";write(self.contract,(HERE/"IMMUTABLE-CONTRACT.json").read_bytes());self.contractv=json.loads(self.contract.read_text());self.binding=[{k:row[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}]
  self.approval=self.control/"approval.txt";required=[E.executor_sha256(),sha(self.contract.read_bytes()),self.contractv["contract_digest"],*self.expected.values(),"platform_permission_verified=true"]
  for b in self.binding:required.extend([b["target"],b["pre_sha256"],b["post_sha256"],b["kind"],str(b["final_mode"])])
  write(self.approval,("\n".join(map(str,required))+"\n").encode(),0o600)
  self.auth=self.control/"auth.json";self.authv={"schema_version":E.AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha256(),"apply_contract_sha256":sha(self.contract.read_bytes()),"apply_contract_digest":self.contractv["contract_digest"],**self.expected,"bindings":self.binding,"approval_text_path":str(self.approval),"approval_text_sha256":sha(self.approval.read_bytes())};self.authwrite();self.receipt=self.control/"receipt.json";self.configure()
 def configure(self,faults=None):E.reset_test();E.configure_for_test({"control":self.control,"staging":self.staging,"portable":self.portable,"target":self.target,"source":self.source,"files":self.files,"expected":self.expected,"faults":faults or {}})
 def authwrite(self):writej(self.auth,self.authv,0o600)
 def apply(self):return E.apply(self.contract,self.auth,self.receipt)
 def assert_pre(self):return self.target.read_bytes()==self.pre and stat.S_IMODE(os.lstat(self.target).st_mode)==0o644
def expect(fn,code):
 try:fn()
 except E.PromoterError as x:
  assert code in str(x),(code,str(x));return {"observed_error":str(x),"expected":code}
 raise AssertionError("expected "+code)
def case(cid,e):
 if cid=="inspect-zero-write":r=E.inspect();assert r["ok"] and e.assert_pre();return {"state":"inspect","mutation":False}
 if cid=="real-frozen-authorization":E.validate_authorization(e.auth,e.contract,e.receipt);return {"state":"authorized","contract":sha(e.contract.read_bytes())}
 if cid=="sandbox-apply":r=e.apply();assert r["state"]=="COMMITTED" and r["durable_receipt_written"] and e.target.read_bytes()==e.post;return {"state":"COMMITTED","mutation_count":1,"receipt":True}
 if cid=="receipt-partial-write":E.TEST["partial_write"]=3;r=e.apply();assert r["state"]=="COMMITTED";return {"hook":"partial_write","state":"COMMITTED"}
 if cid=="preterminal-compensation":e.configure({"after_replace":Bomb()});r=e.apply();assert r["state"]=="COMPENSATED" and e.assert_pre();return {"hook":"after_replace","state":"COMPENSATED","parity":"pre"}
 if cid=="cli-success":return {"exit":E.disposition("apply",{"state":"COMMITTED","durable_receipt_written":True})}
 artifact={"manifest-drift":"candidate_manifest_sha256","bindings-drift":"target_bindings_sha256","diff-drift":"diff_sha256","evaluation-drift":"evaluation_sha256","shadow-drift":"shadow_sha256","portable-plan-drift":"portable_plan_sha256","live-plan-drift":"live_plan_sha256","waiting-drift":"parent_waiting_sha256"}
 if cid in artifact:e.expected[artifact[cid]]=sha(b"bad");return expect(E.inspect,"artifact_hash_drift")
 if cid=="live-lineage-smuggling":d=json.loads(e.files["bindings"].read_text());d["live_successor"][0]["target"]="/other";writej(e.files["bindings"],d);e.expected["target_bindings_sha256"]=sha(e.files["bindings"].read_bytes());return expect(E.inspect,"live_successor_lineage_drift")
 if cid=="stale-pre":e.target.write_text("drift");return expect(E.inspect,"stale_prestate")
 if cid=="source-drift":e.source.write_text("drift");return expect(E.inspect,"source_drift")
 if cid=="target-mode":os.chmod(e.target,0o600);return expect(E.inspect,"stale_prestate")
 if cid=="auth-relative":return expect(lambda:E.validate_authorization(Path("auth"),e.contract,e.receipt),"path_not_absolute")
 if cid=="auth-dotdot":return expect(lambda:E.validate_authorization(e.control/"../auth",e.contract,e.receipt),"unsafe_lexical_path")
 if cid=="auth-nul":return expect(lambda:E.validate_authorization(Path(str(e.auth)+"\x00"),e.contract,e.receipt),"unsafe_lexical_path")
 if cid=="auth-symlink":real=e.control/"real-auth";e.auth.rename(real);os.symlink(real,e.auth);return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"symlink_component")
 if cid=="auth-hardlink":os.link(e.auth,e.control/"hard");return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"nlink_not_one")
 if cid=="auth-mode":os.chmod(e.auth,0o644);return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"mode_mismatch")
 if cid=="auth-hash":e.authv["approval_text_sha256"]=sha(b"bad");e.authwrite();return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"approval_text_hash")
 if cid=="platform-false":e.authv["platform_permission_verified"]=False;e.authwrite();return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"authorization_gate")
 if cid=="schema-drift":p=e.control/"schemas/authorization-v1.json";p.write_text("{}");return expect(E.inspect,"schema_file_drift")
 if cid=="contract-digest":d=json.loads(e.contract.read_text());d["target_count"]=2;writej(e.contract,d);return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"contract_shape")
 hooks={"temp-open":"temp_open","temp-write":"write","file-fsync":"file_fsync","parent-fsync":"temp_parent_fsync","replace":"replace","postverify":"postverify"}
 if cid in hooks:e.configure({hooks[cid]:Bomb()});r=e.apply();assert r["state"] in {"COMPENSATED","COMPENSATION_BLOCKED"};return {"hook":hooks[cid],"state":r["state"],"pre":e.assert_pre()}
 if cid=="cleanup-blocked":e.configure({"file_fsync":Bomb(),"temp_unlink":Bomb()});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"hooks":["file_fsync","temp_unlink"],"state":r["state"]}
 if cid=="compensation-drift":e.configure({"after_replace":Bomb(lambda:e.target.write_text("third-party"))});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"hook":"third-party-drift","state":r["state"]}
 if cid=="after-terminal":e.configure({"after_terminal":Bomb()});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"hook":"after_terminal","state":r["state"],"terminal":True}
 if cid in {"receipt-publish","receipt-finalization","receipt-readback"}:hook=cid.replace("-","_");e.configure({hook:Bomb()});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"hook":hook,"state":r["state"],"terminal":True}
 if cid=="receipt-existing":write(e.receipt,b"x",0o600);return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"receipt_exists")
 if cid=="raw-secret":e.authv["raw_output"]="secret";e.authwrite();return expect(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"authorization_fields")
 if cid=="cli-failure":x=E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False});assert x!=0;return {"state":"SETTLEMENT_REQUIRED","exit":x}
 raise AssertionError(cid)
def evaluate():
 cases=json.loads((HERE/"evals/frozen-cases.json").read_text());rows=[]
 for cls in ("positive","negative","adversarial"):
  for cid in cases[cls]:
   try:
    with tempfile.TemporaryDirectory(dir=HERE/"evals",prefix="dual-exact1-") as td:e=Env(Path(td).resolve());evidence=case(cid,e);E.reset_test()
    assert evidence;rows.append({"id":cid,"class":cls,"ok":True,"executed":True,"evidence":evidence})
   except Exception as x:E.reset_test();rows.append({"id":cid,"class":cls,"ok":False,"executed":True,"evidence":{"error":type(x).__name__,"message":str(x)[:200]}})
 return {"schema_version":"paishu-skill-governance-agent/exact1-dual-surface-evaluation-v1","counts":{k:len(cases[k]) for k in cases},"total":len(rows),"executed":len(rows),"passed":sum(r["ok"] for r in rows),"failed":sum(not r["ok"] for r in rows),"results":rows,"real_target_mutation":False}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
