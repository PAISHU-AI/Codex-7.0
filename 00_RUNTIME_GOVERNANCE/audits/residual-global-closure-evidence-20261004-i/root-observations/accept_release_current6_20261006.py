"""Root physical observation of the newly built Current, without runtime writes."""
import hashlib
import json
import os
import stat
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
N = O.parent / 'primary/closure-capability-repair-20261006/primary-caller-dependency-repair/release-source-applicability-repair'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def new_json(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as output:
        json.dump(value, output, ensure_ascii=False, indent=2)
        output.write('\n')


auth_path = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT6-DIRECT-EXACT-A2.json'
assert sha(auth_path) == '0ef94badea8a6323b6a40b45b82c553ae5242eccca0041aacfb3f370c19b6195'
auth = json.loads(auth_path.read_bytes())
command_path = N / 'CURRENT6-DIRECT-ACTUAL-COMMAND-RECEIPT.json'
command = json.loads(command_path.read_bytes())
assert command['exit_code'] == 0 and command['failure'] is None
assert command['authorization_sha256'] == sha(auth_path)
assert command['argv'] == auth['builder_argv']
assert command['temporary_map_absent'] and command['historical_queue_unchanged']
assert sha(N / 'current6-direct.stdout') == command['stdout_sha256']
assert sha(N / 'current6-direct.stderr') == command['stderr_sha256']
assert not Path(auth['builder_argv'][auth['builder_argv'].index('--expected-prestate') + 1]).exists()
for row in auth['source_live_guards']:
    path = Path(row['path'])
    assert not path.is_symlink() and sha(path) == row['sha256']
    assert stat.S_IMODE(path.stat().st_mode) == row['mode']
surface = P / '输出/资产包工作区/Current'
targets = {Path(row['path']): row for row in command['targets']}
assert set(surface.iterdir()) == set(targets) and len(targets) == 6
post = {}
for path, row in targets.items():
    assert path.resolve() == path and not path.is_symlink()
    assert sha(path) == row['sha256'] and stat.S_IMODE(path.stat().st_mode) == row['mode']
    post[str(path)] = row['sha256']
archive = surface / 'PAISHU-Codex-Current.zip'
assert post[str(archive)] != auth['current_pre_hashes'][str(archive)]
for content, sidecar in [(archive, surface / 'PAISHU-Codex-Current.SHA256.txt'),
                        (surface / 'PAISHU-Codex-Current.install.sh', surface / 'PAISHU-Codex-Current.install.sh.SHA256.txt'),
                        (surface / 'PAISHU-Codex-Current.system-prompt-runtime.txt', surface / 'PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt')]:
    words = sidecar.read_text().strip().split()
    assert words[0] == post[str(content)] and words[-1].lstrip('*') == content.name

sys.path.insert(0, str(P / 'scripts'))
from current_package_contract import scrub_package_brand_bytes, scrub_package_brand_text
from rights_source_selection_v3 import Selection

selection = Selection(P, Path(auth['source_policy_path']), auth['source_policy_sha256'])
assert selection.selected_skill_count == 338
crc_path = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT-CRC.json'
projection = []
with zipfile.ZipFile(archive) as z:
    members = len(z.infolist())
    assert not crc_path.exists()
    assert z.testzip() is None
    new_json(crc_path, {'schema': 'root/new-current-crc-v1',
                       'checked_at': datetime.now(timezone.utc).isoformat(),
                       'zip_sha256': post[str(archive)], 'zip_size': archive.stat().st_size,
                       'member_count': members, 'testzip_return': None, 'full_crc_runs': 1})
    relatives = {f'portable-runtime/.codex/skills/{row["path"]}'
                 for row in selection.selected if row['type'] == 'file'}
    relatives.update(selection.projected_files())
    relatives.update(('scripts/skill_material_ownership_supplement.py',
                      'scripts/skill_ownership_declarations.py',
                      'scripts/rights_source_selection.py', 'scripts/current_package_contract.py',
                      'scripts/validate_paishu_ceo_agent.py', 'scripts/verify_restored_runtime.sh',
                      'scripts/final_release_check.sh',
                      'docs/memory/evidence/index.jsonl', 'docs/memory/invalidations.jsonl',
                      '00_RUNTIME_GOVERNANCE/manifests/skill-material-ownership-supplement.json',
                      '00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json'))
    sdk = 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    relatives.update(sdk + name for name in ('postbuild_resume.py', 'postbuild_resume_bridge.py',
                                           'postbuild_resume_cli.py', 'task_queue.py', 'current_profile_v8.py'))
    relatives.update(sdk + f'task_queue_parts/part_{i:02d}.py' for i in range(1, 18))
    for relative in sorted(relatives):
        data = (P / relative).read_bytes()
        expected = scrub_package_brand_bytes(selection.project_bytes(relative, data))
        actual = z.read('PAISHU-Codex-Current/' + scrub_package_brand_text(relative))
        assert actual == expected, relative
        projection.append({'relative_path': relative,
                           'source_sha256': hashlib.sha256(data).hexdigest(),
                           'package_sha256': hashlib.sha256(actual).hexdigest(),
                           'projection_matches': True})
    assert sum(row['relative_path'].endswith('/OWNERSHIP-DECLARATION.md') for row in projection) == 227
selection.recheck()
proof = {'schema': 'root/postbuild-new-current-physical-acceptance-v1',
         'accepted_internal_physical': True, 'checked_at': datetime.now(timezone.utc).isoformat(),
         'current_post_hashes': post, 'six_delivery_targets': list(targets.values()),
         'exact_six_surface': True, 'sidecar_pairs': 3,
         'zip_sha256': post[str(archive)], 'zip_size': archive.stat().st_size, 'member_count': members,
         'crc_receipt_sha256': sha(crc_path), 'full_crc_runs': 1,
         'selected_skill_count': 338, 'source_projection_rows': projection,
         'ownership_declarations_checked': 227,
         'new_material_member_count': 2, 'new_sdk_entry_and_modules_checked': 4,
         'original_sdk_parts_checked': 17,
         'actual_build_command_receipt_path': str(command_path),
         'actual_build_command_receipt_sha256': sha(command_path),
         'source_policy_sha256': auth['source_policy_sha256'],
         'source_live_queue_guards_preserved': len(auth['source_live_guards']),
         'raw_HostMemory_parity': False, 'public_distribution_accepted': False,
         'global_accepted': False, 'Source_Live_Current_Queue_HostMemory_writes_by_Root': 0}
proof_path = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT-PHYSICAL-ACCEPTANCE.json'
new_json(proof_path, proof)
print(json.dumps({'acceptance_path': str(proof_path), 'sha256': sha(proof_path),
                  'zip_sha256': post[str(archive)], 'members': members,
                  'projection_files': len(projection), 'current_targets': 6, 'CRC': 'PASS'}))
