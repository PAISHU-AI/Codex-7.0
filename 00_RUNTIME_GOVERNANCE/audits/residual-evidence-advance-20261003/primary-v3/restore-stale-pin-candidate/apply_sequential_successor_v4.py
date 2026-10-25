import sys,json,hashlib,importlib.util,argparse
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3/restore-stale-pin-candidate'
f=d/'NATIVE-SEQUENTIAL-SUCCESSOR-PREPARED-BINDINGS.json'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='2641c469794758dc2fc952a99ebaefe8bea32dc2d09b6accdd7ec2fd398a0800'
r=json.loads(f.read_text());a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--authorization-sha256',required=True);args=a.parse_args()
assert args.authorization.is_absolute() and not args.authorization.is_symlink()
assert hashlib.sha256(args.authorization.read_bytes()).hexdigest()==args.authorization_sha256
qp=Path(r['bindings']['queue_path']);newq=Path(r['new_queue_path']);audit=Path(r['new_audit_directory'])
assert not newq.exists() and not audit.exists()
assert hashlib.sha256(qp.read_bytes()).hexdigest()==r['bindings']['queue_pre_sha256']
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';assert hashlib.sha256(e.read_bytes()).hexdigest()=='c04bf043ffcac867e68fb5b4ec88e489fca709211c96ccf804c4f16c8018d09c'
assert hashlib.sha256((p/'scripts/verify_restored_runtime.sh').read_bytes()).hexdigest()=='d7c4e6cb4fa6ee0e8c9a4ff1330b580ed9d5f89c33ce68d9ca8524ce075c4fee'
sys.path[:0]=[str(e.parent),str(p/'scripts')];s=importlib.util.spec_from_file_location('native_sequential_v4',e);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
q=m.load_queue(qp);assert m.supersede_authorization_bindings(q,qp)==r['bindings']
before=json.loads(qp.read_text());terminal=m.supersede(qp,args.authorization,205,r['bindings']['queue_pre_sha256']);assert terminal['revision']==206 and terminal['state']=='CANCELLED'
for k,v in before['tasks'].items():
 if v['status'] in m.TERMINAL:assert terminal['tasks'][k]==v
assert terminal['events'][:len(before['events'])]==before['events']
assert m.successful_result_hashes(terminal)==r['bindings']['preserved_successful_result_hashes']
fresh=m.successor_from_terminated(qp,Path(q['catalog_path']),p,newq,r['new_run_id'],audit)
assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT'
for k,v in fresh['tasks'].items():
 assert v['approval'] is None and v['lease'] is None and v['result'] is None and v['attempts']==0
m.load_queue(newq)
print(json.dumps({'old_queue':str(qp),'old_revision':206,'old_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'new_queue':str(newq),'new_revision':0,'new_sha256':hashlib.sha256(newq.read_bytes()).hexdigest(),'new_run_id':fresh['run_id'],'same_queue_id':fresh['queue_id'],'terminal_task_prefix_preserved':True,'event_prefix_preserved':True,'assets_written':False,'Source1_promoted_by_Root':True},indent=2))
