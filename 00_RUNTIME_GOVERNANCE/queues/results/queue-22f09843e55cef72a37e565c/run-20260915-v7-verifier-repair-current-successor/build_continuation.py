#!/usr/bin/env python3
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[5];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-verifier-repair-current-successor.json";A=P/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-034500";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-verifier-repair-continuation-rev102.json"
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q)
 if q["revision"]!=102 or m.sha256_file(Q)!="325cf7578bfc2214269326c0b141d59cc10850e09f46ba8c4f4faf6731522d75" or A.exists() or O.exists():raise SystemExit("drift")
 b=m.continuation_authorization_bindings(q,A,Q);v={"schema_version":m.CONTINUATION_AUTH_SCHEMA,"operation":m.CONTINUATION_OPERATION,"decision":"approved","approver":"root-host","rationale":"Continue only to bind G15 deferred Current delegation and reach exact14 refresh; no Current or Runtime apply authority is granted.",**b,"remediation_authority":False,"plan_digest":None,"target_bindings_digest":None,"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False}
 m.validate_continuation_authorization(v,q,A,Q);fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,(json.dumps(v,ensure_ascii=False)+"\n").encode());os.close(fd)
if __name__=="__main__":main()
