#!/usr/bin/env python3
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[5];E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-verifier-repair-current-successor.json";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-verifier-repair-G15-phase-rev109.json";F="G15-CURRENT-PACKAGE-FRESHNESS"
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q);b=q["tasks"]["REMEDIATE-FINDING-"+F]["definition"]["finding_binding"]
 if q["revision"]!=109 or m.sha256_file(Q)!="1ac3985d887cda22948875c07d44ce89cf3230a217ecbd94e224fde9c0220223" or O.exists():raise SystemExit("drift")
 v={"schema_version":m.PHASE_SLICE_REQUEST_SCHEMA,"queue_id":q["queue_id"],"parent_finding_id":F,"parent_binding_digest":m.parent_finding_binding_digest(b),"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"binding_revision":109,"engine_sha256":m.engine_sha256(),"creator":"root-host","rationale":"Bind one deferred Current A2 slice only; no Current write authority.","issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,"slices":[{"user_action_class":"A2","target_realpaths":b["target_realpaths"]}]}
 fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,(json.dumps(v)+"\n").encode());os.close(fd)
if __name__=="__main__":main()
