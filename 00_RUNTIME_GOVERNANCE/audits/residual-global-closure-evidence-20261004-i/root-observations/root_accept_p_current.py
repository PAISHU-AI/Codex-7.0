"""Root-owned new-P physical acceptance; no runtime mutation or repeated CRC."""
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
D = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p'
Q = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261005-license-successor-repair-p.json'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_new(path, value):
    assert not path.exists(), str(path)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

q = json.loads(Q.read_text())
t = q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']
assert t['status'] == 'SUCCEEDED' and t['attempts'] == 1
surface = P / '输出/资产包工作区/Current'
ap = O / 'ROOT-LINEAGE-P173-CURRENT6-ACTUAL-NATIVE-BUILD-APPROVAL.json'
a = json.loads(ap.read_text())
targets = [Path(path) for path in a['target_realpaths']]
assert set(surface.iterdir()) == set(targets)
zp = surface / 'PAISHU-Codex-Current.zip'
zip_sha = sha(zp)
assert zip_sha != a['current_pre_hashes'][str(zp)]
rows = [{'path':str(f), 'name':f.name, 'sha256':sha(f),
         'size':f.stat().st_size, 'mode':f.stat().st_mode & 511} for f in targets]
crc_path = O / 'ROOT-LINEAGE-P-CURRENT-ZIP-CRC-ACTUAL-RECEIPT.json'
resume = sys.argv[1:] == ['--resume-projection']
assert (crc_path.exists() if resume else not crc_path.exists())
with zipfile.ZipFile(zp) as z:
    members = len(z.infolist())
    if resume:
        prior_crc = json.loads(crc_path.read_text())
        assert prior_crc['zip_sha256']==zip_sha and prior_crc['member_count']==members
        assert prior_crc['CRC_actual_passed_once'] is True
    else:
        assert z.testzip() is None
        write_new(crc_path, {'schema':'paishu/root-p-new-zip-crc-v1',
              'checked_at':datetime.now(timezone.utc).isoformat(),
              'zip_sha256':zip_sha, 'zip_size':zp.stat().st_size,
              'member_count':members, 'testzip_return':None,
              'CRC_actual_passed_once':True})
    for content, sidecar in [(zp, surface/'PAISHU-Codex-Current.SHA256.txt'),
          (surface/'PAISHU-Codex-Current.install.sh',surface/'PAISHU-Codex-Current.install.sh.SHA256.txt'),
          (surface/'PAISHU-Codex-Current.system-prompt-runtime.txt',surface/'PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt')]:
        parts = sidecar.read_text().strip().split()
        assert parts[0] == sha(content) and parts[-1].lstrip('*') == content.name
    sys.path.insert(0,str(P/'scripts'))
    from rights_source_selection_v3 import Selection
    from current_package_contract import scrub_package_brand_bytes, scrub_package_brand_text, INCLUDED_PATHS
    policy=O/'ROOT-LINEAGE-O-CURRENT-INTERNAL-SOURCE-POLICY.json'
    sel=Selection(P,policy,'37f612040563f52b940e2ef2b488f912226077d9627bf7c22c6bcc23bce8cdeb')
    sel.recheck()
    old=json.loads((O/'ROOT-LINEAGE-O-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json').read_text())
    rels={r['relative_path'] for r in old['source_projection_rows']}
    rels.update(['scripts/skill_ownership_declarations.py',
       '00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json'])
    assert 'tests' not in INCLUDED_PATHS
    assert sha(P/'tests/test_skill_ownership_declarations.py')=='a04c6f5ad22484c217d87a038e26363d9948afade1725690458c2f7052514c51'
    assert 'PAISHU-Codex-Current/tests/test_skill_ownership_declarations.py' not in z.namelist()
    projection=[]
    for rel in sorted(rels):
        source=(P/rel).read_bytes()
        expected=scrub_package_brand_bytes(sel.project_bytes(rel,source))
        member='PAISHU-Codex-Current/'+scrub_package_brand_text(rel)
        actual=z.read(member)
        assert actual==expected, rel
        projection.append({'relative_path':rel,'source_sha256':hashlib.sha256(source).hexdigest(),
           'package_sha256':hashlib.sha256(actual).hexdigest(),'projected_bytes_match':True})
    declarations=[r for r in projection if r['relative_path'].endswith('/OWNERSHIP-DECLARATION.md')]
    assert len(declarations)==227
    old_licenses=json.loads((O/'ROOT-OWNER-M-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json').read_text())['ownership_scoped_LICENSE_rows']
    assert len(old_licenses)==32
    literal_existing_license_count=0
    existing_license_projections=[]
    for row in old_licenses:
        rel=row['path']; source=(P/rel).read_bytes()
        actual=z.read('PAISHU-Codex-Current/'+scrub_package_brand_text(rel))
        assert row['Source_sha256']==sha(P/rel)
        assert actual==scrub_package_brand_bytes(sel.project_bytes(rel,source))
        literal_existing_license_count+=int(actual==source)
        existing_license_projections.append({'relative_path':rel,'Source_unchanged':True,
            'Source_sha256':sha(P/rel),'package_sha256':hashlib.sha256(actual).hexdigest(),
            'literal_byte_parity':actual==source,'contract_projection_match':True})
    upstream=['portable-runtime/.codex/skills/'+name+'/LICENSE' for name in ['doubt-driven-development','idea-refine','interview-me']]
    upstream += ['portable-runtime/.codex/skills/paishu-ppt-skill-main/assets/'+name for name in ['motion.LICENSE.md','framer-motion.LICENSE.md']]
    for rel in upstream:
        assert z.read('PAISHU-Codex-Current/'+scrub_package_brand_text(rel))==(P/rel).read_bytes()
inv=json.loads((D/'P-CURRENT6-CANONICAL-ACTUAL-INVOCATION.json').read_text())
temporary=Path(inv['argv'][inv['argv'].index('--expected-prestate')+1])
assert temporary.parent.name.startswith('paishu-current-approved-map-p-')
assert not temporary.exists() and not temporary.parent.exists()
proof={'schema':'paishu/root-lineage-p-current6-physical-projection-acceptance-v1',
    'accepted':True,'scope':'new internal Current with Source3 compatibility repair and preserved Source9/review2/Snapshot1/P14',
    'zip_sha256':zip_sha,'zip_size':zp.stat().st_size,'member_count':members,
    'CRC_actual_passed_once':True,'CRC_receipt_sha256':sha(crc_path),
    'six_delivery_targets':rows,'exact_six_only':True,'sidecar_pairs':3,
    'source_projection_rows':projection,'ownership_declarations_checked':227,
    'unchanged_existing_scoped_LICENSE_count':32,'new_upstream_LICENSE_exact_byte_parity':5,
    'existing_scoped_LICENSE_literal_package_byte_parity_count':literal_existing_license_count,
    'existing_scoped_LICENSE_package_projection_rows':existing_license_projections,
    'Source3_tests_source_only_not_packaged':True,
    'canonical_Source3_independent_acceptance_sha256':sha(O/'ROOT-LINEAGE-RELEASE-BASELINE-SOURCE3-PHYSICAL-INDEPENDENT-ACCEPTANCE.json'),
    'Root_first_projection_failure':{'chunk':'5da589','cause':'Root wrongly expected source-only tests in Current INCLUDED_PATHS',
        'diagnostic_chunks':['26cddf','3aed30'],'repair':'Read actual unchanged contract; verified source-only test SHA and resumed projection only',
        'CRC_or_build_repeated':False,'Source_mutation':False},
    'Root_LICENSE_literal_expectation_failure':{'chunk':'c04c1c','diagnostic_chunk':'565fbe',
        'cause':'Root expected literal parity for all existing licenses; prototype-distiller uses the existing white-label scrub contract',
        'repair':'Verified all32 unchanged Source hashes and all32 actual contract projections,31 literal parity',
        'CRC_or_build_repeated':False,'Source_mutation':False},
    'native_build_result_sha256':sha(D/'P-CURRENT6-ACTUAL-BUILD-RESULT.json'),
    'temporary_prestate_map_and_parent_absent':True,'raw_HostMemory_parity':False,
    'public_distribution_accepted':False,'global_accepted':False,
    'Source_Live_Current_Queue_HostMemory_writes_by_Root':0}
write_new(O/'ROOT-LINEAGE-P-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json',proof)
print(json.dumps({k:v for k,v in proof.items() if k not in ['source_projection_rows','six_delivery_targets']}))
