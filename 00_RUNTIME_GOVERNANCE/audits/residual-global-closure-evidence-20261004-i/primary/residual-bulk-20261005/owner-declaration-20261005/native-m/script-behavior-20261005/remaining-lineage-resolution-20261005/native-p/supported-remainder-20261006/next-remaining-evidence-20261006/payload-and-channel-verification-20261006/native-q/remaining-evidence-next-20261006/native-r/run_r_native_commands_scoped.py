"""One foreground Queue writer; canonical A1 command calls and complete raw log capture."""
import sys,json,hashlib,time,importlib.util,os
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/native-q/remaining-evidence-next-20261006/native-r')
ENTRY=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
QP=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
assert hashlib.sha256(ENTRY.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(ENTRY.parent),str(P/'scripts')]
spec=importlib.util.spec_from_file_location('actual_r_native_commands',ENTRY);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
realrun=m.subprocess.run;active='';index=0
# Real execution observer. Task-scoped child environment isolates Source/tests; no argv/outcome/guard changes.
def observation(*args,**kwargs):
 global index
 index+=1;label=active+'-command'+str(index);start=time.monotonic()
 child_env=dict(kwargs.get('env') or os.environ)
 if active not in current_consumers:
  for key in source_env_keys+trusted_context_keys:child_env.pop(key,None)
 kwargs['env']=child_env
 out=realrun(*args,**kwargs)
 for suffix,data in [('.stdout',out.stdout or b''),('.stderr',out.stderr or b'')]:
  path=O/(label+suffix);assert not path.exists();path.write_bytes(data)
 (O/(label+'-COMMAND-RECEIPT.json')).write_text(json.dumps({'argv':args[0]if args else kwargs['args'],'exit_code':out.returncode,'elapsed_seconds':time.monotonic()-start,'stdout_sha256':hashlib.sha256(out.stdout or b'').hexdigest(),'stderr_sha256':hashlib.sha256(out.stderr or b'').hexdigest()},indent=2)+'\n');return out
m.subprocess.run=observation
trusted_context_keys=('PAISHU_CURRENT_PROFILE_PROJECT','PAISHU_CURRENT_PROFILE_QUEUE_ID','PAISHU_CURRENT_PROFILE_ENVELOPE','PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256','PAISHU_CURRENT_PROFILE_QUEUE','PAISHU_PACKAGE_SOURCE_SHA256')
source_env_keys=('PAISHU_RIGHTS_SELECTION','PAISHU_RIGHTS_SELECTION_SHA256','PAISHU_RIGHTS_SELECTION_SCOPE')
current_consumers={'STATUS-PACKAGE-FRESHNESS','STATUS-RESTORE-READINESS','AUDIT-PACKAGE-FRESHNESS','AUDIT-RESTORE-DRY-RUN','VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE'}
selection={'PAISHU_RIGHTS_SELECTION':str(P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-NEXT-20261006-R-CURRENT-INTERNAL-SOURCE-POLICY.json'),'PAISHU_RIGHTS_SELECTION_SHA256':'8e688fa0cbd303b4390e9dc7b4d2bf4c2af080932498334547d433bd4bd4bdf9','PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only'}
assert os.environ['PAISHU_CURRENT_PROFILE_QUEUE']==str(QP)
for active in sys.argv[1:]:
 for key in source_env_keys: os.environ.pop(key,None)
 if active in current_consumers: os.environ.update(selection)
 q=m.load_queue(QP);record=q['tasks'][active]
 assert record['status']=='READY' and record['definition']['action_class']=='A1'
 before=hashlib.sha256(QP.read_bytes()).hexdigest();print(json.dumps({'starting':active,'revision':q['revision'],'queue_pre_sha256':before}),flush=True)
 q=m.execute_task(QP,active,q['revision']);record=q['tasks'][active]
 (O/(active+'-NATIVE-RECEIPT.json')).write_text(json.dumps({'task_id':active,'queue_pre_sha256':before,'queue_post_sha256':hashlib.sha256(QP.read_bytes()).hexdigest(),'revision':q['revision'],'record':record},indent=2)+'\n');print(json.dumps({'finished':active,'status':record['status'],'revision':q['revision'],'state':q['state'],'stage':q['current_stage']}),flush=True)
 if record['status'] not in {'SUCCEEDED','MANUAL_CHECK','SKIPPED'}:raise RuntimeError('dependent sequence stopped on '+record['status'])
