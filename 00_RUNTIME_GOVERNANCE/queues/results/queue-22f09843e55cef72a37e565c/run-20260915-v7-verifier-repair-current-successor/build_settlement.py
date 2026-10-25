#!/usr/bin/env python3
import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parents[5];Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-verifier-repair-current-successor.json";E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";R=P/"00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json";O=Path(__file__).with_name("VERIFY-POST-FRESH-MEMORY-SETTLEMENT.json")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q)
 if q["revision"]!=169 or q["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["status"]!="RUNNING" or O.exists():raise SystemExit("drift")
 d=json.loads(R.read_text());sel={"path":str(R),"sha256":h(R),"code_sha256":h(P/"scripts/rights_source_selection.py"),"selected_inventory_sha256":d["selected_source_inventory_sha256"]};pol=m.selected_policy(P,{"source_selection":sel});a=m.current_profile_memory_snapshot(q);b=m.current_profile_memory_snapshot(q)
 if a!=b:raise SystemExit("unstable")
 v={"schema_version":m.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,"agent_runtime_mutation":False,"observed_changes":False,"actor_attribution":"unknown","before":a,"after":b,"settlement_status":"current_profile_ready","successor_required":False,"durable_memory_union_authorized":False,"audit_evidence_refs":["before","after","post-audit-034500"],"profile_binding":m.selected_profile_binding(P,pol),"source_selection":sel};m.validate_selected_profile_settlement(v,"SUCCEEDED");m.validate_current_profile_live_binding(q,v)
 out={"schema_version":m.RESULT_SCHEMA,"task_id":"VERIFY-POST-FRESH-MEMORY-SETTLEMENT","outcome":"SUCCEEDED","redacted_summary":"Stable read-only v4 settlement.","evidence_refs":["v4","stable"],"sensitive_data_included":False,"raw_session_content_included":False,"runtime_mutation":False,"memory_settlement":v};O.write_text(json.dumps(out)+"\n")
if __name__=="__main__":main()
