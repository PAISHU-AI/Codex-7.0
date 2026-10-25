"""Additive SDK read/transaction bridge; original native ledger is immutable.

Production requires the caller's independently pinned private Root context and
both historical-native and upgraded-Current acceptances. No generic retry,
new queue, Source write or Host Memory write is implemented here.
"""
import copy,hashlib,json,os,subprocess,secrets,contextvars
from pathlib import Path
from postbuild_resume import FIELD,PostbuildResume,TASKS,sha,need,delta,PACKAGE_OBSERVATION_POLICY
from current_profile_v8 import read_bound,strict_json

HISTORICAL_SCHEMA='root/r180-scoped-partial-delivery-acceptance-v1'

def canonical(runtime, value):
    return runtime.sha256_bytes(runtime.canonical_json(value))

def idle_eligible(q):
    f=q.get(FIELD)
    need(f is not None and f['attempts']==[] and f['native_frame']['active_attempt'] is None
         and all(t.get('lease') is None for t in q['tasks'].values()), 'idle_zero_attempt_unleased')
    boundaries={'POSTBUILD_SOURCE_UPGRADE_PARENT_SEALED','POSTBUILD_IDLE_REPLACED',
                'POSTBUILD_METADATA_REBOUND','POSTBUILD_METADATA_EPOCH_RENEWED'}
    indexes=[i for i,e in enumerate(q['events']) if e.get('event') in boundaries]
    need(indexes and not any(e.get('event') in {'POSTBUILD_VERIFY_ATTEMPT_STARTED','POSTBUILD_VERIFY_ATTEMPT_SETTLED'}
                            for e in q['events'][indexes[-1]+1:]), 'idle_started_history_refused')

_EXPIRED_FAILED_SETTLEMENT=contextvars.ContextVar('postbuild_expired_failed_settlement',default=None)

class NativeBridge:
    def __init__(self,runtime,context,*,readonly_inspection=False, _archive=False, _seen=()):
        self.r=runtime;self.c=copy.deepcopy(context);self._archive=_archive;self._seen=_seen
        self.ctl=PostbuildResume(runtime,context,readonly_inspection=readonly_inspection,_archive=_archive)
        proof=strict_json(read_bound(self.ctl.project,context['historical_acceptance_relative_path'],context['historical_acceptance_sha256'],private=True))
        need(proof['schema']==HISTORICAL_SCHEMA and proof['queue_sha256']==context['queue_pre_sha256']
             and proof['queue_revision']==context['revision'] and proof['leases']==0
             and proof['native_failure_preserved'] is True and proof['all7_accepted'] is False,'historical_acceptance')
        if context.get('lifecycle_parent') is not None:
            from postbuild_terminal_partial import LifecycleController
            self.ctl=LifecycleController(runtime,context,readonly_inspection=readonly_inspection,_archive=_archive)
        self.current_upgrade = None
        if context.get('source_epoch_changed') is True:
            evidence = strict_json(read_bound(self.ctl.project,context['new_current_acceptance_relative_path'],context['new_current_acceptance_sha256'],private=True))
            need(set(evidence) == {'schema_version','decision','queue_id','source_epoch_hashes','current_post_hashes','actual_build_result','actual_build_command_sha256','no_source_or_memory_write'},'new_current_evidence_shape')
            need(evidence['schema_version']=='paishu/root-postbuild-new-current-evidence-v1'
                and evidence['decision']=='accepted' and evidence['queue_id']==context['queue_id']
                and evidence['source_epoch_hashes']==context['source_code_hashes']
                and evidence['current_post_hashes']==context['current_post_hashes']
                and evidence['no_source_or_memory_write'] is True,'new_current_evidence_binding')
            need(evidence['actual_build_result']['task_id']=='VERIFY-BUILD-CURRENT-PACKAGE'
                and evidence['actual_build_result']['outcome']=='SUCCEEDED'
                and evidence['actual_build_result']['runtime_mutation'] is True,'actual_new_build_required')
            need(evidence['actual_build_result']['current_build_settlement_receipt']['current_post_hashes']==context['current_post_hashes'],'new_build_six_receipt')
            runtime._sha_or_none(evidence['actual_build_command_sha256'],'new build actual command SHA')
            need(context.get('new_build_evidence')=={'result':evidence['actual_build_result']},'new_build_accessor_binding')
            self.current_upgrade=evidence
        else:
            need(context.get('source_epoch_changed') is False and context.get('new_build_evidence') is None,'same_source_epoch')
        self.original_loader=runtime.load_queue
        self.original_validator=runtime.validate_queue_data
        self.original_handler=runtime.handler_argv
        self.original_exit=runtime.current_profile_exit_gate

    def base(self,q):
        if FIELD not in q:return copy.deepcopy(q)
        from postbuild_terminal_partial import execution_view
        q=execution_view(q)
        f=q[FIELD];base=copy.deepcopy(q);base.pop(FIELD)
        prefix=f['native_frame']
        for key in ('revision','updated_at','state','current_stage','counts'):
            base[key]=copy.deepcopy(prefix['original_header'][key])
        base['events']=base['events'][:prefix['original_event_count']]
        if prefix['original_failure_summary_present']:
            base['failure_summary']=copy.deepcopy(prefix['original_failure_summary'])
        else:
            base.pop('failure_summary',None)
        need(canonical(self.r,base)==self.c['original_queue_canonical_sha256'],'whole_base_queue_changed')
        return base

    def validate(self,q,*,check_metadata=True):
        from postbuild_terminal_partial import validate_parent,validate_marker,execution_view,refresh_record
        refresh_record(self,q)
        validate_marker(self,q)
        validate_parent(self,q) if FIELD in q else None
        q=execution_view(q)
        self.release_source_document_pins()
        if FIELD not in q:
            need(canonical(self.r,q)==self.c['original_queue_canonical_sha256'],'initial_whole_queue_changed')
            return q
        base=self.base(q);f=q[FIELD]
        self._idle_replacement_parent(q)
        self._source_upgrade_parent(q)
        need(all(q[k] == f['native_frame']['original_header'][k] for k in ('state','current_stage','counts')), 'original_native_status_changed')
        frame=f['native_frame'];need(set(frame)=={'original_header','original_event_count','original_canonical_sha256','original_failure_summary','original_failure_summary_present','active_attempt','epoch_history'},'native_frame_shape')
        need(isinstance(frame['epoch_history'],list) and len(frame['epoch_history']) <= 2
             and sha(frame['epoch_history']) == self.c.get('epoch_history_sha256',sha([])), 'epoch_history_binding')
        need(frame['original_canonical_sha256']==self.c['original_queue_canonical_sha256'],'frame_binding')
        expected=copy.deepcopy(q);self.r.refresh_failure_summary(expected)
        need(q.get('failure_summary')==expected.get('failure_summary'),'failure_summary_drift')
        # Validate the fixed original task fields, result schemas and new attempt
        # semantics separately; neither historical FAILED record nor old pair is
        # replaced with the upgraded profile's apparent success.
        protected=copy.deepcopy(q);protected[FIELD].pop('native_frame')
        protected[FIELD].pop('source_upgrade_parent',None)
        protected[FIELD].pop('idle_replacement_parent',None)
        if check_metadata and self.c.get('package_host_observation_policy') is not None:
            need(self.ctl.observe(q,f['settlement']['after'])['package_guard_permitted'],'metadata_drift')
        self.ctl.validate(protected,check_metadata=check_metadata and self.c.get('package_host_observation_policy') is None)
        active=frame['active_attempt']
        if active is not None:
            need(set(active)==({'task_id','attempt','worker','token','claimed_at','expires_at','metadata_checkpoint','metadata_checkpoint_observation'} if self.c.get('package_host_observation_policy') is not None else {'task_id','attempt','worker','token','claimed_at','expires_at'}),'active_shape')
            if 'metadata_checkpoint' in active:
                from postbuild_resume import metadata_observation
                prior=f['attempts'][-1].get('metadata_observation',{}).get('current_snapshot',f['settlement']['after']) if f['attempts'] else f['settlement']['after']
                checkpoint=metadata_observation(self.r,prior,active['metadata_checkpoint'],self.c['package_host_observation_policy'])
                need(checkpoint['package_guard_permitted'] and checkpoint==active['metadata_checkpoint_observation'],'active_metadata_checkpoint')
            i=len(f['attempts']);need(i<len(TASKS) and active['task_id']==TASKS[i]
                and active['attempt']==base['tasks'][TASKS[i]]['attempts']+1,'active_fixed_order')
            need(isinstance(active['token'],str) and len(active['token'])==32 and active['worker']=='ceo-primary-postbuild','active_token')
            need(self.r.parse_time(active['claimed_at'],'active_claimed') <= self.r.parse_time(self.r.now(),'now'),'future_active_claim')
            expiry=self.r.parse_time(active['expires_at'],'active_expiry')
            need(self.r.parse_time(active['claimed_at'],'active_claimed') < expiry,'active_time_order')
            failed_scope=_EXPIRED_FAILED_SETTLEMENT.get()
            failed_settlement=(failed_scope=={'queue_id':q['queue_id'],'active_sha256':sha(active)})
            need(self.ctl.readonly_inspection or failed_settlement or self.r.parse_time(self.r.now(),'now') < expiry,'expired_active_attempt')
        return q

    def effective(self,q,active=False,*,check_metadata=True):
        self.validate(q,check_metadata=check_metadata)
        from postbuild_terminal_partial import execution_view
        q=execution_view(q)
        if FIELD not in q:return copy.deepcopy(q)
        f=q[FIELD];frame=f['native_frame'];plain=copy.deepcopy(q);plain[FIELD].pop('native_frame')
        plain[FIELD].pop('source_upgrade_parent',None)
        plain[FIELD].pop('idle_replacement_parent',None)
        task=frame['active_attempt']['task_id'] if active and frame['active_attempt'] else None
        view=self.ctl.view(plain,task,check_metadata=check_metadata and self.c.get('package_host_observation_policy') is None)
        if task:
            lease=frame['active_attempt'];view['tasks'][task]['lease']={k:lease[k] for k in ('worker','token','claimed_at','expires_at')}
        # BLOCKED is terminal in the original catalog. Only the six fixed
        # dependent closeout projections may become pending in the new epoch;
        # this is an in-memory view, never a rewrite of historical records.
        closeout = ('REMEDIATE-CLOSEOUT-FINGERPRINT', 'REMEDIATE-CLOSEOUT-REPETITION-RECORD',
                    'REMEDIATE-CLOSEOUT-REPETITION-QUERY', 'REMEDIATE-CLOSEOUT-ITERATION-ROUTE',
                    'REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF', 'REMEDIATE-CLOSEOUT')
        if all(view['tasks'][t]['status'] == 'SUCCEEDED' for t in TASKS):
            for name in closeout:
                rec = view['tasks'].get(name)
                if rec is not None and rec['status'] == 'BLOCKED':
                    rec['status'] = 'PENDING'
        self.r.refresh(view)
        if task:view['current_stage']='VERIFY'
        return view

    def load(self,path):
        need(Path(path)==self.ctl.path,'exact_queue_path')
        value=self.r.read_json(path)
        self.validate(value)
        return value

    def install(self, *, consumer_active=False):
        self.ctl.require_execution()
        bridge=self
        if consumer_active:
            def deny_write(*args, **kwargs):
                raise ValueError('consumer_readonly_write_refused')
            # All canonical SDK persistence converges on atomic_write. A child
            # projection may validate/read but cannot persist a projected ledger.
            self.r.atomic_write=deny_write
        def handler(q,task,path=None,**kwargs):
            value=bridge.effective(q) if FIELD in q else q
            return bridge.original_handler(value,task,path,**kwargs)
        def loader(path):
            raw=bridge.load(path)
            if not consumer_active:return raw
            need(FIELD in raw and raw[FIELD]['native_frame']['active_attempt'] is not None,'consumer_active_required')
            return bridge.effective(raw,active=True)
        def validator(q,*,path=None,**kwargs):
            if FIELD in q:return bridge.validate(q)
            if consumer_active:
                raw=bridge.load(bridge.ctl.path)
                need(canonical(bridge.r,q)==canonical(bridge.r,bridge.effective(raw,active=True)),'consumer_projection_drift')
                return q
            return bridge.original_validator(q,path=path,**kwargs)
        def exitgate(path,project):
            q=bridge.load(path)
            if FIELD not in q:return bridge.original_exit(path,project)
            view=bridge.effective(q,active=True);rec=view['tasks']['VERIFY-RUNTIME-PARITY']
            need(rec['status']=='RUNNING' and rec['lease'] is not None,'active_parity_required')
            value=view['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
            package=bridge.r.validate_current_profile_zip(view,value)
            return {**bridge.r.selected_exit_fields(view,value),'scope':'current-profile-v8',
                'raw_memory_parity':False,
                'host_memory_observation':self.ctl.observe(q,value['after']),
                'raw_memory_diff':value['after']['raw_diff'],'raw_difference_count':value['after']['raw_difference_count'],
                'raw_diff_sha256':value['after']['raw_diff_sha256'],'actor_attribution':'unknown',
                'package':package,'memory_mutation_authority':False}
        self.r.POSTBUILD_NATIVE_BRIDGE=self
        self.r.handler_argv=handler;self.r.load_queue=loader
        self.r.validate_queue_data=validator;self.r.current_profile_exit_gate=exitgate
        return self

    def publish(self,q,revision,pre_sha,*,check_metadata=True):
        self.ctl.require_execution()
        need(self.r.sha256_file(self.ctl.path)==pre_sha and q['revision']==revision,'atomic_revision_prestate')
        self.validate(q,check_metadata=check_metadata);q['revision']+=1;q['updated_at']=self.r.now()
        self.validate(q,check_metadata=check_metadata);self.r.atomic_write(self.ctl.path,q)
        return q

    def rebind(self,revision,pre_sha):
        self.ctl.require_execution()
        with self.r.locked(self.ctl.path):
            q=self.r.read_json(self.ctl.path)
            self.validate(q);need(q['revision']==revision and pre_sha==self.c['queue_pre_sha256'],'rebind_revision')
            candidate=self.ctl.rebind(q,pre_sha)
            candidate[FIELD]['native_frame']={'original_header':{k:copy.deepcopy(q[k]) for k in ('revision','updated_at','state','current_stage','counts')},
                'original_event_count':len(q['events']),'original_canonical_sha256':canonical(self.r,q),
                'original_failure_summary':copy.deepcopy(q.get('failure_summary')),
                'original_failure_summary_present':'failure_summary' in q,'active_attempt':None,'epoch_history':[]}
            self.r.append_event(candidate,'POSTBUILD_METADATA_REBOUND',None,'original failure preserved; new stable metadata epoch')
            return self.publish(candidate,revision,pre_sha)

    def fixed_environment(self):
        """Only independently Root-bound public deployment dependencies."""
        supplied=self.c.get('caller_environment_bindings')
        if supplied is None:return {}
        profile=self.r._v8_profile();source=profile.source_binding();binding=self.c['root_profile_context']
        manifest='00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
        digest=supplied.get('PAISHU_PACKAGE_SOURCE_SHA256') if isinstance(supplied,dict) else None
        self.r._sha_or_none(digest,'source manifest dependency SHA')
        need(isinstance(digest,str),'source_manifest_dependency_required')
        read_bound(self.ctl.project,manifest,digest)
        expected={'PYTHONPATH':str(self.ctl.project/'scripts'),
            'PAISHU_CURRENT_PROFILE_QUEUE':str(self.ctl.path),
            'PAISHU_CURRENT_PROFILE_PROJECT':str(self.ctl.project),
            'PAISHU_CURRENT_PROFILE_QUEUE_ID':self.c['queue_id'],
            'PAISHU_CURRENT_PROFILE_ENVELOPE':binding['envelope_relative_path'],
            'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256':binding['envelope_sha256'],
            'PAISHU_RIGHTS_SELECTION':source['path'],
            'PAISHU_RIGHTS_SELECTION_SHA256':source['sha256'],
            'PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only',
            'PAISHU_PACKAGE_SOURCE_SHA256':digest}
        need(supplied==expected,'fixed_caller_environment_binding')
        return expected

    def caller_dependency_repair(self, old, pre_sha):
        repair=self.c.get('caller_dependency_repair')
        if repair is None:return False
        need(isinstance(repair,dict) and set(repair)=={'approval_relative_path','approval_sha256',
            'previous_context_relative_path','previous_context_sha256'},'caller_repair_shape')
        for key in ('approval_relative_path','previous_context_relative_path'):
            need(repair[key].startswith('00_RUNTIME_GOVERNANCE/audits/') and
                 '/root-observations/' in repair[key],'caller_repair_root_path')
        previous=strict_json(read_bound(self.ctl.project,repair['previous_context_relative_path'],
            repair['previous_context_sha256'],private=True))
        need(sha(previous)==old['context_sha256'],'caller_repair_previous_context')
        environment=self.fixed_environment()
        need(environment and previous.get('caller_environment_bindings',{})!=environment,
             'caller_repair_no_new_dependency')
        failed=old['attempts'][-1];ce=failed['command_evidence']
        need(failed['task_id']=='VERIFY-RESTORE' and failed['status']=='FAILED'
             and failed['post_command_guard']=='matched' and ce['handler']=='verify-restored-runtime'
             and ce['exit_code']==1 and ce['argv']==['bash',str(self.ctl.project/'scripts/verify_restored_runtime.sh')],
             'caller_repair_failed_restore_required')
        approval=strict_json(read_bound(self.ctl.project,repair['approval_relative_path'],
            repair['approval_sha256'],private=True))
        expected={'schema_version':'paishu/root-postbuild-caller-dependency-repair-v1',
            'decision':'approved','scope':'fixed-restore-caller-dependency-repair',
            'queue_id':self.c['queue_id'],'queue_sha256':pre_sha,
            'previous_epoch_sha256':sha(old),'previous_context_sha256':repair['previous_context_sha256'],
            'failed_command_evidence_sha256':sha(ce),'corrected_environment_sha256':sha(environment),
            'host_memory_write_authorized':False,'source_current_write_authorized':False}
        need(approval==expected,'caller_repair_independent_approval')
        return True

    def release_source_document_pins(self):
        """Recheck exact governance dependencies before and after every attempt."""
        repair=self.c.get('release_source_applicability_repair')
        if repair is None:return
        need(isinstance(repair,dict) and set(repair)=={'approval_relative_path','approval_sha256',
            'previous_context_relative_path','previous_context_sha256'},'release_repair_shape')
        need(repair['approval_relative_path'].startswith('00_RUNTIME_GOVERNANCE/audits/')
             and '/root-observations/' in repair['approval_relative_path'],'release_repair_root_path')
        approval=strict_json(read_bound(self.ctl.project,repair['approval_relative_path'],
            repair['approval_sha256'],private=True))
        item=approval['invalidation']
        need(item['path']=='docs/memory/invalidations.jsonl','release_repair_invalidation_path')
        read_bound(self.ctl.project,item['path'],item['post_sha256'])
        read_bound(self.ctl.project,'docs/memory/evidence/index.jsonl',approval['source_index_sha256'])
        read_bound(self.ctl.project,item['receipt_relative_path'],item['receipt_sha256'])

    def release_source_applicability_repair(self, old, pre_sha):
        """One independently approved failed-Release source applicability repair."""
        repair=self.c.get('release_source_applicability_repair')
        if repair is None:return False
        need(isinstance(repair,dict) and set(repair)=={'approval_relative_path','approval_sha256',
            'previous_context_relative_path','previous_context_sha256'},'release_repair_shape')
        for key in ('approval_relative_path','previous_context_relative_path'):
            need(repair[key].startswith('00_RUNTIME_GOVERNANCE/audits/') and
                 '/root-observations/' in repair[key],'release_repair_root_path')
        previous=strict_json(read_bound(self.ctl.project,repair['previous_context_relative_path'],
            repair['previous_context_sha256'],private=True))
        need(sha(previous)==old['context_sha256'],'release_repair_previous_context')
        failed=old['attempts'][-1];ce=failed['command_evidence']
        need(len(old['attempts'])==5 and all(a['status']=='SUCCEEDED' for a in old['attempts'][:4])
             and failed['task_id']=='VERIFY-RELEASE' and failed['status']=='FAILED'
             and failed['post_command_guard']=='matched' and ce['handler']=='final-release-check'
             and ce['exit_code']==1 and ce['argv']==['bash',str(self.ctl.project/'scripts/final_release_check.sh'),
             '--package','PAISHU-Codex-Current'],'release_repair_failed_release_required')
        approval=strict_json(read_bound(self.ctl.project,repair['approval_relative_path'],
            repair['approval_sha256'],private=True))
        fields={'schema_version','decision','scope','queue_id','queue_sha256','previous_epoch_sha256',
            'previous_context_sha256','failed_command_evidence_sha256','old_release_source_sha256',
            'new_release_source_sha256','invalidation','source_index_sha256','current_post_hashes',
            'host_memory_write_authorized','source_current_write_authorized'}
        need(isinstance(approval,dict) and set(approval)==fields,'release_repair_approval_shape')
        item=approval['invalidation']
        need(isinstance(item,dict) and set(item)=={'path','pre_sha256','post_sha256','prefix_size',
            'appended_record_sha256','retired_source_sha256','receipt_relative_path','receipt_sha256'},'release_repair_invalidation_shape')
        need(item['path']=='docs/memory/invalidations.jsonl' and type(item['prefix_size']) is int
             and item['prefix_size']>0,'release_repair_invalidation_path')
        raw=read_bound(self.ctl.project,item['path'],item['post_sha256'])
        prefix=raw[:item['prefix_size']];suffix=raw[item['prefix_size']:]
        need(hashlib.sha256(prefix).hexdigest()==item['pre_sha256'] and prefix.endswith(b'\n')
             and suffix.endswith(b'\n') and suffix.count(b'\n')==1
             and hashlib.sha256(suffix).hexdigest()==item['appended_record_sha256'],
             'release_repair_append_only')
        record=strict_json(suffix)
        need(record.get('target_id')=='ev.2026-10-01.validator-inner-budget.001'
             and record.get('id')=='inv.2026-10-06.postbuild-validator-environment-source-applicability.001'
             and 'replacement_id' not in record and record.get('authority_scope')=='project'
             and record.get('freshness_status')=='historical-evidence','release_repair_retirement_scope')
        index=read_bound(self.ctl.project,'docs/memory/evidence/index.jsonl',approval['source_index_sha256'])
        target=[strict_json(line) for line in index.splitlines() if line.strip()]
        target=[row for row in target if row.get('id')==record['target_id']]
        need(len(target)==1 and target[0].get('source')=='scripts/validate_paishu_ceo_agent.py'
             and target[0].get('source_hash')=='sha256:'+item['retired_source_sha256']
             and item['retired_source_sha256']!=self.c['source_code_hashes']['scripts/validate_paishu_ceo_agent.py'],
             'release_repair_original_source_claim')
        receipt=strict_json(read_bound(self.ctl.project,item['receipt_relative_path'],item['receipt_sha256']))
        expected_receipt={'schema_version':'paishu/source-applicability-invalidation-receipt-v1',
            'target_relative_path':item['path'],'pre_sha256':item['pre_sha256'],'post_sha256':item['post_sha256'],
            'prefix_size':item['prefix_size'],'appended_record_sha256':item['appended_record_sha256'],
            'source_index_sha256':approval['source_index_sha256'],'retired_source_sha256':item['retired_source_sha256'],
            'original_evidence_record_unchanged':True}
        need(receipt==expected_receipt,'release_repair_actual_append_receipt')
        path='scripts/final_release_check.sh'
        need(self.current_upgrade is not None and previous['current_post_hashes']!=self.c['current_post_hashes']
             and previous['source_code_hashes'][path]!=self.c['source_code_hashes'][path],
             'release_repair_new_source_current_required')
        expected={'schema_version':'paishu/root-postbuild-release-source-applicability-repair-v1',
            'decision':'approved','scope':'fixed-release-source-applicability-repair','queue_id':self.c['queue_id'],
            'queue_sha256':pre_sha,'previous_epoch_sha256':sha(old),
            'previous_context_sha256':repair['previous_context_sha256'],
            'failed_command_evidence_sha256':sha(ce),
            'old_release_source_sha256':previous['source_code_hashes'][path],
            'new_release_source_sha256':self.c['source_code_hashes'][path],
            'invalidation':item,'source_index_sha256':approval['source_index_sha256'],
            'current_post_hashes':self.c['current_post_hashes'],
            'host_memory_write_authorized':False,'source_current_write_authorized':False}
        need(approval==expected,'release_repair_independent_approval')
        return True

    def renew(self, revision, pre_sha):
        """New Root-bound epoch; retain the complete prior extension as history.

        This operation never retries an attempt or edits its old result. Root's
        fresh context binds the current Queue SHA and every archived epoch.
        """
        self.ctl.require_execution()
        with self.r.locked(self.ctl.path):
            q=self.r.read_json(self.ctl.path)
            need(FIELD in q and q['revision']==revision
                 and revision==self.c.get('renewal_revision')
                 and pre_sha==self.r.sha256_file(self.ctl.path)
                 and pre_sha==self.c.get('renewal_queue_sha256'), 'renewal_prestate')
            old=copy.deepcopy(q[FIELD]);frame=old['native_frame']
            need('source_upgrade_parent' not in old, 'renewal_source_upgrade_parent_preserved')
            need(frame['active_attempt'] is None and sha(old)==self.c.get('previous_epoch_sha256'), 'renewal_previous_epoch')
            need(old['attempts'] and old['attempts'][-1]['status']=='FAILED', 'renewal_failed_epoch_required')
            history=copy.deepcopy(frame['epoch_history'])
            archived=copy.deepcopy(old);archived['native_frame'].pop('epoch_history')
            history.append(archived)
            need(len(history)<=2 and sha(history)==self.c.get('epoch_history_sha256'), 'renewal_history_binding')
            base=self.base(q)
            need(not (self.c.get('caller_dependency_repair') and self.c.get('release_source_applicability_repair')),'exclusive_repair_scope')
            if self.c.get('caller_dependency_repair') is not None:self.caller_dependency_repair(old,pre_sha)
            if self.c.get('release_source_applicability_repair') is not None:self.release_source_applicability_repair(old,pre_sha)
            candidate=self.ctl.rebind(base,self.c['queue_pre_sha256'])
            new=candidate[FIELD]
            need(new['settlement']['after'] != old['settlement']['after']
                 or new['settlement']['source_selection'] != old['settlement']['source_selection']
                 or new['settlement']['profile_binding'] != old['settlement']['profile_binding']
                 or self.caller_dependency_repair(old,pre_sha)
                 or self.release_source_applicability_repair(old,pre_sha), 'renewal_unchanged_epoch')
            new['native_frame']={**copy.deepcopy(frame),'epoch_history':history,'active_attempt':None}
            candidate=copy.deepcopy(q);candidate[FIELD]=new
            self.r.append_event(candidate,'POSTBUILD_METADATA_EPOCH_RENEWED',None,
                'complete previous failed epoch preserved; independent Root fresh pair')
            return self.publish(candidate,revision,pre_sha)

    def _idle_replacement_parent(self,q):
        """Validate a bounded immutable history, never historical mutation authority."""
        if self.c.get('lifecycle_parent') is not None:
            need('idle_replacement_parent' not in q[FIELD] and 'source_upgrade_parent' not in q[FIELD], 'lifecycle_parent_exclusive')
            return
        parent=q[FIELD].get('idle_replacement_parent')
        if parent is None:
            need(self.c.get('idle_replacement_parent_sha256') is None, 'idle_parent_required')
            need(self.c.get('package_host_observation_policy') is None, 'idle_policy_requires_parent')
            return
        fields={'schema_version','queue_archive_relative_path','queue_archive_sha256',
                'previous_context_relative_path','previous_context_sha256',
                'history_acceptance_relative_path','history_acceptance_sha256',
                'approval_relative_path','approval_sha256'}
        need(set(parent)==fields and parent['schema_version']=='paishu/postbuild-idle-parent-v1'
             and sha(parent)==self.c.get('idle_replacement_parent_sha256'), 'idle_parent_binding')
        need({k:v for k,v in parent.items() if k!='schema_version'}==self.c.get('idle_replacement'),'idle_parent_context')
        digest=parent['queue_archive_sha256']
        need(digest not in self._seen and len(self._seen)<8,'idle_history_cycle_or_depth')
        for key in ('queue_archive_relative_path','previous_context_relative_path','history_acceptance_relative_path','approval_relative_path'):
            need(parent[key].startswith('00_RUNTIME_GOVERNANCE/audits/') and '/root-observations/' in parent[key], 'idle_Root_path')
        def bound(path_key,hash_key):
            return strict_json(read_bound(self.ctl.project,parent[path_key],parent[hash_key],private=True))
        prior=bound('queue_archive_relative_path','queue_archive_sha256')
        previous=bound('previous_context_relative_path','previous_context_sha256')
        old=prior[FIELD]
        idle_eligible(prior)
        need(old['attempts']==[] and old['native_frame']['active_attempt'] is None
             and all(t.get('lease') is None for t in prior['tasks'].values()),'idle_zero_attempt_unleased')
        need(old['context_sha256']==sha(previous) and old['authorization_sha256']==previous['authorization_sha256'], 'idle_historical_context')
        historical=NativeBridge(self.r,previous,readonly_inspection=True,_archive=True,_seen=(*self._seen,digest))
        historical.validate(prior,check_metadata=False)
        base=historical.base(prior)
        need(canonical(self.r,base)==self.c['original_queue_canonical_sha256']
             and self.base(q)==base and q['tasks']==prior['tasks']
             and q['events'][:len(prior['events'])]==prior['events'], 'idle_native_history')
        need(previous['project_root']==self.c['project_root'] and previous['queue_id']==self.c['queue_id']
             and previous['queue_path']==self.c['queue_path'] and previous['definition_sha256']==self.c['definition_sha256'], 'idle_identity')
        acceptance=bound('history_acceptance_relative_path','history_acceptance_sha256')
        receipt_ref=acceptance.get('readonly_command_receipt',{})
        need(set(receipt_ref)=={'relative_path','sha256'},'idle_history_receipt_ref')
        receipt=strict_json(read_bound(self.ctl.project,receipt_ref['relative_path'],receipt_ref['sha256'],private=True))
        argv=receipt['argv'];expected_tail=['inspect','--root-context',str(self.ctl.project/parent['previous_context_relative_path']),
             '--root-context-sha256',parent['previous_context_sha256'],'--expected-revision',str(prior['revision']),
             '--expected-queue-sha256',digest]
        report=strict_json(receipt['stdout'].encode())
        need(argv[-len(expected_tail):]==expected_tail and receipt['exit_code']==0
             and receipt['queue_pre_sha256']==receipt['queue_post_sha256']==digest
             and receipt['context_sha256']==parent['previous_context_sha256']
             and receipt.get('Source_pins')==previous['source_code_hashes']
             and receipt['inspection_mutated_Queue'] is False and report['mutation_authority'] is False
             and report['active_attempt'] is None and report['revision']==prior['revision'], 'idle_actual_historical_inspection')
        expected_acceptance={'schema_version':'paishu/root-postbuild-idle-history-acceptance-v1','decision':'accepted',
            'queue_id':prior['queue_id'],'queue_revision':prior['revision'],'queue_raw_sha256':digest,
            'context_raw_sha256':parent['previous_context_sha256'],'native_base_sha256':canonical(self.r,base),
            'epoch_sha256':sha(old),'readonly_command_receipt':receipt_ref,'source_code_hashes':previous['source_code_hashes'],
            'live_code_hashes':previous['live_code_hashes'],'current_post_hashes':previous['current_post_hashes'],
            'readonly_result':report,'mutation_authority':False}
        need(acceptance==expected_acceptance,'idle_history_acceptance')
        approval=bound('approval_relative_path','approval_sha256')
        pair=q[FIELD]['settlement'];pair_refs=approval.get('fresh_pair_evidence',{})
        need(set(pair_refs)=={'before','after'},'idle_fresh_pair')
        refs=[]
        for side in ('before','after'):
            ref=pair_refs[side];need(set(ref)=={'relative_path','sha256'},'idle_pair_ref')
            recorded=self.r.validate_profile_snapshot(strict_json(read_bound(self.ctl.project,ref['relative_path'],ref['sha256'],private=True)))
            need(recorded==pair[side],'idle_pair_snapshot')
            refs.append(side+':'+ref['relative_path']+'#sha256:'+ref['sha256'])
        need(pair['before']==pair['after'] and pair['audit_evidence_refs']==refs
             and self.c['new_pair_evidence_refs']==refs
             and old['settlement']['after']['portable_entries']==pair['after']['portable_entries'],'idle_stable_canonical_pair')
        changed=self.c['source_code_hashes']!=previous['source_code_hashes'] or self.c['current_post_hashes']!=previous['current_post_hashes']
        if changed:need(self.current_upgrade is not None and self.c['source_epoch_changed'] is True
                       and self.c['source_code_hashes']!=previous['source_code_hashes']
                       and self.c['current_post_hashes']!=previous['current_post_hashes'],'idle_new_source_actual_current')
        need(self.c['evidence_directory']!=previous['evidence_directory'],'idle_new_evidence_directory')
        policy=self.c.get('package_host_observation_policy')
        need(policy is None or policy==PACKAGE_OBSERVATION_POLICY,'idle_observation_policy')
        expected={'schema_version':'paishu/root-postbuild-idle-replace-v1','decision':'approved',
            'scope':'idle-before-first-fixed-attempt','queue_id':prior['queue_id'],'queue_sha256':digest,'queue_revision':prior['revision'],
            'previous_context_sha256':parent['previous_context_sha256'],'previous_epoch_sha256':sha(old),
            'history_acceptance_sha256':parent['history_acceptance_sha256'],'native_base_sha256':canonical(self.r,base),
            'new_source_code_hashes':self.c['source_code_hashes'],'new_live_code_hashes':self.c['live_code_hashes'],
            'new_engine_sha256':self.c['engine_sha256'],'new_root_profile_sha256':self.c['root_profile_sha256'],
            'new_current_post_hashes':self.c['current_post_hashes'],'new_current_acceptance_sha256':self.c.get('new_current_acceptance_sha256'),
            'new_caller_environment_sha256':sha(self.c.get('caller_environment_bindings',{})),
            'fresh_pair_evidence':pair_refs,'old_snapshot_sha256':sha(old['settlement']['after']),
            'new_snapshot_sha256':sha(pair['after']),'stable_pair_sha256':sha({'before':pair['before'],'after':pair['after']}),
            'metadata_delta_sha256':sha(delta(old['settlement']['after'],pair['after'])),
            'package_host_observation_policy':policy,'new_evidence_directory':self.c['evidence_directory'],
            'new_fixed_six_success_inherited':False,'actor_attribution':'unknown',
            'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False,
            'issued_at':approval.get('issued_at'),'expires_at':approval.get('expires_at')}
        need(approval==expected,'idle_independent_approval')
        start=self.r.parse_time(approval['issued_at'],'idle issued');end=self.r.parse_time(approval['expires_at'],'idle expires')
        need(start<end and start<=self.r.parse_time(self.r.now(),'now'),'idle_historical_period')
        return approval

    def idle_replace_before_first(self,revision,pre_sha):
        self.ctl.require_execution();self.fixed_environment()
        with self.r.locked(self.ctl.path):
            q=self.r.read_json(self.ctl.path)
            need(q['revision']==revision and self.r.sha256_file(self.ctl.path)==pre_sha,'idle_prestate')
            idle_eligible(q)
            old=q.get(FIELD);need(old is not None and old['attempts']==[] and old['native_frame']['active_attempt'] is None
                 and all(t.get('lease') is None for t in q['tasks'].values()),'idle_zero_attempt_unleased')
            parent={'schema_version':'paishu/postbuild-idle-parent-v1',**self.c['idle_replacement']}
            need(parent['queue_archive_sha256']==pre_sha,'idle_raw_CAS')
            candidate_base=self.base(q);transformed=self.ctl.rebind(candidate_base,self.c['queue_pre_sha256'])
            new=transformed[FIELD];new['native_frame']=copy.deepcopy(old['native_frame']);new['idle_replacement_parent']=parent
            candidate=copy.deepcopy(q);candidate[FIELD]=new
            approval=self._idle_replacement_parent(candidate)
            need(self.r.parse_time(self.r.now(),'now')<self.r.parse_time(approval['expires_at'],'idle expiry'),'idle_approval_expired')
            self.validate(candidate);need(new['attempts']==[],'idle_no_success_inheritance')
            self.r.append_event(candidate,'POSTBUILD_IDLE_REPLACED',None,'complete idle history sealed; fresh package-only phase')
            return self.publish(candidate,revision,pre_sha)

    def _source_upgrade_parent(self, q):
        parent = q[FIELD].get('source_upgrade_parent')
        if parent is None:
            need(self.c.get('source_upgrade_parent_sha256') is None, 'source_upgrade_parent_required')
            return
        need(isinstance(parent, dict) and set(parent) == {'schema_version','epoch',
             'previous_context_relative_path','previous_context_sha256','approval_relative_path','approval_sha256'}
             and parent['schema_version'] == 'paishu/postbuild-source-upgrade-parent-v1'
             and sha(parent) == self.c.get('source_upgrade_parent_sha256'), 'source_upgrade_parent_binding')
        binding = self.c.get('source_upgrade_rebind')
        need(isinstance(binding, dict) and set(binding) == {'previous_context_relative_path',
             'previous_context_sha256','approval_relative_path','approval_sha256'}
             and all(parent[key] == binding[key] for key in binding), 'source_upgrade_binding')
        for key in ('previous_context_relative_path','approval_relative_path'):
            need(binding[key].startswith('00_RUNTIME_GOVERNANCE/audits/')
                 and '/root-observations/' in binding[key], 'source_upgrade_Root_path')
        previous = strict_json(read_bound(self.ctl.project, binding['previous_context_relative_path'],
                                         binding['previous_context_sha256'], private=True))
        old = parent['epoch']
        need(isinstance(old, dict) and set(old) == {'schema_version','context_sha256','authorization_sha256',
             'original_tasks_sha256','original_events','original_failure','old_settlement_sha256',
             'settlement','old_new_delta','actor_attribution','attempts','native_frame'},
             'source_upgrade_single_parent')
        need(old['context_sha256'] == sha(previous)
             and old['authorization_sha256'] == previous['authorization_sha256'], 'source_upgrade_previous_context')
        old_auth = strict_json(read_bound(self.ctl.project, previous['authorization_relative_path'],
                                         previous['authorization_sha256'], private=True))
        expected_auth = {'schema_version':'paishu/root-postbuild-verify-resume-v1','decision':'approved',
             'scope':'postbuild-fixed-verify-only','context_sha256':sha({k:v for k,v in previous.items()
                                                                    if k != 'authorization_sha256'}),
             'host_memory_write_authorized':False,'source_current_write_authorized':False,
             'public_distribution_authorized':False,'issued_at':old_auth.get('issued_at'),
             'expires_at':old_auth.get('expires_at')}
        need(old_auth == expected_auth, 'source_upgrade_historical_authority')
        start=self.r.parse_time(old_auth['issued_at'],'historical issued')
        end=self.r.parse_time(old_auth['expires_at'],'historical expires')
        need(start < end and start <= self.r.parse_time(self.r.now(),'now'), 'source_upgrade_historical_period')
        need(old['native_frame']['active_attempt'] is None and len(old['attempts']) == len(TASKS)
             and all(row['task_id'] == task and row['status'] == 'SUCCEEDED'
                     and row['binding_sha256'] == sha(old['settlement'])
                     for row,task in zip(old['attempts'],TASKS)), 'source_upgrade_complete_unleased')
        history = old['native_frame']['epoch_history']
        need(isinstance(history,list) and len(history) <= 2
             and sha(history) == previous.get('epoch_history_sha256',sha([]))
             and history == q[FIELD]['native_frame']['epoch_history'], 'source_upgrade_failed_history_binding')
        base = self.base(q)
        need(old['original_tasks_sha256'] == sha(base['tasks'])
             and old['original_failure'] == base['tasks'][TASKS[0]]
             and old['original_events'] == base['events']
             and old['native_frame']['original_canonical_sha256'] == canonical(self.r,base)
             and old['actor_attribution'] == 'unknown', 'source_upgrade_historical_native_binding')
        need(previous['project_root'] == self.c['project_root'] and previous['queue_id'] == self.c['queue_id']
             and previous['queue_path'] == self.c['queue_path']
             and previous['definition_sha256'] == self.c['definition_sha256']
             and previous['original_queue_canonical_sha256'] == self.c['original_queue_canonical_sha256'],
             'source_upgrade_identity')
        for row in old['attempts']:
            self.r.validate_result(row['result'],row['task_id'],base['tasks'][row['task_id']],base)
            need(row['result']['outcome'] == 'SUCCEEDED', 'source_upgrade_old_result')
        self.r.validate_profile_snapshot(old['settlement']['before'])
        self.r.validate_profile_snapshot(old['settlement']['after'])
        active_pair = q[FIELD]['settlement']
        need(old['settlement']['before'] == old['settlement']['after']
             and active_pair['before'] == active_pair['after'], 'source_upgrade_unstable_memory_pair')
        need(old['settlement']['after']['portable_entries'] == active_pair['after']['portable_entries'],
             'source_upgrade_canonical_memory_drift')
        need(self.c['evidence_directory'] != previous['evidence_directory'],
             'source_upgrade_new_evidence_directory_required')
        need(self.current_upgrade is not None and self.c['source_epoch_changed'] is True
             and self.c['source_code_hashes'] != previous['source_code_hashes']
             and self.c['current_post_hashes'] != previous['current_post_hashes'], 'source_upgrade_new_source_build_required')
        approval = strict_json(read_bound(self.ctl.project,binding['approval_relative_path'],
                                         binding['approval_sha256'],private=True))
        memory_binding = approval.get('memory_snapshot_rebind')
        need(isinstance(memory_binding, dict), 'source_upgrade_memory_delta_approval_required')
        pair_refs = memory_binding.get('fresh_pair_evidence')
        need(isinstance(pair_refs, dict) and set(pair_refs) == {'before','after'},
             'source_upgrade_fresh_pair_binding')
        expected_refs = []
        for side in ('before','after'):
            ref = pair_refs[side]
            need(isinstance(ref, dict) and set(ref) == {'relative_path','sha256'}
                 and ref['relative_path'].startswith('00_RUNTIME_GOVERNANCE/audits/')
                 and '/root-observations/' in ref['relative_path'], 'source_upgrade_fresh_pair_path')
            raw = read_bound(self.ctl.project, ref['relative_path'], ref['sha256'], private=True)
            recorded = self.r.validate_profile_snapshot(strict_json(raw))
            need(recorded == active_pair[side], 'source_upgrade_fresh_pair_snapshot_drift')
            expected_refs.append(side + ':' + ref['relative_path'] + '#sha256:' + ref['sha256'])
        need(self.c['new_pair_evidence_refs'] == expected_refs
             and active_pair['audit_evidence_refs'] == expected_refs, 'source_upgrade_fresh_pair_refs')
        change = delta(old['settlement']['after'], active_pair['after'])
        expected_memory = {'old_snapshot_sha256':sha(old['settlement']['after']),
             'new_snapshot_sha256':sha(active_pair['after']),
             'stable_pair_sha256':sha({'before':active_pair['before'],'after':active_pair['after']}),
             'metadata_delta_sha256':sha(change),
             'observed_metadata_changes':bool(change['portable_entries'] or change['live_entries']),
             'actor_attribution':'unknown','portable_memory_unchanged':True,
             'host_memory_write_authorized':False,'canonical_memory_write_authorized':False,
             'fresh_pair_evidence':pair_refs}
        need(memory_binding == expected_memory, 'source_upgrade_memory_delta_approval')
        expected = {'schema_version':'paishu/root-postbuild-source-upgrade-rebind-v2','decision':'approved',
             'scope':'one-source-upgrade-new-fixed-six','queue_id':self.c['queue_id'],
             'issued_at':approval.get('issued_at'),'expires_at':approval.get('expires_at'),
             'queue_sha256':approval.get('queue_sha256'),'queue_revision':approval.get('queue_revision'),
             'previous_epoch_sha256':sha(old),'previous_context_sha256':binding['previous_context_sha256'],
             'successful_attempts_sha256':sha(old['attempts']),'failed_history_sha256':sha(history),
             'new_source_code_hashes':self.c['source_code_hashes'],'new_live_code_hashes':self.c['live_code_hashes'],
             'new_engine_sha256':self.c['engine_sha256'],'new_root_profile_sha256':self.c['root_profile_sha256'],
             'new_caller_environment_sha256':sha(self.c.get('caller_environment_bindings',{})),
             'memory_snapshot_rebind':expected_memory,'new_evidence_directory':self.c['evidence_directory'],
             'new_current_post_hashes':self.c['current_post_hashes'],
             'new_current_acceptance_sha256':self.c['new_current_acceptance_sha256'],
             'historical_success_only':True,'new_fixed_six_success_inherited':False,
             'host_memory_write_authorized':False,'source_current_write_authorized':False,
             'public_distribution_authorized':False}
        need(approval == expected and type(approval['queue_revision']) is int
             and approval['queue_revision'] >= 0, 'source_upgrade_independent_approval')
        self.r._sha_or_none(approval['queue_sha256'],'source upgrade Queue SHA')
        issued=self.r.parse_time(approval['issued_at'],'source upgrade issued')
        expires=self.r.parse_time(approval['expires_at'],'source upgrade expires')
        need(issued < expires and issued <= self.r.parse_time(self.r.now(),'now'), 'source_upgrade_proof_period')
        return approval

    def source_upgrade_rebind(self, revision, pre_sha):
        """Seal one successful parent; run all fixed checks under new Source."""
        self.ctl.require_execution()
        need(self.c.get('idle_replacement_parent_sha256') is None,'source_upgrade_single_parent')
        need(not {'caller_dependency_repair','release_source_applicability_repair',
                  'previous_epoch_sha256','renewal_revision','renewal_queue_sha256'} & set(self.c),
             'source_upgrade_active_historical_repair_refused')
        need(self.current_upgrade is not None, 'source_upgrade_new_build_acceptance_required')
        self.fixed_environment()
        binding = self.c.get('source_upgrade_rebind')
        need(isinstance(binding,dict) and set(binding) == {'previous_context_relative_path',
             'previous_context_sha256','approval_relative_path','approval_sha256'}, 'source_upgrade_binding')
        with self.r.locked(self.ctl.path):
            q = self.r.read_json(self.ctl.path)
            need(q['revision'] == revision and pre_sha == self.r.sha256_file(self.ctl.path),
                 'source_upgrade_prestate')
            need(FIELD in q and 'source_upgrade_parent' not in q[FIELD] and 'idle_replacement_parent' not in q[FIELD], 'source_upgrade_single_parent')
            old = copy.deepcopy(q[FIELD])
            need(old['native_frame']['active_attempt'] is None
                 and all(t.get('lease') is None for t in q['tasks'].values()), 'source_upgrade_lease')
            parent = {'schema_version':'paishu/postbuild-source-upgrade-parent-v1','epoch':old,**binding}
            base = self.base(q)
            transformed = self.ctl.rebind(base,self.c['queue_pre_sha256'])
            new = transformed[FIELD]
            new['native_frame'] = copy.deepcopy(old['native_frame'])
            new['source_upgrade_parent'] = parent
            candidate = copy.deepcopy(q);candidate[FIELD] = new
            approval = self._source_upgrade_parent(candidate)
            need(approval['queue_sha256'] == pre_sha and approval['queue_revision'] == revision,
                 'source_upgrade_approval_prestate')
            need(self.r.parse_time(self.r.now(),'now') < self.r.parse_time(approval['expires_at'],'source upgrade expires'),
                 'source_upgrade_expired_approval')
            self.validate(candidate)
            need(new['attempts'] == [], 'source_upgrade_no_success_inheritance')
            self.r.append_event(candidate,'POSTBUILD_SOURCE_UPGRADE_PARENT_SEALED',None,
                                'historical success preserved; new Source requires all fixed checks')
            return self.publish(candidate,revision,pre_sha)

    def success_rebind(self, revision, pre_sha):
        """Renew exact Root authority without repeating completed commands.

        Source, Live, Current, metadata and profile pins remain identical. This
        cannot carry old success forward across a changed execution environment.
        """
        self.ctl.require_execution()
        binding = self.c.get('successful_epoch_rebind')
        need(isinstance(binding, dict) and set(binding) == {'approval_relative_path',
             'approval_sha256','previous_context_relative_path','previous_context_sha256'},
             'success_rebind_binding')
        for key in ('approval_relative_path','previous_context_relative_path'):
            need(binding[key].startswith('00_RUNTIME_GOVERNANCE/audits/')
                 and '/root-observations/' in binding[key], 'success_rebind_Root_path')
        previous = strict_json(read_bound(self.ctl.project, binding['previous_context_relative_path'],
                                         binding['previous_context_sha256'], private=True))
        approval = strict_json(read_bound(self.ctl.project, binding['approval_relative_path'],
                                         binding['approval_sha256'], private=True))
        with self.r.locked(self.ctl.path):
            q = self.r.read_json(self.ctl.path)
            need(q['revision'] == revision and pre_sha == self.r.sha256_file(self.ctl.path)
                 and approval.get('queue_revision') == revision and approval.get('queue_sha256') == pre_sha,
                 'success_rebind_prestate')
            need(FIELD in q, 'success_rebind_extension_required')
            old = q[FIELD]
            need(old['native_frame']['active_attempt'] is None and len(old['attempts']) == len(TASKS)
                 and all(row['task_id'] == task and row['status'] == 'SUCCEEDED'
                         for row, task in zip(old['attempts'], TASKS)), 'success_rebind_complete_unleased')
            need(old['context_sha256'] == sha(previous)
                 and old['authorization_sha256'] == previous['authorization_sha256'],
                 'success_rebind_previous_context')
            ignored = {'authorization_relative_path','authorization_sha256','successful_epoch_rebind'}
            need({k:v for k,v in previous.items() if k not in ignored}
                 == {k:v for k,v in self.c.items() if k not in ignored}
                 and self.c['authorization_sha256'] != previous['authorization_sha256'],
                 'success_rebind_context_delta')
            expected = {'schema_version':'paishu/root-postbuild-success-rebind-v1',
                'decision':'approved','scope':'completed-fixed-six-authorization-only',
                'queue_id':self.c['queue_id'],'queue_sha256':pre_sha,'queue_revision':revision,
                'previous_epoch_sha256':sha(old),
                'previous_context_sha256':binding['previous_context_sha256'],
                'successful_attempts_sha256':sha(old['attempts']),
                'historical_success_preserved':True,'host_memory_write_authorized':False,
                'source_current_write_authorized':False,'public_distribution_authorized':False}
            need(approval == expected, 'success_rebind_independent_approval')
            historical = NativeBridge(self.r, previous, readonly_inspection=True)
            historical.validate(q, check_metadata=True)
            candidate = copy.deepcopy(q)
            candidate[FIELD]['context_sha256'] = sha(self.c)
            candidate[FIELD]['authorization_sha256'] = self.c['authorization_sha256']
            self.r.append_event(candidate, 'POSTBUILD_SUCCESS_AUTHORITY_REBOUND', None,
                                'completed fixed attempts and failed epoch history preserved')
            return self.publish(candidate, revision, pre_sha)

    def start(self,task,revision,pre_sha):
        self.ctl.require_execution()
        with self.r.locked(self.ctl.path):
            q=self.load(self.ctl.path);f=q[FIELD];frame=f['native_frame'];need(frame['active_attempt'] is None,'active_attempt_exists')
            i=len(f['attempts']);need(i<len(TASKS) and task==TASKS[i],'fixed_task_order')
            need(not i or f['attempts'][-1]['status']=='SUCCEEDED','failed_predecessor')
            view=self.effective(q);record=view['tasks'][task]
            need(record['attempts']<record['definition']['max_attempts'],'attempt_budget')
            for dep in record['definition']['depends_on']:need(view['tasks'][dep]['status']=='SUCCEEDED','strict_dependency')
            frame['active_attempt']={'task_id':task,'attempt':q['tasks'][task]['attempts']+1,'worker':'ceo-primary-postbuild','claimed_at':self.r.now(),'token':secrets.token_hex(16),
                'expires_at':(self.r.parse_time(self.r.now(),'now')+self.r.dt.timedelta(seconds=record['definition']['timeout_seconds']+30)).isoformat()}
            if self.c.get('package_host_observation_policy') is not None:
                checkpoint=self.ctl.observe(q,f['settlement']['after'])
                frame['active_attempt']['metadata_checkpoint']=checkpoint['current_snapshot']
                frame['active_attempt']['metadata_checkpoint_observation']=checkpoint
            self.r.append_event(q,'POSTBUILD_VERIFY_ATTEMPT_STARTED',task,'new attempt; original native record immutable')
            return self.publish(q,revision,pre_sha)

    def _finish(self,task,revision,pre_sha,stdout,stderr,exit_code,producer,token,final_result=None):
        self.ctl.require_execution()
        with self.r.locked(self.ctl.path):
            q=self.r.read_json(self.ctl.path)
            need(q['revision']==revision and self.r.sha256_file(self.ctl.path)==pre_sha,'finish_exact_CAS')
            active=q[FIELD]['native_frame']['active_attempt']
            need(active is not None and active['task_id']==task and active['token']==token,'active_finish_scope')
            expired=self.r.parse_time(self.r.now(),'finish_now') >= self.r.parse_time(active['expires_at'],'active_expiry')
            if expired:need(type(exit_code) is int and 1<=exit_code<=255,'expired_success_refused')
            permit=None
            if type(exit_code) is int and 1<=exit_code<=255:
                receipt=self.ctl.evidence/(task+'-'+token+'.COMMAND.json')
                need(not receipt.is_symlink() and receipt.is_file() and receipt.stat().st_mode & 0o777==0o600
                     and strict_json(receipt.read_bytes())==producer,'expired_actual_COMMAND_required')
                permit=_EXPIRED_FAILED_SETTLEMENT.set({'queue_id':q['queue_id'],'active_sha256':sha(active)})
            try:return self._finish_record(task,revision,pre_sha,stdout,stderr,exit_code,producer,token,final_result)
            finally:
                if permit is not None:_EXPIRED_FAILED_SETTLEMENT.reset(permit)

    def _finish_record(self,task,revision,pre_sha,stdout,stderr,exit_code,producer,token,final_result=None):
        self.ctl.require_execution()
        q=self.r.read_json(self.ctl.path);self.validate(q,check_metadata=False)
        f=q[FIELD];active=f['native_frame']['active_attempt']
        observation = self.ctl.observe(q,f['settlement']['after'])
        metadata_matched = observation['package_guard_permitted']
        need(active is not None and active['task_id']==task and active['token']==token,'active_finish_scope')
        permitted_failure=(type(exit_code) is int and 1<=exit_code<=255 and _EXPIRED_FAILED_SETTLEMENT.get()=={'queue_id':q['queue_id'],'active_sha256':sha(active)})
        need(permitted_failure or self.r.parse_time(self.r.now(),'finish_now') < self.r.parse_time(active['expires_at'],'active_expiry'), 'expired_active_attempt')
        need(type(exit_code) is int and 0 <= exit_code <= 255, 'exit_code')
        expected_argv=self.r.handler_argv(self.effective(q,active=True,check_metadata=False),task,self.ctl.path) if task != TASKS[-1] else []
        need(producer['argv']==expected_argv and producer['exit_code']==exit_code, 'producer_invocation')
        for key,data in [('stdout',stdout),('stderr',stderr)]:
            target=Path(producer[key+'_path'])
            need(target.parent==self.ctl.evidence and target.is_file() and not target.is_symlink(), 'stdio_target')
            need(target.read_bytes()==data and producer[key+'_sha256']==hashlib.sha256(data).hexdigest(), 'stdio_hash')
        view=self.effective(q,active=True,check_metadata=False);rec=view['tasks'][task]
        outcome='SUCCEEDED' if exit_code==0 and metadata_matched else 'FAILED'
        if task==TASKS[-1]:
            need(isinstance(final_result,dict),'final_result')
            result=copy.deepcopy(final_result)
            if metadata_matched:
                self.aggregate(q);need(result['outcome']=='SUCCEEDED','final_outcome')
            else:
                result['outcome']='FAILED';result['redacted_summary']='Final status metadata guard failed; historical results preserved'
            result=self.r.validate_result(result,task,rec,view);evidence=None
        else:
            # Actual caller saves raw stdio before this validation/publication.
            argv=self.r.handler_argv(view,task,self.ctl.path)
            evidence={'handler':rec['definition']['handler'],'argv':argv,'exit_code':exit_code,
                'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),'stdout_sha256':hashlib.sha256(stdout).hexdigest(),'stderr_sha256':hashlib.sha256(stderr).hexdigest()}
            result={'schema_version':self.r.RESULT_SCHEMA,'task_id':task,'outcome':outcome,'redacted_summary':('Dedicated postbuild attempt finished' if metadata_matched else 'Post-command Host metadata drift; new Root epoch required'),
                'evidence_refs':['stdout-sha256:'+evidence['stdout_sha256'],'stderr-sha256:'+evidence['stderr_sha256']],
                'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
            self.r.validate_result(result,task,rec,view)
        f['attempts'].append({'task_id':task,'attempt':active['attempt'],'binding_sha256':sha(f['settlement']),
            'status':outcome,'result':result,'command_evidence':evidence,
            'post_command_guard':('package_append_observed' if metadata_matched and (observation['observed_drift'] or active.get('metadata_checkpoint_observation',{}).get('observed_drift')) else ('matched' if metadata_matched else 'metadata_drift')),
            'metadata_observation':observation,
            'pre_command_snapshot':copy.deepcopy(active.get('metadata_checkpoint',f['settlement']['after'])),
            'pre_command_observation':copy.deepcopy(active.get('metadata_checkpoint_observation'))})
        f['native_frame']['active_attempt']=None
        self.r.append_event(q,'POSTBUILD_VERIFY_ATTEMPT_SETTLED',task,'effective '+outcome+'; original native record preserved')
        return self.publish(q,revision,pre_sha,check_metadata=False)

    def inspect(self):
        q=self.r.read_json(self.ctl.path);self.validate(q,check_metadata=False)
        from postbuild_terminal_partial import TERMINAL
        if TERMINAL in q:
            return {'revision':q['revision'],'historical_state':'PARTIAL','current_stage':'CLOSEOUT',
                'authorization_current':self.ctl.authorization_current(),'mutation_authority':False,
                'terminal':True,'residual_findings':q[TERMINAL]['residual_findings'],
                'next_action':'Root-exact-continue-partial-only','global_accepted':False,'raw_memory_parity':False}
        if FIELD not in q:self.ctl._base(q)
        observation=self.ctl.observe(q,q[FIELD]['settlement']['after']) if FIELD in q else None
        matched = observation['current_snapshot']==q[FIELD]['settlement']['after'] if observation else None
        allowed = observation['package_guard_permitted'] if observation else None
        current = self.ctl.authorization_current()
        return {'revision':q['revision'],'historical_state':q['state'],'authorization_current':current,
                'historical_archive':self._archive,'physical_source_live_current_verified':not self._archive,
                'metadata_matches_epoch':matched,'package_guard_permitted':allowed,'host_memory_observation':observation,'active_attempt':q.get(FIELD,{}).get('native_frame',{}).get('active_attempt'),
                'active_attempt_expired':bool(q.get(FIELD,{}).get('native_frame',{}).get('active_attempt') and self.r.parse_time(self.r.now(),'now') >= self.r.parse_time(q[FIELD]['native_frame']['active_attempt']['expires_at'],'expiry')),
                'next_action':('Root-new-Source-Current-epoch-required' if self._archive else ('Root-exact-recover-expired-attempt-required' if q.get(FIELD,{}).get('native_frame',{}).get('active_attempt') and self.r.parse_time(self.r.now(),'now') >= self.r.parse_time(q[FIELD]['native_frame']['active_attempt']['expires_at'],'expiry') else ('Root-exact-new-authorization-required' if not current else
                               ('continue-fixed-attempt' if allowed else 'Root-exact-new-epoch-required')))),
                'mutation_authority':False}

    def aggregate(self,q):
        self.ctl.require_execution()
        view=self.effective(q)
        ids=('VERIFY-REGISTRY-DISCOVERY','VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE')
        statuses={t:view['tasks'].get(t,{}).get('status') for t in ids}
        need(all(v=='SUCCEEDED' for v in statuses.values()),'effective_seven_incomplete')
        return {'effective_required7':statuses,'historical_parity_status':q['tasks']['VERIFY-RUNTIME-PARITY']['status'],
            'raw_memory_parity':False,'global_accepted':False,
            'host_memory_observation':self.ctl.observe(q,q[FIELD]['settlement']['after']),
            'view_next_stage':view['current_stage'],'view_ready':[t for t,r in view['tasks'].items() if r['status']=='READY']}


    def execute(self,task,revision,pre_sha,child_environment=None):
        self.ctl.require_execution()
        # Validate independent child authority before publishing an active lease.
        need(isinstance(child_environment, dict), 'child_context_required')
        context_path = child_environment.get('PAISHU_POSTBUILD_ROOT_CONTEXT')
        context_sha = child_environment.get('PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256')
        need(isinstance(context_path, str) and isinstance(context_sha, str), 'child_context_pair')
        cp = Path(context_path)
        need(cp.is_absolute() and cp.resolve() == cp and not cp.is_symlink()
             and cp.is_relative_to(self.ctl.project / '00_RUNTIME_GOVERNANCE/audits')
             and cp.parent.name == 'root-observations'
             and cp.stat().st_mode & 0o777 == 0o600, 'child_context_path')
        raw = cp.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == context_sha
             and strict_json(raw) == self.c, 'child_context_binding')
        fixed_environment=self.fixed_environment()
        started=self.start(task,revision,pre_sha)
        started_sha=self.r.sha256_bytes(self.r.canonical_json(started))
        need(self.r.sha256_file(self.ctl.path)==started_sha,'started_queue_prestate')
        active=started[FIELD]['native_frame']['active_attempt']
        view=self.effective(started,active=True)
        if task==TASKS[-1]:
            aggregate=self.aggregate(started)
            result={'schema_version':self.r.RESULT_SCHEMA,'task_id':task,'outcome':'SUCCEEDED',
                'redacted_summary':'New effective required seven gates passed; original failure preserved',
                'evidence_refs':['effective-required-seven:'+sha(aggregate)],'sensitive_data_included':False,
                'raw_session_content_included':False,'runtime_mutation':False}
            argv=[];out=b'';err=b'';code=0;exception_class=None
        else:
            argv=self.r.handler_argv(view,task,self.ctl.path)
            self.r.preflight_handler_argv(view,task,argv,self.ctl.path)
            # child env only contains the independently approved immutable Root
            # context path/hash and ordinary supported SDK environment.
            exception_class=None
            try:
                child_environment=dict(child_environment);child_environment.update(fixed_environment);child_environment['PAISHU_POSTBUILD_CONSUMER_VIEW']='effective-active'
                completed=subprocess.run(argv,cwd=str(self.ctl.project),env=child_environment,
                    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    timeout=view['tasks'][task]['definition']['timeout_seconds'],check=False)
                out,err,code=completed.stdout,completed.stderr,completed.returncode
                if code < 0:
                    exception_class='signal';code=128+min(-code,127)
            except subprocess.TimeoutExpired as exc:
                out=exc.stdout or b'';err=exc.stderr or b'';code=124;exception_class='TimeoutExpired'
            except OSError as exc:
                out=b'';err=b'';code=127;exception_class=type(exc).__name__
            result=None
        label=task+'-'+active['token']
        producer={'argv':argv,'exit_code':code,'redacted_exception_class':exception_class}
        for key,data in [('stdout',out),('stderr',err)]:
            target=self.ctl.evidence/(label+'.'+key)
            with target.open('xb') as stream:stream.write(data)
            target.chmod(0o600)
            producer[key+'_path']=str(target);producer[key+'_sha256']=hashlib.sha256(data).hexdigest()
        # Persist command receipt before parse/validation or Queue publication.
        receipt=self.ctl.evidence/(label+'.COMMAND.json')
        with receipt.open('x') as stream:json.dump(producer,stream,sort_keys=True)
        receipt.chmod(0o600)
        return self._finish(task,started['revision'],started_sha,out,err,code,producer,active['token'],result)


RECOVERY_SCHEMA='paishu/root-expired-postbuild-attempt-recovery-v1'
RECOVERY_FIELDS={'schema_version','decision','scope','issued_at','expires_at','project_root',
 'queue_id','queue_path','queue_revision','queue_sha256','queue_archive','previous_context',
 'command','active_attempt_sha256','source_code_hashes','live_code_hashes','engine_sha256',
 'current_post_hashes','fresh_pair','host_memory_write_authorized','source_current_write_authorized',
 'public_distribution_authorized','raw_memory_parity','global_accepted'}

def recover_expired_from_file(runtime,path,digest):
    """Fresh exact Root authority closes only a persisted nonzero failed command.

    Old expired credentials are historical evidence. Current Source/Live patches
    and unchanged old Current bytes are independently pinned by this operation;
    this produces no package acceptance and grants no retry authority.
    """
    from postbuild_terminal_partial import reference,read_pair
    p=Path(path)
    need(p.is_absolute() and p.resolve()==p and p.parent.name=='root-observations'
         and not p.is_symlink() and p.stat().st_mode & 0o777==0o600,'recovery_context_path')
    raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==digest,'recovery_context_sha')
    c=strict_json(raw);need(set(c)==RECOVERY_FIELDS and c['schema_version']==RECOVERY_SCHEMA
         and c['decision']=='approved' and c['scope']=='recover-expired-attempt','recovery_context_shape')
    project=Path(c['project_root']);qpath=Path(c['queue_path'])
    need(p.is_relative_to(project/'00_RUNTIME_GOVERNANCE/audits') and qpath.parent==project/'00_RUNTIME_GOVERNANCE/queues',
         'recovery_exact_paths')
    need(all(c[k] is False for k in ('host_memory_write_authorized','source_current_write_authorized',
         'public_distribution_authorized','raw_memory_parity','global_accepted')),'recovery_authority_boundary')
    def current_authority():
        start=runtime.parse_time(c['issued_at'],'recovery issued');end=runtime.parse_time(c['expires_at'],'recovery expiry')
        need(start.microsecond==end.microsecond==0 and start<=runtime.parse_time(runtime.now(),'now')<end,'recovery_expired_authority')
        need(hashlib.sha256(p.read_bytes()).hexdigest()==digest,'recovery_context_drift')
    previous=reference(project,c['previous_context'])
    need(previous['queue_id']==c['queue_id'] and previous['queue_path']==str(qpath),'recovery_previous_identity')
    original=reference(project,c['queue_archive'])
    need(c['queue_archive']['sha256']==c['queue_sha256'],'recovery_raw_archive')
    bridge=NativeBridge(runtime,previous,readonly_inspection=True,_archive=True)
    # Source changes are strictly the installed recovery patch, never arbitrary
    # transitive parts or handler/source-policy changes.
    permitted={'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'+n for n in
         ('postbuild_resume_bridge.py','postbuild_resume_cli.py','postbuild_terminal_partial.py','task_queue.py')}
    permitted.update({'portable-runtime/.codex/agents/paishu-ceo-agent/'+n for n in
          ('tests/test_postbuild_terminal_partial.py','contracts/status-audit-remediate-queue.md')})
    need(set(c['source_code_hashes'])==set(previous['source_code_hashes'])
         and set(c['live_code_hashes'])==set(previous['live_code_hashes'])
         and c['current_post_hashes']==previous['current_post_hashes'],'recovery_exact_pin_sets')
    need({rel for rel,v in c['source_code_hashes'].items() if v!=previous['source_code_hashes'][rel]}<=permitted,
         'recovery_unapproved_source_delta')
    def physical_pins():
        current_authority();need(runtime.engine_sha256()==c['engine_sha256'],'recovery_engine_pin')
        for rel,value in c['source_code_hashes'].items():read_bound(project,rel,value)
        for rel,value in c['live_code_hashes'].items():
            need(set(value)=={'source_relative','sha256'} and value['source_relative']==previous['live_code_hashes'][rel]['source_relative']
                 and value['sha256']==c['source_code_hashes'][value['source_relative']],'recovery_live_binding')
            read_bound(Path(previous['live_projection_root']),rel,value['sha256'])
        for target,value in c['current_post_hashes'].items():read_bound(project,Path(target).relative_to(project).as_posix(),value)
    with runtime.locked(qpath):
        physical_pins();q=runtime.read_json(qpath)
        need(q==original and q['revision']==c['queue_revision'] and q['queue_id']==c['queue_id']
             and runtime.sha256_file(qpath)==c['queue_sha256'],'recovery_exact_CAS')
        bridge.validate(q,check_metadata=False)
        f=q[FIELD];active=f['native_frame']['active_attempt']
        need(active is not None and sha(active)==c['active_attempt_sha256'],'recovery_exact_active')
        need(runtime.parse_time(runtime.now(),'now')>=runtime.parse_time(active['expires_at'],'expiry'), 'recovery_live_lease_refused')
        task=active['task_id'];need(task in TASKS[:-1],'recovery_nonaggregate_failed_command')
        command_path=project/c['command']['relative_path']
        need(command_path.parent==bridge.ctl.evidence and command_path.name==task+'-'+active['token']+'.COMMAND.json',
             'recovery_COMMAND_token_path')
        producer=reference(project,c['command']);code=producer['exit_code']
        need(type(code) is int and 1<=code<=255,'recovery_success_receipt_refused')
        # Historical argv/result shape only; never install expired authority or call execution view.
        view=bridge.ctl.view_for_validation(q,len(f['attempts']))
        argv=bridge.ctl.validation_argv(view,task)
        need(producer['argv']==argv,'recovery_actual_argv')
        streams={}
        for key in ('stdout','stderr'):
            target=Path(producer[key+'_path'])
            need(target.parent==bridge.ctl.evidence and target.name==task+'-'+active['token']+'.'+key
                 and target.is_file() and not target.is_symlink() and target.stat().st_mode & 0o777==0o600,'recovery_stdio_scope')
            streams[key]=target.read_bytes();need(hashlib.sha256(streams[key]).hexdigest()==producer[key+'_sha256'],'recovery_stdio_hash')
        pair=read_pair(runtime,project,c['fresh_pair'])
        need(bridge.ctl.snapshot(q)==pair,'recovery_fresh_snapshot_drift')
        observation=bridge.ctl.observe(q,f['settlement']['after'])
        rec=view['tasks'][task]
        evidence={'handler':rec['definition']['handler'],'argv':argv,'exit_code':code,
            'stdout_bytes':len(streams['stdout']),'stderr_bytes':len(streams['stderr']),
            'stdout_sha256':producer['stdout_sha256'],'stderr_sha256':producer['stderr_sha256']}
        result={'schema_version':runtime.RESULT_SCHEMA,'task_id':task,'outcome':'FAILED',
            'redacted_summary':'Expired active attempt settled FAILED from immutable actual nonzero COMMAND; Root recovery grants no retry',
            'evidence_refs':['recovery-context-sha256:'+digest,'actual-command-sha256:'+c['command']['sha256'],
                 'stdout-sha256:'+producer['stdout_sha256'],'stderr-sha256:'+producer['stderr_sha256']],
            'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
        runtime.validate_result(result,task,rec,view)
        candidate=copy.deepcopy(q);cf=candidate[FIELD]
        cf['attempts'].append({'task_id':task,'attempt':active['attempt'],'binding_sha256':sha(f['settlement']),
             'status':'FAILED','result':result,'command_evidence':evidence,
             'post_command_guard':('package_append_observed' if observation['package_guard_permitted'] and
                 (observation['observed_drift'] or active.get('metadata_checkpoint_observation',{}).get('observed_drift'))
                 else ('matched' if observation['package_guard_permitted'] else 'metadata_drift')),
             'metadata_observation':observation,'pre_command_snapshot':copy.deepcopy(active.get('metadata_checkpoint',f['settlement']['after'])),
             'pre_command_observation':copy.deepcopy(active.get('metadata_checkpoint_observation'))})
        cf['native_frame']['active_attempt']=None
        runtime.append_event(candidate,'POSTBUILD_EXPIRED_ATTEMPT_RECOVERED',task,'FAILED only; immutable actual receipt; Root exact CAS')
        candidate['revision']+=1;candidate['updated_at']=runtime.now()
        bridge.validate(candidate,check_metadata=False)
        need(candidate['tasks']==q['tasks'] and candidate['counts']==q['counts']
             and candidate['events'][:len(q['events'])]==q['events'],'recovery_native_history_preserved')
        physical_pins();need(runtime.sha256_file(qpath)==c['queue_sha256'] and bridge.ctl.snapshot(q)==pair,'recovery_publication_drift')
        current_authority();need(runtime.sha256_file(qpath)==c['queue_sha256'],'recovery_final_CAS')
        runtime.atomic_write(qpath,candidate)
        return candidate,{'queue_id':q['queue_id'],'revision':candidate['revision'],'queue_sha256':runtime.sha256_file(qpath),
            'active_attempt':None,'settled_task_id':task,'settled_status':'FAILED','actual_exit_code':code,
            'previous_context_raw_sha256':c['previous_context']['sha256'],'recovery_context_sha256':digest,
            'actual_command_ref':c['command'],'source_changed_old_Current_stale':c['source_code_hashes']!=previous['source_code_hashes'],
            'package_accepted':False,'mutation_authority':False,'global_accepted':False,'raw_memory_parity':False}
