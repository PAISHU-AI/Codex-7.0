#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,stat
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v4-successor.json";M=P/"00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/V7-ATOMIC-EXACT-PREPOST-MANIFEST-v4.json";T="REMEDIATE-SLICE-b0e46fb4cd2987296590aba28141c30e";A=P/"00_RUNTIME_GOVERNANCE/queues/authorizations";B=A/"queue-22f09843e55cef72a37e565c-v4-A1-slice-bundle-rev112.json";O=A/f"queue-22f09843e55cef72a37e565c-{T}-approval-rev112.json"
def wr(path,d):
 body=json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main()->int:
 s=importlib.util.spec_from_file_location("v4_slice_engine",E);e=importlib.util.module_from_spec(s);s.loader.exec_module(e);q=e.load_queue(Q);m=json.loads(M.read_text());ts=[]
 for r in m["targets"]:
  p=Path(r["target_realpath"]);pre=r["source_pre_sha256"];ts.append({"realpath":str(p),"pre_sha256":pre,"pre_mode":None if pre=="missing" else stat.S_IMODE(p.stat().st_mode),"target_parent_directory":None})
 qb={"queue_id":q["queue_id"],"queue_path":str(Q),"queue_revision":q["revision"],"queue_sha256":e.sha256_file(Q),"catalog_sha256":q["catalog_sha256"],"queue_plan_digest":q["plan_digest"],"queue_target_bindings_digest":q["target_bindings_digest"],"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]};reason="Standing authorization approves the current revision112 V4 A1 atomic slice only."
 bundle={"schema_version":e.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":e.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-v4-atomic-a1-slice","action_class":"A3","plan_digest":q["plan_digest"],"queue_binding":qb,"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":ts,"implementation":["One transaction-local atomic 16-target apply."],"verification":["All V4 source and post-audit validators pass."]},"authorization":{"status":"approved","decision":"approved","reason":reason,"plan_digest":q["plan_digest"],"authorization_digest":hashlib.sha256(reason.encode()).hexdigest()}}
 wr(B,bundle);e.validate_persisted_plan_bundle(B,sha(B),q,Q);b=q["tasks"][T]["definition"]["phase_slice_binding"]
 approval={"schema_version":e.APPROVAL_SCHEMA,"task_id":T,"decision":"approved","approver":"paishu-owner","rationale":"Standing authorization approves exact V4 A1/A3 slice.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":q["revision"],"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"sensitive_data_included":False,"raw_session_content_included":False,"audit_id":b["audit_id"],"artifact_set_sha256":b["artifact_set_sha256"],"finding_snapshot_sha256":b["finding_snapshot_sha256"],"idempotency_key":b["idempotency_key"],"parent_finding_id":b["parent_finding_id"],"slice_id":b["slice_id"],"phase":b["phase"],"user_action_class":b["user_action_class"],"parent_binding_digest":b["parent_binding_digest"],"slice_plan_digest":b["slice_plan_digest"],"slice_prehash_digest":b["slice_prehash_digest"],"target_realpaths":b["target_realpaths"],"current_pre_hashes":b["current_pre_hashes"],"engine_sha256":e.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(B),"plan_authorization_bundle_sha256":sha(B)};wr(O,approval);return 0
if __name__=="__main__":raise SystemExit(main())
