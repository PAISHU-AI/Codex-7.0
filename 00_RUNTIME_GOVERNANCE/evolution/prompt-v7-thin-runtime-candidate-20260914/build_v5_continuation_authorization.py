#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v5-successor.json";POST=P/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-073001";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v5-continuation.json"
def main()->int:
 s=importlib.util.spec_from_file_location("v5_cont",E);e=importlib.util.module_from_spec(s);s.loader.exec_module(e);q=e.load_queue(Q);b=e.continuation_authorization_bindings(q,POST,Q);d={"schema_version":e.CONTINUATION_AUTH_SCHEMA,"operation":e.CONTINUATION_OPERATION,"decision":"approved","approver":"user","rationale":"Standing authorization continues fresh V5 audit into exact16 source apply only.",**b,"remediation_authority":False,"plan_digest":None,"target_bindings_digest":None,"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False};e.validate_continuation_authorization(d,q,POST,Q);body=json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
 return 0
if __name__=="__main__":raise SystemExit(main())
