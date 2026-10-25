"""Exact postbuild metadata rebind and append-only VERIFY attempts.

Candidate only. The trusted controller is supplied by the Root/Host caller,
never constructed from Queue content. Original SDK validation is retained.
"""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import subprocess
from current_profile_v8 import read_bound, strict_json, CurrentProfileV8

FIELD = 'postbuild_resume'
SCHEMA = 'paishu/postbuild-verify-resume-v1'
AUTH_SCHEMA = 'paishu/root-postbuild-verify-resume-v1'
SETTLEMENT = 'VERIFY-POST-FRESH-MEMORY-SETTLEMENT'
BUILD = 'VERIFY-BUILD-CURRENT-PACKAGE'
TASKS = ('VERIFY-RUNTIME-PARITY', 'VERIFY-RESTORE', 'VERIFY-PACKAGE-FRESHNESS',
         'VERIFY-CHECKSUM', 'VERIFY-RELEASE', 'VERIFY-FINAL-STATUS')
HANDLERS = ('audit-portable-runtime', 'verify-restored-runtime', 'audit-current-package-freshness',
            'verify-current-checksum', 'final-release-check', None)

def packed(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode()

def sha(value):
    return hashlib.sha256(packed(value)).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError('postbuild_' + message)


def delta(old, new):
    result = {}
    for side in ('portable_entries', 'live_entries'):
        a = {r['path']: r for r in old[side]}
        b = {r['path']: r for r in new[side]}
        result[side] = [{'path': p, 'before': a.get(p), 'after': b.get(p)}
                        for p in sorted(set(a) | set(b)) if a.get(p) != b.get(p)]
    return result


PACKAGE_OBSERVATION_POLICY = {
    'schema_version':'paishu/package-host-append-observation-v1',
    'scope':'current-package-only', 'append_root':'extensions/skysight/resources/',
    'host_memory_payload':'excluded', 'actor_attribution':'unknown',
    'raw_memory_acceptance':False, 'global_accepted':False}

def metadata_observation(runtime, baseline, current, policy=None):
    """Always validate full inventories and raw bytes; explicit package scope only."""
    runtime.validate_profile_snapshot(baseline); runtime.validate_profile_snapshot(current)
    change = delta(baseline, current)
    matched = baseline == current
    allowed = matched
    if policy is not None:
        need(policy == PACKAGE_OBSERVATION_POLICY, 'package_observation_policy')
        allowed = (baseline['portable_entries'] == current['portable_entries']
            and all(row['before'] is None and row['after']['kind'] == 'file'
                    and row['path'].startswith(policy['append_root'])
                    and not runtime.protected_memory_path(row['path'])
                    for row in change['live_entries']))
    need(current['raw_memory_parity'] is False, 'rawparity_upgrade')
    return {'schema_version':'paishu/package-host-observation-v1',
        'baseline_snapshot_sha256':sha(baseline), 'current_snapshot':copy.deepcopy(current),
        'delta':change, 'observed_drift':not matched, 'package_guard_permitted':allowed,
        'actor_attribution':'unknown', 'raw_memory_parity':False, 'global_accepted':False,
        'memory_settlement_accepted':False}

class PostbuildResume:
    """Caller-owned context and metadata transport are separate trust inputs.

    context is a frozen Root plan: project/queue path and ID, revision/preSHA,
    Root profile envelope SHA, exact task definition hashes, Source/Live code
    pins, six post-build bytes, authorization relative path and SHA, and the
    SDK candidate engine SHA. production sampler is the existing SDK current_profile_memory_snapshot.
    It returns hashes/names/modes/sizes; no bodies are retained or externalized.
    """
    def __init__(self, runtime, context, *, readonly_inspection=False, _archive=False):
        self.r = runtime
        need(type(readonly_inspection) is bool, "readonly_mode")
        self.readonly_inspection = readonly_inspection
        self._archive = _archive
        need(not _archive or readonly_inspection, 'archive_execution_refused')
        self.c = copy.deepcopy(context)
        self.metadata = runtime.current_profile_memory_snapshot
        self.project = Path(context['project_root'])
        self.path = Path(context['queue_path'])
        self.evidence = Path(context['evidence_directory'])
        need(self.evidence.is_absolute() and self.evidence.resolve() == self.evidence
             and self.evidence.is_relative_to(self.project / '00_RUNTIME_GOVERNANCE/audits')
             and self.evidence.is_dir() and not self.evidence.is_symlink(), 'evidence_directory')
        need(self.project.is_absolute() and self.project.resolve() == self.project,
             'project_path')
        need(self.path.parent == self.project / '00_RUNTIME_GOVERNANCE/queues'
             and self.path.resolve() == self.path and self.path.suffix == '.json', 'queue_path')
        need(tuple(context['tasks']) == TASKS, 'task_family')
        need(set(context['definition_sha256']) == set(TASKS), 'definition_pins')
        need(set(context['current_post_hashes']) == set(runtime._current_exact_six(
             {'project_root': str(self.project)})), 'current_six')
        need(context['metadata_transport'] == 'host-supported-metadata-only', 'metadata_transport')
        need(context['source_code_hashes'] and context['live_code_hashes'], 'source_live_pins')
        need({'scripts/audit_portable_runtime.py', 'scripts/audit_asset_pack_freshness.py',
              'scripts/verify_colleague_pack_checksum.sh', 'scripts/final_release_check.sh'}
             <= set(context['source_code_hashes']), 'handler_source_pins')
        for relative in context['source_code_hashes']:
            need(relative.startswith(('scripts/', 'portable-runtime/.codex/agents/')),
                 'source_pin_scope')
        need(context['authorization_relative_path'].startswith('00_RUNTIME_GOVERNANCE/audits/')
             and '/root-observations/' in context['authorization_relative_path'], 'root_authorization_path')
        self.authorization = strict_json(read_bound(self.project,
            context['authorization_relative_path'], context['authorization_sha256'], private=True))
        expected = {'schema_version': AUTH_SCHEMA, 'decision': 'approved',
                    'scope': 'postbuild-fixed-verify-only',
                    'context_sha256': sha({k: v for k, v in context.items()
                                           if k != 'authorization_sha256'}),
                    'host_memory_write_authorized': False,
                    'source_current_write_authorized': False,
                    'public_distribution_authorized': False,
                    'issued_at': self.authorization.get('issued_at'),
                    'expires_at': self.authorization.get('expires_at')}
        need(self.authorization == expected, 'root_authorization')
        self._pins()

    def _pins(self):
        c, r = self.c, self.r
        read_bound(self.project, c['authorization_relative_path'], c['authorization_sha256'], private=True)
        start = r.parse_time(self.authorization['issued_at'], 'postbuild start')
        end = r.parse_time(self.authorization['expires_at'], 'postbuild expiry')
        now = r.parse_time(r.now(), 'postbuild now')
        need(start < end and start <= now, 'not_yet_valid')
        need(self.readonly_inspection or now < end, 'expired')
        if self._archive:
            # No historical physical Source/Live/Current becomes current authority.
            for relative,digest in c['source_code_hashes'].items():
                need(isinstance(digest,str) and len(digest)==64 and all(x in '0123456789abcdef' for x in digest),'archive_source_digest')
            for relative,binding in c['live_code_hashes'].items():
                need(relative.startswith('agents/') and set(binding)=={'source_relative','sha256'}
                     and c['source_code_hashes'].get(binding['source_relative'])==binding['sha256'],'archive_live_pin_scope')
            return
        need(r.engine_sha256() == c['engine_sha256'], 'engine_pin')
        for relative, digest in c['source_code_hashes'].items():
            read_bound(self.project, relative, digest)
        live = Path(c['live_projection_root'])
        need(live.is_absolute() and live.resolve() == live, 'live_root')
        for relative, binding in c['live_code_hashes'].items():
            need(relative.startswith('agents/') and set(binding) == {'source_relative', 'sha256'}
                 and c['source_code_hashes'].get(binding['source_relative']) == binding['sha256'], 'live_pin_scope')
            read_bound(live, relative, binding['sha256'])
        for target, digest in c['current_post_hashes'].items():
            read_bound(self.project, Path(target).relative_to(self.project).as_posix(), digest)

    def require_execution(self):
        need(not self.readonly_inspection, 'readonly_execution_refused')
        self._pins()

    def authorization_current(self):
        now = self.r.parse_time(self.r.now(), 'postbuild now')
        return (self.r.parse_time(self.authorization['issued_at'], 'postbuild start') <= now
                < self.r.parse_time(self.authorization['expires_at'], 'postbuild expiry'))

    def _base(self, queue):
        need(queue['queue_id'] == self.c['queue_id']
             and queue['project_root'] == str(self.project), 'queue_identity')
        need(queue['target_mode'] == 'REMEDIATE' and queue['current_stage'] == 'VERIFY'
             and queue['state'] not in {'COMPLETE', 'CANCELLED', 'PARTIAL'}
             and not queue.get('cancel_requested') and not queue.get('termination'), 'terminal')
        need(all(t.get('lease') is None for t in queue['tasks'].values()), 'active_lease')
        need(queue['tasks'][BUILD]['status'] == 'SUCCEEDED'
             and queue['tasks']['VERIFY-RESTORE']['status'] == 'SUCCEEDED', 'build_restore')
        for task, handler in zip(TASKS, HANDLERS):
            rec = queue['tasks'][task]
            need(sha(rec['definition']) == self.c['definition_sha256'][task], 'definition_drift')
            need(rec['definition']['stage'] == 'VERIFY' and rec['definition']['action_class'] == 'A1'
                 and rec['definition']['handler'] == handler, 'task_kind')
        self._pins()
        if self.readonly_inspection:
            binding = self.c['root_profile_context']
            need(isinstance(binding, dict) and set(binding) == {'project_root','queue_id',
                 'envelope_relative_path','envelope_sha256'} and binding['project_root'] == str(self.project)
                 and binding['queue_id'] == queue['queue_id']
                 and binding['envelope_sha256'] == self.c['root_profile_sha256'], 'inspection_profile_binding')
            profile = CurrentProfileV8(self.r, self.project, binding['envelope_relative_path'],
                                       binding['envelope_sha256'], readonly_inspection=True)
        else:
            profile = self.r._v8_profile(queue)
        need(profile.sha256 == self.c['root_profile_sha256'], 'root_profile')
        profile.policy()  # existing exact Source selection/code parity guard
        return profile

    def snapshot(self, queue):
        value = self.r.validate_profile_snapshot(copy.deepcopy(self.metadata(queue)))
        need(value['raw_memory_parity'] is False, 'rawparity_upgrade')
        return value

    def observe(self, queue, baseline):
        policy=self.c.get('package_host_observation_policy')
        need(policy is None or self.c.get('idle_replacement') is not None, 'package_observation_independent_approval')
        if policy is not None and FIELD in queue:
            f=queue[FIELD]
            for row in f['attempts']:
                if row['status']=='SUCCEEDED' and row.get('metadata_observation',{}).get('package_guard_permitted'):
                    baseline=row['metadata_observation']['current_snapshot']
            active=f.get('native_frame',{}).get('active_attempt')
            if active is not None and 'metadata_checkpoint' in active:baseline=active['metadata_checkpoint']
        return metadata_observation(self.r,baseline,self.snapshot(queue),policy)

    def guard(self, queue, settlement, *, check_metadata=True):
        if self._archive:
            need(set(settlement) == self.r.V7_FIELDS and settlement['schema_version'] == 'paishu-ceo-agent/fresh-memory-settlement-v8',
                 'archive_settlement_shape')
            self.r.validate_profile_snapshot(settlement['before']);self.r.validate_profile_snapshot(settlement['after'])
            need(settlement['before'] == settlement['after'] and settlement['agent_runtime_mutation'] is False
                 and settlement['durable_memory_union_authorized'] is False and settlement['actor_attribution'] == 'unknown'
                 and settlement['successor_required'] is False and settlement['observed_changes'] is False,
                 'archive_settlement_authority')
            return None
        profile = self._base(queue)
        profile.validate_settlement(settlement, 'SUCCEEDED')
        need(settlement['source_selection'] == profile.source_binding(), 'source_binding')
        if check_metadata:need(self.observe(queue,settlement['after'])['package_guard_permitted'], 'metadata_drift')
        need(settlement['profile_binding'] == self.r.v5_profile_binding(self.project, profile.policy()),
             'source_live_projection_drift')
        return profile

    def rebind(self, queue, raw_queue_sha256):
        """Pure candidate transformation; SDK transaction supplies exact raw hash."""
        self.require_execution()
        need(FIELD not in queue, 'already_rebound')
        need(queue['revision'] == self.c['revision']
             and raw_queue_sha256 == self.c['queue_pre_sha256'], 'revision_prestate')
        profile = self._base(queue)
        need(queue['tasks'][TASKS[0]]['status'] == 'FAILED'
             and queue['tasks'][TASKS[0]]['attempts'] == 1, 'original_failure')
        old = queue['tasks'][SETTLEMENT]['result']['memory_settlement']
        # Historical settlement is a committed Root-accepted value, never
        # reinterpreted using the upgraded Source/profile context.
        need(self.r.sha256_bytes(self.r.canonical_json(old)) == self.c['historical_settlement_sha256'],
             'historical_settlement_binding')
        self.r.validate_profile_snapshot(old['before'])
        self.r.validate_profile_snapshot(old['after'])
        need(old['before'] == old['after'] and old['actor_attribution'] == 'unknown'
             and old['durable_memory_union_authorized'] is False, 'historical_settlement_shape')
        first, second = self.snapshot(queue), self.snapshot(queue)
        need(first == second, 'stable_new_pair')
        source = profile.source_binding()
        binding = self.r.v5_profile_binding(self.project, profile.policy())
        need(first != old['after'] or source != old['source_selection']
             or binding != old['profile_binding']
             or self.c['current_post_hashes'] != self.c['historical_current_post_hashes'],
             'unchanged_epoch')
        new = dict(schema_version=old['schema_version'], agent_runtime_mutation=False,
                   observed_changes=False, actor_attribution='unknown',
                   before=first, after=second, settlement_status='current_profile_ready',
                   successor_required=False, durable_memory_union_authorized=False,
                   audit_evidence_refs=list(self.c['new_pair_evidence_refs']),
                   profile_binding=binding, source_selection=source,
                   current_pre_hashes=dict(self.c['new_current_pre_hashes']))
        self.guard(queue, new)
        result = copy.deepcopy(queue)
        result[FIELD] = {'schema_version': SCHEMA, 'context_sha256': sha(self.c),
                        'authorization_sha256': self.c['authorization_sha256'],
                        'original_tasks_sha256': sha(queue['tasks']),
                        'original_events': copy.deepcopy(queue['events']),
                        'original_failure': copy.deepcopy(queue['tasks'][TASKS[0]]),
                        'old_settlement_sha256': sha(old), 'settlement': new,
                        'old_new_delta': delta(old['after'], new['after']),
                        'actor_attribution': 'unknown', 'attempts': []}
        return result

    def validate(self, queue, *, check_metadata=True):
        if FIELD not in queue:
            return queue
        f = queue[FIELD]
        need(set(f) == {'schema_version', 'context_sha256', 'authorization_sha256',
             'original_tasks_sha256', 'original_events', 'original_failure',
             'old_settlement_sha256', 'settlement', 'old_new_delta', 'actor_attribution', 'attempts'},
             'extension_fields')
        need(f['schema_version'] == SCHEMA and f['context_sha256'] == sha(self.c)
             and f['authorization_sha256'] == self.c['authorization_sha256'], 'context')
        need(sha(queue['tasks']) == f['original_tasks_sha256']
             and queue['tasks'][TASKS[0]] == f['original_failure'], 'historical_tasks_changed')
        need(queue['events'][:len(f['original_events'])] == f['original_events'], 'historical_events_changed')
        old = queue['tasks'][SETTLEMENT]['result']['memory_settlement']
        need(sha(old) == f['old_settlement_sha256'] and f['actor_attribution'] == 'unknown'
             and f['old_new_delta'] == delta(old['after'], f['settlement']['after']), 'old_settlement_delta')
        self.guard(queue, f['settlement'], check_metadata=check_metadata)
        attempts = f['attempts']
        need(isinstance(attempts, list) and len(attempts) <= len(TASKS), 'attempt_budget')
        observation_baseline=f['settlement']['after']
        for i, row in enumerate(attempts):
            need(row['task_id'] == TASKS[i] and row['binding_sha256'] == sha(f['settlement'])
                 and row['attempt'] == queue['tasks'][TASKS[i]]['attempts'] + 1, 'attempt_order')
            need(not i or attempts[i-1]['status'] == 'SUCCEEDED', 'failed_predecessor')
            need(row['status'] in {'SUCCEEDED', 'FAILED'}, 'attempt_outcome')
            self.r.validate_result(row['result'], row['task_id'], queue['tasks'][row['task_id']], queue)
            need(row['result']['outcome'] == row['status'], 'attempt_result')
            observation=row.get('metadata_observation')
            if observation is not None:
                pre=row.get('pre_command_snapshot',observation_baseline)
                checkpoint=metadata_observation(self.r,observation_baseline,pre,self.c.get('package_host_observation_policy'))
                need(checkpoint['package_guard_permitted'],'recorded_pre_command_checkpoint')
                if row.get('pre_command_observation') is not None:need(row['pre_command_observation']==checkpoint,'recorded_pre_command_observation')
                expected=metadata_observation(self.r,pre,observation['current_snapshot'],self.c.get('package_host_observation_policy'))
                need(observation == expected, 'recorded_metadata_observation')
                if row['status']=='SUCCEEDED' and expected['package_guard_permitted']:observation_baseline=expected['current_snapshot']
                need(row['post_command_guard'] == ('package_append_observed' if (expected['observed_drift'] or checkpoint['observed_drift']) and expected['package_guard_permitted'] else ('matched' if not expected['observed_drift'] else 'metadata_drift')), 'recorded_observation_outcome')
            e = row['command_evidence']
            if i < len(TASKS) - 1:
                need(e['handler'] == HANDLERS[i] and row.get('post_command_guard', 'matched') in {'matched', 'metadata_drift', 'package_append_observed'}
                     and row['status'] == ('SUCCEEDED' if e['exit_code'] == 0 and row.get('post_command_guard', 'matched') in {'matched','package_append_observed'} else 'FAILED'),
                     'command_outcome')
                need(e['argv'] == self.validation_argv(self.view_for_validation(queue, i), row['task_id']), 'command_argv')
        return queue

    def validation_argv(self, view, task_id):
        if not self.readonly_inspection and self.c.get('package_host_observation_policy') is None:
            return self.r.handler_argv(view, task_id, self.path)
        # Inspect or package history: compare fixed recorded argv without recursive live validation.
        # Source/Live/profile/settlement checks precede this structural comparison.
        # Compare without installing a Root
        # context or calling the executable SDK profile projection. Full pins,
        # source policy and settlement validation precede this comparison.
        need(task_id in TASKS[:-1], 'inspection_fixed_command')
        handler = HANDLERS[TASKS.index(task_id)]
        need(view['tasks'][task_id]['definition']['handler'] == handler, 'inspection_handler')
        argv = self.r.HANDLER_BUILDERS[handler](self.project, view)
        if task_id == TASKS[0]:
            argv.extend(['--current-memory-profile-queue', str(self.path.absolute())])
        if task_id == 'VERIFY-PACKAGE-FRESHNESS':
            source = view['tasks'][SETTLEMENT]['result']['memory_settlement']['source_selection']
            argv.extend(['--internal-current-selection', source['path'],
                         '--internal-current-selection-sha256', source['sha256']])
        return argv

    def clear_inherited_fixed_results(self, view):
        if self.c.get('source_upgrade_parent_sha256') is not None or self.c.get('idle_replacement_parent_sha256') is not None:
            for task in TASKS:
                view['tasks'][task].update(status='PENDING', result=None,
                                          command_evidence=None, lease=None)

    def view_for_validation(self, queue, count):
        result = copy.deepcopy(queue)
        f = result.pop(FIELD)
        result['tasks'][SETTLEMENT]['result']['memory_settlement'] = copy.deepcopy(f['settlement'])
        if self.c.get('new_build_evidence') is not None:
            result['tasks'][BUILD]['result'] = copy.deepcopy(self.c['new_build_evidence']['result'])
        self.clear_inherited_fixed_results(result)
        for row in f['attempts'][:count]:
            result['tasks'][row['task_id']].update(status=row['status'], result=row['result'],
                command_evidence=row['command_evidence'], attempts=row['attempt'], lease=None)
        return result

    def view(self, queue, active_task=None, *, check_metadata=True):
        self.require_execution()
        if FIELD not in queue:
            return copy.deepcopy(queue)
        self.validate(queue,check_metadata=check_metadata)
        result = copy.deepcopy(queue)
        f = result.pop(FIELD)
        result['tasks'][SETTLEMENT]['result']['memory_settlement'] = copy.deepcopy(f['settlement'])
        if self.c.get('new_build_evidence') is not None:
            result['tasks'][BUILD]['result'] = copy.deepcopy(self.c['new_build_evidence']['result'])
        self.clear_inherited_fixed_results(result)
        for row in f['attempts']:
            result['tasks'][row['task_id']].update(status=row['status'], result=row['result'],
                command_evidence=row['command_evidence'], attempts=row['attempt'], lease=None)
        if active_task is not None:
            need(active_task == TASKS[len(f['attempts'])], 'active_task_order')
            rec = result['tasks'][active_task]
            rec.update(status='RUNNING', lease={'token': 'postbuild-attempt-context'}, result=None)
        return result

    def attempt(self, queue, task_id, runner=subprocess.run, final_result=None):
        """No generic retry; one fresh attempt per fixed task and epoch.

        SDK caller persists returned Queue under locked/revision/prehash mutation.
        raw stdout/stderr are returned to the caller for exact private evidence.
        The SDK's canonical handler and preflight are used without custom argv.
        """
        self.require_execution()
        self.validate(queue)
        f = queue[FIELD]
        need(len(f['attempts']) < len(TASKS) and task_id == TASKS[len(f['attempts'])], 'task_order')
        need(not f['attempts'] or f['attempts'][-1]['status'] == 'SUCCEEDED', 'previous_failure')
        view = self.view(queue, task_id)
        rec = view['tasks'][task_id]
        need(rec['attempts'] < rec['definition']['max_attempts'], 'budget')
        for dep in rec['definition']['depends_on']:
            need(view['tasks'][dep]['status'] == 'SUCCEEDED', 'dependency')
        if task_id == TASKS[-1]:
            need(isinstance(final_result, dict), 'final_result_required')
            result = self.r.validate_result(final_result, task_id, rec, view)
            stdout, stderr, evidence = b'', b'', None
            outcome = result['outcome']
            need(outcome in {'SUCCEEDED', 'FAILED'}, 'final_outcome')
        else:
            argv = self.r.handler_argv(view, task_id, self.path)
            self.r.preflight_handler_argv(view, task_id, argv, self.path)
            completed = runner(argv, cwd=str(self.project), stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=rec['definition']['timeout_seconds'], check=False)
            stdout, stderr, code = completed.stdout, completed.stderr, completed.returncode
            # Save exact command outputs before any result validation or parsing.
            label = task_id + '-' + sha(f['settlement'])[:12] + '-attempt' + str(rec['attempts'] + 1)
            outputs = [self.evidence / (label + suffix) for suffix in ('.stdout', '.stderr')]
            need(not any(path.exists() or path.is_symlink() for path in outputs), 'evidence_collision')
            for path, data in zip(outputs, (stdout, stderr)):
                with path.open('xb') as stream:
                    stream.write(data)
                path.chmod(0o600)
            need(type(code) is int and 0 <= code <= 255, 'command_exit_range')
            outcome = 'SUCCEEDED' if code == 0 else 'FAILED'
            evidence = {'handler': rec['definition']['handler'], 'argv': argv, 'exit_code': code,
                        'stdout_bytes': len(stdout), 'stderr_bytes': len(stderr),
                        'stdout_sha256': hashlib.sha256(stdout).hexdigest(),
                        'stderr_sha256': hashlib.sha256(stderr).hexdigest()}
            result = {'schema_version': self.r.RESULT_SCHEMA, 'task_id': task_id, 'outcome': outcome,
                      'redacted_summary': 'Postbuild fixed VERIFY command exited with code ' + str(code),
                      'evidence_refs': ['postbuild-stdout-sha256:' + hashlib.sha256(stdout).hexdigest(),
                                        'postbuild-stderr-sha256:' + hashlib.sha256(stderr).hexdigest()],
                      'sensitive_data_included': False,
                      'raw_session_content_included': False, 'runtime_mutation': False}
            self.r.validate_result(result, task_id, rec, view)
        # No command, source, Current, or metadata drift may be hidden after run.
        self.guard(queue, f['settlement'])
        candidate = copy.deepcopy(queue)
        candidate[FIELD]['attempts'].append({'task_id': task_id, 'attempt': queue['tasks'][task_id]['attempts'] + 1,
            'binding_sha256': sha(f['settlement']), 'status': outcome, 'result': result,
            'command_evidence': evidence})
        self.validate(candidate)
        return candidate, stdout, stderr
