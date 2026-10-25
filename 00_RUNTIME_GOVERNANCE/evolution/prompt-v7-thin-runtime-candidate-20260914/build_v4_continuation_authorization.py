#!/usr/bin/env python3
"""Build private AUDIT-to-REMEDIATE continuation for V4."""
from __future__ import annotations
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
PROJECT=Path(__file__).resolve().parents[3];ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v4-successor.json";POST=PROJECT/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-070001";OUTPUT=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v4-continuation.json"
def main()->int:
 if OUTPUT.exists() or POST.exists():raise SystemExit("output exists")
 s=importlib.util.spec_from_file_location("v4_cont_engine",ENGINE)
 if s is None or s.loader is None:raise SystemExit("cannot load engine")
 e=importlib.util.module_from_spec(s);s.loader.exec_module(e);q=e.load_queue(QUEUE);b=e.continuation_authorization_bindings(q,POST,QUEUE)
 p={"schema_version":e.CONTINUATION_AUTH_SCHEMA,"operation":e.CONTINUATION_OPERATION,"decision":"approved","approver":"user","rationale":"Standing authorization continues the fresh V4 audit only into exact source planning and apply; no Live, Current or external authority.",**b,"remediation_authority":False,"plan_digest":None,"target_bindings_digest":None,"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False}
 e.validate_continuation_authorization(p,q,POST,QUEUE);body=json.dumps(p,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(OUTPUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,body);os.fsync(fd)
 finally:os.close(fd)
 return 0
if __name__=="__main__":raise SystemExit(main())
