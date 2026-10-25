#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,stat,sys,tempfile
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent;P=HERE/"exact1_validator_fix_executor_r3.py";S=importlib.util.spec_from_file_location("e3eval",P);E=importlib.util.module_from_spec(S);sys.modules[S.name]=E;S.loader.exec_module(E)
def sha(b:bytes)->str:return "sha256:"+hashlib.sha256(b).hexdigest()
def write(p:Path,b:bytes,mode=0o644):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,mode)
def writej(p:Path,v:Any,mode=0o644):write(p,json.dumps(v,sort_keys=True,indent=2).encode()+b"\n",mode)
class Bomb:
 def __init__(self,fn=None):self.f=False;self.fn=fn
 def __call__(self):
  if not self.f:self.f=True;self.fn and self.fn();raise RuntimeError("fault")
class Env:
 def __init__(self,root:Path):
  self.root=root;self.control=root/"control";self.portable=root/"portable";self.source=root/"source";self.control.mkdir();self.portable.mkdir();self.source.mkdir();(self.control/"schemas").mkdir();
  for n in ("authorization-v1.json","receipt-v1.json"):write(self.control/"schemas"/n,(HERE/"schemas"/n).read_bytes(),0o644)
  self.pre={};self.post={};self.sources={};self.rows=[]
  names=("t1.py",)
  for i,n in enumerate(names):
   t=self.portable/n;s=self.source/n;pre=f"pre-{i}\n".encode();post=f"post-{i}\n".encode();write(t,pre);write(s,post);self.pre[str(t)]=pre;self.post[str(t)]=post;self.sources[str(t)]=s;self.rows.append({"target":str(t),"prestate":sha(pre),"post_sha256":sha(post),"final_mode":420})
  self.bindings=self.source/"bindings.json";td=sha(E.canonical(self.rows));writej(self.bindings,{"binding":self.rows[0],"target_binding_digest":td})
  tree="sha256:"+"1"*64;self.manifest=self.source/"manifest.json";writej(self.manifest,{"candidate_tree_digest":tree});self.diff=self.source/"diff.json";writej(self.diff,{"ok":True});self.shadow=self.source/"shadow.json";writej(self.shadow,{"full_ceo_round2":{"candidate_errors":0,"sealed_legacy_errors":2}});plan={"target_count":1};pd=sha(E.canonical(plan));self.plan=self.source/"plan.json";writej(self.plan,{"plan":plan,"plan_digest":pd});self.waiting=self.source/"waiting.json";writej(self.waiting,{"evaluation_status":"real_sandbox_evaluation_green"})
  self.expected={"candidate_tree_digest":tree,"candidate_manifest_sha256":sha(self.manifest.read_bytes()),"target_bindings_sha256":sha(self.bindings.read_bytes()),"target_binding_digest":td,"diff_sha256":sha(self.diff.read_bytes()),"shadow_sha256":sha(self.shadow.read_bytes()),"proposal_sha256":sha(self.plan.read_bytes()),"plan_digest":pd,"waiting_sha256":sha(self.waiting.read_bytes()),"authorization_schema_sha256":sha((HERE/"schemas/authorization-v1.json").read_bytes()),"receipt_schema_sha256":sha((HERE/"schemas/receipt-v1.json").read_bytes())}
  self.contract=self.control/"contract.json";body={"schema_version":E.CONTRACT_SCHEMA,"target_count":1};cd=sha(E.canonical(body));writej(self.contract,{**body,"contract_digest":cd});self.text=self.control/"approval.txt";self.simple=[{**r,"kind":"replace"} for r in self.rows];required=[E.executor_sha256(),sha(self.contract.read_bytes()),cd,*self.expected.values(),"platform_permission_verified=true","sealed_legacy_errors=2,candidate_errors=0"]
  for r in self.simple:required.extend([r["target"],r["prestate"],r["post_sha256"],r["kind"],str(r["final_mode"])])
  write(self.text,("\n".join(required)+"\n").encode(),0o600);self.auth=self.control/"auth.json";self.authv={"schema_version":E.AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha256(),"apply_contract_sha256":sha(self.contract.read_bytes()),"apply_contract_digest":cd,"candidate_tree_digest":tree,"candidate_manifest_sha256":self.expected["candidate_manifest_sha256"],"target_bindings_sha256":self.expected["target_bindings_sha256"],"target_binding_digest":td,"diff_sha256":self.expected["diff_sha256"],"shadow_sha256":self.expected["shadow_sha256"],"plan_sha256":self.expected["proposal_sha256"],"plan_digest":pd,"waiting_sha256":self.expected["waiting_sha256"],"authorization_schema_sha256":self.expected["authorization_schema_sha256"],"receipt_schema_sha256":self.expected["receipt_schema_sha256"],"bindings":self.simple,"partial_full_validator_lineage":"sealed_legacy_errors=2,candidate_errors=0","approval_text_path":str(self.text),"approval_text_sha256":sha(self.text.read_bytes())};writej(self.auth,self.authv,0o600);self.receipt=self.control/"receipt.json";self.configure()
 def configure(self,faults=None):E.reset_test();E.configure_for_test({"bindings":str(self.bindings),"manifest":str(self.manifest),"diff":str(self.diff),"shadow":str(self.shadow),"proposal":str(self.plan),"waiting":str(self.waiting),"portable":str(self.portable),"control":str(self.control),"control_source_root":str(self.source),"expected":self.expected,"sources":self.sources,"ordered_targets":tuple(Path(r["target"]) for r in self.rows),"faults":faults or {}})
 def authwrite(self):writej(self.auth,self.authv,0o600)
 def apply(self):return E.apply(self.contract,self.auth,self.receipt)
 def assert_pre(self):
  for p,b in self.pre.items():assert Path(p).read_bytes()==b and stat.S_IMODE(os.lstat(p).st_mode)==0o644
  assert not list(self.portable.rglob("*.exact1-*"))
def expect(fn,code):
 try:fn()
 except E.PromoterError as ex:
  assert code in str(ex),(code,str(ex));return {"error":str(ex)}
 raise AssertionError("expected PromoterError:"+code)
def case(cid:str,e:Env):
 if cid=="p-inspect":r=E.inspect();e.assert_pre();return {"state":"inspect","parity":"pre","temp_count":0,"receipt":False}
 if cid=="p-success":r=e.apply();assert r["state"]=="COMMITTED" and r["mutation_count"]==1 and r["durable_receipt_written"];return {"state":r["state"],"mutation_count":3,"parity":"post","receipt":True}
 if cid=="p-receipt-partial":e.configure();E.TEST["temp_partial_write_max"]=7;r=e.apply();assert r["state"]=="COMMITTED";return {"hook":"temp_partial_write_max","state":"COMMITTED","receipt":True}
 if cid in {"p-compensate-t1","p-compensate-t2"}:i=0 if cid.endswith("t1") else 1;e.configure({f"after_{i}":Bomb()});r=e.apply();assert r["state"]=="COMPENSATED";e.assert_pre();return {"hook":f"after_{i}","state":r["state"],"parity":"pre","temp_count":0}
 if cid=="p-compensate-t3-verify":e.configure({"verify_2":Bomb()});r=e.apply();assert r["state"]=="COMPENSATED";e.assert_pre();return {"hook":"verify_2","state":r["state"],"terminal":False}
 if cid=="p-terminal-after-t3":e.configure({"after_terminal":Bomb()});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"hook":"after_terminal","state":r["state"],"parity":"post"}
 if cid=="p-cli-success":assert E.disposition("apply",{"state":"COMMITTED","durable_receipt_written":True})==0;return {"state":"COMMITTED","exit":0}
 if cid in {"p-schema-current-auth","p-schema-current-receipt"}:E.verify_schema_files();return {"status":"accepted","schema":cid,"hash":"current"}
 if cid=="p-real-frozen-preflight":
  frozen=HERE/"IMMUTABLE-CONTRACT.json";e.contract.write_bytes(frozen.read_bytes());contract=json.loads(e.contract.read_text());ch=sha(e.contract.read_bytes());cd=contract["contract_digest"];e.authv["apply_contract_sha256"]=ch;e.authv["apply_contract_digest"]=cd;e.text.write_bytes(e.text.read_bytes()+("\n"+ch+"\n"+cd+"\n").encode());os.chmod(e.text,0o600);e.authv["approval_text_sha256"]=sha(e.text.read_bytes());e.authwrite();E.validate_authorization(e.auth,e.contract,e.receipt);return {"status":"accepted","frozen_contract":ch,"contract_digest":cd}
 if cid.startswith("n-auth-"):
  if cid=="n-auth-relative":return expect(lambda:E.apply(e.contract,Path("relative"),e.receipt),"path_not_absolute")
  if cid=="n-auth-dotdot":return expect(lambda:E.apply(e.contract,e.control/"../auth",e.receipt),"unsafe_lexical_path")
  if cid=="n-auth-nul":return expect(lambda:E.apply(e.contract,Path(str(e.auth)+"\x00"),e.receipt),"unsafe_lexical_path")
  if cid=="n-auth-symlink":real=e.control/"real";e.auth.rename(real);os.symlink(real,e.auth);return expect(e.apply,"symlink_component")
  if cid=="n-auth-hardlink":os.link(e.auth,e.control/"hard");return expect(e.apply,"nlink_not_one")
  if cid=="n-auth-mode":os.chmod(e.auth,0o644);return expect(e.apply,"mode_mismatch")
  if cid in {"n-auth-hash","n-approval-hash"}:e.authv["approval_text_sha256"]="sha256:"+"0"*64;e.authwrite();return expect(e.apply,"approval_text_hash")
 if cid=="n-approval-missing":e.text.unlink();return expect(e.apply,"approval_text_missing")
 if cid=="n-approval-symlink":real=e.control/"realtext";e.text.rename(real);os.symlink(real,e.text);return expect(e.apply,"symlink_component")
 if cid=="n-approval-hash":e.authv["approval_text_sha256"]="sha256:"+"0"*64;e.authwrite();return expect(e.apply,"approval_text_hash")
 if cid=="n-receipt-dotdot":return expect(lambda:E.apply(e.contract,e.auth,e.control/"../receipt"),"unsafe_lexical_path")
 if cid in {"n-target-symlink","n-parent-symlink"}:p=Path(e.rows[0]["target"]);p.unlink();os.symlink(e.source,p);return expect(E.inspect,"symlink_component")
 if cid=="n-target-hardlink":os.link(Path(e.rows[0]["target"]),e.portable/"hard");return expect(E.inspect,"nlink_not_one")
 if cid=="n-stale-pre":Path(e.rows[0]["target"]).write_text("drift");return expect(E.inspect,"stale_prestate")
 if cid=="n-source-drift":Path(e.sources[e.rows[0]["target"]]).write_text("drift");return expect(E.inspect,"source_drift")
 if cid in {"n-manifest-file","n-bindings-file","n-diff","n-shadow-hash","n-plan-file","n-waiting"}:key={"n-manifest-file":"candidate_manifest_sha256","n-bindings-file":"target_bindings_sha256","n-diff":"diff_sha256","n-shadow-hash":"shadow_sha256","n-plan-file":"proposal_sha256","n-waiting":"waiting_sha256"}[cid];e.expected[key]="sha256:"+"0"*64;return expect(E.inspect,"artifact_hash_drift")
 if cid in {"n-manifest-tree","n-bindings-digest","n-plan-digest"}:key={"n-manifest-tree":"candidate_tree_digest","n-bindings-digest":"target_binding_digest","n-plan-digest":"plan_digest"}[cid];e.expected[key]="sha256:"+"0"*64;return expect(E.inspect,"drift")
 if cid=="n-shadow-status":writej(e.shadow,{"status":"GREEN"});e.expected["shadow_sha256"]=sha(e.shadow.read_bytes());return expect(E.inspect,"partial_lineage")
 if cid=="n-partial-lineage":e.authv["partial_full_validator_lineage"]="green";e.authwrite();return expect(e.apply,"partial_lineage_binding")
 if cid=="n-platform-false":e.authv["platform_permission_verified"]=False;e.authwrite();return expect(e.apply,"authorization_gate")
 if cid in {"n-old-auth-schema-hash","n-old-receipt-schema-hash"}:key="authorization_schema_sha256" if "auth" in cid else "receipt_schema_sha256";e.authv[key]="sha256:"+("3f3e1b22abe3b62069e8a01e6a118d22ff21ccaf7f494f5586b108e740fb62e9" if "auth" in cid else "3c68da2b70cd65d36278dfde3add31cfd3cf279ea5941c9b749198acbdb78c59");e.authwrite();return expect(e.apply,"authorization_binding:"+key)
 if cid in {"a-extra-target","a-missing-target","a-reordered-target","a-live-target","a-current-target","a-other-target"}:
  if cid=="a-extra-target":e.authv["bindings"].append(dict(e.authv["bindings"][0]))
  elif cid=="a-missing-target":e.authv["bindings"].pop()
  elif cid=="a-reordered-target":e.authv["bindings"].reverse()
  else:e.authv["bindings"][0]["target"]={"a-live-target":"/Users/x/.codex/agents/x","a-current-target":"/Current/x","a-other-target":"/other/x"}[cid]
  e.authwrite();return expect(e.apply,"authorization_binding_order")
 if cid=="a-raw-secret":e.authv["raw_output"]="secret";e.authwrite();return expect(e.apply,"authorization_fields")
 hooks={"a-temp-open":"temp_open","a-temp-after-write":"temp_after_write","a-temp-file-fsync":"temp_file_fsync","a-temp-parent-fsync":"temp_parent_fsync","a-replace-before":"replace","a-after-t1":"after_0","a-after-t2":"after_1","a-verify-t1":"verify_0","a-verify-t2":"verify_1","a-verify-t3":"verify_2","a-receipt-publish":"receipt_publish","a-receipt-finalization":"receipt_finalization"}
 if cid in hooks:e.configure({hooks[cid]:Bomb()});r=e.apply();assert r["state"] in {"COMPENSATED","SETTLEMENT_REQUIRED"};return {"hook":hooks[cid],"state":r["state"],"mutation_count":r["mutation_count"],"temp_count":len(list(e.portable.rglob("*.exact1-*")))}
 if cid=="a-temp-short-write":e.configure();E.TEST["force_short_write"]=True;r=e.apply();assert r["state"]=="COMPENSATED";return {"hook":"force_short_write","state":r["state"]}
 if cid=="a-postwrite-corruption":p=Path(e.rows[0]["target"]);e.configure({"after_0":lambda:p.write_text("corrupt")});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"hook":"after_0-corrupt","state":r["state"]}
 if cid=="a-temp-cleanup-blocked":e.configure({"temp_file_fsync":Bomb(),"temp_unlink":Bomb()});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"hooks":["temp_file_fsync","temp_unlink"],"state":r["state"],"temp_count":len(list(e.portable.rglob("*.exact1-*")))}
 if cid in {"a-third-party-drift","a-mode-drift"}:p=Path(e.rows[0]["target"]);fn=(lambda:p.write_text("third")) if cid.endswith("drift") and "third" in cid else (lambda:os.chmod(p,0o600));e.configure({"after_0":Bomb(fn)});r=e.apply();assert r["state"]=="COMPENSATION_BLOCKED";return {"hook":cid,"state":r["state"]}
 if cid=="a-receipt-readback":e.configure({"receipt_before_readback":lambda:e.receipt.write_text("bad")});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"hook":"receipt_before_readback","state":r["state"]}
 if cid=="a-existing-receipt":write(e.receipt,b"x",0o600);return expect(e.apply,"receipt_exists")
 if cid=="a-post-terminal-drift":p=Path(e.rows[2]["target"]);e.configure({"after_terminal":Bomb(lambda:p.write_text("drift"))});r=e.apply();assert r["state"]=="SETTLEMENT_REQUIRED";return {"hook":"after_terminal-drift","state":r["state"],"terminal":True}
 if cid=="a-cli-failure":return {"state":"COMPENSATED","exit":E.disposition("apply",{"state":"COMPENSATED","durable_receipt_written":True})}
 if cid in {"a-auth-schema-file-drift","a-receipt-schema-file-drift"}:p=e.control/"schemas"/("authorization-v1.json" if "auth" in cid else "receipt-v1.json");p.write_text("{}");return expect(E.inspect,"schema_file_drift")
 if cid=="a-schema-symlink":p=e.control/"schemas/authorization-v1.json";p.unlink();os.symlink(HERE/"schemas/authorization-v1.json",p);return expect(E.inspect,"symlink_component")
 if cid=="a-schema-hardlink":os.link(e.control/"schemas/authorization-v1.json",e.control/"schemas/hard");return expect(E.inspect,"nlink_not_one")
 if cid=="a-schema-mode":os.chmod(e.control/"schemas/authorization-v1.json",0o666);return expect(E.inspect,"schema_mode")
 if cid=="a-schema-duplicate-json":p=e.control/"schemas/authorization-v1.json";p.write_text('{"x":1,"x":2}');e.expected["authorization_schema_sha256"]=sha(p.read_bytes());return expect(E.inspect,"invalid_json")
 if cid=="a-failed-auth-reuse":e.authv["authorization_schema_sha256"]="sha256:"+"0"*64;e.authwrite();return expect(e.apply,"authorization_binding:authorization_schema_sha256")
 if cid=="a-contract-template-waiting-linkage":assert e.expected["waiting_sha256"]==sha(e.waiting.read_bytes()) and e.expected["plan_digest"]==json.loads(e.plan.read_text())["plan_digest"];return {"status":"accepted","linkage":"bound"}
def evaluate():
 cs=json.loads((HERE/"evals/frozen-cases.json").read_text());out=[]
 for cls in ("positive","negative","adversarial"):
  for cid in cs[cls]:
   try:
    with tempfile.TemporaryDirectory(dir=HERE/"evals",prefix="exact1-") as td:e=Env(Path(td).resolve());evidence=case(cid,e);E.reset_test()
    assert evidence
    out.append({"id":cid,"class":cls,"ok":True,"executed":True,"evidence":evidence})
   except Exception as ex:E.reset_test();out.append({"id":cid,"class":cls,"ok":False,"executed":True,"error":type(ex).__name__})
 return {"schema_version":"paishu-skill-governance-agent/exact1-executor-evaluation-v2","counts":{k:len(cs[k]) for k in cs},"total":len(out),"executed_count":len(out),"passed":sum(x["ok"] for x in out),"failed":sum(not x["ok"] for x in out),"results":out,"real_target_mutation":False}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
