#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;sp=importlib.util.spec_from_file_location("live_exact1",HERE/"exact1_live_successor_executor.py");E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
def sha(b):return "sha256:"+hashlib.sha256(b).hexdigest()
def w(p,b,m=0o644):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,m)
def wj(p,v,m=0o644):w(p,json.dumps(v,sort_keys=True,indent=2).encode()+b"\n",m)
class Bomb:
 def __init__(self,fn=None):self.x=False;self.fn=fn
 def __call__(self):
  if not self.x:self.x=True;self.fn and self.fn();raise RuntimeError("fault")
class Env:
 def __init__(self,r):
  self.r=r;self.control=r/"control";self.staging=r/"staging";self.project=r/"project";self.live=r/"live";self.control.mkdir();self.staging.mkdir();self.project.mkdir();self.live.mkdir();(self.control/"schemas").mkdir()
  for n in ("authorization-v1.json","receipt-v1.json"):w(self.control/"schemas"/n,(HERE/"schemas"/n).read_bytes())
  self.target=self.live/"target.py";self.source=self.project/"portable.py";self.pre=b"live-pre\n";self.post=b"portable-post\n";w(self.target,self.pre);w(self.source,self.post)
  row={"target":str(self.target),"pre_sha256":hashlib.sha256(self.pre).hexdigest(),"post_sha256":hashlib.sha256(self.post).hexdigest(),"kind":"replace","final_mode":420,"source":"portable.py"};portable={**row,"target":str(self.project/"portable-target.py")};self.files={}
  self.files["manifest"]=self.staging/"manifest.json";tree=sha(E.canonical([{"path":"portable.py","sha256":row["post_sha256"],"mode":420}]));wj(self.files["manifest"],{"candidate_tree_digest":tree})
  self.files["bindings"]=self.staging/"bindings.json";pd=sha(E.canonical([portable]));ld=sha(E.canonical([row]));wj(self.files["bindings"],{"portable":[portable],"live_successor":[row],"portable_binding_digest":pd,"live_successor_binding_digest":ld})
  for k,v in (("diff",{"ok":True}),("evaluation",{"status":"PASS"}),("shadow",{"status":"PASS"}),("waiting",{"status":"WAITING_APPROVAL"})):
   self.files[k]=self.staging/(k+".json");wj(self.files[k],v)
  plan={"phase":"live"};digest=sha(E.canonical(plan));self.files["live_plan"]=self.staging/"live-plan.json";wj(self.files["live_plan"],{"plan":plan,"plan_digest":digest})
  self.pr=self.staging/"portable-receipt.json";wj(self.pr,{"state":"COMMITTED","durable_receipt_written":True,"terminal_commit_reached":True,"mutation_count":1},0o600)
  self.expected={"portable_receipt_sha256":sha(self.pr.read_bytes()),"candidate_tree_digest":tree,"candidate_manifest_sha256":sha(self.files["manifest"].read_bytes()),"target_bindings_sha256":sha(self.files["bindings"].read_bytes()),"portable_binding_digest":pd,"live_successor_binding_digest":ld,"diff_sha256":sha(self.files["diff"].read_bytes()),"evaluation_sha256":sha(self.files["evaluation"].read_bytes()),"evaluation_run_sha256":sha(b"run"),"shadow_sha256":sha(self.files["shadow"].read_bytes()),"live_plan_sha256":sha(self.files["live_plan"].read_bytes()),"live_plan_digest":digest,"parent_waiting_sha256":sha(self.files["waiting"].read_bytes()),"authorization_schema_sha256":sha((HERE/"schemas/authorization-v1.json").read_bytes()),"receipt_schema_sha256":sha((HERE/"schemas/receipt-v1.json").read_bytes())}
  self.contract=self.control/"contract.json";w(self.contract,(HERE/"IMMUTABLE-CONTRACT.json").read_bytes());cv=json.loads(self.contract.read_text());self.binding=[{k:row[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}]
  self.approval=self.control/"approval.txt";vals=[E.executor_sha256(),sha(self.contract.read_bytes()),cv["contract_digest"],*self.expected.values(),"platform_permission_verified=true"]
  for b in self.binding:vals.extend([b["target"],b["pre_sha256"],b["post_sha256"],b["kind"],str(b["final_mode"])])
  w(self.approval,("\n".join(map(str,vals))+"\n").encode(),0o600);self.auth=self.control/"auth.json";self.authv={"schema_version":E.AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha256(),"apply_contract_sha256":sha(self.contract.read_bytes()),"apply_contract_digest":cv["contract_digest"],**self.expected,"bindings":self.binding,"approval_text_path":str(self.approval),"approval_text_sha256":sha(self.approval.read_bytes())};self.aw();self.receipt=self.control/"receipt.json";self.conf()
 def conf(self,f=None):E.reset_test();E.configure_for_test({"control":self.control,"staging":self.staging,"project":self.project,"live":self.live,"target":self.target,"source":self.source,"portable_receipt":self.pr,"files":self.files,"expected":self.expected,"faults":f or {}})
 def aw(self):wj(self.auth,self.authv,0o600)
 def apply(self):return E.apply(self.contract,self.auth,self.receipt)
 def preok(self):return self.target.read_bytes()==self.pre and stat.S_IMODE(os.lstat(self.target).st_mode)==0o644
def reject(fn,code):
 try:fn()
 except E.PromoterError as x:assert code in str(x),(code,str(x));return {"error":str(x),"expected":code}
 raise AssertionError(code)
def case(c,e):
 if c=="inspect":x=E.inspect();assert x["ok"] and e.preok();return {"state":"inspect","mutation":False}
 if c=="frozen-auth":E.validate_authorization(e.auth,e.contract,e.receipt);return {"state":"authorized","contract":sha(e.contract.read_bytes())}
 if c=="apply":x=e.apply();assert x["state"]=="COMMITTED" and x["durable_receipt_written"] and e.target.read_bytes()==e.post;return {"state":"COMMITTED","mutation":1,"receipt":True}
 if c=="partial-receipt":e.conf();E.TEST["partial_write"]=3;x=e.apply();assert x["state"]=="COMMITTED";return {"hook":"partial_write","state":"COMMITTED"}
 if c=="compensate":e.conf({"after_replace":Bomb()});x=e.apply();assert x["state"]=="COMPENSATED" and e.preok();return {"state":"COMPENSATED","pre":True}
 if c=="cli":return {"exit":E.disposition("apply",{"state":"COMMITTED","durable_receipt_written":True})}
 art={"manifest-drift":"candidate_manifest_sha256","bindings-drift":"target_bindings_sha256","diff-drift":"diff_sha256","evaluation-drift":"evaluation_sha256","shadow-drift":"shadow_sha256","live-plan-drift":"live_plan_sha256","waiting-drift":"parent_waiting_sha256"}
 if c in art:e.expected[art[c]]=sha(b"bad");return reject(E.inspect,"artifact_hash_drift")
 if c=="receipt-lineage":e.expected["portable_receipt_sha256"]=sha(b"bad");return reject(E.inspect,"portable_receipt_lineage")
 if c=="source-drift":e.source.write_text("bad");return reject(E.inspect,"portable_source_drift")
 if c=="target-drift":e.target.write_text("bad");return reject(E.inspect,"stale_live_prestate")
 if c=="target-mode":os.chmod(e.target,0o600);return reject(E.inspect,"stale_live_prestate")
 if c=="wrong-surface":E.TEST["target"]=e.project/"wrong.py";return reject(E.inspect,"live_binding_set")
 if c=="auth-relative":return reject(lambda:E.validate_authorization(Path("a"),e.contract,e.receipt),"path_not_absolute")
 if c=="auth-dotdot":return reject(lambda:E.validate_authorization(e.control/"../a",e.contract,e.receipt),"unsafe_lexical_path")
 if c=="auth-nul":return reject(lambda:E.validate_authorization(Path(str(e.auth)+"\x00"),e.contract,e.receipt),"unsafe_lexical_path")
 if c=="auth-symlink":q=e.control/"real";e.auth.rename(q);os.symlink(q,e.auth);return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"symlink_component")
 if c=="auth-hardlink":os.link(e.auth,e.control/"hard");return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"nlink_not_one")
 if c=="auth-mode":os.chmod(e.auth,0o644);return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"mode_mismatch")
 if c=="auth-hash":e.authv["approval_text_sha256"]=sha(b"bad");e.aw();return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"approval_text_hash")
 if c=="platform-false":e.authv["platform_permission_verified"]=False;e.aw();return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"authorization_gate")
 if c=="schema-drift":(e.control/"schemas/authorization-v1.json").write_text("{}");return reject(E.inspect,"schema_file_drift")
 if c=="contract-drift":d=json.loads(e.contract.read_text());d["target_count"]=2;wj(e.contract,d);return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"contract_shape")
 hooks={"temp-open":"temp_open","temp-write":"write","file-fsync":"file_fsync","parent-fsync":"temp_parent_fsync","replace":"replace","postverify":"postverify"}
 if c in hooks:e.conf({hooks[c]:Bomb()});x=e.apply();assert x["state"] in {"COMPENSATED","COMPENSATION_BLOCKED"};return {"hook":hooks[c],"state":x["state"],"pre":e.preok()}
 if c=="cleanup-blocked":e.conf({"file_fsync":Bomb(),"temp_unlink":Bomb()});x=e.apply();assert x["state"]=="COMPENSATION_BLOCKED";return {"state":x["state"],"hooks":2}
 if c=="compensation-drift":e.conf({"after_replace":Bomb(lambda:e.target.write_text("third"))});x=e.apply();assert x["state"]=="COMPENSATION_BLOCKED";return {"state":x["state"],"drift":True}
 if c=="after-terminal":e.conf({"after_terminal":Bomb()});x=e.apply();assert x["state"]=="SETTLEMENT_REQUIRED";return {"state":x["state"],"terminal":True}
 if c in {"receipt-publish","receipt-finalization","receipt-readback"}:h=c.replace("-","_");e.conf({h:Bomb()});x=e.apply();assert x["state"]=="SETTLEMENT_REQUIRED";return {"state":x["state"],"hook":h}
 if c=="receipt-existing":w(e.receipt,b"x",0o600);return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"receipt_exists")
 if c=="raw-secret":e.authv["raw"]="secret";e.aw();return reject(lambda:E.validate_authorization(e.auth,e.contract,e.receipt),"authorization_fields")
 if c=="cli-failure":x=E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False});assert x!=0;return {"exit":x}
 raise AssertionError(c)
def evaluate():
 cs=json.loads((HERE/"evals/frozen-cases.json").read_text());out=[]
 for cl in ("positive","negative","adversarial"):
  for c in cs[cl]:
   try:
    with tempfile.TemporaryDirectory(dir=HERE/"evals",prefix="live-exact1-") as td:e=Env(Path(td).resolve());ev=case(c,e);E.reset_test()
    out.append({"id":c,"class":cl,"ok":True,"executed":True,"evidence":ev})
   except Exception as x:E.reset_test();out.append({"id":c,"class":cl,"ok":False,"executed":True,"evidence":{"error":type(x).__name__,"message":str(x)[:160]}})
 return {"counts":{k:len(cs[k]) for k in cs},"total":len(out),"executed":len(out),"passed":sum(x["ok"] for x in out),"failed":sum(not x["ok"] for x in out),"results":out,"real_live_mutation":False}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
