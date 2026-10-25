"""Root read-only byte verification; writes only an exclusive Root evidence receipt."""
import argparse, hashlib, json, os, stat, sys, zipfile
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D = P / '00_RUNTIME_GOVERNANCE/audits/paishu-mit-holder-default-20261003'
sys.path.insert(0, str(P / 'scripts'))
import current_package_contract as c
from audit_asset_pack_freshness import source_contract_inventory
from rights_source_selection_v3 import Selection

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

ap = argparse.ArgumentParser()
ap.add_argument('--surface', choices=['stage', 'current'], required=True)
a = ap.parse_args()
surface = Path('/private/tmp/paishu-current-mit-holder-review-20261003') if a.surface == 'stage' else P / c.CURRENT_DELIVERY_DIR
assert surface.is_dir() and not surface.is_symlink()
authpath = D / 'root-observations/ROOT-CURRENT6-A2-CONDITIONAL-APPROVAL-172.json'
assert digest(authpath) == 'ebdb3cd1a2fea99eeb5a0382e6be5323ce33302b2d2e88e85da06f89c9e8e471'
auth = json.loads(authpath.read_text())
assert {p.name for p in surface.iterdir()} == {Path(p).name for p in auth['target_realpaths']}
selection = Selection(P, D / 'final-source-selection/FINAL-SOURCE-SELECTION-POLICY.json', '00a4205c76689b1310d44af588b9cbba9445265c7d5d16eea258eb2798466d09')
raw, missing = source_contract_inventory(P)
assert not missing
expected = selection.expected(raw)
actual = {}
zip_path = surface / 'PAISHU-Codex-Current.zip'
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == len(set(z.namelist()))
    for entry in z.infolist():
        assert not entry.is_dir() and entry.filename.startswith('PAISHU-Codex-Current/')
        relative = entry.filename.split('/', 1)[1]
        assert relative not in actual
        actual[relative] = hashlib.sha256(z.read(entry)).hexdigest()
    assert actual == expected
    plan = json.loads((D / 'EXACT9-PLAN-V2.json').read_text())
    for row in plan['target_rows'][:8]:
        relative = row['target']
        assert z.read('PAISHU-Codex-Current/' + relative) == (P / relative).read_bytes()
    for row in plan['upstream_license_preservation']:
        assert digest(P / row['path']) == row['sha256']
        assert z.read('PAISHU-Codex-Current/' + row['path']) == (P / row['path']).read_bytes()
    member_count = len(z.infolist())
for name, sidecar in [('PAISHU-Codex-Current.zip','PAISHU-Codex-Current.SHA256.txt'), ('PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.install.sh.SHA256.txt'), ('PAISHU-Codex-Current.system-prompt-runtime.txt','PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt')]:
    assert (surface / sidecar).read_text() == digest(surface / name) + '  ' + name + '\n'
rows = []
for p in sorted(surface.iterdir()):
    s = p.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_uid == os.getuid()
    assert stat.S_IMODE(s.st_mode) == (0o755 if p.name.endswith('.install.sh') else 0o644)
    rows.append(dict(path=str(p),sha256=digest(p),mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,dev=s.st_dev,inode=s.st_ino,uid=s.st_uid,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns))
q = json.loads((P / '00_RUNTIME_GOVERNANCE/queues/queue-20261003-sol-paishu-mit-holder-successor.json').read_text())
if a.surface == 'stage':
    assert q['revision'] == 173 and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['attempts'] == 0
    assert all(digest(Path(p)) == h for p,h in auth['current_pre_hashes'].items())
else:
    assert not Path('/private/tmp/paishu-current-mit-holder-review-20261003').exists()
selection.recheck()
receipt = dict(accepted=True, surface=a.surface, files=rows, member_count=member_count, crc=True, full_actual_zip_inventory_equals_current_source=True, source_eight_and_six_upstream_license_bytes_equal=True, upstream_copyright_preserved=True, current_unchanged=(a.surface=='stage'), queue_revision_observed=q['revision'], source_root_sha256='fcd6f782429db1f95e2ec634424fad0f2c7b0bbd59c479fe0ab9ded9d879f5d3', public_rights_granted=False, HostMemory_writes=0)
out = D / ('root-observations/ACTUAL-' + a.surface.upper() + '-PACKAGE-INDEPENDENT-ACCEPTANCE.json')
fd = os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:
    f.write(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(receipt=str(out),sha256=digest(out),zip_sha256=digest(zip_path),zip_bytes=zip_path.stat().st_size,members=member_count)))
