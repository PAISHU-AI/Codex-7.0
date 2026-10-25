"""One foreground Queue writer; canonical A1 command calls and complete raw log capture."""
import sys,json,hashlib,time,importlib.util,os
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/primary/lifecycle-h'
ENTRY=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
QP=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
assert hashlib.sha256(ENTRY.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(ENTRY.parent),str(P/'scripts')]
spec=importlib.util.spec_from_file_location('actual_h_native_commands',ENTRY);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
realrun=m.subprocess.run;active='';index=0
# Observes real execution only. No change to argv, validation, outcome, or source/live guards.
def observation(*args,**kwargs):
 global index
 index+=1;label=active+'-command'+str(index);start=time.monotonic();out=realrun(*args,**kwargs)
 for suffix,data in [('.stdout',out.stdout or b''),('.stderr',out.stderr or b'')]:
  path=O/(label+suffix);assert not path.exists();path.write_bytes(data)
 (O/(label+'-COMMAND-RECEIPT.json')).write_text(json.dumps({'argv':args[0]if args else kwargs['args'],'exit_code':out.returncode,'elapsed_seconds':time.monotonic()-start,'stdout_sha256':hashlib.sha256(out.stdout or b'').hexdigest(),'stderr_sha256':hashlib.sha256(out.stderr or b'').hexdigest()},indent=2)+'\n');return out
m.subprocess.run=observation
source_env_keys=('PAISHU_RIGHTS_SELECTION','PAISHU_RIGHTS_SELECTION_SHA256','PAISHU_RIGHTS_SELECTION_SCOPE')
current_consumers={'STATUS-PACKAGE-FRESHNESS','STATUS-RESTORE-READINESS','AUDIT-PACKAGE-FRESHNESS','AUDIT-RESTORE-DRY-RUN','VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE'}
selection={'PAISHU_RIGHTS_SELECTION':str(P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/root-observations/ROOT-G-BOUND-CURRENT-SOURCE-POLICY.json'),'PAISHU_RIGHTS_SELECTION_SHA256':'a802bef38ee7f8726b395872344983fd73a90a4f46dd6c2eb1c9222a28dd7d63','PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only'}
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
