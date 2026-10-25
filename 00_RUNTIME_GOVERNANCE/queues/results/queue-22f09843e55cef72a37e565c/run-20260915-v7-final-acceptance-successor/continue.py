#!/usr/bin/env python3
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[5];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-final-acceptance-successor.json";A=P/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-044500";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-final-accept-cont-rev102.json"
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q)
 if q["revision"]!=102 or m.sha256_file(Q)!="ed8770881a8e47c54e6067a0aa99a988aecfad8334ea5d5f1ca384bacfb04732" or A.exists() or O.exists():raise SystemExit("drift")
 b=m.continuation_authorization_bindings(q,A,Q);v={"schema_version":m.CONTINUATION_AUTH_SCHEMA,"operation":m.CONTINUATION_OPERATION,"decision":"approved","approver":"root-host","rationale":"Continue healthy Current no-mutation acceptance only.",**b,"remediation_authority":False,"plan_digest":None,"target_bindings_digest":None,"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False};fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,(json.dumps(v)+"\n").encode());os.close(fd)
if __name__=="__main__":main()
