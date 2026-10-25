#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
from pathlib import Path
S=Path(__file__).resolve().parent;P=S.parents[2];SRC=S/"generate_audit_artifacts.py";A="G02-V7-ATOMIC-IMPLEMENTATION-V5"
def main()->int:
 sp=importlib.util.spec_from_file_location("v5_audit",SRC);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);m.QUEUE=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v5-successor.json";m.OUTPUT=P/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-073000";m.AUDIT_ID="audit-20260914-073000";rows=[]
 for f in m.FINDINGS:
  r=dict(f);r["action_class"]="manual_only";r["recommended_fix"]=f"Retain as diagnostic evidence; closure is owned by {A}.";r["verification"]="The routing-compatible atomic V5 Finding closes this diagnostic condition.";rows.append(r)
 rows.append({"id":A,"domain":"G02","severity":"high","status":"open","scope":"global-runtime","risk":"V7 source requires one routing-compatible exact16 transaction.","root_cause":"V4 compact routing guidance omitted required Host Project Control markers.","recommended_fix":"Apply the V5 exact16 payload whose only V4 delta restores the required compact Host Project Control contract.","action_class":"approval_required","owner":"rule-governor","verification":"Verify 16 post-hashes, runtime-version, manifest, prompt, routing golden, history, communication and post-audit."});m.FINDINGS=rows;return m.main()
if __name__=="__main__":raise SystemExit(main())
