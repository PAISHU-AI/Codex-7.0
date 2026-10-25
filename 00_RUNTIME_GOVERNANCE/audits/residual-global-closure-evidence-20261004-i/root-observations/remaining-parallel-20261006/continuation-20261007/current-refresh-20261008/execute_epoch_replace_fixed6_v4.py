"""Root-approved native continuation and fixed six; never relabel failed evidence."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
C = Path(__file__).resolve().parent
O = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
PY = '/opt/homebrew/opt/python@3.14/bin/python3.14'
CLI = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py'
Q = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def call(operation, context, expected_sha, name, task=None):
    assert digest(context) == expected_sha
    raw = Q.read_bytes()
    before = json.loads(raw)
    argv = [PY, '-B', str(CLI), operation, '--root-context', str(context),
        '--root-context-sha256', expected_sha, '--expected-revision', str(before['revision']),
        '--expected-queue-sha256', hashlib.sha256(raw).hexdigest()]
    if task:
        argv += ['--task-id', task]
    result = subprocess.run(argv, cwd=P, env=os.environ.copy(), capture_output=True, check=False)
    record = {'argv': argv, 'exit_code': result.returncode,
        'stdout': result.stdout.decode(), 'stderr': result.stderr.decode(),
        'queue_pre_sha256': hashlib.sha256(raw).hexdigest(), 'queue_post_sha256': digest(Q)}
    target = C / name
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as w:
        json.dump(record, w, ensure_ascii=False, indent=2)
        w.write('\n')
    print(json.dumps({'operation': operation, 'task': task, 'exit_code': result.returncode,
        'queue_sha256': digest(Q), 'receipt': str(target)}), flush=True)
    if result.returncode:
        print(record['stderr'], flush=True)
        raise RuntimeError('Actual failure retained; no equivalent retry')
    return json.loads(Q.read_bytes())

def main():
    lc = O / 'ROOT-CURRENT-REFRESH-CONTINUE-CONTEXT-V4.json'
    vc = O / 'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V4.json'
    assert digest(lc) == '6e2ae649a247bc70bca73c2ae3d79c49f334b143aee3e19c2bc5596849fac6cd'
    assert digest(vc) == '2a1620d8b02a4f67fa620d6582f9546e1e9d74e48a6a99e4d7316fbe7cc40435'
    assert digest(Q) == '9af7a592d406cd7f84e26d03e1492c3070366c0dbb54f7fbadf4be29c78c7f1d'
    context = json.loads(vc.read_bytes())
    os.environ.update(context['caller_environment_bindings'])
    q = call('completed-epoch-replace', lc, digest(lc), 'NATIVE-EPOCH-REPLACE-V4-ACTUAL.json')
    assert q['postbuild_resume']['attempts'] == []
    assert 'postbuild_current_refresh' not in q and 'postbuild_terminal_partial' not in q
    tasks = ['VERIFY-RUNTIME-PARITY', 'VERIFY-RESTORE', 'VERIFY-PACKAGE-FRESHNESS',
        'VERIFY-CHECKSUM', 'VERIFY-RELEASE', 'VERIFY-FINAL-STATUS']
    assert context['tasks'] == tasks
    for task in tasks:
        q = call('attempt', vc, digest(vc), 'NATIVE-' + task + '-V4-ACTUAL.json', task)
        latest = q['postbuild_resume']['attempts'][-1]
        assert latest['task_id'] == task and latest['status'] == 'SUCCEEDED', 'Native task did not succeed'
        print(json.dumps({'verified_task': task, 'status': latest['status'],
            'revision': q['revision'], 'global_accepted': False, 'raw_memory_parity': False}), flush=True)
    print(json.dumps({'fixed_six_completed': True, 'revision': q['revision'],
        'queue_sha256': digest(Q), 'global_accepted': False, 'raw_memory_parity': False}), flush=True)

if __name__ == '__main__':
    main()
