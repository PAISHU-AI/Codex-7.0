#!/usr/bin/env python3
"""Build exact supersede authorization for the V3 PARTIAL Queue."""
from __future__ import annotations
import hashlib,importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
PROJECT=Path(__file__).resolve().parents[3]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
OUTPUT=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-supersede-rev116-v4-replan.json"
EXPECTED="a728433388ce497d15b2f257aa06999e72c7768bfa8d1d606a11cb4109d7a6a7"
def main()->int:
  if OUTPUT.exists() or OUTPUT.is_symlink(): raise SystemExit("authorization exists")
  spec=importlib.util.spec_from_file_location("v3_partial_supersede_engine",ENGINE)
  if spec is None or spec.loader is None: raise SystemExit("cannot load engine")
  engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
  q=engine.load_queue(QUEUE)
  if q["revision"]!=116 or engine.sha256_file(QUEUE)!=EXPECTED: raise SystemExit("Queue drift")
  bindings=engine.supersede_authorization_bindings(q,QUEUE)
  summary="User granted standing authorization for this frozen V4 A1 source migration and explicitly authorized native supersede of V3 Queue revision 116/SHA a728433388ce497d15b2f257aa06999e72c7768bfa8d1d606a11cb4109d7a6a7, preserving V3 approvals, failed slice, audit, plan, precommit receipt 9c974cca4d01c3e9b17d67b4cd17e5c5abf6c6748c35dd44b54dc5cf687038e2 and partial-successor receipt f3502d61a63d15be0450408566bc02cc5a4b653dbd057b347fd4a1b32cd3fb67. Live, Current, Host memory, install/delete, permissions, providers, cleanup and publication remain excluded."
  packet={"schema_version":engine.SUPERSEDE_AUTH_SCHEMA,"operation":engine.SUPERSEDE_OPERATION,"decision":"approved","approver":"user","rationale":"Retire the failed V3 source plan as immutable history before one fresh V4 compatibility-preserving successor.",**bindings,"approval_evidence_summary":summary,"approval_evidence_sha256":hashlib.sha256(summary.encode()).hexdigest(),"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False}
  engine.validate_supersede_authorization(packet,q,QUEUE)
  body=json.dumps(packet,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(OUTPUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  try:os.write(fd,body);os.fsync(fd)
  finally:os.close(fd)
  return 0
if __name__=="__main__":raise SystemExit(main())
