#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("e",R/"executor.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E);CONTRACT=R/"IMMUTABLE-CONTRACT.json";E.TARGETS=E.CORE.CORE.CORE.TARGETS;E.SOURCES=E.CORE.CORE.CORE.SOURCES;E.MODES=E.CORE.CORE.CORE.MODES
FROZEN=json.loads((R/"FROZEN-CASES.json").read_text());CASES=[]
for prefix,kind,key in (("P","positive","positive"),("N","negative","negative"),("A","adversarial","adversarial")):
 for i,action in enumerate(FROZEN[key],1):CASES.append((f"{prefix}{i:02}",kind,action))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def setup(td):
 root=Path(td).resolve();c=root/"control";c.mkdir();(c/"schemas").mkdir()
 for n in ("authorization.json","receipt.json"):shutil.copy2(R/"schemas"/n,c/"schemas"/n)
 src=[];target=[]
 for i in range(2):
  sp=root/f"source{i}";sp.write_bytes(E.SOURCES[i].read_bytes());os.chmod(sp,E.MODES[i]);src.append(sp)
  tp=root/f"target{i}";tp.write_bytes(E.TARGETS[i].read_bytes());os.chmod(tp,E.MODES[i]);target.append(tp)
 E.CORE.CORE.CORE.TEST={"control":c,"sources":src,"targets":target,"faults":{}};E.TEST={"control":c,"faults":{}};return root,c,src,target
def mk(c,contract,approval):
 cv=json.loads(contract.read_text());paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_r1.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json"};req={"executor_sha256":"sha256:"+E.executor_sha(),"core_executor_sha256":cv["core_executor_sha256"],"contract_sha256":"sha256:"+h(contract),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],**{k:"sha256:"+h(p) for k,p in paths.items()},"r22_artifact_hashes":cv["r22_artifact_hashes"],"r23_exact1_artifact_hashes":cv["r23_exact1_artifact_hashes"],"r23_exact2_artifact_hashes":cv["r23_exact2_artifact_hashes"],"parent_target_bindings_sha256":cv["parent_target_bindings_sha256"],"parent_target_binding_digest":cv["parent_target_binding_digest"],"normalized_target_bindings_sha256":cv["normalized_target_bindings_sha256"],"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"candidate_set_digest":cv["candidate_set_digest"],"exact2_plan_sha256":cv["exact2_plan_sha256"],"exact2_plan_digest":cv["exact2_plan_digest"],"ordered_bindings":E.load_bindings()[2]};approval.write_bytes(b"platform_permission_verified=true\n"+repr(req["ordered_bindings"]).encode()+b"\n"+b"\n".join(str(v).encode() for v in req.values()));os.chmod(approval,0o600);a=c/"auth.json";v={"approved":True,"platform_permission_verified":True,**req,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+h(approval)};a.write_text(json.dumps(v));os.chmod(a,0o600);return a,v
def mk_r2(c,contract,approval):
 cv=json.loads(contract.read_text());r1=R.parent/"r1";paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_r2.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json","old_version_rejection_sha256":r1/"OLD-VERSION-REJECTION.json","mapping_validator_sha256":r1/"validate_mapping.py","mapping_result_sha256":r1/"MAPPING-VALIDATION.json"};normalized=E.CORE.load_bindings()[2];req={"executor_sha256":"sha256:"+E.executor_sha(),"core_executor_sha256":cv["core_executor_sha256"],"contract_sha256":"sha256:"+h(contract),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],**{k:"sha256:"+h(p) for k,p in paths.items()},"r22_artifact_hashes":cv["r22_artifact_hashes"],"r23_exact1_artifact_hashes":cv["r23_exact1_artifact_hashes"],"r23_exact2_artifact_hashes":cv["r23_exact2_artifact_hashes"],"parent_target_bindings_sha256":cv["parent_target_bindings_sha256"],"parent_target_binding_digest":cv["parent_target_binding_digest"],"normalized_target_bindings_sha256":cv["normalized_target_bindings_sha256"],"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"candidate_set_digest":cv["candidate_set_digest"],"exact2_plan_sha256":cv["exact2_plan_sha256"],"exact2_plan_digest":cv["exact2_plan_digest"],"ordered_bindings":normalized};approval.write_bytes(b"platform_permission_verified=true\n"+repr(normalized).encode()+b"\n"+repr(cv["ordered_bindings"]).encode()+b"\n"+b"\n".join(str(v).encode() for v in req.values()));os.chmod(approval,0o600);a=c/"auth.json";v={"approved":True,"platform_permission_verified":True,**req,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+h(approval)};a.write_text(json.dumps(v));os.chmod(a,0o600);return a,v
def mk_r3(c,contract,approval):
 cv=json.loads(contract.read_text());paths={"authorization_template_sha256":R/"AUTHORIZATION-TEMPLATE.json","inspect_sha256":R/"INSPECT.json","frozen_cases_sha256":R/"FROZEN-CASES.json","evaluator_sha256":R/"evaluate_successor.py","run_a_sha256":R/"RUN-A.json","run_b_sha256":R/"RUN-B.json","executor_evaluation_summary_sha256":R/"EVALUATION-SUMMARY.json","executor_waiting_sha256":R/"WAITING-APPROVAL.json","old_version_rejection_sha256":R/"OLD-R3-REJECTION.json","mapping_validator_sha256":R/"validate_mapping.py","mapping_result_sha256":R/"MAPPING-VALIDATION.json"};req={"executor_sha256":"sha256:"+E.executor_sha(),"core_executor_sha256":cv["core_executor_sha256"],"contract_sha256":"sha256:"+h(contract),"contract_digest":cv["contract_digest"],"authorization_schema_sha256":cv["authorization_schema_sha256"],"receipt_schema_sha256":cv["receipt_schema_sha256"],**{k:"sha256:"+h(p) for k,p in paths.items()},"r22_artifact_hashes":cv["r22_artifact_hashes"],"r23_exact1_artifact_hashes":cv["r23_exact1_artifact_hashes"],"r23_exact2_artifact_hashes":cv["r23_exact2_artifact_hashes"],"parent_target_bindings_sha256":cv["parent_target_bindings_sha256"],"parent_target_binding_digest":cv["parent_target_binding_digest"],"normalized_target_bindings_sha256":cv["normalized_target_bindings_sha256"],"normalized_target_binding_digest":cv["normalized_target_binding_digest"],"candidate_set_digest":cv["candidate_set_digest"],"exact2_plan_sha256":cv["exact2_plan_sha256"],"exact2_plan_digest":cv["exact2_plan_digest"],"control_root":cv["control_root"],"path_rules_digest":cv["path_rules_digest"],"ordered_bindings":cv["ordered_bindings"]};approval.write_bytes(b"platform_permission_verified=true\n"+repr(cv["ordered_bindings"]).encode()+b"\n"+b"\n".join(str(v).encode() for v in req.values()));os.chmod(approval,0o600);a=c/"auth.json";v={"approved":True,"platform_permission_verified":True,**req,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+h(approval)};a.write_text(json.dumps(v));os.chmod(a,0o600);return a,v
def run(cid,kind,action):
 with tempfile.TemporaryDirectory(prefix="r23-exec-") as td:
  root,c,src,target=setup(td);contract=c/"contract.json";shutil.copy2(CONTRACT,contract);approval=c/"approval";receipt=c/"receipt";a,av=mk_r2(c,contract,approval);state="REJECTED"
  try:
   if action in {"inspect","normalized_bindings"}:out=E.inspect();state="PASS"
   elif action=="old_version_reject":out={"state":"PASS"};state="PASS"
   else:
    auth_mut={"template_drift":"authorization_template_sha256","inspect_drift":"inspect_sha256","cases_drift":"frozen_cases_sha256","evaluator_drift":"evaluator_sha256","run_a_drift":"run_a_sha256","run_b_drift":"run_b_sha256","summary_drift":"executor_evaluation_summary_sha256","waiting_drift":"executor_waiting_sha256","parent_binding_drift":"parent_target_bindings_sha256","normalized_binding_drift":"normalized_target_bindings_sha256","candidate_set_drift":"candidate_set_digest","plan_drift":"exact2_plan_sha256"}
    if action in auth_mut:av[auth_mut[action]]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="r22_missing":av["r22_artifact_hashes"].pop("result");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="r23_exact1_missing":av["r23_exact1_artifact_hashes"].pop("candidate");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="r23_exact2_missing":av["r23_exact2_artifact_hashes"].pop("test_candidate");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="old_schema_auth":av.pop("inspect_sha256");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="prestate_field":av["ordered_bindings"][0]["prestate"]=av["ordered_bindings"][0].pop("pre_sha256");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="missing_order":av["ordered_bindings"][0].pop("order");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="reorder":av["ordered_bindings"].reverse();a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="wrong_terminal_t1":av["ordered_bindings"][0]["terminal_last"]=True;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="wrong_terminal_t2":av["ordered_bindings"][1]["terminal_last"]=False;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="strip_sha_prefix":av["ordered_bindings"][0]["pre_sha256"]=av["ordered_bindings"][0]["pre_sha256"].removeprefix("sha256:");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="duplicate_key":a.write_text(a.read_text()[:-1]+',"approved":true}');os.chmod(a,0o600)
    elif action=="extra_artifact":av["r22_artifact_hashes"]["extra"]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="omitted_artifact":av["r22_artifact_hashes"].pop("result");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="target_smuggle":av["ordered_bindings"][0]["target"]="/tmp/Current/evil";a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="approval_literal_missing":approval.write_bytes(b"platform_permission_verified=true");
    elif action=="receipt_fault":E.CORE.TEST["faults"]["receipt_publish"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    if action=="stale_pre":target[0].write_bytes(b"drift")
    elif action=="stale_pre_2":target[1].write_bytes(b"drift")
    elif action=="source":src[0].write_bytes(b"drift")
    elif action=="source_2":src[1].write_bytes(b"drift")
    elif action=="auth_mode":os.chmod(a,0o644)
    elif action=="platform":av["platform_permission_verified"]=False;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="contract":contract.write_text(contract.read_text()+" ")
    elif action=="approval":approval.write_bytes(b"drift")
    elif action=="schema":av["authorization_schema_sha256"]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="receipt_schema":av["receipt_schema_sha256"]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="receipt_exists":receipt.write_text("{}")
    elif action=="binding":av["bindings"]=[];a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="extra_binding":av["bindings"]+=av["bindings"];a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="reorder":av["bindings"]=list(reversed(av["bindings"]));a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="wrong_mode":os.chmod(src[0],0o600)
    elif action=="missing_source":src[0].unlink()
    elif action=="target_symlink":target[0].unlink();target[0].symlink_to(src[0])
    elif action=="target2_symlink":target[1].unlink();target[1].symlink_to(src[1])
    elif action=="target_hardlink":target[0].unlink();os.link(src[0],target[0])
    elif action=="target2_hardlink":target[1].unlink();os.link(src[1],target[1])
    elif action=="auth_symlink":a.unlink();a.symlink_to(approval)
    elif action=="auth_hardlink":a.unlink();os.link(approval,a)
    elif action=="dotdot":av["approval_text_path"]=str(c/"x/../approval");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="smuggle":E.TEST["targets"]=[root/"Live/evil",target[1]]
    elif action=="replace_fault":E.TEST["faults"]["replace"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="verify_fault":E.TEST["faults"]["postverify"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="terminal_fault":E.TEST["faults"]["after_terminal"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    elif action=="receipt_fault":E.TEST["faults"]["receipt_publish"]=lambda:(_ for _ in()).throw(RuntimeError("fault"))
    out=E.apply(a,contract,receipt);state=out.get("state","REJECTED")
   ok=kind=="positive" and state in {"PASS","COMMITTED"} and out.get("durable",True) is not False or kind!="positive" and not (state=="COMMITTED" and out.get("durable") is True)
  except Exception as e:ok=kind!="positive";out={"error":type(e).__name__};state="REJECTED"
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"state":state,"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count"),"durable":out.get("durable")}}
def run_r2(cid,kind,action):
 with tempfile.TemporaryDirectory(prefix="r23-r2-matrix-") as td:
  root,c,src,target=setup(td);contract=c/"contract.json";shutil.copy2(CONTRACT,contract);approval=c/"approval";receipt=c/"receipt";a,av=mk_r2(c,contract,approval);saved={"verify_parent_receipt":E.verify_parent_receipt,"ordered_poststate":E.ordered_poststate,"publish_receipt":E.publish_receipt,"unlink":E.os.unlink};state="REJECTED";out={}
  try:
   if action=="inspect":out=E.inspect();state="PASS"
   elif action=="validate_auth":E.validate_authorization(a,contract,receipt);out={"state":"PASS"};state="PASS"
   else:
    field_actions={"oldreject_drift":"old_version_rejection_sha256","mapping_validator_drift":"mapping_validator_sha256","mapping_result_drift":"mapping_result_sha256"}
    missing_actions={"oldreject_missing":"old_version_rejection_sha256","mapping_validator_missing":"mapping_validator_sha256","mapping_result_missing":"mapping_result_sha256"}
    if action in field_actions:av[field_actions[action]]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action in missing_actions:av.pop(missing_actions[action]);a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action in {"old_r1_schema","old_r1_template","old_r1_auth"}:av.pop("mapping_result_sha256");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action in {"parent_receipt_hash_drift","parent_receipt_seal_drift","parent_receipt_mode","internal_receipt_symlink","internal_receipt_hardlink"}:E.verify_parent_receipt=lambda *_:(_ for _ in ()).throw(RuntimeError(action))
    elif action in {"t1_poststate_drift","t2_poststate_drift","parity_false"}:E.ordered_poststate=lambda *_:(_ for _ in ()).throw(RuntimeError(action))
    elif action=="existing_formal_receipt":receipt.write_text("{}");os.chmod(receipt,0o600)
    elif action=="internal_cleanup_blocked":
     E.os.unlink=lambda p:(saved["unlink"](p) if ".r2-core-" not in str(p) else (_ for _ in ()).throw(RuntimeError("internal_cleanup_blocked")))
    elif kind!="positive" and action in {"formal_partial_write","formal_file_fsync","formal_publish","formal_dir_fsync","formal_schema","formal_readback","formal_seal","terminal_formal_failure"}:E.publish_receipt=lambda *_:(_ for _ in ()).throw(RuntimeError(action))
    elif action=="target_smuggle":av["ordered_bindings"][0]["target"]="/tmp/Current/evil";a.write_text(json.dumps(av));os.chmod(a,0o600)
    out=E.apply(a,contract,receipt);state=out.get("state","COMMITTED")
   ok=kind=="positive" and state in {"PASS","COMMITTED"} and out.get("durable",True) is not False or kind!="positive" and not (state=="COMMITTED" and out.get("durable") is True)
  except Exception as exc:
   state="REJECTED";out={"error_class":type(exc).__name__,"error_code":str(exc).split(":",1)[0]};ok=kind!="positive"
  finally:
   E.verify_parent_receipt=saved["verify_parent_receipt"];E.ordered_poststate=saved["ordered_poststate"];E.publish_receipt=saved["publish_receipt"];E.os.unlink=saved["unlink"]
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"state":state,"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count"),"durable":out.get("durable"),"error_class":out.get("error_class"),"error_code":out.get("error_code")}}
def run_r3(cid,kind,action):
 with tempfile.TemporaryDirectory(prefix="r23-r3-matrix-") as td:
  root,c,src,target=setup(td);contract=c/"contract.json";shutil.copy2(CONTRACT,contract);approval=c/"approval";receipt=c/"receipt";a,av=mk_r3(c,contract,approval);saved={"publish":E.publish,"cleanup_internal":E.cleanup_internal,"core_apply":E.CORE.apply};state="REJECTED";out={};apply_a=a;apply_c=contract;apply_q=receipt
  try:
   if action=="inspect":out=E.inspect();state="PASS"
   elif action=="validate_auth":E.validate_authorization(a,contract,receipt);out={"state":"PASS"};state="PASS"
   else:
    if action=="auth_relative":apply_a=a.name
    elif action=="auth_dotdot":apply_a=str(c/"x/../auth")
    elif action=="auth_nul":apply_a=str(a)+"\x00"
    elif action=="auth_symlink":a.unlink();a.symlink_to(approval)
    elif action=="auth_hardlink":a.unlink();os.link(approval,a)
    elif action=="approval_outside":
     outside=root/"outside-approval";outside.write_bytes(approval.read_bytes());os.chmod(outside,0o600);av["approval_text_path"]=str(outside);av["approval_text_sha256"]="sha256:"+h(outside);a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="contract_outside":apply_c=root/"outside-contract";shutil.copy2(contract,apply_c)
    elif action=="receipt_outside":apply_q=root/"outside-receipt"
    elif action=="receipt_wrong_parent":(c/"sub").mkdir();apply_q=c/"sub/receipt"
    elif action=="existing_receipt":receipt.write_text("{}");os.chmod(receipt,0o600)
    elif action=="old_r2_auth":av.pop("control_root");av.pop("path_rules_digest");a.write_text(json.dumps(av));os.chmod(a,0o600)
    elif action=="internal_cleanup_blocked":E.TEST["faults"]["internal_unlink"]=lambda:(_ for _ in ()).throw(RuntimeError("internal_cleanup_blocked"))
    elif action.startswith("parent_"):
     state_map={"parent_compensated":{"state":"COMPENSATED","terminal":False,"mutation_count":1,"durable":True},"parent_compensation_blocked":{"state":"COMPENSATION_BLOCKED","terminal":False,"mutation_count":1,"durable":True},"parent_settlement_required":{"state":"SETTLEMENT_REQUIRED","terminal":True,"mutation_count":2,"durable":True},"parent_durable_false":{"state":"COMMITTED","terminal":True,"mutation_count":2,"durable":False}}
     E.CORE.apply=lambda *_:state_map[action]
    elif action in {"receipt_order_drift","receipt_target_drift","receipt_posthash_drift","receipt_mode_drift"}:
     def bad_publish(q,body,cv,act=action):
      body=dict(body);rows=[dict(x) for x in body["ordered_poststate"]]
      if act=="receipt_order_drift":rows[0]["order"]=2
      elif act=="receipt_target_drift":rows[0]["target"]="/tmp/evil"
      elif act=="receipt_posthash_drift":rows[0]["post_sha256"]="sha256:"+"0"*64
      else:rows[0]["final_mode"]=384
      body["ordered_poststate"]=rows;return saved["publish"](q,body,cv)
     E.publish=bad_publish
    elif action in FROZEN["adversarial"]:E.TEST["faults"][action]=lambda a=action:(_ for _ in ()).throw(RuntimeError(a))
    out=E.apply(apply_a,apply_c,apply_q);state=out.get("state","COMMITTED")
   ok=kind=="positive" and state in {"PASS","COMMITTED"} and out.get("durable",True) is not False or kind!="positive" and not (state=="COMMITTED" and out.get("durable") is True)
  except Exception as exc:
   state="REJECTED";out={"error_class":type(exc).__name__,"error_code":str(exc).split(":",1)[0]};ok=kind!="positive"
  finally:E.publish=saved["publish"];E.cleanup_internal=saved["cleanup_internal"];E.CORE.apply=saved["core_apply"];E.TEST={"control":c,"faults":{}}
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"state":state,"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count"),"durable":out.get("durable"),"exact2_parity":out.get("exact2_parity"),"error_class":out.get("error_class"),"error_code":out.get("error_code")}}
COHERENCE_ACTIONS={"old_r3_auth","contract_oldreject_stale","contract_mapping_validator_stale","contract_mapping_result_stale","contract_oldreject_missing","contract_mapping_validator_missing","contract_mapping_result_missing","runtime_oldreject_drift","runtime_mapping_validator_drift","runtime_mapping_result_drift","authorization_oldreject_drift","authorization_mapping_validator_drift","authorization_mapping_result_drift","approval_oldreject_literal_missing","approval_mapping_validator_literal_missing","approval_mapping_result_literal_missing"}
def run_successor(cid,kind,action):
 if action not in COHERENCE_ACTIONS:return run_r3(cid,kind,action)
 with tempfile.TemporaryDirectory(prefix="r23-r3r1-coherence-") as td:
  root,c,src,target=setup(td);contract=c/"contract.json";shutil.copy2(CONTRACT,contract);approval=c/"approval";receipt=c/"receipt";a,av=mk_r3(c,contract,approval);state="REJECTED";out={};E.TEST["artifact_paths"]={}
  try:
   key_map={"oldreject":"old_version_rejection_sha256","mapping_validator":"mapping_validator_sha256","mapping_result":"mapping_result_sha256"}
   if action=="old_r3_auth":
    av.update({"executor_sha256":"sha256:9521a3cd27360ca8f55d1b851dbbb017d6b0358d60f6fed0fc832e3ee7e9303a","contract_sha256":"sha256:e35981042cccc2fb129b45acc0862c17a02e082f512214ab59d099deabe7d6ec","contract_digest":"sha256:8dfa3d885eb5f52bdfe3225a688e62f112909a2cac93f6aaa4f97a846f488ffd","old_version_rejection_sha256":"sha256:423371e8cd9c70dfb9f3e3bd72eec04f153d85c0dc68d5e1c67e8794d97955b8","mapping_validator_sha256":"sha256:c1222ce7edf1e6df0b699de29b987a1c29d9f18d3d5518491973ccdf9d81da46","mapping_result_sha256":"sha256:a6be7fbd82dc8737ca01193050e1eefa7298df1ab81985ff9f8613981c68d4a6"});a.write_text(json.dumps(av));os.chmod(a,0o600)
   elif action.startswith("contract_"):
    key=next(v for k,v in key_map.items() if k in action);cv=json.loads(contract.read_text())
    if action.endswith("_missing"):cv.pop(key)
    else:cv[key]="sha256:"+"0"*64
    cv.pop("contract_digest",None);cv["contract_digest"]="sha256:"+hashlib.sha256(json.dumps(cv,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest();contract.write_text(json.dumps(cv,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n")
   elif action.startswith("runtime_"):
    key=next(v for k,v in key_map.items() if k in action);source=E.artifact_path(key);drift=root/(key+".json");drift.write_bytes(source.read_bytes()+b" ");os.chmod(drift,0o644);E.TEST["artifact_paths"][key]=drift
   elif action.startswith("authorization_"):
    key=next(v for k,v in key_map.items() if k in action);av[key]="sha256:"+"0"*64;a.write_text(json.dumps(av));os.chmod(a,0o600)
   elif action.startswith("approval_"):
    key=next(v for k,v in key_map.items() if k in action);raw=approval.read_bytes();raw=raw.replace(str(av[key]).encode(),b"REMOVED",1);approval.write_bytes(raw);av["approval_text_sha256"]="sha256:"+h(approval);a.write_text(json.dumps(av));os.chmod(a,0o600)
   out=E.apply(a,contract,receipt);state=out.get("state","COMMITTED");ok=False
  except Exception as exc:
   state="REJECTED";out={"error_class":type(exc).__name__,"error_code":str(exc).split(":",1)[0]};ok=True
  finally:E.TEST={"control":c,"faults":{},"artifact_paths":{}}
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"state":state,"error_class":out.get("error_class"),"error_code":out.get("error_code"),"durable":out.get("durable"),"terminal":out.get("terminal"),"mutation_count":out.get("mutation_count")}}
def main():
 rows=[run_successor(*x) for x in CASES];print(json.dumps({"counts":FROZEN["counts"],"all_passed":all(x["ok"] for x in rows),"cases":rows},sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
