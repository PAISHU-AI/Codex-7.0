"""Apply the seven reviewed execution-mirror files with exact pre/post hashes."""
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
source_receipt = O / 'ROOT-PARALLEL-20261006-SOURCE7-ACTUAL.json'
plan = O / 'remaining-parallel-20261006/primary-repair-v2/LIVE-MAP-V2.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source_receipt) == 'b961541237910bdf09c0ff88fbcab8aa88c7d611add38dcd1e1a1b251c9300aa'
approved = {r['path']: r['post_sha256'] for r in json.loads(source_receipt.read_text())['targets']}
supplement = O / 'ROOT-PARALLEL-20261006-DEPENDENCY2-ACTUAL.json'
assert sha(supplement) == '2bb58b54491288b1d0be77bdb98a2e355417ff181226c299f24e0fe566f3aaa7'
approved.update({r['path']: r['post_sha256'] for r in json.loads(supplement.read_text())['targets']})
rows = json.loads(plan.read_text())['files']
extra = O / 'remaining-parallel-20261006/dependency-completion/SUPPLEMENT-LIVE-MAP.json'
rows += json.loads(extra.read_text())['files']
base = Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts')
names = {'postbuild_resume.py', 'postbuild_resume_bridge.py', 'postbuild_resume_cli.py',
         'current_profile_v8.py', 'task_queue.py', 'task_queue_parts/part_17.py',
         'prepare_source_upgrade_draft.py'}
assert len(rows) == 7 and {r['path'] for r in rows} == {str(base / n) for n in names}
q = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
qsha = sha(q)
assert qsha == '8efd6086dc44b18c023680e3edacd1b1ba1a760a55f3f67434e515ffb783e665'
pending = []
for row in rows:
    dst, src = Path(row['path']), Path(row['source_path'])
    assert src == P / 'portable-runtime/.codex' / dst.relative_to('/Users/hinchamtsang/.codex')
    assert approved[str(src)] == row['post_sha256'] == sha(src)
    for f in (dst, src):
        assert f.resolve() == f
        assert not any(x.is_symlink() for x in (f, *f.parents))
    assert src.is_file()
    assert (sha(dst) if dst.exists() else None) == row['pre_sha256']
    pending.append((row, src.read_bytes(), stat.S_IMODE(dst.stat().st_mode) if dst.exists() else 0o644))
result = {'schema': 'root/parallel-live7-actual/v1', 'targets': [],
          'authorization_basis': 'user explicitly authorized continuing all remaining runtime tasks',
          'Source_Current_Queue_HostMemory_DB_writes': 0}
for row, data, mode in pending:
    dst = Path(row['path'])
    assert (sha(dst) if dst.exists() else None) == row['pre_sha256']
    fd, tmp = tempfile.mkstemp(prefix='.' + dst.name + '.mirror-', dir=dst.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if row['pre_sha256'] is None:
            os.link(tmp, dst)
            os.unlink(tmp)
        else:
            os.replace(tmp, dst)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    assert sha(dst) == row['post_sha256']
    result['targets'].append({'path': str(dst), 'pre_sha256': row['pre_sha256'],
                              'post_sha256': sha(dst), 'mode': mode})
assert sha(q) == qsha
result.update(status='applied', queue_unchanged=True, target_count=7)
receipt = O / 'ROOT-PARALLEL-20261006-LIVE7-ACTUAL.json'
with receipt.open('x') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'status': 'applied', 'target_count': 7, 'receipt': str(receipt)}))
