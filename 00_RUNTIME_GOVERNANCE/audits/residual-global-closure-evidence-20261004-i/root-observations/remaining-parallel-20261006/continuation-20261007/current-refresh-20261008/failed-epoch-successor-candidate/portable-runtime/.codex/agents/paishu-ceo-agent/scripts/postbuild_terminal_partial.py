"""Exact completed-epoch replacement and native PARTIAL lifecycle transactions.

Historical credentials validate evidence only. Every write requires independently
pinned current Root operation authority and a locked exact Queue prestate.
"""
import copy, contextvars, hashlib, json
from pathlib import Path
from current_profile_v8 import read_bound, strict_json
from postbuild_resume import FIELD, TASKS, PostbuildResume, sha, need, delta, metadata_observation, PACKAGE_OBSERVATION_POLICY

CONTEXT_SCHEMA='paishu/postbuild-lifecycle-context-v1'
AUTH_SCHEMA='paishu/root-postbuild-lifecycle-authority-v1'
PROOF_SCHEMA='paishu/root-postbuild-lifecycle-proof-v1'
PARENT='postbuild_lifecycle_parent'
TERMINAL='postbuild_terminal_partial'
OPERATIONS=('completed-epoch-replace','terminal-partial','continue-partial')
BIND_KEYS={'queue_archive','previous_context','readonly_receipt','history_acceptance'}
MAX_DEPTH=8
_ALLOWED_WRITE=contextvars.ContextVar('postbuild_exact_lifecycle_write',default=None)

def reference(project,ref,*,private=True):
    need(isinstance(ref,dict) and set(ref)=={'relative_path','sha256'},'lifecycle_reference')
    path=ref['relative_path']
    need(path.startswith('00_RUNTIME_GOVERNANCE/audits/') and '/root-observations/' in path,'lifecycle_Root_path')
    return strict_json(read_bound(project,path,ref['sha256'],private=private))

def baseline(q):
    value=q[FIELD]['settlement']['after']
    for row in q[FIELD]['attempts']:
        if row['status']=='SUCCEEDED' and row.get('metadata_observation',{}).get('package_guard_permitted'):
            value=row['metadata_observation']['current_snapshot']
    return value

def complete(q):
    rows=q[FIELD]['attempts']
    need(len(rows)==len(TASKS) and all(row['task_id']==task and row['status']=='SUCCEEDED'
         for row,task in zip(rows,TASKS)),'lifecycle_completed_six_required')
    need(q[FIELD]['native_frame']['active_attempt'] is None
         and all(row.get('lease') is None for row in q['tasks'].values()),'lifecycle_unleased_required')

def validate_residuals(value):
    need(isinstance(value,list) and value,'lifecycle_residuals_required')
    ids=[]
    for item in value:
        need(isinstance(item,dict) and set(item)=={'finding_id','evidence','pending_acceptance_requirements'},'lifecycle_residual_shape')
        need(isinstance(item['finding_id'],str) and item['finding_id'] and isinstance(item['evidence'],list)
             and item['evidence'] and isinstance(item['pending_acceptance_requirements'],list)
             and item['pending_acceptance_requirements'],'lifecycle_residual_evidence')
        ids.append(item['finding_id'])
    need(len(ids)==len(set(ids)) and 'G08-DURABLE-MEMORY-PARITY' in ids,'lifecycle_G08_preserved')
    return value

def validate_residual_origin(project,q,value):
    path=Path(q['audit_directory'])/'FINDINGS.jsonl'
    need(path.is_relative_to(project),'lifecycle_original_findings_path')
    raw=read_bound(project,path.relative_to(project).as_posix(),q['finding_snapshot_sha256'])
    originals={row['id']:row for row in (strict_json(line) for line in raw.splitlines() if line)}
    for item in validate_residuals(value):
        source=originals.get(item['finding_id'])
        need(source is not None and item['evidence']==source['evidence']
             and item['pending_acceptance_requirements']==[source['verification']],
             'lifecycle_original_Finding_evidence_required')

def execution_view(q):
    result=copy.deepcopy(q)
    result.pop('postbuild_current_refresh',None)
    marker=result.pop(TERMINAL,None)
    result.pop(PARENT,None)
    if marker is not None:
        need(q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT','lifecycle_terminal_header')
        result['state']=marker['previous_header']['state']
        result['current_stage']=marker['previous_header']['current_stage']
    return result

def install_write_barrier(runtime):
    original=runtime.atomic_write
    def guarded(path,value,**kwargs):
        existing=runtime.read_json(path) if Path(path).exists() else {}
        if TERMINAL in existing or TERMINAL in value:
            permit=_ALLOWED_WRITE.get()
            need(permit is not None and permit['path']==str(path)
                 and permit['pre_sha256']==runtime.sha256_file(path)
                 and permit['candidate_sha256']==sha(value),'lifecycle_terminal_write_barrier')
        return original(path,value,**kwargs)
    runtime.atomic_write=guarded

class LifecycleController(PostbuildResume):
    """The fixed controller with the same append-only policy and fresh pins."""
    def clear_inherited_fixed_results(self,view):
        super().clear_inherited_fixed_results(view)
        if self.c.get('lifecycle_parent') is not None:
            for task in TASKS:view['tasks'][task].update(status='PENDING',result=None,command_evidence=None,lease=None)
    def observe(self,queue,old):
        if self.c.get('lifecycle_parent') is None:return super().observe(queue,old)
        policy=self.c.get('package_host_observation_policy')
        need(policy is None or policy==PACKAGE_OBSERVATION_POLICY,'lifecycle_append_policy')
        if FIELD in queue:
            old=baseline(queue)
            active=queue[FIELD].get('native_frame',{}).get('active_attempt')
            if active is not None and 'metadata_checkpoint' in active:old=active['metadata_checkpoint']
        return metadata_observation(self.r,old,self.snapshot(queue),policy)


def archived_bridge(runtime,context,seen=()):
    from postbuild_resume_bridge import NativeBridge
    return NativeBridge(runtime,context,readonly_inspection=True,_archive=True,_seen=seen)

def validate_normal_failed_attempt(runtime,project,prior,previous,binding,history,actual):
    """A normal fixed command failure is settled evidence, not lease recovery."""
    import re
    row=prior[FIELD]['attempts'][-1];task=row['task_id'];argv=actual['argv']
    need(task in TASKS[:-1] and row['post_command_guard'] in {'matched','package_append_observed'},
         'lifecycle_normal_nonmetadata_failure')
    pre_revision=prior['revision']-2
    expected_tail=['attempt','--root-context',str(project/binding['previous_context']['relative_path']),
        '--root-context-sha256',binding['previous_context']['sha256'],'--expected-revision',str(pre_revision),
        '--expected-queue-sha256',actual['queue_pre_sha256'],'--task-id',task]
    need(argv[-len(expected_tail):]==expected_tail and actual['queue_pre_sha256']!=actual['queue_post_sha256'],
         'lifecycle_normal_actual_CLI')
    report=strict_json(actual['stdout'].encode())
    need(report['queue_id']==prior['queue_id'] and report['revision']==prior['revision']
         and report['queue_sha256']==binding['queue_archive']['sha256']
         and report['native_state']==prior['state'] and report['native_counts']==prior['counts']
         and report['host_memory_mutation'] is False and report['global_accepted'] is False
         and report['dedicated_attempts']==[{'task_id':r['task_id'],'status':r['status']} for r in prior[FIELD]['attempts']],
         'lifecycle_normal_actual_report')
    command=reference(project,actual['command']);command_path=project/actual['command']['relative_path']
    need(command_path.parent==history.ctl.evidence and re.fullmatch(re.escape(task)+r'-[0-9a-f]{32}\.COMMAND\.json',command_path.name),
         'lifecycle_normal_COMMAND_scope')
    evidence=row['command_evidence'];code=command['exit_code']
    view=history.ctl.view_for_validation(prior,len(prior[FIELD]['attempts'])-1)
    need(type(code) is int and 1<=code<=255 and code==evidence['exit_code']
         and command['argv']==evidence['argv']==history.ctl.validation_argv(view,task),
         'lifecycle_normal_actual_nonzero_COMMAND')
    label=command_path.name.removesuffix('.COMMAND.json')
    for key in ('stdout','stderr'):
        path=Path(command[key+'_path'])
        need(path.parent==history.ctl.evidence and path.name==label+'.'+key
             and path.is_file() and not path.is_symlink() and path.stat().st_mode & 0o777==0o600
             and hashlib.sha256(path.read_bytes()).hexdigest()==command[key+'_sha256']==evidence[key+'_sha256'],
             'lifecycle_normal_actual_stdio')
    events=prior['events'];need(len(events)>=2
         and events[-2]['event']=='POSTBUILD_VERIFY_ATTEMPT_STARTED' and events[-2]['task_id']==task
         and events[-1]['event']=='POSTBUILD_VERIFY_ATTEMPT_SETTLED' and events[-1]['task_id']==task,
         'lifecycle_normal_settled_events')
    authority=reference(project,{'relative_path':previous['authorization_relative_path'],'sha256':previous['authorization_sha256']})
    start=runtime.parse_time(events[-2]['timestamp'],'normal claim');finish=runtime.parse_time(events[-1]['timestamp'],'normal finish')
    need(runtime.parse_time(authority['issued_at'],'issued')<=start<=finish<runtime.parse_time(authority['expires_at'],'expiry')
         and finish<=runtime.parse_time(prior['updated_at'],'settled updated')<runtime.parse_time(authority['expires_at'],'expiry'), 'lifecycle_normal_execution_period')
    return actual

def validate_recovered_failed_archive(runtime,project,prior,previous,binding,history,seen=()):
    """Only a settled nonzero command FAILED tail with actual evidence is replaceable."""
    digest=binding['queue_archive']['sha256']
    need(digest not in seen and len(seen)<MAX_DEPTH,'lifecycle_failed_refresh_cycle_or_depth')
    if REFRESH in prior:
        # The original attempt receipt remains bound to its original failed
        # Queue. A build child adds events/revisions, never a new attempt.
        refresh_record(history,prior)
        record=prior[REFRESH];context=refresh_context(project,record['context'])
        origin_binding=context['predecessor']
        origin=reference(project,origin_binding['queue_archive'])
        need(binding['previous_context']==origin_binding['previous_context']
             and binding['readonly_receipt']==origin_binding['readonly_receipt'],
             'lifecycle_refresh_original_failed_binding')
        return validate_recovered_failed_archive(runtime,project,origin,previous,origin_binding,history,(*seen,digest))
    rows=prior[FIELD]['attempts'];need(rows and len(rows)<=len(TASKS)
         and all(row['task_id']==task and row['status']=='SUCCEEDED' for row,task in zip(rows[:-1],TASKS))
         and rows[-1]['task_id']==TASKS[len(rows)-1] and rows[-1]['status']=='FAILED'
         and prior[FIELD]['native_frame']['active_attempt'] is None
         and all(row.get('lease') is None for row in prior['tasks'].values()),'lifecycle_recovered_failed_tail')
    actual=reference(project,binding['readonly_receipt'])
    need(actual.get('exit_code')==0 and actual.get('queue_post_sha256')==binding['queue_archive']['sha256'],
         'lifecycle_recovery_actual_poststate')
    if 'attempt' in actual.get('argv',[]):
        return validate_normal_failed_attempt(runtime,project,prior,previous,binding,history,actual)
    report=strict_json(actual['stdout'].encode());argv=actual['argv']
    need('recover-expired-attempt' in argv and '--root-context' in argv and '--root-context-sha256' in argv,
         'lifecycle_recovery_actual_invocation')
    packet_path=Path(argv[argv.index('--root-context')+1]);packet_sha=argv[argv.index('--root-context-sha256')+1]
    packet=reference(project,{'relative_path':packet_path.relative_to(project).as_posix(),'sha256':packet_sha})
    from postbuild_resume_bridge import RECOVERY_SCHEMA,RECOVERY_FIELDS
    need(set(packet)==RECOVERY_FIELDS and packet['schema_version']==RECOVERY_SCHEMA and packet['decision']=='approved'
         and packet['scope']=='recover-expired-attempt' and packet['previous_context']==binding['previous_context']
         and packet['queue_sha256']==actual['queue_pre_sha256']
         and report['recovery_context_sha256']==packet_sha and report['queue_sha256']==actual['queue_post_sha256']
         and report['revision']==prior['revision'] and report['active_attempt'] is None
         and report['settled_status']=='FAILED' and report['mutation_authority'] is False,
         'lifecycle_recovery_actual_binding')
    original=reference(project,packet['queue_archive']);active=original[FIELD]['native_frame']['active_attempt']
    need(active is not None and sha(active)==packet['active_attempt_sha256']
         and original[FIELD]['context_sha256']==sha(previous) and original[FIELD]['authorization_sha256']==previous['authorization_sha256'],
         'lifecycle_recovery_original_active')
    history.validate(original,check_metadata=False)
    command=reference(project,packet['command'])
    row=rows[-1];need(type(command['exit_code']) is int and 1<=command['exit_code']<=255
         and row['command_evidence']['exit_code']==command['exit_code']==report['actual_exit_code']
         and report['actual_command_ref']==packet['command'] and row['task_id']==active['task_id']
         and row['attempt']==active['attempt'] and row['command_evidence']['argv']==command['argv'],
         'lifecycle_recovery_original_COMMAND')
    for key in ('stdout','stderr'):
        path=Path(command[key+'_path']);need(path.parent==history.ctl.evidence
             and path.name==active['task_id']+'-'+active['token']+'.'+key
             and hashlib.sha256(path.read_bytes()).hexdigest()==command[key+'_sha256']==row['command_evidence'][key+'_sha256'],
             'lifecycle_recovery_original_stdio')
    need(prior['revision']==original['revision']+1 and prior['tasks']==original['tasks'] and prior['counts']==original['counts']
         and prior['events'][:-1]==original['events'] and prior['events'][-1]['event']=='POSTBUILD_EXPIRED_ATTEMPT_RECOVERED'
         and rows[:-1]==original[FIELD]['attempts'],'lifecycle_recovery_prefix_preserved')
    before=copy.deepcopy(original[FIELD]);after=copy.deepcopy(prior[FIELD])
    before['attempts']=after['attempts'];before['native_frame']['active_attempt']=None
    need(before==after,'lifecycle_recovery_exact_epoch_delta')
    completed=runtime.parse_time(prior['updated_at'],'recovery completed')
    need(runtime.parse_time(packet['issued_at'],'issued')<=completed<runtime.parse_time(packet['expires_at'],'expiry')
         and completed>=runtime.parse_time(active['expires_at'],'expired lease'),'lifecycle_recovery_time_evidence')
    return actual

def validate_archive(runtime,project,binding,seen=()):
    need(set(binding)==BIND_KEYS,'lifecycle_archive_binding')
    digest=binding['queue_archive']['sha256']
    need(digest not in seen and len(seen)<MAX_DEPTH,'lifecycle_history_cycle_or_depth')
    prior=reference(project,binding['queue_archive']);previous=reference(project,binding['previous_context'])
    need(prior[FIELD]['context_sha256']==sha(previous)
         and prior[FIELD]['authorization_sha256']==previous['authorization_sha256'],'lifecycle_archive_context')
    history=archived_bridge(runtime,previous,(*seen,digest))
    history.validate(prior,check_metadata=False)
    failed=bool(prior[FIELD]['attempts'] and prior[FIELD]['attempts'][-1]['status']=='FAILED')
    if failed:readonly=validate_recovered_failed_archive(runtime,project,prior,previous,binding,history)
    else:
        complete(prior)
        readonly=reference(project,binding['readonly_receipt'])
    if not failed:
        need(readonly.get('exit_code')==0 and readonly.get('queue_pre_sha256')==readonly.get('queue_post_sha256')==digest,
             'lifecycle_actual_readonly_required')
        report=strict_json(readonly['stdout'].encode())
        need(report.get('mutation_authority') is False and report.get('revision')==prior['revision']
             and report.get('active_attempt') is None,'lifecycle_readonly_report')
        tail=['inspect','--root-context',str(project/binding['previous_context']['relative_path']),
              '--root-context-sha256',binding['previous_context']['sha256'],
              '--expected-revision',str(prior['revision']),'--expected-queue-sha256',digest]
        variants=(tail,[tail[0],'--historical-archive',*tail[1:]],
                  [*tail,'--historical-archive'])
        need(any(readonly['argv'][-len(choice):]==choice for choice in variants),
             'lifecycle_readonly_invocation')
    acceptance=reference(project,binding['history_acceptance'])
    expected={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted',
        'queue_id':prior['queue_id'],'queue_revision':prior['revision'],'queue_raw_sha256':digest,
        'context_raw_sha256':binding['previous_context']['sha256'],'epoch_sha256':sha(prior[FIELD]),
        'native_base_sha256':runtime.sha256_bytes(runtime.canonical_json(history.base(prior))),
        'readonly_receipt':binding['readonly_receipt'],'source_code_hashes':previous['source_code_hashes'],
        'live_code_hashes':previous['live_code_hashes'],'current_post_hashes':previous['current_post_hashes'],
        'mutation_authority':False}
    need(acceptance==expected,'lifecycle_history_acceptance')
    return prior,previous,history


def validate_parent(bridge,q):
    parent=q.get(PARENT)
    binding=bridge.c.get('lifecycle_parent')
    if parent is None:
        need(binding is None,'lifecycle_parent_required');return
    need(set(parent)=={'schema_version','predecessor','proof','operation'}
         and parent['schema_version']=='paishu/postbuild-lifecycle-parent-v1'
         and parent==binding and parent['operation'] in {'completed-epoch-replace','continue-partial'},'lifecycle_parent_binding')
    prior,previous,history=validate_archive(bridge.r,bridge.ctl.project,parent['predecessor'],bridge._seen)
    need(q['tasks']==prior['tasks'] and q['counts']==prior['counts']
         and q['events'][:len(prior['events'])]==prior['events']
         and history.base(prior)==bridge.base(q),'lifecycle_immutable_predecessor')
    proof=reference(bridge.ctl.project,parent['proof'])
    validate_proof_shape(proof)
    need(proof['operation']==parent['operation'] and proof['predecessor']==parent['predecessor']
         and proof['queue_sha256']==parent['predecessor']['queue_archive']['sha256']
         and proof['new_source_code_hashes']==bridge.c['source_code_hashes']
         and proof['new_live_code_hashes']==bridge.c['live_code_hashes']
         and proof['new_engine_sha256']==bridge.c['engine_sha256']
         and proof['new_current_post_hashes']==bridge.c['current_post_hashes'], 'lifecycle_parent_proof')
    pair=read_pair(bridge.r,bridge.ctl.project,proof['fresh_pair'])
    local=q[FIELD]['native_frame']['epoch_history']
    origin=local[0]['settlement'] if local else q[FIELD]['settlement']
    need(origin['before']==origin['after']==pair
         and proof['package_host_observation_policy']==bridge.c.get('package_host_observation_policy'),
         'lifecycle_parent_pair')
    if local:
        need(len(local)<=2 and bridge.c.get('lifecycle_renewal') is not None, 'lifecycle_renewal_approval_required')
        renewal=reference(bridge.ctl.project,bridge.c['lifecycle_renewal'])
        fresh=read_pair(bridge.r,bridge.ctl.project,renewal['fresh_pair'])
        expected={'schema_version':'paishu/root-postbuild-lifecycle-renewal-v1','decision':'approved',
            'queue_id':q['queue_id'],'queue_sha256':bridge.c['renewal_queue_sha256'],
            'queue_revision':bridge.c['renewal_revision'],'previous_epoch_sha256':bridge.c['previous_epoch_sha256'],
            'parent_sha256':sha(parent),'local_history_sha256':sha(local),
            'fresh_pair':renewal['fresh_pair'],'memory_delta':renewal['memory_delta'],
            'source_code_hashes':bridge.c['source_code_hashes'],'current_post_hashes':bridge.c['current_post_hashes'],
            'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,
            'host_memory_write_authorized':False,'canonical_memory_write_authorized':False}
        need(renewal==expected and q[FIELD]['settlement']['before']==q[FIELD]['settlement']['after']==fresh, 'lifecycle_renewal_pair')
        validate_delta(bridge.r,local[-1]['settlement']['after'],fresh,renewal['memory_delta'])
    validate_delta(bridge.r,baseline(prior),pair,proof['memory_delta'])


def validate_marker(bridge,q):
    marker=q.get(TERMINAL)
    if marker is None:return
    need(set(marker)=={'schema_version','proof','epoch_sha256','previous_header','residual_findings',
         'global_accepted','raw_memory_parity','memory_settlement_accepted','run_id'}
         and marker['schema_version']=='paishu/native-postbuild-terminal-partial-v1'
         and marker['global_accepted'] is False and marker['raw_memory_parity'] is False
         and marker['memory_settlement_accepted'] is False,'lifecycle_terminal_marker')
    need(q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT'
         and marker['epoch_sha256']==sha(q[FIELD]),'lifecycle_terminal_epoch')
    complete(q);validate_residual_origin(bridge.ctl.project,q,marker['residual_findings'])
    proof=reference(bridge.ctl.project,marker['proof']);validate_proof_shape(proof)
    need(proof['operation']=='terminal-partial' and proof['residual_findings']==marker['residual_findings'],
         'lifecycle_terminal_proof')
    prior,previous,history=validate_archive(bridge.r,bridge.ctl.project,proof['predecessor'],bridge._seen)
    need(proof['queue_sha256']==proof['predecessor']['queue_archive']['sha256']
         and proof['queue_revision']==prior['revision'] and proof['queue_id']==q['queue_id']
         and proof['queue_path']==str(bridge.ctl.path)
         and marker['previous_header']=={'state':prior['state'],'current_stage':prior['current_stage']}
         and q[FIELD]==prior[FIELD] and q['tasks']==prior['tasks'] and q['counts']==prior['counts']
         and q['events'][:len(prior['events'])]==prior['events'], 'lifecycle_terminal_full_predecessor')
    run=validate_actual_seven(bridge,q,proof['acceptance'])
    need(marker['run_id']==run==q['run_id'], 'lifecycle_terminal_run_id')


def read_pair(runtime,project,refs):
    need(set(refs)=={'before','after'},'lifecycle_fresh_pair_required')
    before=runtime.validate_profile_snapshot(reference(project,refs['before']))
    after=runtime.validate_profile_snapshot(reference(project,refs['after']))
    need(before==after and after['raw_memory_parity'] is False,'lifecycle_unstable_pair')
    return after


def validate_delta(runtime,old,new,value):
    runtime.validate_profile_snapshot(old);runtime.validate_profile_snapshot(new)
    need(old['portable_entries']==new['portable_entries'],'lifecycle_Portable_memory_changed')
    expected={'old_baseline_sha256':sha(old),'new_snapshot_sha256':sha(new),
        'stable_pair_sha256':sha({'before':new,'after':new}),'full_delta_sha256':sha(delta(old,new)),
        'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,
        'memory_settlement_accepted':False,'host_memory_write_authorized':False,
        'canonical_memory_write_authorized':False,'portable_memory_unchanged':True}
    need(value==expected,'lifecycle_full_delta_approval_required')

PROOF_FIELDS={'schema_version','decision','operation','queue_id','queue_path','queue_revision','queue_sha256',
    'predecessor','new_source_code_hashes','new_live_code_hashes','new_engine_sha256','new_current_post_hashes',
    'new_current_acceptance_sha256','new_root_profile_sha256','new_caller_environment_sha256','new_evidence_directory',
    'fresh_pair','memory_delta','package_host_observation_policy','residual_findings','continuation_of','acceptance',
    'issued_at','expires_at','global_accepted','raw_memory_parity','memory_settlement_accepted',
    'host_memory_write_authorized','source_current_write_authorized','public_distribution_authorized'}

def validate_proof_shape(proof):
    need(isinstance(proof,dict) and set(proof)==PROOF_FIELDS and proof['schema_version']==PROOF_SCHEMA
         and proof['decision']=='approved' and proof['operation'] in OPERATIONS,'lifecycle_proof_shape')
    need(all(proof[key] is False for key in ('global_accepted','raw_memory_parity','memory_settlement_accepted',
         'host_memory_write_authorized','source_current_write_authorized','public_distribution_authorized')),
         'lifecycle_no_global_or_memory_authority')
    validate_residuals(proof['residual_findings'])


def validate_actual_seven(bridge,q,refs):
    need(isinstance(refs,dict) and set(refs)=={'build','build_command','fixed_six','independent_acceptance','closeout'},
         'lifecycle_actual_seven_required')
    build=reference(bridge.ctl.project,refs['build'])
    need(bridge.current_upgrade is not None and build==bridge.current_upgrade,'lifecycle_actual_new_build')
    command=reference(bridge.ctl.project,refs['build_command'])
    need(refs['build_command']['sha256']==build['actual_build_command_sha256']
         and command.get('exit_code')==0 and isinstance(command.get('argv'),list)
         and len(command['argv'])>=5 and command['argv'][1]=='-B'
         and command['argv'][2]==str(bridge.ctl.project/'scripts/build_current_package.py')
         and '--expected-prestate' in command['argv'], 'lifecycle_actual_build_command')
    need(build['source_epoch_hashes']==bridge.c['source_code_hashes']
         and build['current_post_hashes']==bridge.c['current_post_hashes']
         and build['actual_build_result']['outcome']=='SUCCEEDED'
         and build['actual_build_result']['current_build_settlement_receipt']['current_post_hashes']==bridge.c['current_post_hashes'],
         'lifecycle_actual_build_Source_Current')
    rows=q[FIELD]['attempts'];complete(q)
    need(len(refs['fixed_six'])==len(TASKS),'lifecycle_six_receipts')
    for i,(task,recorded,row) in enumerate(zip(TASKS,refs['fixed_six'],rows)):
        need(set(recorded)=={'task_id','command'} and recorded['task_id']==task,'lifecycle_receipt_task')
        producer=reference(bridge.ctl.project,recorded['command'])
        expected=row['command_evidence']
        if expected is None:
            need(task==TASKS[-1] and producer['argv']==[] and producer['exit_code']==0,'lifecycle_final_actual')
        else:
            need(producer['argv']==expected['argv'] and producer['exit_code']==expected['exit_code']==0
                 and producer['stdout_sha256']==expected['stdout_sha256']
                 and producer['stderr_sha256']==expected['stderr_sha256'],'lifecycle_actual_command_binding')
        for stream in ('stdout','stderr'):
            target=Path(producer[stream+'_path'])
            need(target.parent==bridge.ctl.evidence and target.is_file() and not target.is_symlink(),
                 'lifecycle_command_evidence_path')
            need(hashlib.sha256(target.read_bytes()).hexdigest()==producer[stream+'_sha256'],
                 'lifecycle_command_evidence_hash')
    acceptance=reference(bridge.ctl.project,refs['independent_acceptance'])
    expected={'schema_version':'paishu/root-postbuild-current-seven-acceptance-v1','decision':'accepted',
        'queue_id':q['queue_id'],'epoch_sha256':sha(q[FIELD]),'context_sha256':q[FIELD]['context_sha256'],
        'source_code_hashes':bridge.c['source_code_hashes'],'current_post_hashes':bridge.c['current_post_hashes'],
        'build':refs['build'],'build_command':refs['build_command'],'fixed_six':refs['fixed_six'],'scope':'Current-internal-build-plus-fixed-six',
        'global_accepted':False,'raw_memory_parity':False}
    need(acceptance==expected,'lifecycle_independent_seven_acceptance')
    closeout=reference(bridge.ctl.project,refs['closeout'])
    need(set(closeout)=={'schema_version','decision','queue_id','run_id','artifact_refs','global_accepted',
         'mutation_authority'} and closeout['schema_version']=='paishu/root-postbuild-independent-closeout-v1'
         and closeout['decision']=='accepted' and closeout['queue_id']==q['queue_id']
         and closeout['run_id']==q['run_id'] and closeout['global_accepted'] is False
         and closeout['mutation_authority'] is False,'lifecycle_independent_closeout')
    roles={'fingerprint','record','query','route','handoff','project_hook','summary'}
    need(set(closeout['artifact_refs'])==roles,'lifecycle_closeout_complete_roles')
    for role,ref in closeout['artifact_refs'].items():
        raw=read_bound(bridge.ctl.project,ref['relative_path'],ref['sha256'])
        need(raw,'lifecycle_empty_closeout_artifact')
    route=reference(bridge.ctl.project,closeout['artifact_refs']['route'],private=False)
    handoff=reference(bridge.ctl.project,closeout['artifact_refs']['handoff'],private=False)
    for task,result in [('REMEDIATE-CLOSEOUT-ITERATION-ROUTE',route),('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF',handoff)]:
        bridge.r.validate_result(result,task,q['tasks'][task],q)
    need(route.get('iteration_route') in {'extend-existing','new-skill','knowledge-only','automation-only','evolve-agent','reject'}
         and handoff.get('outcome') in {'SKIPPED','SUCCEEDED'},'lifecycle_closeout_typed_decision')
    return closeout['run_id']

class LifecycleSession:
    def __init__(self,runtime,path,digest,operation):
        self.r=runtime;self.path=Path(path)
        need(self.path.is_absolute() and self.path.resolve()==self.path and self.path.parent.name=='root-observations',
             'lifecycle_context_path')
        raw=self.path.read_bytes();need(self.path.stat().st_mode & 0o777==0o600 and hashlib.sha256(raw).hexdigest()==digest,
             'lifecycle_independent_context_sha')
        self.c=strict_json(raw)
        need(set(self.c)=={'schema_version','operation','project_root','queue_id','queue_path','expected_revision',
             'expected_queue_sha256','verification_context','proof','authorization_relative_path','authorization_sha256'}
             and self.c['schema_version']==CONTEXT_SCHEMA and self.c['operation']==operation and operation in OPERATIONS,
             'lifecycle_context_shape')
        self.project=Path(self.c['project_root']);self.qpath=Path(self.c['queue_path'])
        need(self.path.is_relative_to(self.project/'00_RUNTIME_GOVERNANCE/audits')
             and self.qpath.parent==self.project/'00_RUNTIME_GOVERNANCE/queues','lifecycle_exact_paths')
        self.auth=reference(self.project,{'relative_path':self.c['authorization_relative_path'],'sha256':self.c['authorization_sha256']})
        expected={'schema_version':AUTH_SCHEMA,'decision':'approved','scope':operation,
            'context_sha256':sha({k:v for k,v in self.c.items() if k!='authorization_sha256'}),
            'issued_at':self.auth.get('issued_at'),'expires_at':self.auth.get('expires_at'),
            'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
        need(self.auth==expected,'lifecycle_exact_Root_authority');self.current_period(self.auth)
        self.proof=reference(self.project,self.c['proof']);validate_proof_shape(self.proof);self.current_period(self.proof)
        need(self.proof['operation']==operation and self.proof['queue_id']==self.c['queue_id']
             and self.proof['queue_path']==str(self.qpath) and self.proof['queue_revision']==self.c['expected_revision']
             and self.proof['queue_sha256']==self.c['expected_queue_sha256'],'lifecycle_proof_CAS')
        self.verify=reference(self.project,self.c['verification_context'])
        need(self.verify['queue_id']==self.c['queue_id'] and self.verify['queue_path']==str(self.qpath),
             'lifecycle_verification_identity')
        runtime.V8_ROOT_PROFILE_CONTEXT=copy.deepcopy(self.verify['root_profile_context'])
        from postbuild_resume_bridge import NativeBridge
        self.bridge=NativeBridge(runtime,self.verify,readonly_inspection=operation=='terminal-partial')
        prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
        required={prefix+name for name in ('postbuild_terminal_partial.py','postbuild_resume_bridge.py',
                  'postbuild_resume_cli.py','task_queue.py','prepare_source_upgrade_draft.py')}
        need(required<=set(self.verify['source_code_hashes']),'lifecycle_new_module_Source_pins')
        need(all(any(b['source_relative']==rel and b['sha256']==self.verify['source_code_hashes'][rel]
             for b in self.verify['live_code_hashes'].values()) for rel in required),'lifecycle_new_module_Live_pins')
        for key,expected in [('new_source_code_hashes',self.verify['source_code_hashes']),
            ('new_live_code_hashes',self.verify['live_code_hashes']),('new_engine_sha256',self.verify['engine_sha256']),
            ('new_current_post_hashes',self.verify['current_post_hashes']),('new_root_profile_sha256',self.verify['root_profile_sha256']),
            ('new_current_acceptance_sha256',self.verify.get('new_current_acceptance_sha256')),
            ('new_caller_environment_sha256',sha(self.verify.get('caller_environment_bindings',{}))),
            ('new_evidence_directory',self.verify['evidence_directory'])]:
            need(self.proof[key]==expected,'lifecycle_current_binding_'+key)
        self.bridge.fixed_environment()
    def current_period(self,value):
        start=self.r.parse_time(value['issued_at'],'lifecycle issued');end=self.r.parse_time(value['expires_at'],'lifecycle expires')
        need(start.microsecond==0 and end.microsecond==0 and start<=self.r.parse_time(self.r.now(),'now')<end,
             'lifecycle_expired_or_subsecond_authority')
    def execute(self):
        with self.r.locked(self.qpath):
            self.current_period(self.auth);self.current_period(self.proof)
            if self.c['operation']=='terminal-partial':
                self.bridge.ctl._pins();self.r._v8_profile().policy()
            else:self.bridge.ctl.require_execution()
            q=self.r.read_json(self.qpath)
            need(q['revision']==self.c['expected_revision'] and self.r.sha256_file(self.qpath)==self.c['expected_queue_sha256'],
                 'lifecycle_exact_CAS')
            validate_residual_origin(self.project,q,self.proof['residual_findings'])
            prior,previous,history=validate_archive(self.r,self.project,self.proof['predecessor'])
            need(prior==q and self.proof['predecessor']['queue_archive']['sha256']==self.c['expected_queue_sha256'],
                 'lifecycle_exact_original_bytes')
            pair=read_pair(self.r,self.project,self.proof['fresh_pair'])
            validate_delta(self.r,baseline(prior),pair,self.proof['memory_delta'])
            need(self.bridge.ctl.snapshot(q)==pair,'lifecycle_current_sample_drift')
            op=self.c['operation']
            if op=='terminal-partial':
                need(TERMINAL not in q,'lifecycle_already_terminal');complete(q)
                # Historical completeness is not current execution authority.
                self.bridge.ctl.guard(execution_view(q),q[FIELD]['settlement'],check_metadata=False)
                run=validate_actual_seven(self.bridge,q,self.proof['acceptance'])
                result=copy.deepcopy(q)
                result[TERMINAL]={'schema_version':'paishu/native-postbuild-terminal-partial-v1',
                    'proof':self.c['proof'],'epoch_sha256':sha(q[FIELD]),
                    'previous_header':{'state':q['state'],'current_stage':q['current_stage']},
                    'residual_findings':self.proof['residual_findings'],'run_id':run,
                    'global_accepted':False,'raw_memory_parity':False,'memory_settlement_accepted':False}
                result['state']='PARTIAL';result['current_stage']='CLOSEOUT'
            else:
                if op=='continue-partial':
                    need(TERMINAL in q and q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT'
                         and self.proof['continuation_of']==sha(q[TERMINAL])
                         and self.proof['residual_findings']==q[TERMINAL]['residual_findings'],'lifecycle_continuation_relation')
                else:need(TERMINAL not in q and self.proof['continuation_of'] is None,'lifecycle_completed_epoch_relation')
                if REFRESH in q:validate_refresh_acceptance(self.bridge,q)
                need(set(previous['source_code_hashes'])<=set(self.verify['source_code_hashes'])
                     and set(previous['live_code_hashes'])<=set(self.verify['live_code_hashes']), 'lifecycle_existing_pins_preserved')
                changed=self.verify['source_code_hashes']!=previous['source_code_hashes']
                if changed:need(self.bridge.current_upgrade is not None and self.verify['current_post_hashes']!=previous['current_post_hashes'],
                                'lifecycle_new_Source_actual_Current_required')
                parent={'schema_version':'paishu/postbuild-lifecycle-parent-v1','predecessor':self.proof['predecessor'],
                        'proof':self.c['proof'],'operation':op}
                need(self.verify.get('lifecycle_parent')==parent,'lifecycle_new_context_parent')
                base=history.base(q)
                candidate=self.bridge.ctl.rebind(base,self.verify['queue_pre_sha256'])
                result=copy.deepcopy(q);result.pop(TERMINAL,None);result.pop(REFRESH,None);result[FIELD]=candidate[FIELD]
                result[FIELD]['native_frame']=copy.deepcopy(q[FIELD]['native_frame'])
                result[FIELD]['native_frame']['epoch_history']=[]
                need(self.verify.get('epoch_history_sha256',sha([]))==sha([]), 'lifecycle_new_local_history_empty')
                result[PARENT]=parent
                result['state']=result[FIELD]['native_frame']['original_header']['state'];result['current_stage']='VERIFY'
                need(result[FIELD]['attempts']==[],'lifecycle_success_not_inherited')
                self.bridge.validate(result)
            self.r.append_event(result,'POSTBUILD_'+op.upper().replace('-','_'),None,'exact Root lifecycle; native records immutable')
            need(result['tasks']==q['tasks'] and result['counts']==q['counts'] and result['events'][:len(q['events'])]==q['events'],
                 'lifecycle_native_records_preserved')
            result['revision']+=1;result['updated_at']=self.r.now()
            if op=='terminal-partial':self.bridge.ctl._pins();self.r._v8_profile().policy()
            else:self.bridge.ctl.require_execution()
            self.current_period(self.auth);self.current_period(self.proof)
            # Validate the fully constructed state before any Queue commit.
            self.bridge.validate(result,check_metadata=True)
            need(self.bridge.ctl.snapshot(q)==pair and self.r.sha256_file(self.qpath)==self.c['expected_queue_sha256'],
                 'lifecycle_prepublication_drift')
            token=_ALLOWED_WRITE.set({'path':str(self.qpath),'pre_sha256':self.c['expected_queue_sha256'],
                                      'candidate_sha256':sha(result)})
            try:self.r.atomic_write(self.qpath,result)
            finally:_ALLOWED_WRITE.reset(token)
            return result


def prepare_lifecycle_drafts(argv=None):
    """Create only unauthorized metadata drafts from independently pinned inputs."""
    import argparse,os
    parser=argparse.ArgumentParser()
    parser.add_argument('--lifecycle-request',required=True)
    parser.add_argument('--lifecycle-request-sha256',required=True)
    parser.add_argument('--output-directory',required=True)
    args=parser.parse_args(argv)
    request_path=Path(args.lifecycle_request)
    need(request_path.is_absolute() and request_path.resolve()==request_path
         and request_path.stat().st_mode & 0o777==0o600,'lifecycle_draft_request_path')
    raw=request_path.read_bytes();need(hashlib.sha256(raw).hexdigest()==args.lifecycle_request_sha256,
                                      'lifecycle_draft_request_sha')
    request=strict_json(raw)
    fields={'operation','project_root','predecessor','new_current_acceptance','new_root_profile_context',
            'fresh_pair','residual_findings','package_host_observation_policy','new_evidence_directory',
            'acceptance','final_names'}
    need(set(request)==fields and request['operation'] in OPERATIONS,'lifecycle_draft_request_shape')
    project=Path(request['project_root'])
    need(project.is_absolute() and project.resolve()==project,'lifecycle_draft_project')
    previous=reference(project,request['predecessor']['previous_context'])
    prior=reference(project,request['predecessor']['queue_archive'])
    qp=Path(previous['queue_path']);need(hashlib.sha256(qp.read_bytes()).hexdigest()==request['predecessor']['queue_archive']['sha256'],
                                        'lifecycle_draft_exact_current_CAS')
    validate_residual_origin(project,prior,request['residual_findings'])
    for key in ('PAISHU_POSTBUILD_ROOT_CONTEXT','PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256','PAISHU_POSTBUILD_CONSUMER_VIEW'):
        os.environ.pop(key,None)
    import task_queue as runtime
    history=archived_bridge(runtime,previous)
    history.validate(prior,check_metadata=False)
    failed=bool(prior[FIELD]['attempts'] and prior[FIELD]['attempts'][-1]['status']=='FAILED')
    if failed:
        need(request['operation']=='completed-epoch-replace','lifecycle_draft_failed_operation')
        validate_recovered_failed_archive(runtime,project,prior,previous,request['predecessor'],history)
    else:
        complete(prior)
        receipt=reference(project,request['predecessor']['readonly_receipt'])
        need(receipt['exit_code']==0 and receipt['queue_pre_sha256']==receipt['queue_post_sha256']==request['predecessor']['queue_archive']['sha256'],
             'lifecycle_draft_actual_readonly')
    pair=read_pair(runtime,project,request['fresh_pair']);old=baseline(prior)
    need(pair['portable_entries']==old['portable_entries'],'lifecycle_draft_Portable_changed')
    build=reference(project,request['new_current_acceptance'])
    profile=reference(project,request['new_root_profile_context'])
    need(build['schema_version']=='paishu/root-postbuild-new-current-evidence-v1' and build['decision']=='accepted'
         and build['queue_id']==prior['queue_id'],'lifecycle_draft_actual_new_build')
    context=copy.deepcopy(previous)
    for key in ('lifecycle_parent','lifecycle_renewal','source_upgrade_rebind','source_upgrade_parent_sha256',
                'idle_replacement','idle_replacement_parent_sha256','package_host_observation_policy',
                'successful_epoch_rebind','caller_dependency_repair','release_source_applicability_repair',
                'previous_epoch_sha256','renewal_revision','renewal_queue_sha256','authorization_sha256'):
        context.pop(key,None)
    out=Path(args.output_directory)
    need(out.is_absolute() and out.resolve()==out and out.parent.name=='root-observations'
         and out.is_relative_to(project/'00_RUNTIME_GOVERNANCE/audits') and not out.exists(),'lifecycle_draft_output')
    names=request['final_names']
    need(set(names)=={'history','proof','verification_context','verification_authority','lifecycle_context','lifecycle_authority'},
         'lifecycle_draft_final_names')
    for name in names.values():need(Path(name).name==name and name.endswith('.json'),'lifecycle_draft_name')
    final=out.parent
    def finalref(key):return {'relative_path':str((final/names[key]).relative_to(project)), 'sha256':'ROOT-FINALIZE-SHA-REQUIRED'}
    source=build['source_epoch_hashes']
    prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    required=[prefix+name for name in ('postbuild_terminal_partial.py','postbuild_resume_bridge.py',
                                     'postbuild_resume_cli.py','task_queue.py','prepare_source_upgrade_draft.py')]
    need(set(previous['source_code_hashes'])<=set(source) and set(required)<=set(source),
         'lifecycle_draft_new_module_registry')
    for path,d in source.items():read_bound(project,path,d)
    livepins=copy.deepcopy(previous['live_code_hashes']);live=Path(previous['live_projection_root'])
    for rel,b in livepins.items():b['sha256']=source[b['source_relative']];read_bound(live,rel,b['sha256'])
    for rel in required:
        lp=rel.removeprefix('portable-runtime/.codex/')
        livepins[lp]={'source_relative':rel,'sha256':source[rel]};read_bound(live,lp,source[rel])
    for path,d in build['current_post_hashes'].items():read_bound(project,str(Path(path).relative_to(project)),d)
    context.update(source_code_hashes=source,live_code_hashes=livepins,current_post_hashes=build['current_post_hashes'],
        engine_sha256=source[prefix+'task_queue.py'],root_profile_context=profile,
        root_profile_sha256=profile['envelope_sha256'],source_epoch_changed=True,
        new_current_acceptance_relative_path=request['new_current_acceptance']['relative_path'],
        new_current_acceptance_sha256=request['new_current_acceptance']['sha256'],
        new_build_evidence={'result':build['actual_build_result']},evidence_directory=request['new_evidence_directory'],
        epoch_history_sha256=sha([]),new_pair_evidence_refs=[side+':'+request['fresh_pair'][side]['relative_path']+
        '#sha256:'+request['fresh_pair'][side]['sha256'] for side in ('before','after')],
        authorization_relative_path=finalref('verification_authority')['relative_path'],
        authorization_sha256='ROOT-FINALIZE-SHA-REQUIRED')
    if previous.get('caller_environment_bindings') is not None:
        envelope=reference(project,{'relative_path':profile['envelope_relative_path'],'sha256':profile['envelope_sha256']})
        context['caller_environment_bindings']={'PYTHONPATH':str(project/'scripts'),
            'PAISHU_CURRENT_PROFILE_QUEUE':str(qp),'PAISHU_CURRENT_PROFILE_PROJECT':str(project),
            'PAISHU_CURRENT_PROFILE_QUEUE_ID':prior['queue_id'],'PAISHU_CURRENT_PROFILE_ENVELOPE':profile['envelope_relative_path'],
            'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256':profile['envelope_sha256'],
            'PAISHU_RIGHTS_SELECTION':str(project/envelope['policy_relative_path']),
            'PAISHU_RIGHTS_SELECTION_SHA256':envelope['policy_sha256'],'PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only',
            'PAISHU_PACKAGE_SOURCE_SHA256':hashlib.sha256((project/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json').read_bytes()).hexdigest()}
    predecessor=copy.deepcopy(request['predecessor']);predecessor['history_acceptance']=finalref('history')
    if request['operation']=='terminal-partial':
        # Verification credentials are evidence; fresh dedicated Root authority
        # authorizes the header transaction without rewriting completed results.
        context=previous
    else:
        context['lifecycle_parent']={'schema_version':'paishu/postbuild-lifecycle-parent-v1',
            'predecessor':predecessor,'proof':finalref('proof'),'operation':request['operation']}
        if request['package_host_observation_policy'] is not None:
            need(request['package_host_observation_policy']==PACKAGE_OBSERVATION_POLICY,'lifecycle_draft_append_policy')
            context['package_host_observation_policy']=PACKAGE_OBSERVATION_POLICY
    proof={'schema_version':PROOF_SCHEMA,'decision':'draft-unapproved','operation':request['operation'],
        'queue_id':prior['queue_id'],'queue_path':str(qp),'queue_revision':prior['revision'],
        'queue_sha256':request['predecessor']['queue_archive']['sha256'],'predecessor':predecessor,
        'new_source_code_hashes':context['source_code_hashes'],'new_live_code_hashes':context['live_code_hashes'],
        'new_engine_sha256':context['engine_sha256'],'new_current_post_hashes':context['current_post_hashes'],
        'new_current_acceptance_sha256':context.get('new_current_acceptance_sha256'),
        'new_root_profile_sha256':context['root_profile_sha256'],
        'new_caller_environment_sha256':sha(context.get('caller_environment_bindings',{})),
        'new_evidence_directory':context['evidence_directory'],'fresh_pair':request['fresh_pair'],
        'memory_delta':{'old_baseline_sha256':sha(old),'new_snapshot_sha256':sha(pair),
            'stable_pair_sha256':sha({'before':pair,'after':pair}),'full_delta_sha256':sha(delta(old,pair)),
            'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,'memory_settlement_accepted':False,
            'host_memory_write_authorized':False,'canonical_memory_write_authorized':False,'portable_memory_unchanged':True},
        'package_host_observation_policy':context.get('package_host_observation_policy'),
        'residual_findings':request['residual_findings'],
        'continuation_of':sha(prior[TERMINAL]) if request['operation']=='continue-partial' else None,
        'acceptance':request['acceptance'],'issued_at':'ROOT-UTC-WHOLE-SECOND-REQUIRED','expires_at':'ROOT-BOUNDED-EXPIRY-REQUIRED',
        'global_accepted':False,'raw_memory_parity':False,'memory_settlement_accepted':False,
        'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
    historical={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'draft-unapproved',
        'queue_id':prior['queue_id'],'queue_revision':prior['revision'],'queue_raw_sha256':proof['queue_sha256'],
        'context_raw_sha256':predecessor['previous_context']['sha256'],'epoch_sha256':sha(prior[FIELD]),
        'native_base_sha256':runtime.sha256_bytes(runtime.canonical_json(history.base(prior))),
        'readonly_receipt':predecessor['readonly_receipt'],'source_code_hashes':previous['source_code_hashes'],
        'live_code_hashes':previous['live_code_hashes'],'current_post_hashes':previous['current_post_hashes'],'mutation_authority':False}
    lifecycle={'schema_version':CONTEXT_SCHEMA,'operation':request['operation'],'project_root':str(project),
        'queue_id':prior['queue_id'],'queue_path':str(qp),'expected_revision':prior['revision'],
        'expected_queue_sha256':proof['queue_sha256'],'verification_context':finalref('verification_context'),
        'proof':finalref('proof'),'authorization_relative_path':finalref('lifecycle_authority')['relative_path'],
        'authorization_sha256':'ROOT-FINALIZE-SHA-REQUIRED'}
    out.mkdir(mode=0o700)
    for name,value in [('DRAFT-VERIFICATION-CONTEXT.json',context),('DRAFT-LIFECYCLE-CONTEXT.json',lifecycle),
                       ('DRAFT-LIFECYCLE-PROOF.json',proof),('DRAFT-HISTORY-ACCEPTANCE.json',historical)]:
        target=out/name;target.write_bytes(json.dumps(value,sort_keys=True,ensure_ascii=False,indent=2).encode());target.chmod(0o600)
    need(hashlib.sha256(qp.read_bytes()).hexdigest()==proof['queue_sha256'],'lifecycle_draft_Queue_drift')
    print(json.dumps({'status':'draft-unapproved','directory':str(out),'production_writes':False,'Root_signature_created':False}))


# A build-first transaction carries fresh authority independently of the old
# verification context. Its factual receipt never grants seven-gate acceptance.
REFRESH='postbuild_current_refresh'
REFRESH_OPERATIONS=('current-refresh-bind','current-refresh-retry-bind','current-refresh-upgrade-bind','current-refresh-failed-epoch-bind','current-refresh-build')
REFRESH_CONTEXT_SCHEMA='paishu/current-refresh-context-v1'
REFRESH_AUTH_SCHEMA='paishu/root-current-refresh-authority-v1'
REFRESH_PLATFORM_SCHEMA='paishu/current-refresh-platform-evidence-v1'
REFRESH_FIELDS={'schema_version','project_root','queue_id','queue_path','expected_revision',
    'expected_queue_sha256','predecessor','current_pre_hashes','source_code_hashes',
    'live_code_hashes','engine_sha256','root_profile_context','interpreter','receipt_directory',
    'authorization','platform_evidence'}

def refresh_context(project,ref):
    value=reference(project,ref)
    need(set(value)==REFRESH_FIELDS and value['schema_version']==REFRESH_CONTEXT_SCHEMA,
         'refresh_context_shape')
    need(value['project_root']==str(project),'refresh_project')
    return value

def refresh_period(runtime,value,instant=None):
    start=runtime.parse_time(value['issued_at'],'refresh issued')
    end=runtime.parse_time(value['expires_at'],'refresh expiry')
    now=runtime.parse_time(instant or runtime.now(),'refresh now')
    need(start.microsecond==end.microsecond==0 and start<=now<end,'refresh_expired')

def refresh_authority(project,c,ref,runtime,instant=None):
    auth=reference(project,c['authorization'])
    expected={'schema_version':REFRESH_AUTH_SCHEMA,'decision':'approved',
        'scope':'Current-internal-exact-six-refresh','context_sha256':sha({k:v for k,v in c.items() if k!='authorization'}),
        'issued_at':auth.get('issued_at'),'expires_at':auth.get('expires_at'),
        'current_build_authorized':True,'queue_refresh_authorized':True,
        'public_distribution_authorized':False,'host_memory_write_authorized':False,
        'canonical_memory_write_authorized':False,'raw_memory_parity':False,'global_accepted':False}
    need(auth==expected,'refresh_independent_Root_authority')
    refresh_period(runtime,auth,instant)
    return auth

def refresh_record(bridge,q,seen=()):
    record=q.get(REFRESH)
    if record is None:return
    project=bridge.ctl.project
    need(set(record)=={'schema_version','context','predecessor','current_pre_hashes','transitions'}
         and record['schema_version']=='paishu/current-refresh-transaction-v1','refresh_record_shape')
    c=refresh_context(project,record['context'])
    need(record['predecessor']==c['predecessor'] and record['current_pre_hashes']==c['current_pre_hashes']
         and c['queue_id']==q['queue_id'],'refresh_record_binding')
    digest=c['predecessor']['queue_archive']['sha256']
    need(digest not in seen and len(seen)<MAX_DEPTH,'refresh_history_cycle_or_depth')
    original=reference(project,c['predecessor']['queue_archive'])
    if REFRESH in original:
        refresh_record(bridge,original,(*seen,digest))
        if original[REFRESH]['transitions'][-1]['state']=='FAILED':
            refresh_retry_parent(bridge,original,c,record['context'])
        else:
            refresh_upgrade_parent(bridge,original,c,record['context'])
    elif original.get(FIELD,{}).get('attempts') and original[FIELD]['attempts'][-1]['status']=='FAILED':
        previous=reference(project,c['predecessor']['previous_context'])
        refresh_failed_epoch_parent(bridge,original,previous,c,record['context'])
    need(original['revision']==c['expected_revision']
         and c['predecessor']['queue_archive']['sha256']==c['expected_queue_sha256']
         and original['tasks']==q['tasks'] and original['counts']==q['counts'], 'refresh_original_records')
    # append_event refreshes this derived diagnostic window, including when
    # the immutable native tasks retain an earlier FAILED/BLOCKED record.
    derived=copy.deepcopy(q);bridge.r.refresh_failure_summary(derived)
    need(('failure_summary' in q)==('failure_summary' in derived)
         and q.get('failure_summary')==derived.get('failure_summary'),
         'refresh_failure_summary_derived')
    unchanged=copy.deepcopy(q);unchanged.pop(REFRESH)
    if REFRESH in original:unchanged[REFRESH]=copy.deepcopy(original[REFRESH])
    for key in ('revision','updated_at','events'):unchanged[key]=copy.deepcopy(original[key])
    if 'failure_summary' in original:
        unchanged['failure_summary']=copy.deepcopy(original['failure_summary'])
    else:
        unchanged.pop('failure_summary',None)
    need(unchanged==original,'refresh_original_full_records')
    rows=record['transitions']
    need(isinstance(rows,list) and 1<=len(rows)<=3,'refresh_transition_count')
    need(q['revision']==original['revision']+len(rows)
         and q['events'][:len(original['events'])]==original['events']
         and len(q['events'])==len(original['events'])+len(rows),'refresh_append_only_events')
    for index,row in enumerate(rows):
        need(set(row)=={'state','at','previous_sha256','receipt'} and row['previous_sha256']==sha(rows[:index]),
             'refresh_transition_chain')
        need(row['state']==('AUTHORIZED' if index==0 else 'RUNNING' if index==1 else row['state'])
             and (index!=2 or row['state'] in {'SUCCEEDED','FAILED'}),'refresh_transition_state')
        refresh_authority(project,c,record['context'],bridge.r,row['at'])
        if index<2:need(row['receipt'] is None,'refresh_premature_receipt')
        else:
            receipt=reference(project,row['receipt'])
            need(receipt['schema_version']=='paishu/current-refresh-command-receipt-v1'
                 and receipt['context']==record['context'] and receipt['current_pre_hashes']==c['current_pre_hashes']
                 and receipt['outcome']==row['state'] and type(receipt['exit_code']) is int
                 and (receipt['exit_code']==0)==(row['state']=='SUCCEEDED')
                 and receipt['raw_memory_parity'] is False and receipt['global_accepted'] is False,
                 'refresh_actual_receipt')
            expected_argv=[c['interpreter'],'-B',str(project/'scripts/build_current_package.py'),
                '--expected-prestate',str(project/c['receipt_directory']/'current-prestate.json'),
                '--source-selection',str(project/reference(project,
                    {'relative_path':c['root_profile_context']['envelope_relative_path'],
                     'sha256':c['root_profile_context']['envelope_sha256']})['policy_relative_path']),
                '--source-selection-sha256',reference(project,
                    {'relative_path':c['root_profile_context']['envelope_relative_path'],
                     'sha256':c['root_profile_context']['envelope_sha256']})['policy_sha256'],
                '--source-selection-v3']
            need(receipt['argv']==expected_argv and set(receipt['current_post_hashes'])==set(c['current_pre_hashes'])
                 and receipt['independent_acceptance_required'] is True,'refresh_actual_receipt_binding')
            for name in ('stdout','stderr'):
                need(receipt[name+'_path']==str(project/c['receipt_directory']/name),'refresh_stdio_path')
                read_bound(project,str(Path(receipt[name+'_path']).relative_to(project)),receipt[name+'_sha256'],private=True)
            for digest in receipt['current_post_hashes'].values():bridge.r._sha_or_none(digest,'refresh Current post SHA')


def refresh_retry_parent(bridge,prior,c,new_ref):
    """Replace a settled failed child after an exact execution-source repair.

    Call only after validating the failed child's complete refresh_record.
    The failed Queue remains the immutable raw predecessor, never reset.
    """
    record=prior[REFRESH];rows=record['transitions']
    need(len(rows)==3 and rows[-1]['state']=='FAILED','refresh_retry_failed_parent_required')
    old=refresh_context(bridge.ctl.project,record['context'])
    receipt=reference(bridge.ctl.project,rows[-1]['receipt'])
    need(receipt['outcome']=='FAILED' and type(receipt['exit_code']) is int
         and receipt['exit_code']!=0
         and receipt['current_pre_hashes']==receipt['current_post_hashes']==c['current_pre_hashes'],
         'refresh_retry_unchanged_Current_required')
    need(record['context']!=new_ref and old['receipt_directory']!=c['receipt_directory']
         and old['authorization']!=c['authorization'] and old['platform_evidence']!=c['platform_evidence'],
         'refresh_retry_fresh_bindings_required')
    old_sources=old['source_code_hashes'];new_sources=c['source_code_hashes']
    need(set(old_sources)<=set(new_sources),'refresh_retry_Source_pins_preserved')
    envelope=reference(bridge.ctl.project,
        {'relative_path':old['root_profile_context']['envelope_relative_path'],
         'sha256':old['root_profile_context']['envelope_sha256']})
    execution_sources={'scripts/build_current_package.py',*envelope['implementation_hashes'],
        'portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_current_refresh_resume.py'}
    need(any(path in old_sources and path in new_sources
             and old_sources[path]!=new_sources[path] for path in execution_sources),
         'refresh_retry_actual_execution_source_repair_required')
    need(all(task.get('lease') is None for task in prior['tasks'].values())
         and prior[FIELD]['native_frame']['active_attempt'] is None,'refresh_retry_active_lease')


def refresh_upgrade_parent(bridge,prior,c,new_ref):
    """Preserve a successful package while binding a real Source upgrade build."""
    record=prior[REFRESH];rows=record['transitions']
    need(len(rows)==3 and rows[-1]['state']=='SUCCEEDED','refresh_upgrade_successful_parent_required')
    old=refresh_context(bridge.ctl.project,record['context'])
    receipt=reference(bridge.ctl.project,rows[-1]['receipt'])
    need(receipt['outcome']=='SUCCEEDED' and type(receipt['exit_code']) is int
         and receipt['exit_code']==0 and receipt['current_post_hashes']==c['current_pre_hashes'],
         'refresh_upgrade_previous_Current_required')
    need(record['context']!=new_ref and old['receipt_directory']!=c['receipt_directory']
         and old['authorization']!=c['authorization'] and old['platform_evidence']!=c['platform_evidence'],
         'refresh_upgrade_fresh_bindings_required')
    old_sources=old['source_code_hashes'];new_sources=c['source_code_hashes']
    need(set(old_sources)<=set(new_sources),'refresh_upgrade_Source_pins_preserved')
    envelope=reference(bridge.ctl.project,
        {'relative_path':old['root_profile_context']['envelope_relative_path'],
         'sha256':old['root_profile_context']['envelope_sha256']})
    prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    execution_sources={'scripts/build_current_package.py',*envelope['implementation_hashes'],
        'portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_current_refresh_resume.py',
        *(prefix+name for name in ('current_profile_v8.py','postbuild_resume.py',
            'postbuild_terminal_partial.py','task_queue_parts/part_17.py','task_queue.py'))}
    need(any(path in old_sources and path in new_sources
             and old_sources[path]!=new_sources[path] for path in execution_sources),
         'refresh_upgrade_actual_execution_source_change_required')
    need(all(task.get('lease') is None for task in prior['tasks'].values())
         and prior[FIELD]['native_frame']['active_attempt'] is None,'refresh_upgrade_active_lease')


def refresh_failed_epoch_parent(bridge,prior,previous,c,new_ref):
    """Authorize only an immutable normal nonzero failed fixed epoch rebuild."""
    need(TERMINAL not in prior and REFRESH not in prior and prior['current_stage']=='VERIFY'
         and prior['state'] not in {'PARTIAL','COMPLETE','CANCELLED'}
         and not prior.get('cancel_requested') and not prior.get('termination'),
         'refresh_failed_epoch_nonterminal_required')
    origin_history=archived_bridge(bridge.r,previous)
    actual=validate_recovered_failed_archive(bridge.r,bridge.ctl.project,prior,previous,
        c['predecessor'],origin_history)
    need('attempt' in actual.get('argv',[]),'refresh_failed_epoch_normal_attempt_required')
    need(c['current_pre_hashes']==previous['current_post_hashes'],
         'refresh_failed_epoch_current_post_required')
    need(new_ref!=c['predecessor']['previous_context']
         and c['authorization']!={'relative_path':previous['authorization_relative_path'],
             'sha256':previous['authorization_sha256']}
         and (bridge.ctl.project/c['receipt_directory']).resolve()!=Path(previous['evidence_directory']).resolve(),
         'refresh_failed_epoch_fresh_bindings_required')
    old_sources=previous['source_code_hashes'];new_sources=c['source_code_hashes']
    need(set(old_sources)<=set(new_sources),'refresh_failed_epoch_Source_pins_preserved')
    prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    execution_sources={'scripts/build_current_package.py','scripts/current_package_contract.py',
        'scripts/restore_on_new_mac.sh','scripts/verify_restored_runtime.sh',
        'scripts/final_release_check.sh','scripts/validate_paishu_ceo_agent.py',
        *(prefix+name for name in ('current_profile_v8.py','postbuild_resume.py',
          'postbuild_terminal_partial.py','task_queue_parts/part_17.py','task_queue.py'))}
    need(any(path in old_sources and path in new_sources
             and old_sources[path]!=new_sources[path] for path in execution_sources),
         'refresh_failed_epoch_actual_execution_source_change_required')

def validate_refresh_acceptance(bridge,q):
    if REFRESH not in q:return
    refresh_record(bridge,q)
    rows=q[REFRESH]['transitions']
    need(len(rows)==3 and rows[-1]['state']=='SUCCEEDED','refresh_actual_success_before_continue')
    receipt=reference(bridge.ctl.project,rows[-1]['receipt'])
    acceptance=bridge.current_upgrade
    need(acceptance is not None
         and acceptance['actual_build_command_sha256']==rows[-1]['receipt']['sha256']
         and acceptance['current_post_hashes']==receipt['current_post_hashes']
         and acceptance['actual_build_result']['outcome']=='SUCCEEDED','refresh_independent_acceptance_binding')

class CurrentRefreshSession:
    def __init__(self,runtime,path,digest):
        self.r=runtime;self.path=Path(path)
        need(self.path.is_absolute() and self.path.parent.name=='root-observations','refresh_context_path')
        raw=self.path.read_bytes();self.project=Path(strict_json(raw)['project_root'])
        self.ref={'relative_path':str(self.path.relative_to(self.project)),'sha256':digest}
        self.c=refresh_context(self.project,self.ref);c=self.c
        self.qpath=Path(c['queue_path'])
        need(self.qpath.parent==self.project/'00_RUNTIME_GOVERNANCE/queues','refresh_queue_path')
        need(c['predecessor']['queue_archive']['sha256']==c['expected_queue_sha256'],'refresh_predecessor_SHA')
        self.auth=refresh_authority(self.project,c,self.ref,runtime)
        self.prior,self.previous,self.history=validate_archive(runtime,self.project,c['predecessor'])
        need(self.prior['revision']==c['expected_revision'] and self.prior['queue_id']==c['queue_id'],
             'refresh_predecessor_identity')
        self.failed_epoch=bool(self.prior[FIELD]['attempts']
                              and self.prior[FIELD]['attempts'][-1]['status']=='FAILED')
        self.parent_operation='current-refresh-bind'
        if REFRESH in self.prior:
            # validate_archive has verified every child and its immutable
            # original attempt. A successful build never changes FAILED into
            # a complete epoch; only an explicit fresh successor may rebuild.
            if self.failed_epoch:
                need(TERMINAL not in self.prior and self.prior['current_stage']=='VERIFY'
                     and self.prior['state'] not in {'PARTIAL','COMPLETE','CANCELLED'}
                     and not self.prior.get('cancel_requested') and not self.prior.get('termination'),
                     'refresh_failed_epoch_nonterminal_required')
                actual=validate_recovered_failed_archive(runtime,self.project,self.prior,
                    self.previous,c['predecessor'],self.history)
                need('attempt' in actual.get('argv',[]),'refresh_failed_epoch_normal_attempt_required')
            else:
                need(self.prior['state']=='PARTIAL' and self.prior['current_stage']=='CLOSEOUT'
                     and TERMINAL in self.prior,'refresh_terminal_predecessor')
                complete(self.prior)
            if self.prior[REFRESH]['transitions'][-1]['state']=='FAILED':
                refresh_retry_parent(self.history,self.prior,c,self.ref)
                self.parent_operation='current-refresh-retry-bind'
            else:
                refresh_upgrade_parent(self.history,self.prior,c,self.ref)
                self.parent_operation='current-refresh-upgrade-bind'
        elif self.failed_epoch:
            refresh_failed_epoch_parent(self.history,self.prior,self.previous,c,self.ref)
            self.parent_operation='current-refresh-failed-epoch-bind'
        else:
            need(self.prior['state']=='PARTIAL' and self.prior['current_stage']=='CLOSEOUT'
                 and TERMINAL in self.prior,'refresh_terminal_predecessor')
            complete(self.prior)
        need(set(self.previous['source_code_hashes'])<=set(c['source_code_hashes'])
             and set(self.previous['live_code_hashes'])<=set(c['live_code_hashes']),'refresh_old_pins_preserved')
        need(set(c['current_pre_hashes'])==set(runtime._current_exact_six(self.prior)),'refresh_exact_six')
        self.profile_binding=c['root_profile_context']
        need(set(self.profile_binding)=={'project_root','queue_id','envelope_relative_path','envelope_sha256'}
             and self.profile_binding['project_root']==str(self.project)
             and self.profile_binding['queue_id']==c['queue_id'],'refresh_profile_binding')
        from current_profile_v8 import CurrentProfileV8
        self.profile=CurrentProfileV8(runtime,self.project,self.profile_binding['envelope_relative_path'],
                                     self.profile_binding['envelope_sha256'])
        self.directory=self.project/c['receipt_directory']
        need(not Path(c['receipt_directory']).is_absolute() and '..' not in Path(c['receipt_directory']).parts
             and self.directory.is_relative_to(self.project/'00_RUNTIME_GOVERNANCE/audits')
             and '/root-observations/' in str(self.directory) and self.directory.is_dir()
             and self.directory.resolve()==self.directory,'refresh_receipt_directory')
        self.prestate_path=self.directory/'current-prestate.json'
        self.receipt_path=self.directory/'COMMAND.json'
        self.argv=[c['interpreter'],'-B',str(self.project/'scripts/build_current_package.py'),
            '--expected-prestate',str(self.prestate_path),'--source-selection',
            str(self.project/self.profile.envelope['policy_relative_path']),
            '--source-selection-sha256',self.profile.envelope['policy_sha256'],'--source-selection-v3']
        need(Path(c['interpreter']).is_absolute(),'refresh_interpreter')
        self.recheck()
    def recheck(self,*,current=True):
        c=self.c
        refresh_authority(self.project,c,self.ref,self.r)
        refresh_context(self.project,self.ref)
        need(c['engine_sha256']==self.r.engine_sha256(),'refresh_engine_drift')
        prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
        required={prefix+name for name in ('task_queue.py','postbuild_resume_bridge.py',
            'postbuild_resume_cli.py','postbuild_terminal_partial.py','current_profile_v8.py')}
        required|={'scripts/build_current_package.py',*self.profile.envelope['implementation_hashes']}
        need(required<=set(c['source_code_hashes']),'refresh_required_Source_pins')
        for relative,digest in c['source_code_hashes'].items():read_bound(self.project,relative,digest)
        live=Path(self.previous['live_projection_root'])
        need(isinstance(c['live_code_hashes'],dict),'refresh_Live_shape')
        for relative,row in c['live_code_hashes'].items():
            need(set(row)=={'source_relative','sha256'} and row['source_relative'] in c['source_code_hashes']
                 and row['sha256']==c['source_code_hashes'][row['source_relative']], 'refresh_Live_binding')
            read_bound(live,relative,row['sha256'])
        need(all(any(row['source_relative']==relative for row in c['live_code_hashes'].values())
             for relative in required if relative.startswith(prefix)), 'refresh_required_Live_pins')
        self.profile._execution_authority();self.profile.policy()
        platform=reference(self.project,c['platform_evidence'])
        expected={'schema_version':REFRESH_PLATFORM_SCHEMA,'decision':'granted',
            'scope':'Current-internal-exact-six-refresh','queue_path':str(self.qpath),
            'context_sha256':sha({k:v for k,v in c.items() if k!='platform_evidence' and k!='authorization'}),
            'current_targets':sorted(c['current_pre_hashes']), 'argv':self.argv,
            'issued_at':platform.get('issued_at'),'expires_at':platform.get('expires_at'),
            'host_memory_write_authorized':False,'public_distribution_authorized':False}
        need(platform==expected,'refresh_independent_platform_evidence');refresh_period(self.r,platform)
        if current:
            for path,digest in c['current_pre_hashes'].items():
                read_bound(self.project,str(Path(path).relative_to(self.project)),digest)
    def write_queue(self,q,pre):
        refresh_record(self.history,q)
        # Recheck fresh authority and exact CAS after potentially slow reads.
        platform=reference(self.project,self.c['platform_evidence'])
        refresh_period(self.r,platform)
        refresh_authority(self.project,self.c,self.ref,self.r)
        self.profile._execution_authority()
        need(self.r.sha256_file(self.qpath)==pre,'refresh_final_CAS')
        token=_ALLOWED_WRITE.set({'path':str(self.qpath),'pre_sha256':pre,'candidate_sha256':sha(q)})
        try:self.r.atomic_write(self.qpath,q)
        finally:_ALLOWED_WRITE.reset(token)
    def transition(self,q,state,receipt=None):
        rows=q[REFRESH]['transitions'];rows.append({'state':state,'at':self.r.now(),
            'previous_sha256':sha(rows),'receipt':receipt})
        q['revision']+=1;q['updated_at']=self.r.now()
        self.r.append_event(q,'POSTBUILD_CURRENT_REFRESH_'+state,None,'exact Current refresh transaction')
    def execute(self,operation,expected_revision,expected_sha):
        import os,subprocess
        need(operation in REFRESH_OPERATIONS,'refresh_operation')
        with self.r.locked(self.qpath):
            self.recheck()
            raw=read_bound(self.project,str(self.qpath.relative_to(self.project)),expected_sha,private=True)
            q=strict_json(raw)
            need(q['revision']==expected_revision,'refresh_CAS')
            need(q['tasks']==self.prior['tasks'] and q['counts']==self.prior['counts']
                 and q[FIELD]==self.prior[FIELD] and q.get(TERMINAL)==self.prior.get(TERMINAL)
                 and q.get(PARENT)==self.prior.get(PARENT)
                 and all(t.get('lease') is None for t in q['tasks'].values()),'refresh_original_or_lease_drift')
            if operation in ('current-refresh-bind','current-refresh-retry-bind','current-refresh-upgrade-bind','current-refresh-failed-epoch-bind'):
                need(operation==self.parent_operation,'refresh_parent_explicit_operation_required')
                need(raw==read_bound(self.project,
                    self.c['predecessor']['queue_archive']['relative_path'],self.c['expected_queue_sha256'],private=True)
                    and ((REFRESH in q) if self.parent_operation in ('current-refresh-retry-bind','current-refresh-upgrade-bind') else (REFRESH not in q)),
                    'refresh_duplicate_or_original_drift')
                if self.parent_operation=='current-refresh-retry-bind':
                    refresh_retry_parent(self.history,q,self.c,self.ref)
                elif self.parent_operation=='current-refresh-upgrade-bind':
                    refresh_upgrade_parent(self.history,q,self.c,self.ref)
                elif self.parent_operation=='current-refresh-failed-epoch-bind':
                    refresh_failed_epoch_parent(self.history,q,self.previous,self.c,self.ref)
                q[REFRESH]={'schema_version':'paishu/current-refresh-transaction-v1','context':self.ref,
                    'predecessor':self.c['predecessor'],'current_pre_hashes':copy.deepcopy(self.c['current_pre_hashes']),
                    'transitions':[]}
                self.transition(q,'AUTHORIZED');self.recheck();self.write_queue(q,expected_sha);return q
            need(q.get(REFRESH,{}).get('context')==self.ref,'refresh_bound_context_required')
            refresh_record(self.history,q)
            need(len(q[REFRESH]['transitions'])==1,'refresh_replay_or_recovery_refused')
            need(not any((self.directory/name).exists() for name in ('COMMAND.json','current-prestate.json','stdout','stderr')),
                 'refresh_receipt_collision')
            self.transition(q,'RUNNING');self.write_queue(q,expected_sha)
            running_sha=self.r.sha256_file(self.qpath)
            # A failure after this durable boundary stays RUNNING. It must never
            # be relabelled as success or silently retried by a fresh caller.
            self.recheck()
            def private_write(path,data):
                fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
                with os.fdopen(fd,'wb') as f:f.write(data)
            private_write(self.prestate_path,json.dumps(self.c['current_pre_hashes'],sort_keys=True).encode())
            result=subprocess.run(self.argv,cwd=self.project,capture_output=True,check=False)
            for name,data in [('stdout',result.stdout),('stderr',result.stderr)]:private_write(self.directory/name,data)
            self.recheck(current=False)
            post={}
            for path in self.c['current_pre_hashes']:
                target=Path(path);data=read_bound(self.project,str(target.relative_to(self.project)),self.r.sha256_file(target))
                post[path]=hashlib.sha256(data).hexdigest()
            receipt={'schema_version':'paishu/current-refresh-command-receipt-v1','context':self.ref,
                'argv':self.argv,'exit_code':result.returncode,'outcome':'SUCCEEDED' if result.returncode==0 else 'FAILED',
                'current_pre_hashes':self.c['current_pre_hashes'],'current_post_hashes':post,
                'stdout_path':str(self.directory/'stdout'),'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),
                'stderr_path':str(self.directory/'stderr'),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),
                'raw_memory_parity':False,'global_accepted':False,'independent_acceptance_required':True}
            private_write(self.receipt_path,json.dumps(receipt,sort_keys=True).encode())
            need(self.r.sha256_file(self.qpath)==running_sha and self.r.read_json(self.qpath)==q,
                 'refresh_running_CAS_drift')
            self.transition(q,receipt['outcome'],{'relative_path':str(self.receipt_path.relative_to(self.project)),
                'sha256':self.r.sha256_file(self.receipt_path)})
            refresh_record(self.history,q);self.write_queue(q,running_sha);return q
