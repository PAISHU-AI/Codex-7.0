"""One actual project hook after independent current-epoch required7 acceptance."""
import hashlib
import json
import os
import stat
import subprocess
import time
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
I = O.parent
D = I / 'primary/closure-capability-repair-20261006/primary-caller-dependency-repair/release-source-applicability-repair'
fs = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
acceptancep = O / 'ROOT-RESUME-20261006-RELEASE-ACTUAL-REQUIRED7-INDEPENDENT-ACCEPTANCE.json'
accepted = json.loads(acceptancep.read_bytes())
assert accepted['all7_accepted_internal'] and accepted['active_attempts'] == 0
assert accepted['global_accepted'] is False and accepted['raw_memory_parity'] is False
queue = Path(accepted['queue_path'])
assert fs(queue) == accepted['queue_sha256']
paths = {Path(x['path']) for x in json.loads((D / 'CURRENT6-SOURCE-LIVE-GUARDS.json').read_bytes())}
paths.update(Path(x) for x in accepted['current_post_hashes'])
paths.update((acceptancep, I / 'PAYLOAD-CHANNEL-VERIFICATION-RESULT-20261006.md',
    P / '00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md', I / 'DELIVERY-RECEIPT.json'))
for rel in ('scripts/post_delivery_closeout.sh', 'scripts/post_delivery_memory_update.py', 'scripts/clean_after_delivery.py'):
    paths.add(P / rel)
guards = []
for path in sorted(paths):
    assert path.is_file() and not path.is_symlink()
    guards.append({'path': str(path), 'sha256': fs(path), 'mode': stat.S_IMODE(path.stat().st_mode)})
argv = ['bash', str(P / 'scripts/post_delivery_closeout.sh'),
    '--title', '构建后实际续接与Current内部验收',
    '--summary', 'Source与Live修复已落地，新Current实物及实际续接七门通过；旧失败保留，原始Host Memory和外部验收保持分开。',
    '--deliverable', str(I / 'PAYLOAD-CHANNEL-VERIFICATION-RESULT-20261006.md'),
    '--validation', 'Root独立required7验收、一次新ZIP完整CRC、3301源码投影、实际包内三例0/0/2通过。',
    '--memory', '本项目构建后续接必须由独立Root上下文绑定Source、Live、Current六件和队列前态，并保留完整旧失败阶段；元数据稳定与Current内部验收不能替代Host Memory原始字节一致。']
receiptp = O / 'ROOT-RESUME-20261006-RELEASE-DELIVERY-CLOSEOUT-ACTUAL-RECEIPT.json'
assert not receiptp.exists()
started = time.time()
result = subprocess.run(argv, cwd=P, capture_output=True)
for side, data in (('stdout', result.stdout), ('stderr', result.stderr)):
    p = O / ('caller-delivery-closeout.' + side)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)
evidence = {'schema': 'root/project-delivery-hook-actual-receipt-v1', 'argv': argv,
    'exit_code': result.returncode, 'elapsed_seconds': time.time() - started,
    'stdout_sha256': hashlib.sha256(result.stdout).hexdigest(),
    'stderr_sha256': hashlib.sha256(result.stderr).hexdigest(), 'guards_before': guards,
    'accepted': False, 'cleanup_deletions': 0, 'Portable_Live_Host_memory_writes': 0}
for row in guards:
    p = Path(row['path'])
    assert fs(p) == row['sha256'] and stat.S_IMODE(p.stat().st_mode) == row['mode']
assert result.returncode == 0
lines = result.stdout.decode().splitlines()
proposals = [x.removeprefix('memory_proposal=') for x in lines if x.startswith('memory_proposal=')]
assert len(proposals) == 1
proposal = Path(proposals[0])
assert proposal.parent == P / 'memory_staging/post-delivery' and not proposal.is_symlink()
assert stat.S_IMODE(proposal.stat().st_mode) == 0o600
assert 'Mutation Authority: `false`' in proposal.read_text()
assert lines.count('mutation_authority=false') >= 1
counts = [int(x.split('=')[1]) for x in lines if x.startswith('cleanup_targets=')]
assert len(counts) == 1
evidence.update(accepted=True, protected_targets_unchanged=len(guards),
    proposal_path=str(proposal), proposal_sha256=fs(proposal),
    proposal_mode='0600', proposal_mutation_authority=False,
    readonly_residue_candidates=counts[0], cleanup_performed=False)
fd = os.open(receiptp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
with os.fdopen(fd, 'w', encoding='utf-8') as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'receipt_path': str(receiptp), 'sha256': fs(receiptp),
    'proposal_path': str(proposal), 'protected_targets': len(guards),
    'readonly_residue_candidates': counts[0], 'cleanup_deletions': 0}))
