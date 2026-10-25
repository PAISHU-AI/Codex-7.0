#!/usr/bin/env python3
"""One-time exact1 existing-file Live successor executor."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat
from pathlib import Path
from typing import Any
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");STAGING=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/dual-surface-test-fix-staging";CONTROL=STAGING/"live-successor-executor-staging";ENGINE=STAGING/"executor-staging/exact1_dual_surface_executor.py";ENGINE_SHA="sha256:3914d44b5bc5fbb6be15f745c93f8820e2648549fa25df61bafc23814bee71c7"
if "sha256:"+hashlib.sha256(ENGINE.read_bytes()).hexdigest()!=ENGINE_SHA:raise RuntimeError("transaction_engine_drift")
spec=importlib.util.spec_from_file_location("portable_exact1_engine",ENGINE);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
LIVE=Path("/Users/hinchamtsang/.codex/agents");TARGET=LIVE/"paishu-skill-governance-agent/tests/test_frozen_evaluation.py";SOURCE=PROJECT/"portable-runtime/.codex/agents/paishu-skill-governance-agent/tests/test_frozen_evaluation.py";PORTABLE_RECEIPT=STAGING/"executor-staging/PORTABLE-APPLY-RECEIPT.json"
FILES={"manifest":STAGING/"CANDIDATE-MANIFEST.json","bindings":STAGING/"TARGET-BINDINGS.json","diff":STAGING/"DIFF-CONTRACT.json","evaluation":STAGING/"EVALUATION-RESULTS.json","shadow":STAGING/"SHADOW-RESULTS.json","live_plan":STAGING/"LIVE-SUCCESSOR-PLAN.json","waiting":STAGING/"WAITING-APPROVAL.json"}
EXPECTED={"portable_receipt_sha256":"sha256:861fe49559f1b91db821272baef727a77f312fa4f27180ab9bbf38c75fd069a7","candidate_tree_digest":"sha256:1c7d7fe0cc120aa627a36e464314010d55011fc9bbd4eac8c3005f8f4c26b090","candidate_manifest_sha256":"sha256:be81aeed2f72527358b33782bb3d3bb1d1bfd02ef3ce9530166140e81acb57ac","target_bindings_sha256":"sha256:97a436e0b30c3a45d7b684243f5c3e13e45721097da935d5d1f758bc075bea7e","portable_binding_digest":"sha256:6d5156281442ce7c1f57cb22de70ef9401680bece20959b15eb95a14b404879e","live_successor_binding_digest":"sha256:8b93a5b888282a37894df03e88fec9b05299e958aacae33d9bce0faac39b05f2","diff_sha256":"sha256:30c703095ff7b02c9e70c9d52e904adfae0a31dcfeddd516847b167f66cf6f26","evaluation_sha256":"sha256:27f6f081ddbe4b41e0737ff50946e2da9aabb239b9e3ea58cd9e8ce068f0fea5","evaluation_run_sha256":"sha256:e648218f32cccd88fcd5efa365f7ffbce26836bd965a46548b3a58e98e19e250","shadow_sha256":"sha256:1ffe18ee3c8dbcfa043645eb093a02acdeb953b272a899888c311cba28e8eb2b","live_plan_sha256":"sha256:6d7745736406257685e09c4a5adf2673361a64f6a41f673589386496db46a603","live_plan_digest":"sha256:bd9abccbb8203db603ba8c0cca3cadd263616bb3aa16df1048de03dc50da7a0b","parent_waiting_sha256":"sha256:5cad4818b36154e30f554e62e741ceead97b79011c7a08ad40f902ad9002b847","authorization_schema_sha256":"sha256:21b5cbc00a3e3dfbe7563f42c6149b24e32acc9da72b2b591487e1c3c91cee9e","receipt_schema_sha256":"sha256:c83339ab0fc076a6b6883f3171875ae414e07927ee1c101286466e020f2e239d"}
AUTH_SCHEMA="paishu-skill-governance-agent/exact1-live-successor-authorization-v1";RECEIPT_SCHEMA="paishu-skill-governance-agent/exact1-live-successor-receipt-v1";CONTRACT_SCHEMA="paishu-skill-governance-agent/exact1-live-successor-contract-v1";TEST:dict[str,Any]|None=None
class PromoterError(RuntimeError):pass
def cfg(k,d):return TEST.get(k,d) if TEST else d
def configure_for_test(v):
 global TEST;TEST=v
def reset_test():
 global TEST;TEST=None;B.reset_test()
def canonical(v):return B.canonical(v)
def sha_bytes(v):return B.sha_bytes(v)
def sha_file(p):return B.sha_file(Path(p))
def executor_sha256():return sha_file(Path(__file__))
def configure_engine(faults=None):
 config={"control":Path(cfg("control",CONTROL)),"portable":Path(cfg("live",LIVE)),"faults":faults if faults is not None else cfg("faults",{})}
 if cfg("partial_write",None) is not None:config["partial_write"]=cfg("partial_write",None)
 B.reset_test();B.configure_for_test(config);B.RECEIPT_SCHEMA=RECEIPT_SCHEMA;B.executor_sha256=executor_sha256
def load_json(p,mode=None,root=None):
 try:return B.load_json(Path(p),mode,Path(root) if root else None)
 except B.PromoterError as e:raise PromoterError(str(e)) from e
def read_regular(p,mode=None,root=None):
 try:return B.read_regular(Path(p),mode,Path(root) if root else None)
 except B.PromoterError as e:raise PromoterError(str(e)) from e
def chain(p,root):
 try:return B.chain(Path(p),Path(root))
 except B.PromoterError as e:raise PromoterError(str(e)) from e
def verify_schemas():
 control=Path(cfg("control",CONTROL));exp=cfg("expected",EXPECTED)
 for n,k in (("authorization-v1.json","authorization_schema_sha256"),("receipt-v1.json","receipt_schema_sha256")):
  p=control/"schemas"/n;raw,s=read_regular(p,root=control)
  if stat.S_IMODE(s.st_mode)!=0o644:raise PromoterError("schema_mode")
  if sha_bytes(raw)!=exp[k]:raise PromoterError("schema_file_drift:"+k)
  load_json(p,root=control)
def artifact_row():
 verify_schemas();root=Path(cfg("staging",STAGING));paths=cfg("files",FILES);exp=cfg("expected",EXPECTED);keymap={"manifest":"candidate_manifest_sha256","bindings":"target_bindings_sha256","diff":"diff_sha256","evaluation":"evaluation_sha256","shadow":"shadow_sha256","live_plan":"live_plan_sha256","waiting":"parent_waiting_sha256"};vals={}
 for k,p in paths.items():
  p=Path(p);vals[k],_=load_json(p,root=root)
  if sha_file(p)!=exp[keymap[k]]:raise PromoterError("artifact_hash_drift:"+k)
 receipt_path=Path(cfg("portable_receipt",PORTABLE_RECEIPT));receipt,_=load_json(receipt_path,0o600,root)
 if sha_file(receipt_path)!=exp["portable_receipt_sha256"] or receipt.get("state")!="COMMITTED" or receipt.get("durable_receipt_written") is not True or receipt.get("terminal_commit_reached") is not True or receipt.get("mutation_count")!=1:raise PromoterError("portable_receipt_lineage")
 if vals["manifest"].get("candidate_tree_digest")!=exp["candidate_tree_digest"]:raise PromoterError("candidate_tree_drift")
 portable=vals["bindings"].get("portable");live=vals["bindings"].get("live_successor")
 if sha_bytes(canonical(portable))!=exp["portable_binding_digest"] or vals["bindings"].get("portable_binding_digest")!=exp["portable_binding_digest"]:raise PromoterError("portable_lineage_drift")
 if not isinstance(live,list) or len(live)!=1 or live[0].get("target")!=str(Path(cfg("target",TARGET))):raise PromoterError("live_binding_set")
 if sha_bytes(canonical(live))!=exp["live_successor_binding_digest"] or vals["bindings"].get("live_successor_binding_digest")!=exp["live_successor_binding_digest"]:raise PromoterError("live_binding_drift")
 if sha_bytes(canonical(vals["live_plan"].get("plan")))!=exp["live_plan_digest"] or vals["live_plan"].get("plan_digest")!=exp["live_plan_digest"]:raise PromoterError("live_plan_digest_drift")
 if vals["evaluation"].get("status")!="PASS" or vals["shadow"].get("status")!="PASS" or vals["waiting"].get("status")!="WAITING_APPROVAL":raise PromoterError("lineage_status")
 return live[0]
def prepared():
 row=artifact_row();live=Path(cfg("live",LIVE));target=Path(cfg("target",TARGET));source=Path(cfg("source",SOURCE));project=Path(cfg("project",PROJECT));chain(target,live);pre,s=read_regular(target,root=live)
 if hashlib.sha256(pre).hexdigest()!=row["pre_sha256"] or stat.S_IMODE(s.st_mode)!=0o644:raise PromoterError("stale_live_prestate")
 post,ss=read_regular(source,root=project)
 if hashlib.sha256(post).hexdigest()!=row["post_sha256"] or stat.S_IMODE(ss.st_mode)!=0o644:raise PromoterError("portable_source_drift")
 return {**row,"target_path":target,"source_path":source,"pre":pre,"post":post}
def inspect():
 r=prepared();return {"schema_version":"paishu-skill-governance-agent/exact1-live-successor-inspect-v1","ok":True,"target_count":1,"targets":[{k:r[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}],"portable_binding_lineage_only":True,"platform_permission_verified":False,"mutation_performed":False}
def verify_post(r):
 B.fault("postverify");raw,s=read_regular(r["target_path"],root=Path(cfg("live",LIVE)))
 if hashlib.sha256(raw).hexdigest()!=r["post_sha256"]:raise PromoterError("posthash_verify")
 if stat.S_IMODE(s.st_mode)!=r["final_mode"]:raise PromoterError("postmode_verify")
def compensate(r):
 try:
  raw,s=read_regular(r["target_path"],root=Path(cfg("live",LIVE)));digest=hashlib.sha256(raw).hexdigest()
  if digest==r["pre_sha256"] and stat.S_IMODE(s.st_mode)==0o644:return True
  if digest!=r["post_sha256"] or stat.S_IMODE(s.st_mode)!=r["final_mode"]:return False
  B.replace(r["target_path"],r["pre"],0o644);return True
 except Exception:return False
def validate_authorization(auth_path,contract_path,receipt_path):
 control=Path(cfg("control",CONTROL));chain(auth_path,control);chain(contract_path,control);chain(Path(receipt_path).parent,control)
 if Path(receipt_path).exists() or Path(receipt_path).is_symlink():raise PromoterError("receipt_exists")
 auth,_=load_json(auth_path,0o600,control);contract,craw=load_json(contract_path,root=control)
 allowed={"schema_version","approved","platform_permission_verified","executor_sha256","apply_contract_sha256","apply_contract_digest","authorization_schema_sha256","receipt_schema_sha256","portable_receipt_sha256","candidate_tree_digest","candidate_manifest_sha256","target_bindings_sha256","portable_binding_digest","live_successor_binding_digest","diff_sha256","evaluation_sha256","evaluation_run_sha256","shadow_sha256","live_plan_sha256","live_plan_digest","parent_waiting_sha256","bindings","approval_text_path","approval_text_sha256"}
 if set(auth)!=allowed:raise PromoterError("authorization_fields")
 if auth.get("schema_version")!=AUTH_SCHEMA or auth.get("approved") is not True or auth.get("platform_permission_verified") is not True:raise PromoterError("authorization_gate")
 if contract.get("schema_version")!=CONTRACT_SCHEMA or contract.get("target_count")!=1 or contract.get("transaction_engine_sha256")!=ENGINE_SHA:raise PromoterError("contract_shape")
 body={k:v for k,v in contract.items() if k!="contract_digest"}
 if contract.get("contract_digest")!=sha_bytes(canonical(body)):raise PromoterError("contract_digest")
 exp=cfg("expected",EXPECTED);required={"executor_sha256":executor_sha256(),"apply_contract_sha256":sha_bytes(craw),"apply_contract_digest":contract["contract_digest"],**exp}
 for k,v in required.items():
  if auth.get(k)!=v:raise PromoterError("authorization_binding:"+k)
 r=prepared();binding=[{k:r[k] for k in ("target","pre_sha256","post_sha256","kind","final_mode")}]
 if auth.get("bindings")!=binding:raise PromoterError("authorization_binding_order")
 text,_=read_regular(Path(auth.get("approval_text_path")),0o600,control)
 if sha_bytes(text)!=auth.get("approval_text_sha256"):raise PromoterError("approval_text_hash")
 values=[*required.values(),"platform_permission_verified=true"]
 for b in binding:values.extend([b["target"],b["pre_sha256"],b["post_sha256"],b["kind"],str(b["final_mode"])])
 for v in values:
  if str(v).encode() not in text:raise PromoterError("approval_text_missing_binding")
 return auth,contract
def apply(contract,authorization,receipt_path):
 configure_engine();auth,ct=validate_authorization(authorization,contract,receipt_path);r=prepared();B.fault("after_preflight");touched=False;complete=False;terminal=False
 try:
  touched=True;B.replace(r["target_path"],r["post"],r["final_mode"]);B.fault("after_replace");verify_post(r);complete=True;terminal=True;B.fault("after_terminal");state="COMMITTED"
 except Exception as e:
  state="SETTLEMENT_REQUIRED" if terminal else ("COMPENSATION_BLOCKED" if "temp_cleanup_blocked" in str(e) else ("COMPENSATED" if compensate(r) else "COMPENSATION_BLOCKED"))
  body={"state":state,"terminal_commit_reached":terminal,"mutation_performed":touched,"mutation_count":1 if complete else 0,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"live_successor_binding_digest":cfg("expected",EXPECTED)["live_successor_binding_digest"],"error_class":type(e).__name__}
  try:return B.receipt(receipt_path,body)
  except Exception as re:return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED" if terminal else state,"durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(re).__name__}
 body={"state":state,"terminal_commit_reached":True,"mutation_performed":True,"mutation_count":1,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"live_successor_binding_digest":cfg("expected",EXPECTED)["live_successor_binding_digest"]}
 try:return B.receipt(receipt_path,body)
 except Exception as e:return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(e).__name__}
def disposition(cmd,out):return B.disposition(cmd,out)
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("inspect");a=s.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:out=inspect() if n.cmd=="inspect" else apply(Path(n.contract),Path(n.authorization),Path(n.receipt))
 except Exception as e:print(json.dumps({"ok":False,"error":str(e)},sort_keys=True));return 2
 print(json.dumps(out,sort_keys=True,indent=2));return disposition(n.cmd,out)
if __name__=="__main__":raise SystemExit(main())
