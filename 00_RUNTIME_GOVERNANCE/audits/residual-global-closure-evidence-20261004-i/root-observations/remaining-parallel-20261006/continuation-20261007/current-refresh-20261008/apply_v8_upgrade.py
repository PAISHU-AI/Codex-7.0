"""Root-accepted exact Source8/Live7 repair; no Queue/Current/memory mutation."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import tempfile

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
C = Path(__file__).resolve().parent
B = C.parent / 'current-refresh-resume-candidate-20261008/v8-upgrade-candidate'
MAP_SHA = '86ffeccf3c2baebf2442fdb3fdf28cbb28b61821f58fec61711f7aa1fd9c9718'

def digest(p):
    assert p.is_file() and not p.is_symlink() and p.resolve() == p and p.stat().st_nlink == 1
    return hashlib.sha256(p.read_bytes()).hexdigest()

def save(p, v):
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as w:
        json.dump(v, w, ensure_ascii=False, indent=2)
        w.write('\n')

def main():
    m = B / 'V8-SOURCE8-LIVE7-MAP.json'
    assert digest(m) == MAP_SHA
    packet = json.loads(m.read_bytes())
    source, live = packet['source_targets'], packet['live_targets']
    expected = {str(P / 'portable-runtime/.codex/agents/paishu-ceo-agent' / rel)
        for rel in ('scripts/current_profile_v8.py', 'scripts/postbuild_resume.py', 'scripts/postbuild_terminal_partial.py', 'scripts/task_queue_parts/part_17.py', 'scripts/task_queue.py', 'tests/test_current_refresh_resume.py', 'tests/test_postbuild_terminal_partial.py')}
    expected |= {str(P / rel) for rel in ('docs/operations/current-refresh-resume.md',)}
    assert len(source) == 8 and len(live) == 7 and {r['source'] for r in source} == expected
    q = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
    qsha = digest(q)
    assert qsha == '6088b6f535fabbceb0a614a460d304855f5e836589182946dd311e657213c2c1'
    for r in source:
        assert digest(Path(r['source'])) == r['pre_sha256']
        assert digest(Path(r['candidate'])) == r['post_sha256']
    for r in live:
        assert r['source'] in expected
        rel = Path(r['source']).relative_to(P / 'portable-runtime/.codex')
        assert Path(r['target']) == Path('/Users/hinchamtsang/.codex') / rel
        assert digest(Path(r['target'])) == r['pre_sha256']
    save(C / 'V8-UPGRADE-ROOT-APPROVAL.json', {'decision': 'approved', 'map_sha256': MAP_SHA,
        'basis': 'Standing user execution authorization; Root reviewed exact V8 projection/source-upgrade code delta, actual R260 success predecessor, five actual targeted tests and readonly real-project projection evidence; Primary acceptance and CQO scope_pass confirmed.',
        'source_targets': 8, 'live_targets': 7, 'queue_current_memory_write_authorized': False})
    done = []
    outcome = 'failed'
    try:
        for rows, input_key, target_key in ((source, 'candidate', 'source'), (live, 'source', 'target')):
            for r in rows:
                src, dst = Path(r[input_key]), Path(r[target_key])
                assert digest(src) == r['post_sha256'] and digest(dst) == r['pre_sha256']
                raw = src.read_bytes()
                fd, name = tempfile.mkstemp(prefix='.paishu-summary-repair-', dir=dst.parent)
                temp = Path(name)
                try:
                    with os.fdopen(fd, 'wb') as w:
                        w.write(raw)
                        w.flush()
                        os.fsync(w.fileno())
                    temp.chmod(dst.stat().st_mode & 0o777)
                    assert digest(dst) == r['pre_sha256']
                    os.replace(temp, dst)
                finally:
                    temp.unlink(missing_ok=True)
                assert digest(dst) == r['post_sha256']
                done.append({'target': str(dst), 'sha256': r['post_sha256']})
        assert digest(q) == qsha
        outcome = 'succeeded'
    finally:
        out = C / 'V8-UPGRADE-DEPLOYMENT-RECEIPT.json'
        save(out, {'outcome': outcome, 'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'map_sha256': MAP_SHA, 'completed': done, 'queue_unchanged': digest(q) == qsha,
            'current_written': False, 'memory_written': False})
        print(json.dumps({'outcome': outcome, 'completed': len(done), 'receipt_sha256': digest(out)}))

if __name__ == '__main__':
    main()
