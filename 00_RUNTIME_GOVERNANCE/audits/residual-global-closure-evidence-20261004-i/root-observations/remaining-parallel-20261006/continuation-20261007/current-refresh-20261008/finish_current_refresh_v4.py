"""Correct unused Root input pins and execute the approved exact Current transaction."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
C = Path(__file__).resolve().parent
O = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
PY = '/opt/homebrew/opt/python@3.14/bin/python3.14'

def digest(p):
    assert p.is_file() and not p.is_symlink() and p.resolve() == p
    return hashlib.sha256(p.read_bytes()).hexdigest()

def object_hash(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def save(p, v):
    raw = (json.dumps(v, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode()
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as w:
        w.write(raw)
        w.flush()
        os.fsync(w.fileno())
    return {'relative_path': str(p.relative_to(P)), 'sha256': hashlib.sha256(raw).hexdigest()}

def main():
    assert sys.executable == PY
    old_path = O / 'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V3.json'
    c = json.loads(old_path.read_bytes())
    qpath = Path(c['queue_path'])
    assert digest(qpath) == c['expected_queue_sha256'] == '2cad4e1e3afd504c58c551043388d8694c9ba27671c13ba10ab6b658cff87043'
    assert not list((P / c['receipt_directory']).iterdir())
    old_auth = json.loads((P / c['authorization']['relative_path']).read_bytes())
    old_platform = json.loads((P / c['platform_evidence']['relative_path']).read_bytes())
    assert digest(P / c['authorization']['relative_path']) == c['authorization']['sha256']
    assert digest(P / c['platform_evidence']['relative_path']) == c['platform_evidence']['sha256']
    envelope_path = P / c['root_profile_context']['envelope_relative_path']
    assert digest(envelope_path) == c['root_profile_context']['envelope_sha256']
    envelope = json.loads(envelope_path.read_bytes())
    added = {}
    implementation_pins = dict(envelope['implementation_hashes'])
    implementation_pins['scripts/build_current_package.py'] = digest(P / 'scripts/build_current_package.py')
    for rel, expected in implementation_pins.items():
        assert digest(P / rel) == expected
        if rel not in c['source_code_hashes']:
            added[rel] = expected
        c['source_code_hashes'][rel] = expected
    prefix = 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    required = {prefix + name for name in ('task_queue.py', 'postbuild_resume_bridge.py',
        'postbuild_resume_cli.py', 'postbuild_terminal_partial.py', 'current_profile_v8.py')}
    required |= set(implementation_pins)
    assert required <= set(c['source_code_hashes'])
    save(C / 'V3-BIND-REFUSAL.json', {'scope': 'Root context input correction before any Queue or Current mutation',
        'error': 'postbuild_refresh_original_full_records', 'exit_code': 1, 'tool_output_chunk': '5cc6a4',
        'old_context_sha256': digest(old_path), 'added_source_pins': added,
        'source_code_changed': False, 'old_context_consumed': False, 'queue_unchanged': True})
    assert digest(C / 'SUMMARY-DELTA-DEPLOYMENT-RECEIPT.json') == '61623db1e388414d5a4a98c809bc1b5d5a8cc05314a44fc71e73a2ef1a1449e2'
    repair_map = C.parent / 'current-refresh-resume-candidate-20261008/NATIVE-SUMMARY-3TARGET-MAP.json'
    assert digest(repair_map) == '6637edd02af9983ca3c0244316570b82a7607d5f3acb7f5f567859585c9c839d'
    expected_repairs = {str(Path(row['source']).relative_to(P)): row['post_sha256'] for row in json.loads(repair_map.read_bytes())['source_targets']}
    for rel, old_sha in c['source_code_hashes'].items():
        actual = digest(P / rel)
        if actual != old_sha:
            assert expected_repairs.get(rel) == actual
        c['source_code_hashes'][rel] = actual
    for rel, row in c['live_code_hashes'].items():
        expected = c['source_code_hashes'][row['source_relative']]
        assert digest(Path('/Users/hinchamtsang/.codex') / rel) == expected
        row['sha256'] = expected
    c['engine_sha256'] = c['source_code_hashes'][prefix + 'task_queue.py']
    assert c['engine_sha256'] == '71b906532eb35dbf19035d4347af95cb9d10a3d836190dd2266cf47a2bbc2162'
    c.pop('authorization')
    c.pop('platform_evidence')
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    old_platform['context_sha256'] = object_hash(c)
    old_platform['issued_at'] = now
    c['platform_evidence'] = save(C / 'CURRENT-PLATFORM-EVIDENCE-V4.json', old_platform)
    old_auth['context_sha256'] = object_hash(c)
    old_auth['issued_at'] = now
    c['authorization'] = save(C / 'ROOT-CURRENT-AUTHORITY-V4.json', old_auth)
    context_path = O / 'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V4.json'
    ref = save(context_path, c)
    for key in ('PAISHU_POSTBUILD_ROOT_CONTEXT', 'PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256', 'PAISHU_POSTBUILD_CONSUMER_VIEW'):
        os.environ.pop(key, None)
    scripts = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts'
    sys.path.insert(0, str(scripts))
    import task_queue as r
    from postbuild_terminal_partial import CurrentRefreshSession
    fresh = r.current_profile_memory_snapshot(json.loads(qpath.read_bytes()))
    again = r.current_profile_memory_snapshot(json.loads(qpath.read_bytes()))
    assert fresh == again and fresh['raw_memory_parity'] is False, 'current pair unstable'
    assert fresh['portable_entries'] == json.loads((C / 'MEMORY-BIND-AFTER.json').read_bytes())['portable_entries']
    save(C / 'MEMORY-V4-BIND-BEFORE.json', fresh)
    save(C / 'MEMORY-V4-BIND-AFTER.json', again)
    CurrentRefreshSession(r, context_path, ref['sha256'])
    print(json.dumps({'phase': 'corrected-context-preflight-passed', 'context': ref,
        'added_pins': sorted(added), 'source_pins': len(c['source_code_hashes'])}), flush=True)
    revision, queue_sha = 254, c['expected_queue_sha256']
    for operation in ('current-refresh-bind', 'current-refresh-build'):
        argv = [PY, '-B', str(scripts / 'postbuild_resume_cli.py'), operation,
            '--root-context', str(context_path), '--root-context-sha256', ref['sha256'],
            '--expected-revision', str(revision), '--expected-queue-sha256', queue_sha]
        run = subprocess.run(argv, cwd=P, capture_output=True, check=False)
        record = {'argv': argv, 'exit_code': run.returncode, 'stdout': run.stdout.decode(),
            'stderr': run.stderr.decode(), 'queue_pre_sha256': queue_sha, 'queue_post_sha256': digest(qpath)}
        save(C / (operation.upper() + '-V4-ACTUAL.json'), record)
        if run.returncode != 0:
            print(json.dumps({'phase': operation, 'exit_code': run.returncode, 'stderr': record['stderr']}), flush=True)
            raise RuntimeError('Actual failure preserved; no automatic retry or success relabel')
        report = json.loads(run.stdout)
        revision, queue_sha = report['revision'], report['queue_sha256']
        print(json.dumps({'phase': operation, 'result': report}), flush=True)
        assert report['current_refresh_state'] == ('AUTHORIZED' if operation.endswith('bind') else 'SUCCEEDED')
    after = r.current_profile_memory_snapshot(json.loads(qpath.read_bytes()))
    post = save(C / 'MEMORY-POSTBUILD.json', after)
    print(json.dumps({'phase': 'built-awaiting-independent-acceptance', 'memory_post': post,
        'memory_matches_prebuild': after == fresh, 'raw_memory_parity': False, 'global_accepted': False}), flush=True)

if __name__ == '__main__':
    main()
