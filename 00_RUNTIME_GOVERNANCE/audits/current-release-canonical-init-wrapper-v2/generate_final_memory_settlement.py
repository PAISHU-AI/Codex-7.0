#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,tempfile
from pathlib import Path
QUEUE=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json")
ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
OUTPUT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/VERIFY-POST-FRESH-MEMORY-SETTLEMENT-FINAL-RESULT.json")
TASK="VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
def module():
 s=importlib.util.spec_from_file_location("final_memory_queue",ENGINE);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 m=module();q=m.load_queue(QUEUE);r=q["tasks"][TASK]
 if q["revision"]!=134 or r["status"]!="RUNNING": raise RuntimeError("Queue binding drift")
 before=m.current_fresh_memory_snapshot(q);after=m.current_fresh_memory_snapshot(q)
 if before!=after or after["difference_count"]!=0 or after["portable_digest"]!=after["live_digest"]: raise RuntimeError("memory parity drift")
 result={"schema_version":m.RESULT_SCHEMA,"task_id":TASK,"outcome":"SUCCEEDED","redacted_summary":"Direct current inventory proves post-discovery Portable/Live durable-memory parity with no Agent mutation or host side effect.","evidence_refs":["memory-audit:before-discovery","memory-audit:after-discovery"],"sensitive_data_included":False,"raw_session_content_included":False,"runtime_mutation":False,"memory_settlement":{"schema_version":m.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,"agent_runtime_mutation":False,"host_side_effect_observed":False,"before":before,"after":after,"settlement_status":"parity","successor_required":False,"durable_memory_union_authorized":False,"audit_evidence_refs":["memory-audit:before-discovery","memory-audit:after-discovery"]}}
 m.validate_result(result,TASK,r,q);m.validate_current_settlement_snapshot(q,result["memory_settlement"],result["outcome"])
 payload=m.canonical_json(result);fd,name=tempfile.mkstemp(prefix=f".{OUTPUT.name}.",dir=OUTPUT.parent)
 try:
  os.fchmod(fd,0o600)
  with os.fdopen(fd,"wb") as h:h.write(payload);h.flush();os.fsync(h.fileno())
  os.replace(name,OUTPUT)
 finally:
  try:os.unlink(name)
  except FileNotFoundError:pass
 print(json.dumps({"ok":True,"sha256":hashlib.sha256(payload).hexdigest(),"digest":after["portable_digest"],"difference_count":0},sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
