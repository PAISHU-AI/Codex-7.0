"""One exact Root-bound attempt; raw stdio is saved before result inspection."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).resolve().parent
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
TASKS=('VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE','VERIFY-FINAL-STATUS')
a=argparse.ArgumentParser();a.add_argument('--task-id',choices=TASKS,required=True);args=a.parse_args()
qp=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
raw=qp.read_bytes();q=json.loads(raw);attempts=q['postbuild_resume']['attempts']
assert len(attempts)<6 and args.task_id==TASKS[len(attempts)] and all(x['status']=='SUCCEEDED' for x in attempts)
assert q['postbuild_resume']['native_frame']['active_attempt'] is None
context=O/'ROOT-RESUME-20261006-RELEASE-PRODUCTION-ROOT-CONTEXT.json'
contextsha='aee1c608a41fe8c255fcbb0f3085ef1728093451e394e419e0ca6aecb85fd87c'
assert hashlib.sha256(context.read_bytes()).hexdigest()==contextsha
argv=[sys.executable,'-B',str(P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py'),'attempt','--root-context',str(context),'--root-context-sha256',contextsha,'--expected-revision',str(q['revision']),'--expected-queue-sha256',hashlib.sha256(raw).hexdigest(),'--task-id',args.task_id]
env=dict(os.environ);env['PYTHONPATH']=str(P/'scripts')
label='PRODUCTION-'+args.task_id
out=D/(label+'.stdout');err=D/(label+'.stderr');receipt=D/(label+'-COMMAND-RECEIPT.json');assert not any(f.exists() for f in (out,err,receipt))
t=time.monotonic();r=subprocess.run(argv,env=env,capture_output=True)
out.write_bytes(r.stdout);err.write_bytes(r.stderr)
v={'argv':argv,'env_delta':{'PYTHONPATH':env['PYTHONPATH']},'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-t,'stdout_path':str(out),'stderr_path':str(err),'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'queue_post_sha256':hashlib.sha256(qp.read_bytes()).hexdigest()}
receipt.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v),flush=True)
post=json.loads(qp.read_bytes());rows=post['postbuild_resume']['attempts']
ok=r.returncode==0 and len(rows)==len(attempts)+1 and rows[-1]['task_id']==args.task_id and rows[-1]['status']=='SUCCEEDED'
print(json.dumps({'ok':ok,'revision':post['revision'],'dedicated_attempt_count':len(rows),'last_status':None if not rows else rows[-1]['status']}),flush=True)
if not ok:print(r.stderr.decode()[-4000:],flush=True)
raise SystemExit(0 if ok else 1)
