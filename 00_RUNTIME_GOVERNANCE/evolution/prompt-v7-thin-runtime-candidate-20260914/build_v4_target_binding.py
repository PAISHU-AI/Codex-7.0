#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json
from pathlib import Path
S=Path(__file__).resolve().parent;M=S/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v4.json";O=S/"v4-target-binding-result.json";F="G02-V7-ATOMIC-IMPLEMENTATION-V4"
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main()->int:
 d=json.loads(M.read_text());targets=[];pre={}
 for r in d["targets"]:
  t=Path(r["target_realpath"]);p=Path(r["payload_path"]);e=r["source_pre_sha256"]
  if e=="missing":
   if t.exists() or t.is_symlink():raise SystemExit("prestate drift")
  elif not t.is_file() or t.is_symlink() or sha(t)!=e:raise SystemExit("prehash drift")
  if not p.is_file() or sha(p)!=r["candidate_post_sha256"]:raise SystemExit("payload drift")
  targets.append(str(t));pre[str(t)]=e
 result={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":"REMEDIATE-TARGET-BINDINGS","outcome":"SUCCEEDED","evidence_refs":["queue-plan-digest:fafbb3070a69f3eb76799d6c14b989bbfc84efaacb4818fff9c8b7adf713f2fc","v4-manifest-sha256:53143e86739070e954e1529e06ff0d3a188a26e11f20dab6b15abead5d0e57e7"],"finding_bindings":[{"finding_id":F,"target_realpaths":targets,"current_pre_hashes":pre,"compensation_scope":"One atomic V4 source transaction; in-memory preimages only, remove only same-transaction new files on failure, no backup package."}],"redacted_summary":"Bound one V4 implementation Finding to 16 unique compatibility-preserving source targets; diagnostics own no writer targets.","runtime_mutation":False,"sensitive_data_included":False,"raw_session_content_included":False}
 O.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n");return 0
if __name__=="__main__":raise SystemExit(main())
