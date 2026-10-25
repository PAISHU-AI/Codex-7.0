#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v4-successor.json";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v4-A1-phase-slice-request-rev108.json";F="G02-V7-ATOMIC-IMPLEMENTATION-V4"
def main()->int:
 s=importlib.util.spec_from_file_location("v4_phase_engine",E);e=importlib.util.module_from_spec(s);s.loader.exec_module(e);q=e.load_queue(Q);b=q["tasks"][f"REMEDIATE-FINDING-{F}"]["definition"]["finding_binding"]
 r={"schema_version":e.PHASE_SLICE_REQUEST_SCHEMA,"queue_id":q["queue_id"],"parent_finding_id":F,"parent_binding_digest":e.parent_finding_binding_digest(b),"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"binding_revision":q["revision"],"engine_sha256":e.engine_sha256(),"creator":"root-rule-governor","rationale":"Standing authorization binds all 16 V4 source targets to one A1/A3 atomic slice.","issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,"slices":[{"user_action_class":"A1","phase":"A3","target_realpaths":b["target_realpaths"],"resource_ids":[]}]}
 body=json.dumps(r,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
 return 0
if __name__=="__main__":raise SystemExit(main())
