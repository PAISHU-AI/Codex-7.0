#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parents[3];S=Path(__file__).resolve().parent;BASE=json.loads((S/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v4.json").read_text());OUT=S/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v5.json";PAY=S/"payload-v5";F="G02-V7-ATOMIC-IMPLEMENTATION-V5"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main()->int:
 rows=[]
 for old in BASE["targets"]:
  t=Path(old["target_realpath"]);rel=t.relative_to(P);p=PAY/rel;pre="missing" if not t.exists() else sha(t)
  rows.append({**old,"source_pre_sha256":pre,"payload_path":str(p),"candidate_post_sha256":sha(p),"writer_finding_id":F,"behavior_reason":"V5 restores only the required compact Host Project Control routing markers over the V4 payload."})
 d={**BASE,"schema_version":"paishu-prompt-v7/atomic-exact-prepost-manifest-v5","run_id":"run-20260914-v7-prompt-migration-v5-successor","audit_id":"audit-20260914-073000","writer_finding_id":F,"targets":rows};OUT.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n");return 0
if __name__=="__main__":raise SystemExit(main())
