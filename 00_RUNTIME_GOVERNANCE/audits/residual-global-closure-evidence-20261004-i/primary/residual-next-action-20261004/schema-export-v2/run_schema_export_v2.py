import argparse
import hashlib
import json
import os
import selectors
import signal
import stat
import subprocess
import time
from pathlib import Path

D = Path(__file__).resolve().parent
P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
PLAN = D / 'PLAN-v2.json'
PLAN_SHA = 'ed9fcb73d77a1d01d729428ec1d5bf9a48d3a784f80040e219378fb73f461c9d'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def no_symlinks(p):
    for a in [p, *p.parents]:
        if a.exists() or a.is_symlink():
            assert not a.is_symlink(), str(a)

def bounded_run(argv, env, cwd, out):
    started = time.monotonic()
    proc = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=True)
    sel = selectors.DefaultSelector()
    streams = {'stdout': bytearray(), 'stderr': bytearray()}
    for n, pipe in [('stdout', proc.stdout), ('stderr', proc.stderr)]:
        os.set_blocking(pipe.fileno(), False)
        sel.register(pipe, selectors.EVENT_READ, n)
    failure = None
    while sel.get_map():
        if time.monotonic() - started > 15:
            failure = 'timeout'
            break
        for key, _ in sel.select(0.1):
            data = os.read(key.fileobj.fileno(), 8192)
            if not data:
                sel.unregister(key.fileobj)
                continue
            name = key.data
            if len(streams[name]) + len(data) > 65536:
                streams[name].extend(data[:65536 - len(streams[name])])
                failure = name + '_limit'
                break
            streams[name].extend(data)
        if failure:
            break
    if failure and proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
    try:
        proc.wait(timeout=max(0.1, 15 - (time.monotonic() - started)))
    except subprocess.TimeoutExpired:
        failure = failure or 'exit_timeout'
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=2)
    try:
        os.killpg(proc.pid, 0)
        failure = failure or 'remaining_process_group'
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    sel.close()
    for n, data in streams.items():
        (out / n).write_bytes(bytes(data))
    return {'argv': argv, 'exit_code': proc.returncode,
            'elapsed_seconds': time.monotonic() - started,
            'limit_failure': failure, 'pid': proc.pid,
            'process_exited_and_reaped': proc.poll() is not None,
            'stdout_sha256': sha(out / 'stdout'),
            'stderr_sha256': sha(out / 'stderr')}

def output_inventory(root):
    rows = []
    total = 0
    for f in sorted(root.rglob('*')):
        no_symlinks(f)
        st = f.lstat()
        if stat.S_ISDIR(st.st_mode):
            continue
        assert stat.S_ISREG(st.st_mode) and f.suffix == '.json'
        assert st.st_size <= 2097152
        data = f.read_bytes()
        json.loads(data)
        total += len(data)
        rows.append({'path': str(f.relative_to(root)), 'bytes': len(data),
                     'sha256': hashlib.sha256(data).hexdigest()})
        assert len(rows) <= 1000 and total <= 16777216
    assert rows
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--authorization', required=True)
    ap.add_argument('--authorization-sha256', required=True)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    assert sha(PLAN) == PLAN_SHA
    plan = json.loads(PLAN.read_text())
    au = Path(args.authorization)
    no_symlinks(au)
    assert au.stat().st_mode & 0o777 == 0o600
    assert sha(au) == args.authorization_sha256
    authority = json.loads(au.read_text())
    assert au.resolve().parent == P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
    assert authority['root_decision'] == 'approved'
    assert authority.get('template_not_authority', False) is False
    profile = Path(plan['native_sandbox']['profile_path'])
    binary = Path(plan['binary']['path'])
    root = Path(plan['disposition_contract']['temp_root'])
    for f in [profile, binary]:
        no_symlinks(f)
    assert sha(profile) == plan['native_sandbox']['profile_sha256']
    assert sha(binary) == plan['binary']['sha256']
    assert authority['operation'] == 'tmp-isolated-schema-export-v2'
    assert authority['plan_sha256'] == PLAN_SHA
    assert authority['caller_sha256'] == sha(Path(__file__))
    assert authority['binary_sha256'] == sha(binary)
    assert authority['temp_root'] == str(root)
    assert authority['profile_sha256'] == sha(profile)
    assert authority['argvs'] == plan['argvs']
    assert authority['network_denied'] is True
    no_symlinks(root)
    assert not root.exists()
    assert plan['child_minimal_env']['HOME'] == '/Users/hinchamtsang'
    assert plan['child_minimal_env']['CODEX_HOME'] == '/Users/hinchamtsang/.codex'
    if not args.apply:
        print(json.dumps({'preflight': 'PASS', 'CLI_launches': 0,
                          'root_absent': True, 'plan_sha256': PLAN_SHA}))
        return
    evidence = D / 'execution-evidence'
    assert not evidence.exists()
    evidence.mkdir(mode=0o700)
    root.mkdir(mode=0o700)
    receipts = []
    failure = None
    inventories = {}
    try:
        for index, argv in enumerate(plan['argvs']):
            output = Path(argv[-1])
            assert output.parent == root and not output.exists()
            output.mkdir(mode=0o700)
            log = root / ('stage-' + str(index + 1))
            log.mkdir(mode=0o700)
            command = ['/usr/bin/sandbox-exec', '-f', str(profile), *argv]
            receipt = bounded_run(command, plan['child_minimal_env'], root, log)
            receipts.append(receipt)
            assert receipt['exit_code'] == 0 and receipt['limit_failure'] is None
            inventories[output.name] = output_inventory(output)
        assert sha(binary) == plan['binary']['sha256']
    except Exception as exc:
        failure = {'type': type(exc).__name__, 'detail': str(exc)[:512]}
    finally:
        for i in range(len(receipts)):
            log = root / ('stage-' + str(i + 1))
            for n in ['stdout', 'stderr']:
                (evidence / ('stage-' + str(i + 1) + '.' + n)).write_bytes((log / n).read_bytes())
        result = {'plan_sha256': PLAN_SHA, 'caller_sha256': sha(Path(__file__)),
                  'authorization_sha256': sha(au), 'binary_pre_post_sha256': sha(binary),
                  'same_binary': sha(binary) == plan['binary']['sha256'],
                  'native_sandbox_profile_sha256': sha(profile),
                  'actual_calls': receipts, 'inventories': inventories,
                  'failure': failure, 'temp_root_retained': str(root),
                  'network_or_Home_access_not_authorized': True,
                  'Source_Live_Current_Queue_Memory_mutation_authority': False,
                  'schema_is_not_current_Host_RPC_or_backend_attestation': True}
        (evidence / 'ACTUAL-EXECUTION-RECEIPT.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps({'exit': 0 if failure is None else 1,
                          'receipt': str(evidence / 'ACTUAL-EXECUTION-RECEIPT.json'),
                          'receipt_sha256': sha(evidence / 'ACTUAL-EXECUTION-RECEIPT.json'),
                          'calls': len(receipts), 'failure': failure}))
    if failure:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
