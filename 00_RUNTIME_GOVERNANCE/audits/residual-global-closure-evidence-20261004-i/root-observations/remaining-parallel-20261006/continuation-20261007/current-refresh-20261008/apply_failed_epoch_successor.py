"""Root-accepted exact Source4/Live3 repair; no Queue/Current/memory mutation."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import tempfile

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
C = Path(__file__).resolve().parent
B = C / 'failed-epoch-successor-candidate'
import sys
MAP_SHA = sys.argv[1]
assert len(MAP_SHA) == 64 and all(c in '0123456789abcdef' for c in MAP_SHA)

def digest(p):
    assert p.is_file() and not p.is_symlink() and p.resolve() == p and p.stat().st_nlink == 1
    return hashlib.sha256(p.read_bytes()).hexdigest()

def save(p, v):
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as w:
        json.dump(v, w, ensure_ascii=False, indent=2)
        w.write('\n')

def main():
    m = B / 'SUCCESSOR-SOURCE4-LIVE3-MAP.json'
    assert digest(m) == MAP_SHA
    packet = json.loads(m.read_bytes())
    source = packet['source_targets']
    live = [dict(row, target=row['live']) for row in packet['live_targets']]
    expected = {str(P / 'portable-runtime/.codex/agents/paishu-ceo-agent' / rel)
        for rel in ('scripts/postbuild_terminal_partial.py', 'scripts/task_queue.py', 'tests/test_current_refresh_resume.py')}
    expected |= {str(P / rel) for rel in ('docs/operations/current-refresh-resume.md',)}
    assert len(source) == 4 and len(live) == 3 and {r['source'] for r in source} == expected
    q = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
    qsha = digest(q)
    assert qsha == 'ce91da0cd10b41083d104b8097b9c9df0cb057f1bd500cd7615644f80b0292ea'
    for r in source:
        assert digest(Path(r['source'])) == r['pre_sha256']
        assert digest(Path(r['candidate'])) == r['post_sha256']
    for r in live:
        assert r['source'] in expected
        rel = Path(r['source']).relative_to(P / 'portable-runtime/.codex')
        assert Path(r['target']) == Path('/Users/hinchamtsang/.codex') / rel
        assert digest(Path(r['target'])) == r['pre_sha256']
    save(C / 'FAILED-EPOCH-SUCCESSOR-ROOT-APPROVAL.json', {'decision': 'approved', 'map_sha256': MAP_SHA,
        'basis': 'Standing user execution authorization; Root reviewed exact normal-failed child Source upgrade and retry bindings, actual R271 successful child archive, default-environment same-process 33-method regression and module-cache isolation repair; Primary acceptance and CQO scope_pass confirmed.',
        'source_targets': 4, 'live_targets': 3, 'queue_current_memory_write_authorized': False})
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
        out = C / 'FAILED-EPOCH-SUCCESSOR-DEPLOYMENT-RECEIPT.json'
        save(out, {'outcome': outcome, 'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'map_sha256': MAP_SHA, 'completed': done, 'queue_unchanged': digest(q) == qsha,
            'current_written': False, 'memory_written': False})
        print(json.dumps({'outcome': outcome, 'completed': len(done), 'receipt_sha256': digest(out)}))

if __name__ == '__main__':
    main()
