"""Root independent read-only verification of the one native H Current build."""
import datetime
import hashlib
import json
import stat
import sys
import unicodedata
import zipfile
from pathlib import Path, PurePosixPath

p = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d = p / '00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/root-observations'
sys.path.insert(0, str(p / 'scripts'))
from rights_source_selection_v3 import Selection
from current_package_contract import scrub_package_brand_bytes

def sha(data):
    return hashlib.sha256(data).hexdigest()

qp = p / '00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
q = json.loads(qp.read_text())
t = q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']
assert t['status'] == 'SUCCEEDED'
evidence_path = p / '00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/primary/lifecycle-h/H-CURRENT6-ORDINARY-PHYSICAL-POSTSTATE-EVIDENCE.json'
evidence_bytes = evidence_path.read_bytes()
assert sha(evidence_bytes) == '48e1aa2a3520a243e5b07f027cf61b0e7eace921a2302eba1aa49dc6d5c25dbf'
assert str(evidence_path) in t['result']['evidence_refs']
assert 'current_build_settlement_receipt' not in t['result']
evidence = json.loads(evidence_bytes)
assert evidence['actual_build_count'] == 1 and evidence['build_exit_code'] == 0
assert evidence['delegated_phase'] is False
post = evidence['current_post_hashes']
surface = p / '输出/资产包工作区/Current'
assert set(str(x) for x in surface.iterdir()) == set(post)
assert len(post) == 6
actual = {name: sha(Path(name).read_bytes()) for name in post}
assert actual == post
zp = surface / 'PAISHU-Codex-Current.zip'
assert actual[str(zp)] != '9b05f76680f5298e1dc0767de0644bf4d6644426cf0c420f2d7e696e3f4bf56b'
for payload, side in [(zp, surface/'PAISHU-Codex-Current.SHA256.txt'),
        (surface/'PAISHU-Codex-Current.install.sh', surface/'PAISHU-Codex-Current.install.sh.SHA256.txt'),
        (surface/'PAISHU-Codex-Current.system-prompt-runtime.txt', surface/'PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt')]:
    assert side.read_text().split()[0] == actual[str(payload)]
policy = p / '00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/root-observations/ROOT-G-BOUND-CURRENT-SOURCE-POLICY.json'
selection = Selection(p, policy, 'a802bef38ee7f8726b395872344983fd73a90a4f46dd6c2eb1c9222a28dd7d63')
old = json.loads((p/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/root-observations/ROOT-G-CURRENT-INDEPENDENT-CRC-SOURCE24-ACCEPTANCE.json').read_text())
checks = []
with zipfile.ZipFile(zp) as z:
    assert z.testzip() is None
    infos = z.infolist()
    normalized = [unicodedata.normalize('NFC', i.filename).casefold() for i in infos]
    assert len(normalized) == len(set(normalized))
    for i in infos:
        path = PurePosixPath(i.filename)
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in i.filename
        assert path.parts[0] == 'PAISHU-Codex-Current'
        assert not stat.S_ISLNK(i.external_attr >> 16)
    for row in old['checks']:
        rel = row['source']
        data = (p/rel).read_bytes()
        projected = scrub_package_brand_bytes(selection.project_bytes(rel, data))
        member = 'PAISHU-Codex-Current/' + rel
        body = z.read(member)
        assert body == projected, rel
        checks.append({'source':rel,'member':member,'source_sha256':sha(data),
                       'expected_projected_sha256':sha(projected),'member_sha256':sha(body),'accepted':True})
    memory_members = [i.filename for i in infos if '/portable-runtime/.codex/memories/' in i.filename and not i.is_dir()]
    assert memory_members == ['PAISHU-Codex-Current/portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md']
opening = json.loads((d/'ROOT-H-OPENING-FREEZE.json').read_text())
engine = p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
assert sha(engine.read_bytes()) == opening['Source_engine_sha256']
for name, expected in opening['Source_parts_sha256'].items():
    assert sha((engine.parent/'task_queue_parts'/name).read_bytes()) == expected
assert actual == {name:sha(Path(name).read_bytes()) for name in post}
out = {'schema':'paishu/H-root-current-independent-acceptance-v1',
       'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'accepted':True,'global_accepted':False,'accepted_scope':'exact six internal Current and 24 source projections',
       'queue_revision_observed':q['revision'],'zip_sha256':actual[str(zp)],'zip_bytes':zp.stat().st_size,
       'zip_members':len(infos),'crc_all_members_pass':True,'unique_NFC_casefold_names':True,
       'safe_relative_names_no_symlinks':True,'surface_exact_six':True,'sidecars_all_three_pass':True,
       'current_post_hashes':actual,'checks':checks,'memory_members':memory_members,
       'Source_engine_and17_parts_unchanged':True,'whole_distribution_rights':False,
       'writes':{'Source':0,'Live':0,'Current':0,'HostMemory':0}}
target = d/'ROOT-H-CURRENT-INDEPENDENT-CRC-SOURCE24-ACCEPTANCE.json'
assert not target.exists()
target.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['accepted','global_accepted','zip_sha256','zip_bytes','zip_members','queue_revision_observed']}))
