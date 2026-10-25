from pathlib import Path
import sys, importlib.util, tempfile, shutil, hashlib, json, time
root=Path.cwd()
out=root/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/policy-document-identity-fix'
sys.path.insert(0,str(root/'scripts'))
spec=importlib.util.spec_from_file_location('current_package_contract',out/'candidate/scripts/current_package_contract.py')
c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
import build_current_package as b
started=time.time()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((out/'MANIFEST.json').read_text())
pre={r['path']:h(root/r['path']) for r in manifest['targets']}
surface=c.snapshot_current_delivery_surface(root/c.CURRENT_DELIVERY_DIR)
forbidden=c.current_private_payload_hashes(root)
with tempfile.TemporaryDirectory(prefix='paishu-policy-producer-',dir='/tmp') as temp:
 payload=Path(temp)/c.PACKAGE_NAME;payload.mkdir()
 for rel in c.INCLUDED_PATHS:b.copy_item(root/rel,payload/rel,project_root=root)
 projection_count=sum(p.is_file() for p in payload.rglob('*'))
 overlays=[]
 for r in manifest['targets']:
  dest=payload/r['path']
  if dest.exists():shutil.copy2(root/r['candidate'],dest);overlays.append(r['path'])
 b.write_condensed_runtime_memory(payload);b.write_packaged_system_prompts(payload);c.scrub_package_brand_tree(payload)
 archive=Path(temp)/'candidate.zip';b.write_archive(payload,archive)
 result=c.validate_current_archive(archive,forbidden_payload_hashes=forbidden,expected_runtime_manifest=c.scrub_package_brand_bytes((root/c.CURRENT_RUNTIME_MANIFEST).read_bytes()),expected_runtime_prompt=b.RUNTIME_PROMPT.read_bytes())
 result.update(schema='candidate-full-source-producer-check-v1',projection_files_before_generated=projection_count,overlays=overlays,forbidden_fingerprints=len(forbidden),archive_sha256=h(archive),archive_bytes=archive.stat().st_size,elapsed_seconds=time.time()-started,source_hashes_unchanged=pre=={r['path']:h(root/r['path']) for r in manifest['targets']},current_surface_unchanged=surface==c.snapshot_current_delivery_surface(root/c.CURRENT_DELIVERY_DIR),producer_main_called=False,queue_written=False,temporary_projection_only=True)
 assert result['source_hashes_unchanged'] and result['current_surface_unchanged']
 (out/'PRODUCER-RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
