#!/usr/bin/env python3
from __future__ import annotations
import hashlib, importlib.util, json, os, stat, tempfile
from pathlib import Path
from typing import Any, Callable

HERE=Path(__file__).resolve().parent; EP=HERE/"exact17_portable_promoter.py"
spec=importlib.util.spec_from_file_location("exact17",EP); assert spec and spec.loader
E=importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
def sha(b:bytes)->str:return "sha256:"+hashlib.sha256(b).hexdigest()
def write(p:Path,b:bytes,mode:int=0o600):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,mode)
def writej(p:Path,v:Any,mode:int=0o600):write(p,json.dumps(v,sort_keys=True,indent=2).encode()+b"\n",mode)
class Bomb:
 def __init__(self,fn:Callable[[],None]|None=None):self.f=False;self.fn=fn
 def __call__(self):
  if not self.f:self.f=True; self.fn and self.fn(); raise RuntimeError("fault")
class Env:
 def __init__(self,root:Path):
  self.root=root;self.control=root/"control";self.portable=root/"portable";self.agent_root=self.portable/E.DIRECTORY_SUFFIXES[0];self.source=root/"source";self.control.mkdir();self.portable.mkdir();self.source.mkdir();self.rows=[];self.pre={};self.post={};patches=[]
  for i in range(3):
   t=self.portable/f"existing-{i}.txt"; pre=f"old-{i}\nTOKEN-{i}\n".encode(); post=f"old-{i}\nNEW-{i}\n".encode();write(t,pre,0o644 if i==1 else 0o600);self.pre[str(t)]=(pre,stat.S_IMODE(os.lstat(t).st_mode));self.post[str(t)]=post
   patches.append({"target":str(t),"search_text":f"TOKEN-{i}","replacement_text":f"NEW-{i}"})
   self.rows.append({"kind":"exact_replace_patch","patch_index":i,"source":"PATCH","source_sha256":"PATCHSHA","target":str(t),"prestate":sha(pre),"post_sha256":sha(post)})
  for i in range(14):
   s=self.source/f"agent/{i:02d}.txt"; data=f"candidate-{i}\n".encode();write(s,data,0o644);t=self.agent_root/f"{i:02d}.txt";self.post[str(t)]=data
   self.rows.append({"kind":"create","source":str(s),"source_sha256":sha(data),"target":str(t),"prestate":"absent","post_sha256":sha(data)})
  self.rows.sort(key=lambda x:x["target"]);self.patches=self.source/"patches.json";writej(self.patches,{"patches":patches});psha=sha(self.patches.read_bytes())
  for r in self.rows:
   if r["kind"]=="exact_replace_patch":r["source"]=str(self.patches);r["source_sha256"]=psha
  self.bindings=self.source/"bindings.json";td=sha(E.canonical(self.rows));writej(self.bindings,{"bindings":self.rows,"target_binding_digest":td})
  tree="sha256:"+"1"*64;self.manifest=self.source/"manifest.json";writej(self.manifest,{"candidate_tree_digest":tree})
  plan={"targets":[r["target"] for r in self.rows],"target_binding_digest":td};pd=sha(E.canonical(plan));self.proposal=self.source/"proposal.json";writej(self.proposal,{"plan":plan,"plan_digest":pd})
  self.expected={"target_bindings_sha256":sha(self.bindings.read_bytes()),"candidate_manifest_sha256":sha(self.manifest.read_bytes()),"integration_patch_sha256":psha,"proposal_sha256":sha(self.proposal.read_bytes()),"target_binding_digest":td,"candidate_tree_digest":tree,"plan_digest":pd,"authorization_schema_sha256":sha((HERE/"schemas/authorization-v1.json").read_bytes()),"receipt_schema_sha256":sha((HERE/"schemas/receipt-v1.json").read_bytes())}
  self.contract=self.control/"contract.json";body={"schema_version":E.CONTRACT_SCHEMA,"terminal_target":self.rows[-1]["target"],"target_count":17};cd=sha(E.canonical(body));writej(self.contract,{**body,"contract_digest":cd});self.contract_sha=sha(self.contract.read_bytes())
  self.simple=[]
  for r in self.rows:
   fm=stat.S_IMODE(os.lstat(r["target"]).st_mode) if r["kind"]=="exact_replace_patch" else stat.S_IMODE(os.lstat(r["source"]).st_mode)
   self.simple.append({**{k:r[k] for k in ("target","prestate","post_sha256","kind")},"final_mode":fm})
  self.dirs=[{"target":str(self.portable/s),"prestate":"absent","kind":"create_directory","final_mode":0o755} for s in E.DIRECTORY_SUFFIXES]
  self.text=self.control/"approval.txt";required=[E.executor_sha256(),self.contract_sha,cd,self.expected["proposal_sha256"],pd,self.expected["integration_patch_sha256"],self.expected["authorization_schema_sha256"],self.expected["receipt_schema_sha256"],tree,self.expected["candidate_manifest_sha256"],self.expected["target_bindings_sha256"],td,"platform_permission_verified=true"]
  for r in self.simple:required.extend([r["target"],r["prestate"],r["post_sha256"],r["kind"],str(r["final_mode"])])
  for r in self.dirs:required.extend([r["target"],r["prestate"],r["kind"],str(r["final_mode"])])
  write(self.text,("\n".join(required)+"\n").encode(),0o600)
  self.auth=self.control/"authorization.json";self.authv={"schema_version":E.AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha256(),"apply_contract_sha256":self.contract_sha,"apply_contract_digest":cd,"plan_sha256":self.expected["proposal_sha256"],"plan_digest":pd,"integration_patch_sha256":self.expected["integration_patch_sha256"],"authorization_schema_sha256":self.expected["authorization_schema_sha256"],"receipt_schema_sha256":self.expected["receipt_schema_sha256"],"candidate_tree_digest":tree,"candidate_manifest_sha256":self.expected["candidate_manifest_sha256"],"target_bindings_sha256":self.expected["target_bindings_sha256"],"target_binding_digest":td,"bindings":self.simple,"directory_bindings":self.dirs,"approval_text_path":str(self.text),"approval_text_sha256":sha(self.text.read_bytes())};writej(self.auth,self.authv,0o600);self.receipt=self.control/"receipt.json";self.configure()
 def configure(self,faults=None):E.reset_test();E.configure_for_test({"bindings":str(self.bindings),"manifest":str(self.manifest),"patches":str(self.patches),"proposal":str(self.proposal),"portable":str(self.portable),"control":str(self.control),"control_source_root":str(self.source),"expected":self.expected,"faults":faults or {}})
 def rewrite_auth(self):writej(self.auth,self.authv,0o600)
 def apply(self):return E.apply(self.contract,self.auth,self.receipt)
 def prestate(self):
  for p,(b,m) in self.pre.items():assert Path(p).read_bytes()==b and stat.S_IMODE(os.lstat(p).st_mode)==m
  for r in self.rows:
   if r["kind"]=="create":assert not Path(r["target"]).exists()
def fail(fn):
 try:fn()
 except Exception:return
 raise AssertionError("expected failure")
def run_case(cid:str,env:Env):
 if cid=="p01-inspect-zero-write": assert E.inspect()["mutation_performed"] is False;env.prestate()
 elif cid=="p02-success-transaction-mode-preserved":
  assert env.apply()["state"]=="COMMITTED"
  for p,(_,m) in env.pre.items():assert stat.S_IMODE(os.lstat(p).st_mode)==m
  for r in env.rows:
   if r["kind"]=="create":assert stat.S_IMODE(os.lstat(r["target"]).st_mode)==0o644
  assert stat.S_IMODE(os.lstat(env.agent_root).st_mode)==0o755
 elif cid=="p03-existing-patch":env.apply();r=next(x for x in env.rows if x["kind"]=="exact_replace_patch");assert Path(r["target"]).read_bytes()==env.post[r["target"]]
 elif cid=="p04-absent-no-overwrite":env.apply();assert all(Path(r["target"]).exists() for r in env.rows if r["kind"]=="create")
 elif cid=="p05-preterminal-compensation":env.configure({"after_5":Bomb()});assert env.apply()["state"]=="COMPENSATED";env.prestate()
 elif cid=="p06-terminal-settlement":env.configure({"after_terminal":Bomb()});assert env.apply()["state"]=="SETTLEMENT_REQUIRED"
 elif cid=="p07-partial-receipt-write-loop":env.configure();E.TEST["temp_partial_write_max"]=7;r=env.apply();assert r["state"]=="COMMITTED" and r["durable_receipt_written"] is True
 elif cid=="n01-stale-prehash":r=next(x for x in env.rows if x["kind"]=="exact_replace_patch");Path(r["target"]).write_text("drift");fail(E.inspect)
 elif cid=="n02-source-drift":Path(next(r["source"] for r in env.rows if r["kind"]=="create")).write_text("drift");fail(E.inspect)
 elif cid=="n03-candidate-drift":env.expected["candidate_tree_digest"]="sha256:"+"2"*64;fail(E.inspect)
 elif cid=="n04-plan-drift":env.expected["plan_digest"]="sha256:"+"2"*64;fail(E.inspect)
 elif cid=="n05-target-binding-drift":env.expected["target_binding_digest"]="sha256:"+"2"*64;fail(E.inspect)
 elif cid=="n06-auth-mode":os.chmod(env.auth,0o644);fail(env.apply)
 elif cid=="n07-auth-path":env.authv["approval_text_path"]="relative";env.rewrite_auth();fail(env.apply)
 elif cid=="n08-auth-hash":env.authv["approval_text_sha256"]="sha256:"+"0"*64;env.rewrite_auth();fail(env.apply)
 elif cid=="n09-approval-text-missing-binding":write(env.text,b"missing\n",0o600);env.authv["approval_text_sha256"]=sha(env.text.read_bytes());env.rewrite_auth();fail(env.apply)
 elif cid=="n10-platform-false":env.authv["platform_permission_verified"]=False;env.rewrite_auth();fail(env.apply)
 elif cid=="n11-auth-symlink":real=env.control/"real-auth";env.auth.rename(real);os.symlink(real,env.auth);fail(env.apply)
 elif cid=="n12-auth-hardlink":os.link(env.auth,env.control/"auth-hardlink");fail(env.apply)
 elif cid=="n13-approval-text-missing":env.text.unlink();fail(env.apply)
 elif cid=="n14-auth-dotdot":fail(lambda:E.apply(env.contract,env.control/"../outside-auth",env.receipt))
 elif cid=="n15-approval-dotdot":env.authv["approval_text_path"]=str(env.control/"../outside-text");env.rewrite_auth();fail(env.apply)
 elif cid=="n16-receipt-dotdot":r=env.control/"../outside-receipt";fail(lambda:E.apply(env.contract,env.auth,r))
 elif cid=="a01-extra-binding":env.authv["bindings"].append({"target":str(env.portable/"extra"),"prestate":"absent","post_sha256":"sha256:"+"0"*64,"kind":"create"});env.rewrite_auth();fail(env.apply)
 elif cid=="a02-missing-binding":env.authv["bindings"].pop();env.rewrite_auth();fail(env.apply)
 elif cid=="a03-reordered-binding":env.authv["bindings"].reverse();env.rewrite_auth();fail(env.apply)
 elif cid=="a04-symlink-target":p=Path(next(r["target"] for r in env.rows if r["kind"]=="create"));p.parent.mkdir();os.symlink(env.source,p);fail(E.inspect)
 elif cid=="a05-hardlink-target":r=next(x for x in env.rows if x["kind"]=="exact_replace_patch");p=Path(r["target"]);q=p.with_name("hard");os.link(p,q);fail(E.inspect)
 elif cid=="a06-fsync-fault":env.configure({"fsync":Bomb()});assert env.apply()["state"] in {"COMPENSATED","COMPENSATION_BLOCKED"}
 elif cid=="a07-direct-live-smuggling":env.authv["bindings"][0]["target"]=str(env.root/"live");env.rewrite_auth();fail(env.apply)
 elif cid=="a08-secret-raw-output":env.authv["raw_output"]="secret";env.rewrite_auth();fail(env.apply)
 elif cid=="a09-compensation-mismatch":
  victim=Path(next(r["target"] for r in env.rows if r["kind"]=="create"));env.configure({"after_5":Bomb(lambda: victim.write_text("third-party-drift"))});assert env.apply()["state"]=="COMPENSATION_BLOCKED"
 elif cid=="a10-link-fault":env.configure({"link":Bomb()});assert env.apply()["state"]=="COMPENSATED";env.prestate()
 elif cid=="a11-replace-fault":env.configure({"replace":Bomb()});assert env.apply()["state"]=="COMPENSATED";env.prestate()
 elif cid=="a12-post-terminal-drift":env.configure({"after_terminal":Bomb()});assert env.apply()["state"]=="SETTLEMENT_REQUIRED";p=Path(env.rows[-1]["target"]);p.write_text("post-terminal-drift");fail(E.inspect)
 elif cid=="a13-temp-fault":env.configure({"temp":Bomb()});assert env.apply()["state"]=="COMPENSATED";env.prestate()
 elif cid=="a14-symlink-parent":p=env.agent_root;os.symlink(env.source,p);fail(E.inspect)
 elif cid=="a15-postwrite-verify-fault":env.configure({"verify_3":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED" and r["mutation_count"]==3;env.prestate()
 elif cid=="a16-postwrite-corruption":
  victim=Path(env.rows[3]["target"]);env.configure({"after_3":lambda:victim.write_text("corrupt")});r=env.apply();assert r["state"]=="COMPENSATION_BLOCKED" and r["mutation_count"]==3
 elif cid=="a17-final-verify-failure":env.configure({"verify_16":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED" and r["terminal_commit_reached"] is False and r["mutation_count"]==16;env.prestate()
 elif cid=="a18-terminal-receipt-finalization-failure":env.configure({"receipt_finalization":Bomb()});r=env.apply();assert r["state"]=="SETTLEMENT_REQUIRED" and r["terminal_commit_reached"] is True and r["durable_receipt_written"] is False
 elif cid=="a19-temp-file-fsync-fault":env.configure({"temp_file_fsync":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED";assert not list(env.portable.rglob("*.exact17-*"));env.prestate()
 elif cid=="a20-temp-parent-fsync-fault":env.configure({"temp_parent_fsync":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED";assert not list(env.portable.rglob("*.exact17-*"));env.prestate()
 elif cid=="a21-temp-unlink-fault-manual-check":
  env.configure({"temp_file_fsync":Bomb(),"temp_unlink":Bomb()});r=env.apply();res=list(env.portable.rglob("*.exact17-*"));assert r["state"]=="COMPENSATION_BLOCKED" and len(res)==1 and res[0].is_file()
 elif cid=="a22-cli-disposition":
  assert E.disposition("inspect",{"ok":True,"mutation_performed":False})==0
  assert E.disposition("apply",{"state":"COMMITTED","durable_receipt_written":True})==0
  assert E.disposition("apply",{"state":"COMPENSATED","durable_receipt_written":True})!=0
  assert E.disposition("apply",{"state":"COMPENSATION_BLOCKED","durable_receipt_written":True})!=0
  assert E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False})!=0
 elif cid=="a23-link-cleanup-failure":
  env.configure({"link":Bomb(),"temp_unlink":Bomb()});r=env.apply();res=list(env.portable.rglob("*.exact17-*"));assert r["state"]=="COMPENSATION_BLOCKED" and len(res)==1 and all("exact17-" in p.name for p in res)
 elif cid=="a24-replace-cleanup-failure":
  env.configure({"replace":Bomb(),"temp_unlink":Bomb()});r=env.apply();res=list(env.portable.rglob("*.exact17-*"));assert r["state"]=="COMPENSATION_BLOCKED" and len(res)==1 and all("exact17-" in p.name for p in res)
 elif cid=="a25-created-directory-residue":
  residue=env.agent_root/"residue";env.configure({"after_3":Bomb(lambda:residue.write_text("unbound"))});r=env.apply();assert r["state"]=="COMPENSATION_BLOCKED" and residue.exists()
 elif cid=="a26-precreated-empty-directory":p=env.agent_root;p.mkdir(mode=0o755);fail(E.inspect);env.prestate()
 elif cid=="a27-precreated-wrong-mode-directory":p=env.agent_root;p.mkdir(mode=0o700);fail(E.inspect);env.prestate()
 elif cid=="a28-directory-symlink":os.symlink(env.source,env.agent_root);fail(E.inspect);env.prestate()
 elif cid=="a29-directory-preflight-drift":
  p=env.agent_root;env.configure({"after_full_preflight":lambda:p.mkdir(mode=0o755)});r=env.apply();assert r["state"]=="COMPENSATED" and r["mutation_count"]==0;env.prestate()
 elif cid=="a30-postcreate-directory-mode-drift":
  p=env.agent_root;env.configure({"after_directories":Bomb(lambda:os.chmod(p,0o700))});r=env.apply();assert r["state"]=="COMPENSATION_BLOCKED" and p.exists()
 elif cid in {"a31-first-directory-fsync-failure","a32-middle-directory-fsync-failure","a33-last-directory-fsync-failure"}:
  index={"a31-first-directory-fsync-failure":0,"a32-middle-directory-fsync-failure":3,"a33-last-directory-fsync-failure":5}[cid];env.configure({f"dir_after_mkdir_{index}":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED" and r["terminal_commit_reached"] is False and r["mutation_count"]==0;assert not any(Path(x["target"]).exists() or Path(x["target"]).is_symlink() for x in env.dirs);env.prestate()
 elif cid=="a34-middle-directory-postverify-failure":env.configure({"dir_before_verify_3":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED" and r["mutation_count"]==0;assert not any(Path(x["target"]).exists() for x in env.dirs);env.prestate()
 elif cid=="a35-next-directory-mkdir-preoccupation":env.configure({"dir_before_mkdir_3":Bomb()});r=env.apply();assert r["state"]=="COMPENSATED" and r["mutation_count"]==0;assert not any(Path(x["target"]).exists() for x in env.dirs);env.prestate()
 elif cid=="a36-middle-directory-mode-drift":
  p=Path(env.dirs[3]["target"]);env.configure({"dir_before_verify_3":lambda:os.chmod(p,0o700)});r=env.apply();assert r["state"]=="COMPENSATION_BLOCKED" and p.exists()
 else:raise AssertionError(cid)
def evaluate()->dict[str,Any]:
 cases=json.loads((HERE/"evals/frozen-cases.json").read_text());results=[]
 for cls in ("positive","negative","adversarial"):
  for cid in cases[cls]:
   try:
    with tempfile.TemporaryDirectory(prefix="exact17-eval-") as td:env=Env(Path(td).resolve());run_case(cid,env);E.reset_test()
    results.append({"id":cid,"class":cls,"ok":True})
   except Exception as exc:E.reset_test();results.append({"id":cid,"class":cls,"ok":False,"error":type(exc).__name__})
 return {"schema_version":"paishu-skill-governance-agent/exact17-evaluation-v1","counts":{k:len(cases[k]) for k in ("positive","negative","adversarial")},"total":len(results),"passed":sum(x["ok"] for x in results),"failed":sum(not x["ok"] for x in results),"results":results,"runtime_target_mutation":False}
if __name__=="__main__":
 result=evaluate();print(json.dumps(result,sort_keys=True,indent=2));raise SystemExit(0 if result["failed"]==0 else 1)
