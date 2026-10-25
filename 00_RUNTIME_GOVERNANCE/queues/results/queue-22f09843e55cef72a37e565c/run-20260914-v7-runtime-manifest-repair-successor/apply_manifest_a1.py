#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,tempfile
from pathlib import Path
P=Path(__file__).resolve().parents[5];Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-runtime-manifest-repair-successor.json";T=P/"portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json";C=Path("/private/tmp/paishu-v7-runtime-manifest-rebind-rev165/portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json");TASK="REMEDIATE-SLICE-5586a6d58dff04224542d65451765681";R=Path(__file__).with_name(TASK+".json");PRE="0940fb3b8717c14cd640eb6a373c0ffd85f2b8d1ad863ee385342d83d0ca66e0";POST="50fcdc1d149a65e7cb315cb900cb12bb9899050cbf93972b88d132058a168f60";KEY="portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json"
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 q=json.loads(Q.read_text());rec=q["tasks"][TASK]
 if q["revision"]!=115 or rec["status"]!="RUNNING" or h(T)!=PRE or h(C)!=POST or R.exists():raise SystemExit("drift")
 a=json.loads(T.read_text());b=json.loads(C.read_text());old=a["source_evidence_sha256"][KEY];a["source_evidence_sha256"][KEY]=b["source_evidence_sha256"][KEY]
 if a!=b or old!="bffbe4e42c022c79d2cec0769bfa9375c9a0a278c3c8fbc5a5b606cd225b4897":raise SystemExit("candidate scope")
 original=T.read_bytes();fd,tmp=tempfile.mkstemp(prefix=".runtime-manifest.",dir=T.parent)
 try:os.write(fd,C.read_bytes());os.fchmod(fd,0o644);os.fsync(fd);os.close(fd);fd=-1;os.replace(tmp,T);df=os.open(T.parent,os.O_RDONLY);os.fsync(df);os.close(df);assert h(T)==POST
 except Exception:
  if fd>=0:os.close(fd)
  if os.path.exists(tmp):os.unlink(tmp)
  fd,tmp=tempfile.mkstemp(prefix=".runtime-manifest.rollback.",dir=T.parent);os.write(fd,original);os.fchmod(fd,0o644);os.fsync(fd);os.close(fd);os.replace(tmp,T);raise
 claim=rec["lease"]["a3_no_overwrite_claim"];receipt={"schema_version":"paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1","queue_id":q["queue_id"],"task_id":TASK,"approval_bundle_sha256":claim["approval_bundle_sha256"],"prehash_digest":claim["prehash_digest"],"lease_token_sha256":claim["lease_token_sha256"],"post_hashes":{str(T):POST}};result={"schema_version":"paishu-ceo-agent/task-result-v1","task_id":TASK,"outcome":"SUCCEEDED","redacted_summary":"Applied the exact one-value Portable runtime-manifest evidence rebind. Post-hash is 50fcdc1d; Live, Current, Host memory, provider, cleanup, and deletion remain untouched.","evidence_refs":["prehash:"+PRE,"posthash:"+POST,"field-changes:1"],"verification_evidence":["candidate byte equality","one JSON evidence value changed"],"a3_no_overwrite_post_hash_receipt":receipt,"sensitive_data_included":False,"raw_session_content_included":False,"runtime_mutation":True};R.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
