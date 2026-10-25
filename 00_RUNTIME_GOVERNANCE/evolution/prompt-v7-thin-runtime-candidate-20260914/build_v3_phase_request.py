#!/usr/bin/env python3
"""Build one private A1/A3 phase-slice request for the atomic V3 Finding."""

from __future__ import annotations

import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT=Path(__file__).resolve().parents[3]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
OUTPUT=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v3-A1-phase-slice-request-rev108.json"
FINDING="G02-V7-ATOMIC-IMPLEMENTATION-V3"

def main()->int:
    if OUTPUT.exists() or OUTPUT.is_symlink(): raise SystemExit("phase request output must be absent")
    spec=importlib.util.spec_from_file_location("v3_phase_engine",ENGINE)
    if spec is None or spec.loader is None: raise SystemExit("cannot load Queue engine")
    engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    queue=engine.load_queue(QUEUE)
    if queue["revision"]!=108 or engine.sha256_file(QUEUE)!="0cb1d09df477eae11f37d885593cf82cb64a181475fa2e7d92eb5a364284deea": raise SystemExit("Queue drift")
    parent=queue["tasks"][f"REMEDIATE-FINDING-{FINDING}"]["definition"]["finding_binding"]
    request={
      "schema_version":engine.PHASE_SLICE_REQUEST_SCHEMA,
      "queue_id":queue["queue_id"],"parent_finding_id":FINDING,
      "parent_binding_digest":engine.parent_finding_binding_digest(parent),
      "plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],
      "binding_revision":queue["revision"],"engine_sha256":engine.engine_sha256(),
      "creator":"root-rule-governor","rationale":"Bind all 16 V3 targets to one atomic user-facing A1 slice with no cross-Finding overlap.",
      "issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
      "remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,
      "slices":[{"user_action_class":"A1","phase":"A3","target_realpaths":parent["target_realpaths"],"resource_ids":[]}]
    }
    body=json.dumps(request,ensure_ascii=False,indent=2).encode()+b"\n"
    fd=os.open(OUTPUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try: os.write(fd,body);os.fsync(fd)
    finally: os.close(fd)
    return 0
if __name__=="__main__": raise SystemExit(main())
