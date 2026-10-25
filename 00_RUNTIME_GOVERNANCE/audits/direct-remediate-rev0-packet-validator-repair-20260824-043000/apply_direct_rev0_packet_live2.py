#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, stat, subprocess, tempfile
from pathlib import Path

PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE=PROJECT/"00_RUNTIME_GOVERNANCE/audits/direct-remediate-rev0-packet-validator-repair-20260824-043000"
PORTABLE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
TARGETS=(
 ("scripts/validate_ceo_run.py","1b558af09f43cd59409e66931917f28f4ad1fc28cbf8ac958423ea79e6c43bb5","d0cc974b689d071c712524dacd93051bbe326d5403677057cf9e66aa3e979092",0o644),
 ("tests/test_validate_ceo_run.py","c766b11fa77646ea09161298d4ca4d0bb7443e9eb232d1a891e43f9f3f2b9f61","2b7b6a718dc5adc56dc2e8f1383bd6fc9fe665e72eef426ab0b7abd0d55d8e33",0o644),
)
class ApplyError(RuntimeError): pass
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atomic(path,content,mode):
 fd,name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
 try:
  os.fchmod(fd,mode)
  with os.fdopen(fd,"wb") as h: h.write(content);h.flush();os.fsync(h.fileno())
  os.replace(name,path); d=os.open(path.parent,os.O_RDONLY)
  try: os.fsync(d)
  finally: os.close(d)
 finally:
  try: os.unlink(name)
  except FileNotFoundError: pass
def strict(path):
 value=json.loads(Path(path).read_text(encoding="utf-8"))
 if not isinstance(value,dict): raise ApplyError("JSON root mismatch")
 return value
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--authorization",type=Path,required=True);ap.add_argument("--receipt",type=Path,required=True);ap.add_argument("--apply",action="store_true");args=ap.parse_args()
 if not args.apply: raise ApplyError("--apply required")
 auth=strict(args.authorization)
 if stat.S_IMODE(args.authorization.stat().st_mode)!=0o600 or auth.get("decision")!="approved" or auth.get("entry_sha256")!=sha(Path(__file__).resolve()): raise ApplyError("authorization drift")
 if QUEUE.exists() or QUEUE.is_symlink(): raise ApplyError("future Queue drift")
 prepared=[]; expected=[]
 for rel,pre,post,mode in TARGETS:
  source=PORTABLE/rel;target=LIVE/rel
  if source.is_symlink() or target.is_symlink() or source.resolve()!=source or target.resolve()!=target or sha(source)!=post or sha(target)!=pre or stat.S_IMODE(source.stat().st_mode)!=mode or stat.S_IMODE(target.stat().st_mode)!=mode: raise ApplyError("target drift")
  expected.append({"source":str(source),"target":str(target),"pre_sha256":pre,"post_sha256":post,"mode":f"{mode:04o}"});prepared.append((source,target,target.read_bytes(),mode))
 if auth.get("target_bindings")!=expected: raise ApplyError("target binding drift")
 changed=[]
 try:
  for source,target,preimage,mode in prepared: atomic(target,source.read_bytes(),mode);changed.append((target,preimage,mode))
  for source,target,_,_ in prepared:
   if sha(source)!=sha(target): raise ApplyError("parity drift")
  env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"}
  validator=subprocess.run(["python3","scripts/validate_paishu_ceo_agent.py"],cwd=PROJECT,env=env,capture_output=True,text=True)
  if validator.returncode!=0: raise ApplyError("default validator failed")
  summary=json.loads(validator.stdout)
  if not (summary.get("ok") is True and summary.get("unit_test_count")==807 and summary.get("live_resource_parity") is True and summary.get("executed_eval_pass_count")==35 and summary.get("governance_master_eval_pass_count")==8 and summary.get("warnings")==[] and summary.get("errors")==[]): raise ApplyError("default validator summary drift")
 except BaseException:
  for target,preimage,mode in reversed(changed): atomic(target,preimage,mode)
  raise
 receipt={"schema_version":"paishu-rule-governor/direct-remediate-rev0-packet-live2-receipt-v1","status":"APPLIED","entry_sha256":sha(Path(__file__).resolve()),"target_count":2,"posthash_parity":True,"default_validator":summary,"canonical_init_pending":True,"rollback_used":False}
 atomic(args.receipt,(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n").encode(),0o600)
 print(json.dumps(receipt,sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
