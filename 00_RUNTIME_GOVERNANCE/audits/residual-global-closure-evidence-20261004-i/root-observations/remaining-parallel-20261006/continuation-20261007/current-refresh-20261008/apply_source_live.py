"""One exact Root-reviewed Source6/Live5 deployment; no memory/Queue/Current writes."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

HERE = Path(__file__).resolve().parent
PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
PLAN_SHA = 'a0258ddb1e3a2d8930fb402d4550772937b5f508d6e9646ab54e52e7a964d980'

def digest(path):
    assert not path.is_symlink() and path.resolve() == path
    if not path.exists():
        return None
    s = path.stat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    plan_file = HERE / 'SOURCE-LIVE-DEPLOYMENT-PLAN.json'
    assert digest(plan_file) == PLAN_SHA
    plan = json.loads(plan_file.read_bytes())
    approval_file = HERE / 'SOURCE-LIVE-DEPLOYMENT-APPROVAL.json'
    approval = json.loads(approval_file.read_bytes())
    assert approval['decision'] == 'approved' and approval['plan_sha256'] == PLAN_SHA
    rows = plan['targets']
    assert len(rows) == 11 and sum(x['kind'] == 'Canonical Source' for x in rows) == 6
    assert len({x['target'] for x in rows}) == 11
    queue = PROJECT / '00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
    assert digest(queue) == plan['queue_pre_sha256']
    for row in rows:
        target = Path(row['target'])
        assert digest(target) == row['pre_sha256'], str(target)
        assert target.parent.is_dir() and target.parent.resolve() == target.parent
        if row['kind'] == 'Canonical Source':
            assert target.is_relative_to(PROJECT)
            assert digest(Path(row['input'])) == row['post_sha256']
        else:
            assert target.is_relative_to(Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent'))
    receipt_file = HERE / 'SOURCE-LIVE-DEPLOYMENT-RECEIPT.json'
    assert not receipt_file.exists()
    completed = []
    outcome = 'failed'
    try:
        for row in rows:
            target, source = Path(row['target']), Path(row['input'])
            assert digest(source) == row['post_sha256']
            raw = source.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == row['post_sha256']
            assert digest(target) == row['pre_sha256']
            mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else 0o644
            fd, temporary = tempfile.mkstemp(prefix='.paishu-current-refresh-', dir=target.parent)
            temporary = Path(temporary)
            try:
                with os.fdopen(fd, 'wb') as w:
                    w.write(raw)
                    w.flush()
                    os.fsync(w.fileno())
                temporary.chmod(mode)
                assert digest(target) == row['pre_sha256']
                os.replace(temporary, target)
            finally:
                temporary.unlink(missing_ok=True)
            assert digest(target) == row['post_sha256']
            completed.append({'target': str(target), 'sha256': row['post_sha256']})
        assert digest(queue) == plan['queue_pre_sha256']
        outcome = 'succeeded'
    finally:
        receipt = {'schema_version': 'paishu/root-exact-deployment-receipt-v1',
                   'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   'outcome': outcome, 'plan_sha256': PLAN_SHA,
                   'approval_sha256': digest(approval_file), 'completed': completed,
                   'queue_unchanged': digest(queue) == plan['queue_pre_sha256'],
                   'host_memory_mutation': False, 'current_mutation': False,
                   'rollback_performed': False}
        fd = os.open(receipt_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as w:
            json.dump(receipt, w, ensure_ascii=False, indent=2)
            w.write('\n')
        print(json.dumps({'outcome': outcome, 'completed': len(completed),
                          'receipt': str(receipt_file), 'receipt_sha256': digest(receipt_file)}))

if __name__ == '__main__':
    main()
