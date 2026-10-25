"""Explicit Root-bound foreground CLI and child-process bootstrap."""
import argparse,hashlib,json,os,sys
from pathlib import Path
from current_profile_v8 import strict_json,read_bound
from postbuild_resume import FIELD,need
from postbuild_resume_bridge import NativeBridge,recover_expired_from_file
from postbuild_terminal_partial import LifecycleSession,OPERATIONS,CurrentRefreshSession,REFRESH_OPERATIONS

CONTEXT_ENV='PAISHU_POSTBUILD_ROOT_CONTEXT'
HASH_ENV='PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256'
CONSUMER_ENV='PAISHU_POSTBUILD_CONSUMER_VIEW'

def configure_from_file(runtime,path,expected_sha256,*,consumer_active=False,readonly_inspection=False,historical_archive=False):
    p=Path(path)
    need(p.is_absolute() and p.resolve()==p and not p.is_symlink() and p.is_file(),'context_path')
    need(p.stat().st_mode & 0o777 == 0o600,'context_private')
    raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==expected_sha256,'independent_context_sha')
    c=strict_json(raw)
    project=Path(c['project_root'])
    need(p.is_relative_to(project/'00_RUNTIME_GOVERNANCE/audits') and p.parent.name=='root-observations','root_context_scope')
    binding=c.get('root_profile_context')
    need(isinstance(binding,dict) and set(binding)=={'project_root','queue_id','envelope_relative_path','envelope_sha256'}, 'root_v8_context_shape')
    need(binding['project_root']==c['project_root'] and binding['queue_id']==c['queue_id']
         and binding['envelope_sha256']==c['root_profile_sha256'], 'root_v8_context_binding')
    need(not (consumer_active and readonly_inspection),'inspection_consumer_refused')
    need(not historical_archive or readonly_inspection,'archive_readonly_only')
    if readonly_inspection:
        return NativeBridge(runtime,c,readonly_inspection=True,_archive=historical_archive)
    runtime.V8_ROOT_PROFILE_CONTEXT=dict(binding)
    return NativeBridge(runtime,c).install(consumer_active=consumer_active)

def bootstrap(runtime,environ=None):
    env=os.environ if environ is None else environ
    path,sha=env.get(CONTEXT_ENV),env.get(HASH_ENV)
    mode=env.get(CONSUMER_ENV)
    need(mode in {None,'effective-active'},'consumer_mode')
    need(mode is None or bool(path and sha),'consumer_Root_context_required')
    if path or sha:
        need(bool(path) and bool(sha),'context_environment_pair')
        bridge=configure_from_file(runtime,path,sha,consumer_active=mode=='effective-active')
        runtime.POSTBUILD_NATIVE_BRIDGE=bridge
        return bridge
    original=runtime.load_queue
    def no_context(path):
        raw=runtime.read_json(path)
        if FIELD in raw:raise runtime.QueueError('postbuild Root context absent')
        return original(path)
    runtime.load_queue=no_context
    return None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('operation',choices=['recover-expired-attempt','rebind','renew','success-rebind','source-upgrade-rebind','idle-replace','attempt','inspect',*OPERATIONS,*REFRESH_OPERATIONS])
    parser.add_argument('--root-context',required=True)
    parser.add_argument('--root-context-sha256',required=True)
    parser.add_argument('--expected-revision',type=int,required=True)
    parser.add_argument('--expected-queue-sha256',required=True)
    parser.add_argument('--task-id')
    parser.add_argument('--historical-archive',action='store_true')
    args=parser.parse_args()
    need(not args.historical_archive or args.operation=='inspect','historical_archive_inspect_only')
    # Clear bootstrap inheritance before import: CLI independently binds context.
    os.environ.pop(CONTEXT_ENV,None);os.environ.pop(HASH_ENV,None);os.environ.pop(CONSUMER_ENV,None)
    import task_queue as runtime
    if args.operation in REFRESH_OPERATIONS:
        need(args.task_id is None,'refresh_no_arbitrary_task')
        session=CurrentRefreshSession(runtime,args.root_context,args.root_context_sha256)
        q=session.execute(args.operation,args.expected_revision,args.expected_queue_sha256)
        print(json.dumps({'queue_id':q['queue_id'],'revision':q['revision'],
            'queue_sha256':runtime.sha256_file(session.qpath),
            'current_refresh_state':q['postbuild_current_refresh']['transitions'][-1]['state'],
            'global_accepted':False,'raw_memory_parity':False},sort_keys=True));return
    if args.operation=='recover-expired-attempt':
        need(args.task_id is None,'recovery_no_arbitrary_task')
        from current_profile_v8 import strict_json
        packet=strict_json(Path(args.root_context).read_bytes())
        need(packet['queue_revision']==args.expected_revision and packet['queue_sha256']==args.expected_queue_sha256,'recovery_cli_CAS')
        q,report=recover_expired_from_file(runtime,args.root_context,args.root_context_sha256)
        print(json.dumps(report,sort_keys=True));return
    if args.operation in OPERATIONS:
        need(args.task_id is None,'lifecycle_no_arbitrary_task')
        session=LifecycleSession(runtime,args.root_context,args.root_context_sha256,args.operation)
        need(session.c['expected_revision']==args.expected_revision
             and session.c['expected_queue_sha256']==args.expected_queue_sha256,'lifecycle_cli_CAS')
        q=session.execute()
        print(json.dumps({'queue_id':q['queue_id'],'revision':q['revision'],
            'queue_sha256':runtime.sha256_file(session.qpath),'native_state':q['state'],
            'native_stage':q['current_stage'],'dedicated_attempts':len(q[FIELD]['attempts']),
            'global_accepted':False,'raw_memory_parity':False,'memory_settlement_accepted':False},sort_keys=True))
        return
    bridge=configure_from_file(runtime,args.root_context,args.root_context_sha256,readonly_inspection=args.operation=='inspect',historical_archive=args.historical_archive)
    need(runtime.sha256_file(bridge.ctl.path)==args.expected_queue_sha256,'cli_queue_prestate')
    q=runtime.read_json(bridge.ctl.path);need(q['revision']==args.expected_revision,'cli_revision')
    if args.operation not in {'inspect','renew','success-rebind','source-upgrade-rebind','idle-replace'}:bridge.validate(q)
    if args.operation=='rebind':
        need(args.task_id is None,'rebind_no_arbitrary_task');q=bridge.rebind(args.expected_revision,args.expected_queue_sha256)
    elif args.operation=='renew':
        need(args.task_id is None,'renew_no_arbitrary_task');q=bridge.renew(args.expected_revision,args.expected_queue_sha256)
    elif args.operation=='success-rebind':
        need(args.task_id is None,'success_rebind_no_arbitrary_task')
        q=bridge.success_rebind(args.expected_revision,args.expected_queue_sha256)
    elif args.operation=='source-upgrade-rebind':
        need(args.task_id is None,'source_upgrade_no_arbitrary_task')
        q=bridge.source_upgrade_rebind(args.expected_revision,args.expected_queue_sha256)
    elif args.operation=='idle-replace':
        need(args.task_id is None,'idle_no_arbitrary_task')
        q=bridge.idle_replace_before_first(args.expected_revision,args.expected_queue_sha256)
    elif args.operation=='attempt':
        need(args.task_id in bridge.c['tasks'],'cli_fixed_task')
        env=dict(os.environ);env[CONTEXT_ENV]=args.root_context;env[HASH_ENV]=args.root_context_sha256
        q=bridge.execute(args.task_id,args.expected_revision,args.expected_queue_sha256,env)
    else:
        need(args.task_id is None,'inspect_no_arbitrary_task')
        print(json.dumps(bridge.inspect(),sort_keys=True));return
    f=q.get(FIELD)
    print(json.dumps({'queue_id':q['queue_id'],'revision':q['revision'],'queue_sha256':runtime.sha256_file(bridge.ctl.path),
        'native_state':q['state'],'native_counts':q['counts'],
        'effective_counts':bridge.effective(q)['counts'] if f else q['counts'],
        'historical_parity_status':q['tasks']['VERIFY-RUNTIME-PARITY']['status'],
        'dedicated_attempts':[{'task_id':x['task_id'],'status':x['status']} for x in f['attempts']] if f else [],
        'host_memory_mutation':False,'global_accepted':False},sort_keys=True))
if __name__=='__main__':main()
