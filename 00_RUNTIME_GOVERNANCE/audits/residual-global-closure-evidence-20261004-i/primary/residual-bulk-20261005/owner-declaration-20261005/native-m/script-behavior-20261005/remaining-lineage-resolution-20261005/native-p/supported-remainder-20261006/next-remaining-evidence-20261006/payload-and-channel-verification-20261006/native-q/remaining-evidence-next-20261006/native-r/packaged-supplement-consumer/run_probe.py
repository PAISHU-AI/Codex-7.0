"""Two real consumers of seven frozen package members; no full archive test."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import zipfile

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
args = argparse.ArgumentParser()
args.add_argument('--plan', required=True, type=Path)
args.add_argument('--plan-sha256', required=True)
args.add_argument('--authorization', required=True, type=Path)
args.add_argument('--authorization-sha256', required=True)
a = args.parse_args()
assert sha(a.plan) == a.plan_sha256
assert sha(a.authorization) == a.authorization_sha256
assert stat.S_IMODE(a.authorization.stat().st_mode) == 0o600
plan = json.loads(a.plan.read_text())
authority = json.loads(a.authorization.read_text())
assert authority['approved'] is True
assert authority['plan_sha256'] == a.plan_sha256
assert authority['caller_sha256'] == sha(__file__)
assert authority['zip_sha256'] == plan['zip_sha256']
fixture = Path(plan['fixture_path'])
assert authority['fixture_path'] == str(fixture)
assert fixture.parent == Path('/private/tmp')
assert not fixture.exists() and not fixture.is_symlink()
output = Path(plan['output_dir'])
assert output == Path(__file__).resolve().parent
archive_path = Path(plan['zip_path'])
assert sha(archive_path) == plan['zip_sha256']
assert len(plan['members']) == 7
assert len({r['member'] for r in plan['members']}) == 7
assert all(r['member'] == 'PAISHU-Codex-Current/' + r['relative_path'] for r in plan['members'])
for row in plan['members']:
    rel = PurePosixPath(row['relative_path'])
    assert not rel.is_absolute() and '..' not in rel.parts
for name in ['positive.stdout', 'positive.stderr', 'negative.stdout', 'negative.stderr', 'ACTUAL-RECEIPT.json']:
    assert not (output / name).exists()
created = False
commands = []
try:
    fixture.mkdir(mode=0o700)
    created = True
    initial = fixture.stat()
    with zipfile.ZipFile(archive_path) as archive:
        for row in plan['members']:
            info = archive.getinfo(row['member'])
            assert not info.is_dir() and info.file_size == row['size'] <= 2_000_000
            assert not stat.S_ISLNK(info.external_attr >> 16)
            data = archive.read(row['member'])
            assert hashlib.sha256(data).hexdigest() == row['sha256']
            target = fixture / row['relative_path']
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    code = """import json,sys
from pathlib import Path
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'scripts'))
from skill_material_ownership_supplement import verify_natural_current
if sys.argv[2]=='positive':
 result=verify_natural_current(root)
 assert result['self_contained'] is True
 assert result['whole_package_rights_closed'] is False
 assert result['redistribution_grant_created'] is False
 print(json.dumps({'case':'positive','result':result}))
else:
 try: verify_natural_current(root)
 except ValueError as error:
  assert str(error)=='rights_supplement_material_drift'
  print(json.dumps({'case':'negative','error_code':str(error),'rejected':True}))
 else: raise AssertionError('tampered reference accepted')
"""
    for case in ['positive', 'negative']:
        if case == 'negative':
            material = fixture / 'portable-runtime/.codex/skills/04-backend-design/references/service-boundaries.md'
            material.write_bytes(material.read_bytes() + b'\nfixture-only tamper\n')
        argv = [sys.executable, '-I', '-S', '-B', '-c', code, str(fixture), case]
        result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        for ext, data in [('stdout', result.stdout), ('stderr', result.stderr)]:
            with (output / (case + '.' + ext)).open('xb') as stream:
                stream.write(data)
        commands.append({'case': case, 'argv': argv, 'exit_code': result.returncode,
                         'stdout_sha256': hashlib.sha256(result.stdout).hexdigest(),
                         'stderr_sha256': hashlib.sha256(result.stderr).hexdigest()})
        if result.returncode != 0:
            raise RuntimeError('consumer case failed: ' + case)
finally:
    if created:
        current = fixture.lstat()
        assert stat.S_ISDIR(current.st_mode)
        assert (current.st_dev, current.st_ino) == (initial.st_dev, initial.st_ino)
        shutil.rmtree(fixture)
    receipt = {'commands': commands, 'zip_sha256': plan['zip_sha256'],
               'plan_sha256': a.plan_sha256, 'caller_sha256': sha(__file__),
               'fixture_path': str(fixture), 'fixture_absent_after': not fixture.exists(),
               'member_crc_implicit': True, 'full_testzip_run': False,
               'Source_Live_Current_Queue_HostMemory_DB_writes': 0,
               'canonical_source_review_sha256': next(r['canonical_source_sha256'] for r in plan['members'] if r['relative_path'].endswith('/skill-source-review.json')),
               'actual_packaged_source_review_sha256': next(r['sha256'] for r in plan['members'] if r['relative_path'].endswith('/skill-source-review.json'))}
    with (output / 'ACTUAL-RECEIPT.json').open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    print(json.dumps(receipt))
