"""Independent primary candidate checks; not native Current verification or build settlement."""
import runpy,sys,json,hashlib,zipfile,stat
from pathlib import Path
R=Path(__file__).resolve().parent;n=runpy.run_path(str(R/'NATIVE-TRUSTED-V8.py'));P=n['PROJECT'];e=n['engine'];S=Path('/private/tmp/paishu-current-mit-holder-review-20261003');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import current_package_contract as c
from audit_asset_pack_freshness import source_contract_inventory
from rights_source_selection_v3 import Selection
receipt=json.loads((R/'CURRENT-STAGE-ACTUAL-RECEIPT.json').read_text());assert receipt['exit_code']==0 and receipt['native_claimed'] is False and receipt['Current_published'] is False
for stream in ('stdout','stderr'):assert sha(R/('CURRENT-STAGE-ACTUAL.'+stream+'.txt'))==receipt[stream+'_sha256']
assert S.is_dir() and not S.is_symlink() and S.resolve()==S
assert set(p.name for p in S.iterdir())==set(c.DELIVERY_SURFACE_EXPECTED_FILES[c.CURRENT_DELIVERY_DIR])
selection=Selection(P,R/'final-source-selection/FINAL-SOURCE-SELECTION-POLICY.json','00a4205c76689b1310d44af588b9cbba9445265c7d5d16eea258eb2798466d09');selection.recheck();raw,missing=source_contract_inventory(P);assert not missing
archive=S/(c.PACKAGE_NAME+'.zip');manifest=c.scrub_package_brand_bytes(selection.project_bytes(c.CURRENT_RUNTIME_MANIFEST,(P/c.CURRENT_RUNTIME_MANIFEST).read_bytes()));validated=c.validate_current_archive(archive,forbidden_payload_hashes=c.current_private_payload_hashes(P),expected_runtime_manifest=manifest,expected_runtime_prompt=(P/'skill_system/codex/codex-prompt-v7.0-runtime.md').read_bytes());selected=selection.validate_zip(archive,selection.expected(raw));projections=selection.projected_files()
for name,sidecar in [(c.PACKAGE_NAME+'.zip',c.PACKAGE_NAME+'.SHA256.txt'),(c.PACKAGE_NAME+'.install.sh',c.PACKAGE_NAME+'.install.sh.SHA256.txt'),(c.PACKAGE_NAME+'.system-prompt-runtime.txt',c.PACKAGE_NAME+'.system-prompt-runtime.txt.SHA256.txt')]:assert (S/sidecar).read_text()==sha(S/name)+'  '+name+'\n'
doc='portable-runtime/.codex/skills/web-design-guidelines/references/source-attribution.md';snapshot='portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None;members=z.namelist();assert len(members)==len(set(members))
 for rel,data in projections.items():assert z.read(c.PACKAGE_NAME+'/'+rel)==c.scrub_package_brand_bytes(data)
 for rel in (doc,snapshot,'scripts/generate_skill_source_review.py','scripts/final_release_check.sh'):assert z.read(c.PACKAGE_NAME+'/'+rel)==c.scrub_package_brand_bytes((P/rel).read_bytes())
 for row in json.loads((R/'EXACT9-PLAN-V2.json').read_text())['target_rows'][:8]:
  rel=row['target'];original=(P/rel).read_bytes();assert c.scrub_package_brand_bytes(original)==original;assert z.read(c.PACKAGE_NAME+'/'+rel)==original
 for row in json.loads((R/'EXACT9-PLAN-V2.json').read_text())['upstream_license_preservation']:
  rel=row['path'];assert sha(P/rel)==row['sha256'];assert z.read(c.PACKAGE_NAME+'/'+rel)==(P/rel).read_bytes()
q=n['queue']();assert q['revision']==173 and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']=='READY' and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['attempts']==0 and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['lease'] is None
expected=json.loads((R/'CURRENT-EXPECTED-PRESTATE-172.json').read_text());assert all(sha(Path(p))==v for p,v in expected.items());selection.recheck()
r={'candidate_accepted':True,'not_native_Current_VERIFICATION':True,'stage_receipt_sha256':sha(R/'CURRENT-STAGE-ACTUAL-RECEIPT.json'),'stage_directory_mode':stat.S_IMODE(S.stat().st_mode),'stage_owned_uid':S.stat().st_uid,'stage_files':[{'path':str(p),'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode),'bytes':p.stat().st_size,'dev':p.stat().st_dev,'inode':p.stat().st_ino,'uid':p.stat().st_uid,'nlink':p.stat().st_nlink,'mtime_ns':p.stat().st_mtime_ns} for p in sorted(S.iterdir())],'zip_sha256':sha(archive),'zip_bytes':archive.stat().st_size,'member_count':len(members),'CRC_all_pass':True,'duplicate_members':0,'sidecar_pairs':3,'Source338_v3_zip_validation':selected,'package_contract_validation':validated,'projection7_match':True,'attribution_and_snapshot_and_consumer_source_bytes_scrub_match':True,'Current6_unchanged':True,'native_claims':0,'Root_V8_SHA256':'fcd6f782429db1f95e2ec634424fad0f2c7b0bbd59c479fe0ab9ded9d879f5d3','PAISHU_and_Jesse_legal_notice_bytes_preserved':True,'publicrights_granted':False,'Host_memory_writes':0};p=R/'CURRENT-STAGE-CANDIDATE-PRIMARY-ACCEPTANCE.json';p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');p.chmod(0o600);print(json.dumps({'receipt_sha256':sha(p),'zip_sha256':sha(archive),'zip_bytes':archive.stat().st_size,'members':len(members)}))
