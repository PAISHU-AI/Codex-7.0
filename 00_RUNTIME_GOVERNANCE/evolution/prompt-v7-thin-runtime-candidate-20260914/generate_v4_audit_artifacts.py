#!/usr/bin/env python3
"""Generate fresh V4 audit artifacts with one compatibility-preserving writer."""
from __future__ import annotations
import importlib.util
from pathlib import Path
STAGING=Path(__file__).resolve().parent;PROJECT=STAGING.parents[2];SOURCE=STAGING/"generate_audit_artifacts.py";ATOMIC="G02-V7-ATOMIC-IMPLEMENTATION-V4"
def main()->int:
 spec=importlib.util.spec_from_file_location("v4_audit_generator",SOURCE)
 if spec is None or spec.loader is None: raise SystemExit("cannot load generator")
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v4-successor.json";m.OUTPUT=PROJECT/"00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-070000";m.AUDIT_ID="audit-20260914-070000"
 diagnostics=[]
 for f in m.FINDINGS:
  row=dict(f);row["action_class"]="manual_only";row["recommended_fix"]=f"Retain as diagnostic evidence; closure is owned by {ATOMIC}.";row["verification"]="The compatibility-preserving atomic V4 Finding closes this diagnostic condition without a separate writer.";diagnostics.append(row)
 diagnostics.append({"id":ATOMIC,"domain":"G02","severity":"high","status":"open","scope":"global-runtime","risk":"V7 source cannot become current until runtime/display/compatibility identity, Portable manifest, prompts and validators move in one exact transaction.","root_cause":"V3 created new v7 filenames and omitted the Portable manifest/runtime validator closure.","recommended_fix":"Apply one atomic 16-target V4 transaction using the existing v6 prompt filenames as V7 compatibility carriers and a separate display_version.","action_class":"approval_required","owner":"rule-governor","verification":"Verify 16 post-hashes, prompt directory current-only, runtime 7.0.0 with compatibility 6.0/display 7.0, Portable manifest parity, routing, prompt and manifest suites, then independent post-audit."})
 m.FINDINGS=diagnostics;return m.main()
if __name__=="__main__":raise SystemExit(main())
