#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,subprocess,tempfile
from pathlib import Path
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ROOT=PROJECT/"00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py");PROPOSAL=ROOT/"CURRENT-SIX-PUBLIC-FINAL-PROPOSAL.json";AUTH=ROOT/"CURRENT-SIX-APPLY-AUTHORIZATION.json";RESULT=ROOT/"VERIFY-BUILD-CURRENT-PACKAGE-FINAL-RESULT.json";EXPECTED_QUEUE="2d5531fc0a628e2dd22378610284efc4b38c4dd9b67b45b5845da5453ccb4587";EXPECTED_PROPOSAL="6c82e087b26ff5435510d8be73c613b37227325a0aa0ea80ca3bd5859a6fb0a8"
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def atom(path,payload,mode):
 fd,name=tempfile.mkstemp(prefix=f'.{path.name}.',dir=path.parent)
 try:
  os.fchmod(fd,mode)
  with os.fdopen(fd,'wb') as h:h.write(payload);h.flush();os.fsync(h.fileno())
  os.replace(name,path);d=os.open(path.parent,os.O_RDONLY);os.fsync(d);os.close(d)
 finally:
  try:os.unlink(name)
  except FileNotFoundError:pass
def run(*args):
 r=subprocess.run(['python3',str(ENGINE),*args,'--summary'],cwd=PROJECT,capture_output=True,text=True)
 if r.returncode!=0:raise RuntimeError('Queue command failed')
 v=json.loads(r.stdout)
 if v.get('ok') is not True:raise RuntimeError('Queue receipt failed')
 return v
def main():
 p=json.loads(PROPOSAL.read_text());a=json.loads(AUTH.read_text())
 if sha(PROPOSAL)!=EXPECTED_PROPOSAL or AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or a.get('decision')!='approved' or a.get('entry_sha256')!=sha(Path(__file__).resolve()) or a.get('proposal_sha256')!=EXPECTED_PROPOSAL:raise RuntimeError('authority drift')
 if sha(QUEUE)!=EXPECTED_QUEUE or json.loads(QUEUE.read_text())['revision']!=136:raise RuntimeError('Queue drift')
 pre=p['target_pre_sha256'];post=p['target_post_sha256'];stage=Path(p['staging']);targets=sorted(pre)
 if len(targets)!=6 or sorted(x.name for x in stage.iterdir() if x.is_file())!=sorted(Path(x).name for x in targets):raise RuntimeError('exact6 drift')
 images={};modes={}
 for t in targets:
  target=Path(t);source=stage/target.name
  if target.is_symlink() or source.is_symlink() or sha(target)!=pre[t] or sha(source)!=post[t]:raise RuntimeError('target/source drift')
  images[t]=target.read_bytes();modes[t]=stat.S_IMODE(target.stat().st_mode)
 claim=run('claim','--queue',str(QUEUE),'--task-id','VERIFY-BUILD-CURRENT-PACKAGE','--worker','final-closure-v4','--lease-seconds','300','--expected-revision','136')
 if claim['revision']!=137:raise RuntimeError('claim drift')
 changed=[]
 try:
  for t in targets:
   target=Path(t);source=stage/target.name;atom(target,source.read_bytes(),stat.S_IMODE(source.stat().st_mode));changed.append(t)
  if any(sha(Path(t))!=post[t] for t in targets):raise RuntimeError('Current posthash drift')
  result={'schema_version':'paishu-ceo-agent/task-result-v1','task_id':'VERIFY-BUILD-CURRENT-PACKAGE','outcome':'SUCCEEDED','redacted_summary':'Published the approved exact-six Current public delivery surface from the verified isolated candidate with exact5 redactions and exact7 private-raw exclusions.','evidence_refs':['current-plan:'+p['plan_digest'],'current-source:'+p['source_digest'],'zip-sha256:'+p['zip_sha256'],'exact-target-count:6'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':True}
  RESULT.write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');os.chmod(RESULT,0o600)
  complete=run('complete','--queue',str(QUEUE),'--task-id','VERIFY-BUILD-CURRENT-PACKAGE','--result',str(RESULT),'--expected-revision','137')
  if complete['revision']!=138:raise RuntimeError('complete drift')
 except BaseException:
  for t in reversed(changed):atom(Path(t),images[t],modes[t])
  raise
 print(json.dumps({'ok':True,'status':'APPLIED','queue_revision':138,'target_count':6,'posthashes':post,'rollback_used':False},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
