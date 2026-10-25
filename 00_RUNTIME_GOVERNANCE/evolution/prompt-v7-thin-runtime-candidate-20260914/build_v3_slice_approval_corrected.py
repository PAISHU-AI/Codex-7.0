#!/usr/bin/env python3
"""Build the current-revision A3 bundle and corrected V3 slice approval."""
from __future__ import annotations
import hashlib,importlib.util,json,os,stat
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
PROJECT=Path(__file__).resolve().parents[3]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
MANIFEST=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/V7-ATOMIC-EXACT-PREPOST-MANIFEST-v3.json"
TASK="REMEDIATE-SLICE-8e619f76dc035fa69fd5f1830529a25b"
AUTH=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations"
BUNDLE=AUTH/"queue-22f09843e55cef72a37e565c-v3-A1-slice-bundle-rev112.json"
APPROVAL=AUTH/f"queue-22f09843e55cef72a37e565c-{TASK}-approval-rev112-corrected.json"
def write(path:Path,value:dict)->None:
  if path.exists() or path.is_symlink(): raise SystemExit(f"output exists:{path}")
  body=json.dumps(value,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  try: os.write(fd,body);os.fsync(fd)
  finally: os.close(fd)
def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def main()->int:
  spec=importlib.util.spec_from_file_location("v3_slice_corrected_engine",ENGINE)
  if spec is None or spec.loader is None: raise SystemExit("cannot load engine")
  engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
  q=engine.load_queue(QUEUE)
  if q["revision"]!=112 or engine.sha256_file(QUEUE)!="462e88fccf9fbe7539fb792dbee1e49b33743cbcffb44850aa6c26e097d4539a": raise SystemExit("Queue drift")
  manifest=json.loads(MANIFEST.read_text(encoding="utf-8"));targets=[]
  for row in manifest["targets"]:
    p=Path(row["target_realpath"]);pre=row["source_pre_sha256"]
    targets.append({"realpath":str(p),"pre_sha256":pre,"pre_mode":None if pre=="missing" else stat.S_IMODE(p.stat().st_mode),"target_parent_directory":None})
  qb={"queue_id":q["queue_id"],"queue_path":str(QUEUE),"queue_revision":q["revision"],"queue_sha256":engine.sha256_file(QUEUE),"catalog_sha256":q["catalog_sha256"],"queue_plan_digest":q["plan_digest"],"queue_target_bindings_digest":q["target_bindings_digest"],"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]}
  reason="User authorized the exact V3 atomic A1 apply; this corrected slice bundle binds the post-prehash revision 112 without expanding targets or authority."
  bundle={"schema_version":engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-v3-atomic-a1-slice","action_class":"A3","plan_digest":q["plan_digest"],"queue_binding":qb,"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":targets,"implementation":["Execute one atomic 16-target source transaction only."],"verification":["Verify all post-hashes and V3 validators before Queue completion."]},"authorization":{"status":"approved","decision":"approved","reason":reason,"plan_digest":q["plan_digest"],"authorization_digest":hashlib.sha256(reason.encode()).hexdigest()}}
  write(BUNDLE,bundle);engine.validate_persisted_plan_bundle(BUNDLE,sha(BUNDLE),q,QUEUE)
  b=q["tasks"][TASK]["definition"]["phase_slice_binding"]
  approval={"schema_version":engine.APPROVAL_SCHEMA,"task_id":TASK,"decision":"approved","approver":"paishu-owner","rationale":"Approve the corrected revision112 exact V3 A1/A3 atomic slice with current private plan bundle.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":q["revision"],"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"sensitive_data_included":False,"raw_session_content_included":False,"audit_id":b["audit_id"],"artifact_set_sha256":b["artifact_set_sha256"],"finding_snapshot_sha256":b["finding_snapshot_sha256"],"idempotency_key":b["idempotency_key"],"parent_finding_id":b["parent_finding_id"],"slice_id":b["slice_id"],"phase":b["phase"],"user_action_class":b["user_action_class"],"parent_binding_digest":b["parent_binding_digest"],"slice_plan_digest":b["slice_plan_digest"],"slice_prehash_digest":b["slice_prehash_digest"],"target_realpaths":b["target_realpaths"],"current_pre_hashes":b["current_pre_hashes"],"engine_sha256":engine.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(BUNDLE),"plan_authorization_bundle_sha256":sha(BUNDLE)}
  write(APPROVAL,approval)
  return 0
if __name__=="__main__":raise SystemExit(main())
