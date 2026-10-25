"""Root-accepted exact Source4/Live5 repair; no Queue/Current/memory mutation."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import tempfile

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
C = Path(__file__).resolve().parent
B = C / 'failed-epoch-refresh-candidate'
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
    m = B / 'FAILED-EPOCH-SOURCE4-LIVE3-MAP.json'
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
    assert qsha == '73f7378e8a7dc4046c57e3a57d0fc9851e605187c23dd9569b315dccb78c2016'
    for r in source:
        assert digest(Path(r['source'])) == r['pre_sha256']
        assert digest(Path(r['candidate'])) == r['post_sha256']
    extra = C / 'ROOT-FIXTURE-SOURCE2-LIVE2-MAP.json'
    assert digest(extra) == '17ae2ece00278465af5eba7c91c2d8412511ad9f789e2da48b5094e2b81a931b'
    extras = json.loads(extra.read_bytes())['rows']
    extra_expected = {str(P / 'portable-runtime/.codex/agents/paishu-ceo-agent/tests' / name)
        for name in ('test_postbuild_terminal_partial.py','test_v7_internal_current_selection.py')}
    assert len(extras) == 2 and {r['source'] for r in extras} == extra_expected
    for row in extras:
        assert digest(Path(row['source'])) == row['post_sha256']
    live = live + extras
    for r in live:
        assert r['source'] in expected | extra_expected
        rel = Path(r['source']).relative_to(P / 'portable-runtime/.codex')
        assert Path(r['target']) == Path('/Users/hinchamtsang/.codex') / rel
        assert digest(Path(r['target'])) == r['pre_sha256']
    save(C / 'FAILED-EPOCH-ROOT-APPROVAL.json', {'decision': 'approved', 'map_sha256': MAP_SHA,
        'basis': 'Standing user execution authorization; Root reviewed exact normal-failed-epoch transaction and archive bindings, actual R268 failed predecessor, default-environment 30-method regression and real child-runtime fixture repair; Primary acceptance and CQO scope_pass confirmed.',
        'source_targets': 4, 'live_targets': 5, 'queue_current_memory_write_authorized': False})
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
        out = C / 'FAILED-EPOCH-DEPLOYMENT-RECEIPT.json'
        save(out, {'outcome': outcome, 'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'map_sha256': MAP_SHA, 'completed': done, 'queue_unchanged': digest(q) == qsha,
            'current_written': False, 'memory_written': False})
        print(json.dumps({'outcome': outcome, 'completed': len(done), 'receipt_sha256': digest(out)}))

if __name__ == '__main__':
    main()
