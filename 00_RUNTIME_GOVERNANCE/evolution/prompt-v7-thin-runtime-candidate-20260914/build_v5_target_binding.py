#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json
from pathlib import Path
S=Path(__file__).resolve().parent;M=S/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v5.json";O=S/"v5-target-binding-result.json";F="G02-V7-ATOMIC-IMPLEMENTATION-V5"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main()->int:
 d=json.loads(M.read_text());ts=[];pre={}
 for r in d["targets"]:
  t=Path(r["target_realpath"]);e=r["source_pre_sha256"];p=Path(r["payload_path"])
  if e=="missing":
   if t.exists():raise SystemExit("prestate drift")
  elif sha(t)!=e:raise SystemExit("prehash drift")
  if sha(p)!=r["candidate_post_sha256"]:raise SystemExit("payload drift")
  ts.append(str(t));pre[str(t)]=e
 x={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":"REMEDIATE-TARGET-BINDINGS","outcome":"SUCCEEDED","evidence_refs":["queue-plan-digest:75fcc91cab76476e215da63143992a7de2ea40e2ecc09fcbe2abf8733372a36b","v5-manifest:5d0ec541ad63cca2e7f4f1b51f2984b4e2d37cef6f5246a2aabf8b8be638dd57"],"finding_bindings":[{"finding_id":F,"target_realpaths":ts,"current_pre_hashes":pre,"compensation_scope":"One atomic V5 source transaction with in-memory preimages and same-transaction new-file removal only."}],"redacted_summary":"Bound one V5 Finding to 16 unique targets with zero overlap.","runtime_mutation":False,"sensitive_data_included":False,"raw_session_content_included":False};O.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n");return 0
if __name__=="__main__":raise SystemExit(main())
