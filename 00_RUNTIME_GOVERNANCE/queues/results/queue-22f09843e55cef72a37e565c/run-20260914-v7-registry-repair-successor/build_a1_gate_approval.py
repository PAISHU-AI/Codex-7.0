#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT=Path(__file__).resolve().parents[5]
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-registry-repair-successor.json"
ENGINE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
TARGET=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json"
BUNDLE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-registry-repair-a1-gate-bundle-rev109.json"
APPROVAL=PROJECT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-registry-repair-a1-gate-approval-rev109.json"

def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,value):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:os.write(fd,(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode());os.fsync(fd)
    finally:os.close(fd)

def main():
    if BUNDLE.exists() or APPROVAL.exists():raise SystemExit("output collision")
    spec=importlib.util.spec_from_file_location("queue_engine",ENGINE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    q=m.load_queue(QUEUE)
    if q["revision"]!=109 or m.sha256_file(QUEUE)!="2adc8b753aeff2d99d2e8fc5fa434bc5024ac6749ed5421081283ec54ab0e45e":raise SystemExit("queue drift")
    plan={"schema_version":"paishu-ceo-agent/a3-plan-authorization-bundle-v1","operation":"approve-v7-registry-repair-a1-portable-source","action_class":"A3","plan_digest":q["plan_digest"],"queue_binding":{"queue_id":q["queue_id"],"queue_path":str(QUEUE),"queue_revision":q["revision"],"queue_sha256":m.sha256_file(QUEUE),"catalog_sha256":q["catalog_sha256"],"queue_plan_digest":q["plan_digest"],"queue_target_bindings_digest":q["target_bindings_digest"],"phase_slice_bindings_digest":q["phase_slice_bindings_digest"]},"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":[{"realpath":str(TARGET),"pre_sha256":"bffbe4e42c022c79d2cec0769bfa9375c9a0a278c3c8fbc5a5b606cd225b4897","pre_mode":420,"target_parent_directory":None}],"implementation":["Replace only four source_sha256 values in the one Portable progressive-routing registry from a725a28b to e68aaf0f using the validated candidate a066a50f."],"verification":["Verify candidate and applied registry at 12 nodes and 11 edges, run three focused progressive-routing tests, then run the complete CEO validator; do not touch Live or Current."]}
    reason="The user authorized this exact one-file Canonical Portable A1 source repair; G09, Live, Current, Host memory, provider, install, cleanup, and deletion remain excluded."
    auth_core={"status":"approved","decision":"approved","reason":reason,"plan_digest":q["plan_digest"]}
    bundle={"schema_version":"paishu-ceo-agent/a3-plan-authorization-bundle-v1","plan":plan,"authorization":{**auth_core,"authorization_digest":hashlib.sha256(canon(auth_core)).hexdigest()}}
    write(BUNDLE,bundle)
    m.validate_persisted_plan_bundle(BUNDLE,sha(BUNDLE),q,QUEUE)
    approval={"schema_version":"paishu-ceo-agent/task-approval-v1","task_id":"REMEDIATE-APPROVAL-GATE","decision":"approved","approver":"paishu-owner","rationale":"Approve only the exact one-file Portable progressive-routing registry A1 repair.","queue_id":q["queue_id"],"catalog_sha256":q["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":q["revision"],"plan_digest":q["plan_digest"],"target_bindings_digest":q["target_bindings_digest"],"issued_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":m.engine_sha256(),"phase_slice_bindings_digest":q["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(BUNDLE),"plan_authorization_bundle_sha256":sha(BUNDLE)}
    write(APPROVAL,approval)
    return 0
if __name__=="__main__":raise SystemExit(main())
