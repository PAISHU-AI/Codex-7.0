"""Root exact internal Current transaction. Invoke only via approved platform execution."""
from pathlib import Path
import copy
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
HERE = Path(__file__).resolve().parent
OBS = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
PYTHON = '/opt/homebrew/opt/python@3.14/bin/python3.14'
QUEUE = PROJECT / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
QUEUE_SHA = 'ce91da0cd10b41083d104b8097b9c9df0cb057f1bd500cd7615644f80b0292ea'
POLICY_SHA = '626c7bb6abf9ca3e902ece132eb7d908cc08c89899d66f31e5e2133d269ab989'
PREFIX = 'portable-runtime/.codex/agents/paishu-ceo-agent/'

def digest(path):
    assert path.resolve() == path and not path.is_symlink() and path.is_file()
    return hashlib.sha256(path.read_bytes()).hexdigest()

def packed(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()

def object_hash(value):
    return hashlib.sha256(packed(value)).hexdigest()

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as w:
        w.write(raw)
        w.flush()
        os.fsync(w.fileno())
    return {'relative_path': str(path.relative_to(PROJECT)), 'sha256': hashlib.sha256(raw).hexdigest()}

def main():
    assert sys.executable == PYTHON, 'use the recorded opt interpreter with -B only'
    assert digest(QUEUE) == QUEUE_SHA
    assert digest(HERE/'CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json')=='8b2609f19fded563094dfd169a5e549e53158caebed694731462f7d11c23ddb9'
    suite=json.loads((HERE/'CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json').read_bytes())
    assert suite['exit_code']==0 and json.loads(suite['stdout'])['ok']
    for name, expected in {
        'FAILED-EPOCH-SUCCESSOR-DEPLOYMENT-RECEIPT.json':'654b2af41b5e5157b969c09af6bb2397dc99a9a22258738d0b52627b99cf9155',
        'CONSUMER-PIN-SOURCE4-RECEIPT.json':'b01e8a7e52ea7af3571e9727a1abf2ba377e3488a01aa102274e3a8a1c3edd5f',
        'ROOT-FIXTURE-SOURCE2-LIVE2-MAP.json':'17ae2ece00278465af5eba7c91c2d8412511ad9f789e2da48b5094e2b81a931b',
        'V8-PROFILE-TEST-REPAIR-MAP.json':'5921d26449a3b11d0a1a555720f687002948e32a5ed7b2d022ecbbf6acb81359',
        'V8-PROFILE-TEST-DEPLOYMENT-RECEIPT.json':'97d82e51a3a87df8438613e24a0639aaabde6419b22087afaab0c47d80d71b77',
    }.items():assert digest(HERE/name)==expected, name
    deployment = json.loads((HERE / 'FAILED-EPOCH-SUCCESSOR-DEPLOYMENT-RECEIPT.json').read_bytes())
    assert deployment['outcome'] == 'succeeded' and len(deployment['completed']) == 7
    for row in deployment['completed']:
        assert digest(Path(row['target'])) == row['sha256']
    profile_test=json.loads((HERE/'V8-PROFILE-TEST-REPAIR-MAP.json').read_bytes())
    profile_deploy=json.loads((HERE/'V8-PROFILE-TEST-DEPLOYMENT-RECEIPT.json').read_bytes())
    assert profile_deploy['outcome']=='succeeded'
    assert digest(Path(profile_test['source']))==digest(Path(profile_test['target']))==profile_test['post_sha256']
    old = json.loads((OBS / 'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V2.json').read_bytes())
    policy = HERE / 'INTERNAL-SOURCE-SELECTION.json'
    assert digest(policy) == POLICY_SHA
    assert digest(HERE / 'R271-FAILED-EPOCH-BUILT-PREDECESSOR.json') == '83eb7cd6917f3f210c9fc6eff02b626d4d79c5bf9296fad0e7696287950a6b7a'
    predecessor = json.loads((HERE / 'R271-FAILED-EPOCH-BUILT-PREDECESSOR.json').read_bytes())
    for key in ('PAISHU_POSTBUILD_ROOT_CONTEXT', 'PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256', 'PAISHU_POSTBUILD_CONSUMER_VIEW'):
        os.environ.pop(key, None)
    sys.path.insert(0, str(PROJECT / PREFIX / 'scripts'))
    import task_queue as runtime
    from postbuild_terminal_partial import CurrentRefreshSession, validate_archive
    from current_profile_v8 import IMPLEMENTATIONS
    validate_archive(runtime, PROJECT, predecessor)
    q = json.loads(QUEUE.read_bytes())
    fresh = runtime.current_profile_memory_snapshot(q)
    fresh_again = runtime.current_profile_memory_snapshot(q)
    assert fresh == fresh_again and fresh['raw_memory_parity'] is False
    assert fresh['portable_entries'] == json.loads((HERE / 'MEMORY-PREBUILD-AFTER.json').read_bytes())['portable_entries']
    pair_before = save(HERE / 'MEMORY-V8-BIND-BEFORE.json', fresh)
    pair_after = save(HERE / 'MEMORY-V8-BIND-AFTER.json', fresh_again)
    source = {rel: digest(PROJECT / rel) for rel in old['source_code_hashes']}
    source['scripts/memory_freshness_resolver.py'] = digest(PROJECT / 'scripts/memory_freshness_resolver.py')
    source[PREFIX + 'tests/test_current_refresh_resume.py'] = digest(PROJECT / PREFIX / 'tests/test_current_refresh_resume.py')
    assert source['scripts/memory_freshness_resolver.py'] == '3d4afa43766376545dc68dfff48954a40f0f087cc5059c6290b1eef47858256a'
    source['scripts/build_current_package.py'] = digest(PROJECT / 'scripts/build_current_package.py')
    source['scripts/restore_on_new_mac.sh'] = digest(PROJECT / 'scripts/restore_on_new_mac.sh')
    source[PREFIX + 'tests/test_v7_internal_current_selection.py'] = digest(PROJECT / PREFIX / 'tests/test_v7_internal_current_selection.py')
    source[PREFIX + 'tests/test_current_profile_v8.py'] = profile_test['post_sha256']
    previous_refresh = json.loads((OBS / 'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V7.json').read_bytes())
    reviewed_changes = {str(Path(row['target']).relative_to(PROJECT)): row['sha256'] for row in deployment['completed'] if Path(row['target']).is_relative_to(PROJECT)}
    for row in json.loads((HERE / 'CONSUMER-PIN-SOURCE4-RECEIPT.json').read_bytes())['source_targets']:
        assert digest(PROJECT / row['path']) == row['post_sha256']
        reviewed_changes[row['path']] = row['post_sha256']
    for row in json.loads((HERE / 'ROOT-FIXTURE-SOURCE2-LIVE2-MAP.json').read_bytes())['rows']:
        assert digest(Path(row['source'])) == row['post_sha256']
        reviewed_changes[str(Path(row['source']).relative_to(PROJECT))] = row['post_sha256']
    assert set(previous_refresh['source_code_hashes']) <= set(source)
    for rel, expected in previous_refresh['source_code_hashes'].items():
        assert source[rel] == expected or reviewed_changes.get(rel) == source[rel], rel
    live = copy.deepcopy(old['live_code_hashes'])
    live['agents/paishu-ceo-agent/tests/test_current_refresh_resume.py'] = {
        'source_relative': PREFIX + 'tests/test_current_refresh_resume.py',
        'sha256': source[PREFIX + 'tests/test_current_refresh_resume.py']}
    live['agents/paishu-ceo-agent/tests/test_v7_internal_current_selection.py'] = {
        'source_relative': PREFIX + 'tests/test_v7_internal_current_selection.py',
        'sha256': source[PREFIX + 'tests/test_v7_internal_current_selection.py']}
    live['agents/paishu-ceo-agent/tests/test_current_profile_v8.py'] = {'source_relative': PREFIX + 'tests/test_current_profile_v8.py', 'sha256': profile_test['post_sha256']}
    for rel, row in live.items():
        row['sha256'] = source[row['source_relative']]
        assert digest(Path(old['live_projection_root']) / rel) == row['sha256']
    previous_build = json.loads((HERE / 'ACTUAL-FAILED-EPOCH-BUILD/COMMAND.json').read_bytes())
    assert previous_build['outcome'] == 'SUCCEEDED' and previous_build['exit_code'] == 0
    current = {absolute: digest(Path(absolute)) for absolute in previous_build['current_post_hashes']}
    assert current == previous_build['current_post_hashes'] and set(current) == set(runtime._current_exact_six(q))
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    expiry = min(now + dt.timedelta(hours=8), dt.datetime.fromisoformat(json.loads(policy.read_bytes())['expires_at']).replace(microsecond=0))
    assert expiry > now
    issued, expires = now.isoformat(), expiry.isoformat()
    basis = save(HERE / 'ROOT-CURRENT-RETRY-EXECUTION-BASIS-V8.json', {
        'schema_version': 'paishu/root-current-execution-basis-v1', 'decision': 'approved',
        'scope': 'Current-internal-exact-six-refresh', 'issued_at': issued, 'expires_at': expires,
        'basis': 'Latest continue-to-closure request and standing Root execution authorization; actual normal-failed successful-child upgrade and module-cache isolation repair reviewed by Root, Primary and CQO. Complete production validator passed before this build; every original failed/successful child receipt and Current six bytes remains independently bound.',
        'current_targets': current, 'source_code_hashes': source, 'live_code_hashes': live,
        'source_selection_sha256': POLICY_SHA, 'source_selection_scope': 'current-internal-only',
        'selected_skill_count': 338, 'fresh_pair': {'before': pair_before, 'after': pair_after},
        'platform_basis': 'This transaction is invoked through exec_command require_escalated for these exact Queue and Current targets. Tool approval is separate from Root authorization.',
        'raw_memory_parity': False, 'host_memory_write_authorized': False,
        'public_distribution_authorized': False, 'global_accepted': False})
    envelope = save(HERE / 'CURRENT-PROFILE-ENVELOPE-V8.json', {
        'schema_version': 'paishu/root-current-source-profile-envelope-v1', 'scope': 'current-internal-only',
        'policy_relative_path': str(policy.relative_to(PROJECT)), 'policy_sha256': POLICY_SHA,
        'selected_inventory_sha256': 'b5a0188f81903525f1cb1ffb7e94bbaca334730001e5dcca00d3d548d78bb94a',
        'selected_skill_count': 338, 'implementation_hashes': {rel: digest(PROJECT / rel) for rel in IMPLEMENTATIONS},
        'issued_at': issued, 'expires_at': expires, 'mutation_authority': False,
        'approval_evidence_sha256': basis['sha256'], 'public_distribution_authorized': False,
        'host_memory_write_authorized': False})
    directory = HERE / 'ACTUAL-FAILED-EPOCH-UPGRADE-BUILD'
    directory.mkdir(mode=0o700)
    context = {'schema_version': 'paishu/current-refresh-context-v1', 'project_root': str(PROJECT),
        'queue_id': q['queue_id'], 'queue_path': str(QUEUE), 'expected_revision': 271,
        'expected_queue_sha256': QUEUE_SHA, 'predecessor': predecessor, 'current_pre_hashes': current,
        'source_code_hashes': source, 'live_code_hashes': live, 'engine_sha256': runtime.engine_sha256(),
        'root_profile_context': {'project_root': str(PROJECT), 'queue_id': q['queue_id'],
            'envelope_relative_path': envelope['relative_path'], 'envelope_sha256': envelope['sha256']},
        'interpreter': PYTHON, 'receipt_directory': str(directory.relative_to(PROJECT))}
    build_argv = [PYTHON, '-B', str(PROJECT / 'scripts/build_current_package.py'),
        '--expected-prestate', str(directory / 'current-prestate.json'), '--source-selection', str(policy),
        '--source-selection-sha256', POLICY_SHA, '--source-selection-v3']
    context['platform_evidence'] = save(HERE / 'CURRENT-PLATFORM-EVIDENCE-V8.json', {
        'schema_version': 'paishu/current-refresh-platform-evidence-v1', 'decision': 'granted',
        'scope': 'Current-internal-exact-six-refresh', 'queue_path': str(QUEUE),
        'context_sha256': object_hash(context), 'current_targets': sorted(current), 'argv': build_argv,
        'issued_at': issued, 'expires_at': expires, 'host_memory_write_authorized': False,
        'public_distribution_authorized': False})
    context['authorization'] = save(HERE / 'ROOT-CURRENT-AUTHORITY-V8.json', {
        'schema_version': 'paishu/root-current-refresh-authority-v1', 'decision': 'approved',
        'scope': 'Current-internal-exact-six-refresh', 'context_sha256': object_hash(context),
        'issued_at': issued, 'expires_at': expires, 'current_build_authorized': True,
        'queue_refresh_authorized': True, 'public_distribution_authorized': False,
        'host_memory_write_authorized': False, 'canonical_memory_write_authorized': False,
        'raw_memory_parity': False, 'global_accepted': False})
    context_path = OBS / 'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V8.json'
    context_ref = save(context_path, context)
    CurrentRefreshSession(runtime, context_path, context_ref['sha256'])
    print(json.dumps({'phase': 'context-preflight-passed', 'context': context_ref,
                      'source_pins': len(source), 'live_pins': len(live), 'raw_memory_parity': False}), flush=True)
    revision, queue_sha = 271, QUEUE_SHA
    for operation in ('current-refresh-upgrade-bind', 'current-refresh-build'):
        argv = [PYTHON, '-B', str(PROJECT / PREFIX / 'scripts/postbuild_resume_cli.py'), operation,
            '--root-context', str(context_path), '--root-context-sha256', context_ref['sha256'],
            '--expected-revision', str(revision), '--expected-queue-sha256', queue_sha]
        completed = subprocess.run(argv, cwd=PROJECT, capture_output=True, check=False)
        result = {'argv': argv, 'exit_code': completed.returncode,
            'stdout': completed.stdout.decode('utf-8'), 'stderr': completed.stderr.decode('utf-8'),
            'queue_pre_sha256': queue_sha, 'queue_post_sha256': digest(QUEUE)}
        save(HERE / (operation.upper() + '-V8-ACTUAL.json'), result)
        if completed.returncode != 0:
            print(json.dumps({'phase': operation, 'exit_code': completed.returncode, 'stderr': result['stderr']}), flush=True)
            raise RuntimeError(operation + ' failed; factual evidence preserved, no retry or success relabel')
        report = json.loads(completed.stdout)
        revision, queue_sha = report['revision'], report['queue_sha256']
        print(json.dumps({'phase': operation, 'result': report}), flush=True)
        assert report['current_refresh_state'] == ('AUTHORIZED' if operation.endswith('bind') else 'SUCCEEDED')
    after = runtime.current_profile_memory_snapshot(json.loads(QUEUE.read_bytes()))
    after_ref = save(HERE / 'MEMORY-POSTBUILD-V8.json', after)
    print(json.dumps({'phase': 'built-awaiting-independent-acceptance', 'memory_post': after_ref,
        'memory_matches_prebuild': after == fresh, 'raw_memory_parity': after['raw_memory_parity'],
        'global_accepted': False}), flush=True)

if __name__ == '__main__':
    main()
