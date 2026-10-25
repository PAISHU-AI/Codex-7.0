#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, stat, subprocess, tempfile
from pathlib import Path

PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE=PROJECT/"00_RUNTIME_GOVERNANCE/audits/post-exact14-atomic-recovery-staging-20260824-003000"
PORTABLE=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
TARGETS=(
 ("scripts/task_queue.py","9ad3209f4423181a6e250eb42a49d8cc8bc2c75234a472298e86e1932afa06ff","0cd39b58d572f1de92211224d2b9906492f83ffb8391f1997d6cc8d9029d51b2",0o600),
 ("tests/test_queue_engine_exact14.py","9d8510ecbf2311beac697c83dd9cb48ab1b472dfa9da1088a56547d12f9cca3d","984ddc8b13e7e5cd73f8bea2ab558cbee807b28fa0ebca7ef0297ea9ace25774",0o644),
 ("tests/test_queue_persistence_safety.py","fad80461e8d1b04c2bff56fb9422b7e617b02959e4b363d635406b8e4a87878d","3f1b303067b3d911ac60f41dc249f7630ccb31be05e05b8ac0c0a0025496be11",0o644),
 ("tests/test_queue_e2e.py","f97572ab3559f2f19590469b32cec48beef0f72f8b941c27151266e7e4e04b1f","44fb9bf92ebb52c16fffb54dbc8f1300c2d2925c7fc0e81867133ad70706e777",0o644),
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
 if sha(QUEUE)!="65a3b01d11babca97ae0036368a3d0cb4deb823fc571cf46999331db3ea8ade3" or strict(QUEUE).get("revision")!=17: raise ApplyError("Queue drift")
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
  if not (summary.get("ok") is True and summary.get("unit_test_count")==800 and summary.get("live_resource_parity") is True and summary.get("executed_eval_pass_count")==35 and summary.get("governance_master_eval_pass_count")==8 and summary.get("warnings")==[] and summary.get("errors")==[]): raise ApplyError("default validator summary drift")
 except BaseException:
  for target,preimage,mode in reversed(changed): atomic(target,preimage,mode)
  raise
 receipt={"schema_version":"paishu-rule-governor/post-exact14-recovery-live4-receipt-v1","status":"APPLIED","entry_sha256":sha(Path(__file__).resolve()),"target_count":4,"posthash_parity":True,"default_validator":summary,"recovery_pending":True,"rollback_used":False}
 atomic(args.receipt,(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n").encode(),0o600)
 print(json.dumps(receipt,sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
