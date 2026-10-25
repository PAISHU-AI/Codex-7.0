#!/usr/bin/env python3
"""Build private Queue gate authorization for the exact V3 A1/A3 plan."""

from __future__ import annotations

import hashlib, importlib.util, json, os, stat
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT=Path(__file__).resolve().parents[3]
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
MANIFEST=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/V7-ATOMIC-EXACT-PREPOST-MANIFEST-v3.json"
AUTH_DIR=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations"
BUNDLE=AUTH_DIR/"queue-22f09843e55cef72a37e565c-v3-A1-plan-gate-bundle-rev109.json"
APPROVAL=AUTH_DIR/"queue-22f09843e55cef72a37e565c-v3-REMEDIATE-APPROVAL-GATE-rev109.json"

def write_private(path:Path,value:dict)->None:
    if path.exists() or path.is_symlink(): raise SystemExit(f"output exists: {path}")
    body=json.dumps(value,ensure_ascii=False,indent=2).encode()+b"\n";fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try: os.write(fd,body);os.fsync(fd)
    finally: os.close(fd)

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()

def main()->int:
    spec=importlib.util.spec_from_file_location("v3_gate_engine",ENGINE)
    if spec is None or spec.loader is None: raise SystemExit("cannot load Queue engine")
    engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    queue=engine.load_queue(QUEUE)
    if queue["revision"]!=109 or engine.sha256_file(QUEUE)!="da91398b825179a7b8935ef777869282b92c3c2c60179e2febd227492da05fc9": raise SystemExit("Queue drift")
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    targets=[]
    for row in manifest["targets"]:
        path=Path(row["target_realpath"]);pre=row["source_pre_sha256"]
        mode=None if pre=="missing" else stat.S_IMODE(path.stat().st_mode)
        targets.append({"realpath":str(path),"pre_sha256":pre,"pre_mode":mode,"target_parent_directory":None})
    queue_binding={"queue_id":queue["queue_id"],"queue_path":str(QUEUE),"queue_revision":queue["revision"],"queue_sha256":engine.sha256_file(QUEUE),"catalog_sha256":queue["catalog_sha256"],"queue_plan_digest":queue["plan_digest"],"queue_target_bindings_digest":queue["target_bindings_digest"],"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"]}
    auth_reason="User authorized the exact V3 atomic A1 source apply bound to Queue revision 108 before phase-slice binding; this gate bundle is the canonical revision-109 descendant with identical plan, targets and pre/post manifest."
    bundle={"schema_version":engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-v3-atomic-a1-source-apply","action_class":"A3","plan_digest":queue["plan_digest"],"queue_binding":queue_binding,"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":targets,"implementation":["Verify all payload and pre/post hashes before first write.","Apply all 16 files through one transaction-local atomic writer.","Restore in-memory preimages and remove only same-transaction new files on failure."],"verification":["Verify 16 post-hashes and V3 payload, runtime-manifest, prompt, routing, tests and runtime-version gates."]},"authorization":{"status":"approved","decision":"approved","reason":auth_reason,"plan_digest":queue["plan_digest"],"authorization_digest":hashlib.sha256(auth_reason.encode()).hexdigest()}}
    engine.validate_persisted_plan_bundle_value = getattr(engine,"validate_persisted_plan_bundle_value",None)
    write_private(BUNDLE,bundle)
    # Validate from the persisted private descriptor using the canonical engine.
    engine.validate_persisted_plan_bundle(BUNDLE,sha(BUNDLE),queue,QUEUE)
    approval={"schema_version":engine.APPROVAL_SCHEMA,"task_id":"REMEDIATE-APPROVAL-GATE","decision":"approved","approver":"paishu-owner","rationale":"Approve only the exact V3 atomic A1 source plan and its one A3 phase slice.","queue_id":queue["queue_id"],"catalog_sha256":queue["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":engine.engine_sha256(),"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(BUNDLE),"plan_authorization_bundle_sha256":sha(BUNDLE)}
    write_private(APPROVAL,approval)
    return 0
if __name__=="__main__": raise SystemExit(main())
