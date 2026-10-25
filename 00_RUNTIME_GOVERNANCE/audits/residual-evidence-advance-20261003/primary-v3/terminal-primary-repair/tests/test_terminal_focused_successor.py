#!/usr/bin/env python3
"""Native full-ledger tests. Writes confined to fresh /tmp clones.

Only observation seams (memory snapshot, clock, one file digest) are mocked.
The complete revision-199 ledger retains 107 tasks and native validators.
Clone transplant changes precisely continuation.queue_path and the one path
operand in VERIFY-RUNTIME-PARITY command_evidence.argv. No expected argv is
read from command evidence; production handler builders compute it.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import traceback
from unittest.mock import patch


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--case', type=int, action='append', choices=range(1, 20))
    args = parser.parse_args()
    f = json.loads(args.freeze.read_text())
    for row in f['bound_files']:
        assert sha(row['path']) == row['sha256'], row['path']
    entry = Path(f['entrypoint'])
    project = Path(f['project_root'])
    sys.path[:0] = [str(entry.parent), str(project / 'scripts')]
    spec = importlib.util.spec_from_file_location('terminal_v3_real_engine', entry)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    m.V8_ROOT_PROFILE_CONTEXT = dict(f['root_context'])
    assert m.engine_sha256() == sha(entry)
    raw = Path(f['queue_path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == f['queue_sha256']
    original = json.loads(raw)
    assert len(original['tasks']) == 107 and original['revision'] == 199
    assert not original.get('engine_transitions')
    results = []
    negatives = []
    clone_maps = []
    temp = tempfile.TemporaryDirectory(prefix='terminal-v3-')
    root = Path(temp.name).resolve()

    def dump(path, value):
        path.write_bytes(m.canonical_json(value))
        path.chmod(0o600)

    def clone(name):
        q = copy.deepcopy(original)
        path = root / (name + '.json')
        old = f['queue_path']
        assert q['continuation']['queue_path'] == old
        q['continuation']['queue_path'] = str(path)
        argv = q['tasks']['VERIFY-RUNTIME-PARITY']['command_evidence']['argv']
        assert argv[-2:] == ['--current-memory-profile-queue', old]
        argv[-1] = str(path)
        clone_maps.append({'clone': str(path), 'source': old,
                          'changed_fields': ['continuation.queue_path',
                          'tasks.VERIFY-RUNTIME-PARITY.command_evidence.argv[4]'],
                          'task_count': len(q['tasks'])})
        dump(path, q)
        return q, path

    def reject(label, fn, contains=None):
        try:
            fn()
        except (m.QueueError, ValueError) as exc:
            if contains:
                accepted = (contains,) if isinstance(contains, str) else contains
                assert any(text in str(exc) for text in accepted), (label, type(exc).__name__, str(exc))
            negatives.append({'check': label, 'class': type(exc).__name__, 'error': str(exc), 'guard': 'host_epoch' if 'v8 Host memory drift' in str(exc) else ('engine_identity' if 'engine identity drifted' in str(exc) else 'native_validation')})
        else:
            raise AssertionError('native validator accepted negative: ' + label)

    def authorize(q, path):
        value = m.supersede_authorization_bindings(q, path)
        summary = 'Synthetic isolated full-ledger supersede authorization; no real Queue authority.'
        value.update(schema_version=m.SUPERSEDE_AUTH_SCHEMA,
                     operation=m.SUPERSEDE_OPERATION, decision='approved',
                     approver='test-only-root', rationale='Isolated behavioral acceptance.',
                     approval_evidence_summary=summary,
                     approval_evidence_sha256=m.sha256_bytes(summary.encode()),
                     issued_at=m.now(), expires_on_drift=True,
                     external_side_effect=False, data_leaves_device=False,
                     sensitive_data_included=False, raw_session_content_included=False)
        ap = path.with_name(path.stem + '-authorization.json')
        dump(ap, value)
        return value, ap

    terminal = None
    terminal_path = None

    def case1():
        q, path = clone('terminal-positive')
        with patch.object(m, 'current_profile_memory_snapshot', return_value={'synthetic_epoch': 'new'}) as seam:
            m.validate_queue_termination_source(q, path)
            assert seam.call_count == 0

    def case2():
        q, path = clone('bindings-positive')
        value = m.supersede_authorization_bindings(q, path)
        assert value['binding_revision'] == 199
        assert value['engine_sha256'] == sha(entry)
        assert value['queue_pre_sha256'] == sha(path)
        assert value['preserved_successful_result_hashes'] == m.successful_result_hashes(q)

    def case3():
        q, path = clone('ordinary-load')
        reject('ordinary load epoch', lambda: m.load_queue(path), ('v8 Host memory drift', 'approval engine identity drifted'))

    def case4():
        q, path = clone('active-handler')
        reject('active freshness argv epoch', lambda: m.handler_argv(q, 'VERIFY-PACKAGE-FRESHNESS', path), 'v8 Host memory drift')

    def case5():
        q, path = clone('active-guards')
        before = sha(path)
        value = q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
        reject('claim under epoch', lambda: m.claim_task(path, 'VERIFY-BUILD-CURRENT-PACKAGE', 'test-worker', 60, 199), ('v8 Host memory drift', 'approval engine identity drifted'))
        reject('build ZIP validation under epoch', lambda: m.validate_current_profile_zip(q, value), 'v8 Host memory drift')
        reject('settlement completion live binding under epoch', lambda: m.validate_current_profile_live_binding(q, value), 'v8 Host memory drift')
        reject('selected exit settlement under epoch', lambda: m.selected_exit_fields(q, value), 'v8 Host memory drift')
        assert sha(path) == before

    def case6():
        nonlocal terminal, terminal_path
        q, path = clone('native-supersede')
        _, ap = authorize(q, path)
        terminal = m.supersede(path, ap, 199, sha(path))
        terminal_path = path
        assert terminal['state'] == 'CANCELLED' and terminal['revision'] == 200
        assert terminal['termination']['source_revision'] == 199
        m.validate_queue_termination_source(terminal, path)
        assert m._terminal_v8_argv_replay_context(q, path) != m._terminal_v8_argv_replay_context(terminal, path)

    def case7():
        assert terminal is not None
        output = root / 'fresh-successor.json'
        audit = root / 'PAISHU-Codex-Global-Audit-20261003-120000'
        successor = m.successor_from_terminated(terminal_path, Path(original['catalog_path']), project,
                                               output, 'run-isolated-native-successor', audit)
        assert successor['queue_id'] == original['queue_id']
        assert successor['run_id'] != original['run_id'] and successor['revision'] == 0
        assert successor['target_mode'] == 'AUDIT' and successor['current_stage'] == 'STATUS'
        for field in ['plan_digest', 'audit_lineage', 'finding_snapshot_sha256', 'target_bindings_digest', 'continuation']:
            assert successor.get(field) is None, field
        assert successor['phase_slice_bindings'] == []
        assert successor['phase_slice_bindings_digest'] == m.sha256_bytes(m.canonical_json([]))
        for task_id, rec in successor['tasks'].items():
            assert rec.get('approval') is None and rec.get('lease') is None and rec.get('result') is None
            assert rec['attempts'] == 0
            assert rec['status'] in {'PENDING', 'READY'} or (task_id == 'QUEUE-INIT' and rec['status'] == 'SUCCEEDED')
        m.load_queue(output)
        # Fresh STATUS then AUDIT means a new AUDIT target starting in STATUS;
        # no audit commands are executed or inherited in this acceptance.

    def case8():
        q, path = clone('argv-tamper')
        q['tasks']['VERIFY-PACKAGE-FRESHNESS']['command_evidence']['argv'].append('--forged')
        reject('stored argv changed', lambda: m.validate_queue_termination_source(q, path), 'argv drift')

    def case9():
        for action in ['extra', 'missing']:
            q, path = clone('shape-' + action)
            value = q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
            if action == 'extra': value['invented_field'] = False
            else: value.pop('actor_attribution')
            reject('settlement ' + action, lambda: m.validate_queue_termination_source(q, path), 'settlement shape invalid')

    def case10():
        q, path = clone('settlement-drift')
        value = q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
        value['after']['portable_entries'][0]['size'] += 1
        m.validate_profile_snapshot(value['before'])
        m.validate_profile_snapshot(value['after'])
        assert value['before'] != value['after']
        reject('before after observed drift', lambda: m.validate_queue_termination_source(q, path), 'memory settlement drift')

    def case11():
        q, path = clone('result-tamper')
        value, _ = authorize(q, path)
        q['tasks']['VERIFY-PACKAGE-FRESHNESS']['result']['redacted_summary'] += ' altered'
        dump(path, q)
        reject('successful result changed after authorization', lambda: m.validate_supersede_authorization(value, q, path), 'binding mismatch')

    def case12():
        q, path = clone('root-digest-tamper')
        context = dict(m.V8_ROOT_PROFILE_CONTEXT, envelope_sha256='0' * 64)
        with patch.object(m, 'V8_ROOT_PROFILE_CONTEXT', context):
            reject('false trusted Root digest', lambda: m.validate_queue_termination_source(q, path), 'profile file hash drift')

    def case13():
        for name, malformed in [('tasks-list', []), ('tasks-null', None)]:
            q, path = clone('malformed-' + name)
            q['tasks'] = malformed
            assert m._terminal_v8_argv_replay_context(q, path) is None
            negatives.append({'check': 'malformed ' + name, 'error': 'native replay admission returned None without exception'})
        for name, malformed in [('record-list', []), ('result-list', [])]:
            q, path = clone('malformed-' + name)
            if name == 'record-list': q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT'] = malformed
            else: q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result'] = malformed
            assert m._terminal_v8_argv_replay_context(q, path) is None
            negatives.append({'check': 'malformed ' + name, 'error': 'native replay admission returned None without exception'})
        for state in ['RUNNING', 'READY']:
            q, path = clone('nonterminal-' + state.lower())
            rec = q['tasks']['VERIFY-PACKAGE-FRESHNESS']
            rec['status'] = state
            if state == 'RUNNING': rec['lease'] = {'worker': 'test-worker'}
            assert m._terminal_v8_argv_replay_context(q, path) is None
            reject('nonterminal context ' + state, lambda: m.validate_queue_termination_source(q, path))

    def case14():
        q, path = clone('noncloseout')
        q['current_stage'] = 'VERIFY'
        assert m._terminal_v8_argv_replay_context(q, path) is None
        reject('nonCLOSEOUT', lambda: m.validate_queue_termination_source(q, path))

    def case15():
        q, path = clone('context-drift')
        context = m._terminal_v8_argv_replay_context(q, path)
        for index in [1, 4, 5, 6]:
            changed = list(context)
            changed[index] = (context[index] + 1) if index == 4 else 'altered'
            reject('context component ' + str(index), lambda: m.handler_argv(q, 'VERIFY-PACKAGE-FRESHNESS', path, _terminal_v8_argv_context=tuple(changed)), 'context drifted')
        _, ap = authorize(q, path)
        before = sha(path)
        reject('supersede source prehash', lambda: m.supersede(path, ap, 199, '0' * 64), 'pre-hash drifted')
        reject('supersede source revision', lambda: m.supersede(path, ap, 198, before), 'pre-hash drifted')
        assert before == sha(path)
        # Explicit project equality is retained in the candidate in addition
        # to existing Root-context Queue/project identity validation.
        drifted = copy.deepcopy(q)
        drifted['project_root'] = str(root)
        reject('terminal project root drift', lambda: m.handler_argv(drifted, 'VERIFY-PACKAGE-FRESHNESS', path, _terminal_v8_argv_context=m._terminal_v8_argv_replay_context(drifted, path)), 'Queue context drift')

    def case16():
        for kind in ['catalog', 'approval-engine', 'audit']:
            q, path = clone('identity-' + kind)
            if kind == 'catalog': q['catalog_sha256'] = '0' * 64
            elif kind == 'audit': q['audit_lineage']['artifact_set_sha256'] = '0' * 64
            else: q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval']['engine_sha256'] = '0' * 64
            reject('identity ' + kind, lambda: m.validate_queue_termination_source(q, path))

    def case17():
        q, path = clone('current-posthash')
        target = Path(m._current_exact_six(q)[0])
        real_sha = m.sha256_file
        def observation(p):
            return '0' * 64 if Path(p) == target else real_sha(p)
        with patch.object(m, 'sha256_file', side_effect=observation):
            reject('Current posthash', lambda: m.validate_queue_termination_source(q, path), 'Current build settlement posthash drift')

    def case18():
        q, path = clone('envelope-expired')
        env = json.loads((project / f['root_context']['envelope_relative_path']).read_text())
        with patch.object(m, 'now', return_value=env['expires_at']):
            reject('expired trusted Root envelope', lambda: m.validate_queue_termination_source(q, path), 'expired/not yet valid')

    def case19():
        status_path = root / 'inert-status.json'
        q = m.init_queue(Path(original['catalog_path']), project, status_path, 'run-inert-status', 'STATUS', None)
        _, ap = authorize(q, status_path)
        ended = m.supersede(status_path, ap, q['revision'], sha(status_path))
        m.load_queue(status_path)
        assert ended['state'] == 'CANCELLED'
        out = root / 'inert-successor.json'
        successor = m.successor_from_terminated(status_path, Path(original['catalog_path']), project,
                 out, 'run-inert-successor', root / 'PAISHU-Codex-Global-Audit-20261003-120001')
        m.load_queue(out)
        assert successor['current_stage'] == 'STATUS' and successor['target_mode'] == 'AUDIT'

    functions = [case1, case2, case3, case4, case5, case6, case7, case8, case9,
                 case10, case11, case12, case13, case14, case15, case16, case17, case18, case19]
    with patch.object(m, 'current_profile_memory_snapshot', return_value={'synthetic_epoch': 'new'}):
        for index, fn in enumerate(functions, 1):
            if args.case and index not in args.case:
                continue
            try:
                fn()
            except Exception as exc:
                results.append({'case': index, 'status': 'failed', 'error': str(exc),
                                'traceback': traceback.format_exc()})
            else:
                results.append({'case': index, 'status': 'passed'})
    outcome = {'schema_version': 'terminal-cto/native-behavior-v3',
               'engine_sha256': m.engine_sha256(), 'results': results,
               'negative_observations': negatives, 'clone_path_transplants': clone_maps,
               'full_source_task_count': 107, 'real_queue_unchanged': sha(f['queue_path']) == f['queue_sha256'],
               'bound_files_unchanged': all(sha(row['path']) == row['sha256'] for row in f['bound_files']),
               'real_queue_mutations': 0, 'canonical_live_current_memory_writes': 0,
               'temporary_native_terminal_revision': terminal['revision'] if terminal else None}
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    temp.cleanup()
    return 0 if all(row['status'] == 'passed' for row in results) and outcome['real_queue_unchanged'] and outcome['bound_files_unchanged'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
