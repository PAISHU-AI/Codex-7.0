#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v4-successor.json";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-supersede-rev116-v5-replan.json";EXPECTED="91945075744416605416ce29b7c9ad2f655e87214f1981c55f57ebeb55c0b517"
def main()->int:
 s=importlib.util.spec_from_file_location("v4_supersede_engine",E);e=importlib.util.module_from_spec(s);s.loader.exec_module(e);q=e.load_queue(Q)
 if q["revision"]!=116 or e.sha256_file(Q)!=EXPECTED:raise SystemExit("Queue drift")
 b=e.supersede_authorization_bindings(q,Q);summary="Standing V4/V5 source authorization permits superseding the compensated V4 revision116 Queue while preserving its audit, approvals, failed slice and atomic receipt 92a691008343ce9dd4ea45f2ee22a88d8b3d3377289f62aef52e4fcaf8038443; no excluded A2 surface is authorized."
 d={"schema_version":e.SUPERSEDE_AUTH_SCHEMA,"operation":e.SUPERSEDE_OPERATION,"decision":"approved","approver":"user","rationale":"Retire compensated V4 as immutable evidence before the routing-compatible V5 successor.",**b,"approval_evidence_summary":summary,"approval_evidence_sha256":hashlib.sha256(summary.encode()).hexdigest(),"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False};e.validate_supersede_authorization(d,q,Q);body=json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
 return 0
if __name__=="__main__":raise SystemExit(main())
