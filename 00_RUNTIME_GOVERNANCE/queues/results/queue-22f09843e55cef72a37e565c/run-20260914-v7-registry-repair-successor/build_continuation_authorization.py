#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT=Path(__file__).resolve().parents[5]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-registry-repair-successor.json"
POST=PROJECT/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-231500"
OUTPUT=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-registry-repair-continuation-rev102.json"

def main():
    if OUTPUT.exists() or OUTPUT.is_symlink() or POST.exists() or POST.is_symlink():raise SystemExit("output collision")
    spec=importlib.util.spec_from_file_location("queue_engine",ENGINE);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    queue=module.load_queue(QUEUE)
    if queue["revision"]!=102 or module.sha256_file(QUEUE)!="c7415fbfd1957b506b8d9473adf5870652994b001a42c7a148f9a4ccc52086ca":raise SystemExit("queue drift")
    bindings=module.continuation_authorization_bindings(queue,POST,QUEUE)
    packet={"schema_version":module.CONTINUATION_AUTH_SCHEMA,"operation":module.CONTINUATION_OPERATION,"decision":"approved","approver":"paishu-owner","rationale":"Continue the fresh registry-repair AUDIT ledger to REMEDIATE planning for the exact one-file Portable A1 repair; G09 stays report-only and this continuation grants no repair apply, Live, Current, memory, provider, cleanup, or deletion authority.",**bindings,"remediation_authority":False,"plan_digest":None,"target_bindings_digest":None,"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"expires_on_drift":True,"external_side_effect":False,"data_leaves_device":False,"sensitive_data_included":False,"raw_session_content_included":False}
    module.validate_continuation_authorization(packet,queue,POST,QUEUE)
    fd=os.open(OUTPUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:os.write(fd,(json.dumps(packet,ensure_ascii=False,indent=2)+"\n").encode());os.fsync(fd)
    finally:os.close(fd)
    return 0
if __name__=="__main__":raise SystemExit(main())
