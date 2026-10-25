"""Independent Root read-only acceptance of the actual replacement ZIP."""
import hashlib,json,os,runpy,sys,zipfile,datetime
from pathlib import Path
B=Path(__file__).resolve().parents[1]
n=runpy.run_path(str(B/'NATIVE-TRUSTED-V8.py')); P=n['PROJECT']; e=n['engine']
sys.path.insert(0,str(P/'scripts'))
import current_package_contract as c
from rights_source_selection_v3 import Selection
from audit_asset_pack_freshness import source_contract_inventory
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
auth=json.loads((B/'root-observations/ROOT-CURRENT-BUILD173-EXACT6-A2-APPROVAL.json').read_text())
receipt=json.loads((B/'CURRENT-BUILDER-ACTUAL-RECEIPT.json').read_text())
assert receipt['exit_code']==0 and receipt['Root_approval_sha256']=='c55e1222605addd881c04573646fd3028bb86db0772a17ae3c04ee840e874ace'
assert receipt['caller_sha256']=='9306c387e6de91cd30c06a75eabf7c24434993c0c99b9123241137f485d1b737'
for stream in ('stdout','stderr'):
    assert sha(B/f'CURRENT-BUILDER-ACTUAL.{stream}.txt')==receipt[f'{stream}_sha256']
policy=B/'final-source-selection/FINAL-SOURCE-SELECTION-POLICY.json'
selection=Selection(P,policy,'893c35ef0ee33e12c107d7f591285ce81bc9cedbb8770fea64cc05d8311a982c')
raw,missing=source_contract_inventory(P);assert not missing
selection.recheck();parity=selection.source_parity()
surface=P/c.CURRENT_DELIVERY_DIR
assert set(p.name for p in surface.iterdir())==set(c.DELIVERY_SURFACE_EXPECTED_FILES[c.CURRENT_DELIVERY_DIR])
posts={p:sha(Path(p)) for p in auth['target_realpaths']}
archive=surface/f'{c.PACKAGE_NAME}.zip'
assert posts[str(archive)]!=auth['current_pre_hashes'][str(archive)]
for name,sidecar in [(f'{c.PACKAGE_NAME}.zip',f'{c.PACKAGE_NAME}.SHA256.txt'),(f'{c.PACKAGE_NAME}.install.sh',f'{c.PACKAGE_NAME}.install.sh.SHA256.txt'),(f'{c.PACKAGE_NAME}.system-prompt-runtime.txt',f'{c.PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt')]:
    assert (surface/sidecar).read_text()==f'{sha(surface/name)}  {name}\n'
manifest=c.scrub_package_brand_bytes(selection.project_bytes(c.CURRENT_RUNTIME_MANIFEST,(P/c.CURRENT_RUNTIME_MANIFEST).read_bytes()))
validated=c.validate_current_archive(archive,forbidden_payload_hashes=c.current_private_payload_hashes(P),expected_runtime_manifest=manifest,expected_runtime_prompt=(P/'skill_system/codex/codex-prompt-v7.0-runtime.md').read_bytes())
selected_zip=selection.validate_zip(archive,selection.expected(raw))
projections=selection.projected_files()
source_docs=['.ai_project.md','docs/CURRENT_OPERATING_STATE.md','docs/governance/paishu-cleaner-agent.md','docs/memory/invalidations.jsonl','docs/memory/evidence/index.jsonl','docs/knowledge/project-graph.json']
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for rel,data in projections.items():assert z.read(c.PACKAGE_NAME+'/'+rel)==c.scrub_package_brand_bytes(data)
    for rel in source_docs:assert z.read(c.PACKAGE_NAME+'/'+rel)==c.scrub_package_brand_bytes((P/rel).read_bytes())
assert sha(B/'final-source-selection/FINAL-SOURCE-SELECTION-FREEZE.json')=='77f60ba730a1c44896db8934af168a69b60dc84a122871456107507760cc78dd'
result={'accepted':True,'accepted_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'new internal Current exact6 only; global remains partial','actual_zip_sha256':sha(archive),'actual_zip_bytes':archive.stat().st_size,'actual_zip_validation':validated,'actual_selected_zip_validation':selected_zip,'projection_files':len(projections),'six_source_documents_match':True,'all_member_crc_pass':True,'current_post_hashes':posts,'actual_source_parity':parity,'source_freeze_unchanged':True,'Host_memory_writes':False,'native_display_confirmed':False}
out=B/'root-observations/ROOT-NEW-CURRENT-INDEPENDENT-ACCEPTANCE.json';assert not out.exists()
fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'accepted':True,'receipt':str(out),'sha256':sha(out),'zip_sha256':sha(archive),'zip_bytes':archive.stat().st_size,'validation':validated}))
