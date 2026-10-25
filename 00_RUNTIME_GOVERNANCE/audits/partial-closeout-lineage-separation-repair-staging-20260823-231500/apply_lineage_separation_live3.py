#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, stat, subprocess, tempfile
from pathlib import Path

PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE=PROJECT/"00_RUNTIME_GOVERNANCE/audits/partial-closeout-lineage-separation-repair-staging-20260823-231500"
PORTABLE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
TARGETS=(
 ("scripts/task_queue.py","fa1394056309bd58b738c649c93588adebd0640993030c807acf40fe2901e2d7","9ad3209f4423181a6e250eb42a49d8cc8bc2c75234a472298e86e1932afa06ff",0o600),
 ("tests/test_queue_e2e.py","b4bdbac0df0b199016c51f4f9ad1952b146dbab316d86683c043aed8b09a9b49","f97572ab3559f2f19590469b32cec48beef0f72f8b941c27151266e7e4e04b1f",0o644),
 ("contracts/control-plane-contract.md","ebd63fb3d21a97a903b93bcbedf84514e326ec3e5f2852689cb8109928cd1476","d0c7da2ec0f92a47ae147c2a5786773cf9976ac929172bc59a41f10cc0829c29",0o644),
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
 if sha(QUEUE)!="535fd03af00a98de3eae34686c8fafac4bbd14535bb8850a6cfb5a9bf55a19c8" or strict(QUEUE).get("revision")!=0: raise ApplyError("Queue drift")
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
  if not (summary.get("ok") is True and summary.get("unit_test_count")==798 and summary.get("live_resource_parity") is True and summary.get("executed_eval_pass_count")==35 and summary.get("governance_master_eval_pass_count")==8 and summary.get("warnings")==[] and summary.get("errors")==[]): raise ApplyError("default validator summary drift")
  qcheck=subprocess.run(["python3",str(LIVE/"scripts/task_queue.py"),"validate-queue","--queue",str(QUEUE)],cwd=PROJECT,env=env,capture_output=True,text=True)
  if qcheck.returncode!=0 or json.loads(qcheck.stdout).get("ok") is not True: raise ApplyError("Queue rejected by Live engine")
 except BaseException:
  for target,preimage,mode in reversed(changed): atomic(target,preimage,mode)
  raise
 receipt={"schema_version":"paishu-rule-governor/lineage-separation-live3-receipt-v1","status":"APPLIED","entry_sha256":sha(Path(__file__).resolve()),"target_count":3,"posthash_parity":True,"default_validator":summary,"queue_validation":True,"rollback_used":False}
 atomic(args.receipt,(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n").encode(),0o600)
 print(json.dumps(receipt,sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
