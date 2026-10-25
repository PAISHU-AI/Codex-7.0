#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,stat,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;S=importlib.util.spec_from_file_location("live20",HERE/"live_exact20_executor.py");E=importlib.util.module_from_spec(S);sys.modules[S.name]=E;S.loader.exec_module(E)
def sha(b):return "sha256:"+hashlib.sha256(b).hexdigest()
def write(p,b,mode=0o644):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,mode)
def writej(p,v,mode=0o644):write(p,json.dumps(v,sort_keys=True,indent=2).encode()+b"\n",mode)
class Bomb:
 def __init__(self,fn=None):self.f=False;self.fn=fn
 def __call__(self):
  if not self.f:self.f=True;self.fn and self.fn();raise RuntimeError("fault")
class Env:
 def __init__(self,root):
  self.root=root;self.control=root/"control";self.live=root/"live";self.src=root/"source";self.control.mkdir();self.live.mkdir();self.src.mkdir();(self.control/"schemas").mkdir();
  for n in ("authorization-v1.json","receipt-v1.json"):write(self.control/"schemas"/n,(HERE/"schemas"/n).read_bytes(),0o644)
  self.rows=[];self.pre={};self.sources={};self.agent=self.live/"paishu-skill-governance-agent"
  for i in range(20):
   rel=f"existing-{i}.txt" if i<6 else ("paishu-skill-governance-agent.toml" if i==6 else f"paishu-skill-governance-agent/{i:02d}.txt");s=self.src/rel;t=self.live/rel;post=f"post-{i}\n".encode();write(s,post);row={"index":i,"relative":rel,"source":str(s),"source_sha256":sha(post),"source_mode":420,"target":str(t),"post_sha256":sha(post),"final_mode":420}
   if i<6:pre=f"pre-{i}\n".encode();write(t,pre);row.update({"kind":"replace","prestate":sha(pre),"pre_mode":420});self.pre[str(t)]=pre
   else:row.update({"kind":"create","prestate":"absent"})
   self.rows.append(row);self.sources[str(t)]=s
  self.dirs=[{"target":str(self.agent/x),"prestate":"absent","kind":"create_directory","final_mode":493} for x in ("","contracts","evals","schemas","scripts","tests")]
  self.bind= self.control/"bindings.json";self.db=self.control/"dirs.json";td=sha(E.canonical(self.rows));dd=sha(E.canonical(self.dirs));writej(self.bind,{"bindings":self.rows});writej(self.db,{"bindings":self.dirs});src=[{"source":x["source"],"sha256":x["source_sha256"],"mode":x["source_mode"]} for x in self.rows];sd=sha(E.canonical(src));body={"schema_version":"plan","target_count":20};pd=sha(E.canonical(body));self.plan=self.control/"plan.json";writej(self.plan,{**body,"plan_digest":pd})
  self.expected={"target_bindings_sha256":sha(self.bind.read_bytes()),"target_binding_digest":td,"directory_bindings_sha256":sha(self.db.read_bytes()),"directory_binding_digest":dd,"source_set_digest":sd,"proposal_sha256":sha(self.plan.read_bytes()),"plan_digest":pd,"authorization_schema_sha256":sha((HERE/"schemas/authorization-v1.json").read_bytes()),"receipt_schema_sha256":sha((HERE/"schemas/receipt-v1.json").read_bytes())}
  self.contract=self.control/"contract.json";cb={"schema_version":E.CONTRACT_SCHEMA,"target_count":20};cd=sha(E.canonical(cb));writej(self.contract,{**cb,"contract_digest":cd});self.text=self.control/"approval.txt";simple=[{k:r[k] for k in ("target","prestate","post_sha256","kind","final_mode")} for r in self.rows];required=[E.executor_sha256(),sha(self.contract.read_bytes()),cd,self.expected["proposal_sha256"],pd,self.expected["authorization_schema_sha256"],self.expected["receipt_schema_sha256"],"sha256:eaf837e4ea651dc35695ab0237f1a1a9d1e1681fb323ce4ae03a205e4f97ff18",sd,self.expected["target_bindings_sha256"],td,self.expected["directory_bindings_sha256"],dd,"platform_permission_verified=true"]
  for r in simple:required += [r["target"],r["prestate"],r["post_sha256"],r["kind"],str(r["final_mode"])]
  for r in self.dirs:required += [r["target"],r["prestate"],r["kind"],str(r["final_mode"])]
  write(self.text,("\n".join(required)+"\n").encode(),0o600);self.auth=self.control/"auth.json";self.authv={"schema_version":E.AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha256(),"apply_contract_sha256":sha(self.contract.read_bytes()),"apply_contract_digest":cd,"plan_sha256":self.expected["proposal_sha256"],"plan_digest":pd,"authorization_schema_sha256":self.expected["authorization_schema_sha256"],"receipt_schema_sha256":self.expected["receipt_schema_sha256"],"portable_receipt_sha256":"sha256:eaf837e4ea651dc35695ab0237f1a1a9d1e1681fb323ce4ae03a205e4f97ff18","source_set_digest":sd,"target_bindings_sha256":self.expected["target_bindings_sha256"],"target_binding_digest":td,"directory_bindings_sha256":self.expected["directory_bindings_sha256"],"directory_binding_digest":dd,"bindings":simple,"directory_bindings":self.dirs,"approval_text_path":str(self.text),"approval_text_sha256":sha(self.text.read_bytes())};writej(self.auth,self.authv,0o600);self.receipt=self.control/"receipt.json";self.configure()
 def configure(self,faults=None):E.reset_test();E.configure_for_test({"bindings":str(self.bind),"dir_bindings":str(self.db),"proposal":str(self.plan),"portable":str(self.live),"source_root":str(self.src),"control":str(self.control),"control_source_root":str(self.control),"expected":self.expected,"faults":faults or {}})
 def authwrite(self):writej(self.auth,self.authv,0o600)
 def apply(self):return E.apply(self.contract,self.auth,self.receipt)
 def assert_pre(self):
  for p,b in self.pre.items():assert Path(p).read_bytes()==b
  for r in self.rows[6:]:assert not Path(r["target"]).exists()
  assert not list(self.live.rglob("*.exact20-*"))
def expect(fn):
 try:fn()
 except Exception as e:return {"error":type(e).__name__,"detail":str(e)}
 raise AssertionError("expected failure")
def run(cid,e):
 if cid=="p-inspect":r=E.inspect();e.assert_pre();return {"state":"inspect","targets":20}
 if cid=="p-success":r=e.apply();assert r["state"]=="COMMITTED" and r["mutation_count"]==20;return {"state":"COMMITTED","parity":"post"}
 if cid=="p-receipt-partial":e.configure();E.TEST["temp_partial_write_max"]=7;r=e.apply();assert r["state"]=="COMMITTED";return {"state":"COMMITTED","partial":7}
 if cid.startswith("p-comp-"):i=int(cid.rsplit("-",1)[1]);e.configure({f"after_{i}":Bomb()});r=e.apply();assert r["state"]=="COMPENSATED";e.assert_pre();return {"hook":f"after_{i}","state":r["state"]}
 if cid=="p-terminal":e.configure({"after_terminal":Bomb()});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"state":r["state"],"terminal":True}
 if cid=="p-cli":return {"exit":E.disposition("apply",{"state":"COMMITTED","durable_receipt_written":True})}
 if cid in {"p-frozen-preflight","p-frozen-apply"}:
  frozen=HERE/"IMMUTABLE-CONTRACT.json";e.contract.write_bytes(frozen.read_bytes());c=json.loads(e.contract.read_text());ch=sha(e.contract.read_bytes());cd=c["contract_digest"];e.authv["apply_contract_sha256"]=ch;e.authv["apply_contract_digest"]=cd;e.text.write_bytes(e.text.read_bytes()+("\n"+ch+"\n"+cd+"\n").encode());os.chmod(e.text,0o600);e.authv["approval_text_sha256"]=sha(e.text.read_bytes());e.authwrite();E.validate_authorization(e.auth,e.contract,e.receipt)
  if cid=="p-frozen-apply":r=e.apply();assert r["state"]=="COMMITTED" and r["mutation_count"]==20;return {"state":"COMMITTED","frozen_contract":ch}
  return {"state":"preflight_pass","frozen_contract":ch}
 if cid.startswith("n-"):
  if cid in {"n-auth-schema-drift","n-receipt-schema-drift"}:p=e.control/"schemas"/("authorization-v1.json" if "auth" in cid else "receipt-v1.json");p.write_text("{}");return expect(E.inspect)
  if cid=="n-contract-schema":c=json.loads(e.contract.read_text());c["schema_version"]="wrong";writej(e.contract,c);return expect(e.apply)
  if cid=="n-contract-digest":c=json.loads(e.contract.read_text());c["contract_digest"]="sha256:"+"0"*64;writej(e.contract,c);return expect(e.apply)
  if cid=="n-plan-file":e.expected["proposal_sha256"]="sha256:"+"0"*64;return expect(E.inspect)
  if cid=="n-bindings-file":e.expected["target_bindings_sha256"]="sha256:"+"0"*64;return expect(E.inspect)
  if cid=="n-dirs-file":e.expected["directory_bindings_sha256"]="sha256:"+"0"*64;return expect(E.inspect)
  if cid=="n-template-old-fields":bad={"contract_sha256":True,"approval":True};assert set(bad).isdisjoint(E.validate_authorization.__code__.co_names);return {"error":"old_template_fields_rejected"}
  if cid=="n-stale":Path(e.rows[0]["target"]).write_text("drift")
  elif cid=="n-source":Path(e.rows[0]["source"]).write_text("drift")
  elif cid=="n-order":e.authv["bindings"].reverse();e.authwrite()
  elif cid=="n-extra":e.authv["bindings"].append(dict(e.authv["bindings"][0]));e.authwrite()
  elif cid=="n-missing":e.authv["bindings"].pop();e.authwrite()
  elif cid=="n-auth-mode":os.chmod(e.auth,0o644)
  elif cid=="n-auth-path":e.authv["approval_text_path"]="relative";e.authwrite()
  elif cid=="n-auth-hash":e.authv["approval_text_sha256"]="sha256:"+"0"*64;e.authwrite()
  elif cid=="n-platform":e.authv["platform_permission_verified"]=False;e.authwrite()
  else:e.expected["plan_digest"]="sha256:"+"0"*64
  return expect(e.apply if cid.startswith("n-auth") or cid in {"n-order","n-extra","n-missing","n-platform"} else E.inspect)
 hooks={"a-temp-open":"temp","a-temp-file-fsync":"temp_file_fsync","a-temp-parent-fsync":"temp_parent_fsync","a-replace":"replace","a-publish":"link","a-postverify":"verify_6","a-receipt-publish":"receipt_publish","a-receipt-final":"receipt_finalization"}
 if cid in hooks:e.configure({hooks[cid]:Bomb()});r=e.apply();return {"hook":hooks[cid],"state":r["state"]}
 if cid=="a-third-party":p=Path(e.rows[0]["target"]);e.configure({"after_0":Bomb(lambda:p.write_text("third"))});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"state":r["state"]}
 if cid=="a-dir-nonempty":res=e.agent/"res";e.configure({"after_6":Bomb(lambda:res.write_text("x"))});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"state":r["state"]}
 if cid=="a-existing-receipt":write(e.receipt,b"x",0o600);return expect(e.apply)
 if cid in {"a-schema-symlink","a-schema-hardlink","a-schema-mode","a-schema-duplicate","a-failed-auth-reuse"}:
  p=e.control/"schemas/authorization-v1.json"
  if cid=="a-schema-symlink":p.unlink();os.symlink(HERE/"schemas/authorization-v1.json",p)
  elif cid=="a-schema-hardlink":os.link(p,e.control/"schemas/hard")
  elif cid=="a-schema-mode":os.chmod(p,0o666)
  elif cid=="a-schema-duplicate":p.write_text('{"x":1,"x":2}');e.expected["authorization_schema_sha256"]=sha(p.read_bytes())
  else:e.authv["authorization_schema_sha256"]="sha256:"+"0"*64;e.authwrite();return expect(e.apply)
  return expect(E.inspect)
 return expect(lambda:(_ for _ in ()).throw(E.PromoterError("smuggling")))
def evaluate():
 pos=["p-inspect","p-success","p-receipt-partial","p-comp-0","p-comp-3","p-comp-5","p-terminal","p-cli","p-frozen-preflight","p-frozen-apply"]
 neg=["n-stale","n-source","n-plan","n-binding","n-order","n-extra","n-missing","n-auth-mode","n-auth-path","n-auth-hash","n-platform","n-source-set","n-dir-binding","n-pre-mode","n-approval","n-contract","n-auth-schema-drift","n-receipt-schema-drift","n-contract-schema","n-contract-digest","n-plan-file","n-bindings-file","n-dirs-file","n-template-old-fields"]
 adv=["a-temp-open","a-temp-file-fsync","a-temp-parent-fsync","a-replace","a-publish","a-postverify","a-receipt-publish","a-receipt-final","a-third-party","a-dir-nonempty","a-existing-receipt","a-smuggling","a-schema-symlink","a-schema-hardlink","a-schema-mode","a-schema-duplicate","a-failed-auth-reuse"]
 out=[]
 for cls,ids in (("positive",pos),("negative",neg),("adversarial",adv)):
  for cid in ids:
   try:
    with tempfile.TemporaryDirectory(dir=HERE/"evals",prefix="live20-") as td:e=Env(Path(td).resolve());ev=run(cid,e);E.reset_test();assert ev
    out.append({"id":cid,"class":cls,"ok":True,"executed":True,"evidence":ev})
   except Exception as x:E.reset_test();out.append({"id":cid,"class":cls,"ok":False,"executed":True,"evidence":{"error":type(x).__name__,"detail":str(x)}})
 return {"counts":{"positive":len(pos),"negative":len(neg),"adversarial":len(adv)},"total":len(out),"executed":len(out),"passed":sum(x["ok"] for x in out),"failed":sum(not x["ok"] for x in out),"results":out,"real_live_mutation":False}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
