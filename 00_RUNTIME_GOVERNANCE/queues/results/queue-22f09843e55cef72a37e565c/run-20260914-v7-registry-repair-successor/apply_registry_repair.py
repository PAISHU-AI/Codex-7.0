#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,tempfile
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[5]
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-registry-repair-successor.json"
TARGET=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json"
CANDIDATE=Path("/private/tmp/paishu-v7-progressive-routing-registry-repair-rev169.json")
RESULT=Path(__file__).with_name("REMEDIATE-SLICE-22fbf4652f5443b4886ae973c0859cb1.json")
TASK="REMEDIATE-SLICE-22fbf4652f5443b4886ae973c0859cb1"
PRE="bffbe4e42c022c79d2cec0769bfa9375c9a0a278c3c8fbc5a5b606cd225b4897"
POST="a066a50f1282b7dceb3f3d80843e9c1e5bee89db1778cb46fd7939c22dc33559"
OLD="a725a28b73d2e88084194ab346e62fc68eb81f222f83097207e24465d91cee5c"
NEW="e68aaf0f87f6729e3a1d202abc97fe4faee9ae7497a041de17c94f9f7ed58798"
NODES={"policy.ceo-scope-v1","policy.cleaner-scope-v1","policy.governance-master-scope-v1","policy.content-design-scope-v1"}
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
def main():
 if RESULT.exists() or RESULT.is_symlink():raise SystemExit("result collision")
 q=json.loads(QUEUE.read_text());r=q["tasks"][TASK]
 if q["revision"]!=114 or r["status"]!="RUNNING" or not isinstance(r.get("lease"),dict):raise SystemExit("queue claim drift")
 if TARGET.is_symlink() or not TARGET.is_file() or sha(TARGET)!=PRE or stat.S_IMODE(TARGET.stat().st_mode)!=0o644:raise SystemExit("target prestate drift")
 if CANDIDATE.is_symlink() or not CANDIDATE.is_file() or sha(CANDIDATE)!=POST:raise SystemExit("candidate drift")
 before=json.loads(TARGET.read_text());after=json.loads(CANDIDATE.read_text());changed=[]
 before_nodes={x["node_id"]:x for x in before["nodes"]};after_nodes={x["node_id"]:x for x in after["nodes"]}
 if set(before_nodes)!=set(after_nodes):raise SystemExit("node set drift")
 for node in sorted(before_nodes):
  a=dict(before_nodes[node]);b=dict(after_nodes[node])
  if a==b:continue
  if node not in NODES or a.get("source_sha256")!=OLD or b.get("source_sha256")!=NEW:raise SystemExit("candidate scope drift")
  a["source_sha256"]=NEW
  if a!=b:raise SystemExit("candidate changes more than source_sha256")
  changed.append(node)
 if set(changed)!=NODES:raise SystemExit("candidate does not change exact four nodes")
 original=TARGET.read_bytes();candidate=CANDIDATE.read_bytes();fd,tmp=tempfile.mkstemp(prefix=".progressive-routing-registry.",dir=TARGET.parent)
 try:
  os.write(fd,candidate);os.fchmod(fd,0o644);os.fsync(fd);os.close(fd);fd=-1;os.replace(tmp,TARGET);dfd=os.open(TARGET.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
  if sha(TARGET)!=POST:raise RuntimeError("posthash drift")
 except Exception:
  if fd>=0:os.close(fd)
  if os.path.exists(tmp):os.unlink(tmp)
  rfd,rollback=tempfile.mkstemp(prefix=".progressive-routing-registry.rollback.",dir=TARGET.parent)
  os.write(rfd,original);os.fchmod(rfd,0o644);os.fsync(rfd);os.close(rfd);os.replace(rollback,TARGET)
  raise
 claim=r["lease"].get("a3_no_overwrite_claim")
 if not isinstance(claim,dict):raise SystemExit("lease claim missing")
 receipt={"schema_version":"paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1","queue_id":q["queue_id"],"task_id":TASK,"approval_bundle_sha256":claim["approval_bundle_sha256"],"prehash_digest":claim["prehash_digest"],"lease_token_sha256":claim["lease_token_sha256"],"post_hashes":{str(TARGET):POST}}
 result={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":TASK,"outcome":"SUCCEEDED","redacted_summary":"Applied the exact one-file Portable registry repair: only four routing-core source_sha256 fields changed and the target post-hash matches the validated candidate. Live, Current, Host memory, provider, install, cleanup, deletion, and G09 remained untouched.","evidence_refs":[f"prehash:{PRE}",f"posthash:{POST}","field-changes:4","platform-permission:workspace-write"],"verification_evidence":["exact four-node semantic diff","Portable post-hash matches validated candidate"],"a3_no_overwrite_post_hash_receipt":receipt,"sensitive_data_included":False,"raw_session_content_included":False,"runtime_mutation":True}
 RESULT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return 0
if __name__=="__main__":raise SystemExit(main())
