#!/usr/bin/env python3
"""Build the exact private approval for the single V3 A1/A3 slice."""
from __future__ import annotations
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
PROJECT=Path(__file__).resolve().parents[3]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
TASK="REMEDIATE-SLICE-8e619f76dc035fa69fd5f1830529a25b"
OUTPUT=PROJECT/f"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-{TASK}-approval-rev112.json"
def main()->int:
  if OUTPUT.exists() or OUTPUT.is_symlink(): raise SystemExit("slice approval exists")
  spec=importlib.util.spec_from_file_location("v3_slice_engine",ENGINE)
  if spec is None or spec.loader is None: raise SystemExit("cannot load engine")
  engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
  q=engine.load_queue(QUEUE)
  if q["revision"]!=112 or engine.sha256_file(QUEUE)!="462e88fccf9fbe7539fb792dbee1e49b33743cbcffb44850aa6c26e097d4539a": raise SystemExit("Queue drift")
  b=q["tasks"][TASK]["definition"]["phase_slice_binding"]
  approval={"schema_version":engine.APPROVAL_SCHEMA,"task_id":TASK,"decision":"approved","approver":"paishu-owner","rationale":"Approve exactly one atomic V3 A1 source slice for the 16 manifest-bound pre/post targets; all excluded surfaces remain forbidden.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":q["revision"],"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"sensitive_data_included":False,"raw_session_content_included":False,"audit_id":b["audit_id"],"artifact_set_sha256":b["artifact_set_sha256"],"finding_snapshot_sha256":b["finding_snapshot_sha256"],"idempotency_key":b["idempotency_key"],"parent_finding_id":b["parent_finding_id"],"slice_id":b["slice_id"],"phase":b["phase"],"user_action_class":b["user_action_class"],"parent_binding_digest":b["parent_binding_digest"],"slice_plan_digest":b["slice_plan_digest"],"slice_prehash_digest":b["slice_prehash_digest"],"target_realpaths":b["target_realpaths"],"current_pre_hashes":b["current_pre_hashes"],"engine_sha256":engine.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]}
  body=json.dumps(approval,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(OUTPUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  try: os.write(fd,body);os.fsync(fd)
  finally: os.close(fd)
  return 0
if __name__=="__main__": raise SystemExit(main())
