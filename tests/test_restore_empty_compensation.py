from pathlib import Path
import ast,hashlib,json,os,shutil,subprocess,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=Path(os.environ.get('PAISHU_RESTORE_EMPTY_UNDER_TEST',ROOT/'scripts/restore_on_new_mac.sh'))
FIXED='structured-text-pipeline/references'
class EmptyCompensationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);base=Path(self.tmp.name).resolve();self.package=base/'Current';self.home=base/'home';self.home.mkdir();self.package.mkdir()
  namespace={'__name__':'restore_input_fixture'};exec((ROOT/'scripts/current_package_contract.py').read_text(),namespace);self.scrub=namespace['scrub_package_brand_bytes']
  for directory in ['scripts','skill_system/codex','00_RUNTIME_GOVERNANCE/state','00_RUNTIME_GOVERNANCE/manifests','portable-runtime/.codex/skills/example','portable-runtime/.codex/memories','portable-runtime/.codex/agents','portable-runtime/.agents/skills']:(self.package/directory).mkdir(parents=True,exist_ok=True)
  script=self.scrub(SCRIPT.read_bytes())
  version=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').read_text());(self.package/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').write_text(json.dumps(version))
  runtime=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json').read_text());note=namespace['render_condensed_runtime_memory'](runtime).encode();(self.package/'portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md').write_bytes(note)
  for kind,name in version['active_prompt_files'].items():
   raw=self.scrub((ROOT/'skill_system/codex'/name).read_bytes());(self.package/'skill_system/codex'/name).write_bytes(raw);(self.package/f'Current.system-prompt-{kind}.md').write_bytes(raw)
  (self.package/'portable-runtime/.codex/skills/example/SKILL.md').write_text('public fixture')
  for rel in ['00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json','00_RUNTIME_GOVERNANCE/manifests/current-package-transform-manifest.json','00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json']:
   (self.package/rel).write_bytes(self.scrub((ROOT/rel).read_bytes()))
  script=namespace['bind_restore_source_manifest_hash'](script,(self.package/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json').read_bytes())
  (self.package/'scripts/restore_on_new_mac.sh').write_bytes(script)
  preservation=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json').read_text())
  for row in preservation['preserved_live_only_files']:
   rel=row['source_path'];self.assertFalse(Path(rel).is_absolute());dest=self.package/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(self.scrub((ROOT/rel).read_bytes()))
  manifest=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/manifests/current-canonical-empty-directories.json').read_text())
  for index,row in enumerate(manifest['entries']):
   row['portable_realpath']=str(base/'UNAVAILABLE-ORIGINAL-MACHINE'/str(index));self.assertFalse(Path(row['portable_realpath']).exists())
  self.empty_manifest=self.package/'00_RUNTIME_GOVERNANCE/manifests/current-canonical-empty-directories.json';self.empty_manifest.write_text(json.dumps(manifest));self.empty_manifest.chmod(0o644)
  self.env={k:v for k,v in os.environ.items() if not k.startswith('PAISHU_')};self.env['HOME']=str(self.home);self.env['PAISHU_CANONICAL_EMPTY_SHA256']=hashlib.sha256(self.empty_manifest.read_bytes()).hexdigest()
 def run_restore(self):
  return subprocess.run(['bash',str(self.package/'scripts/restore_on_new_mac.sh'),'--dry-run'],cwd=self.package,env=self.env,capture_output=True,text=True,timeout=30)
 def test_clean_home_with_unavailable_original_machine_passes_no_compensation(self):
  result=self.run_restore();self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertIn('source_context=package',result.stdout);self.assertIn('restore_dry_run_ready=1',result.stdout);self.assertNotIn('canonical_empty_compensation_required=1',result.stdout);self.assertNotIn(FIXED,result.stdout);self.assertEqual(list(self.home.iterdir()),[])
 def test_clean_home_does_not_read_unneeded_manifest(self):
  self.empty_manifest.unlink();result=self.run_restore();self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertEqual(list(self.home.iterdir()),[])
 def test_related_target_only_still_rejects_unavailable_identity(self):
  p=self.home/'.codex/skills'/FIXED;p.mkdir(parents=True);result=self.run_restore();self.assertNotEqual(result.returncode,0);self.assertIn('restore_dry_run_ready=0',result.stdout);self.assertTrue(p.is_dir())
 def test_unrelated_target_only_is_not_broadly_preserved(self):
  p=self.home/'.codex/skills/unknown-extra';p.mkdir(parents=True);result=self.run_restore();self.assertNotEqual(result.returncode,0);self.assertIn('target_only=',result.stdout);self.assertTrue(p.exists())
 def test_related_symlink_and_missing_contract_reject(self):
  p=self.home/'.codex/skills'/FIXED;p.parent.mkdir(parents=True);p.symlink_to(self.package/'portable-runtime/.codex/skills/example',target_is_directory=True);result=self.run_restore();self.assertNotEqual(result.returncode,0);p.unlink();p.mkdir();self.empty_manifest.unlink();result=self.run_restore();self.assertNotEqual(result.returncode,0)
 def test_original_strict_identity_checks_remain(self):
  source=SCRIPT.read_text()
  for marker in ['portable.resolve(strict=True) != portable','row["portable"] != {"inode": ps.st_ino','row["live"] != {"inode": ls.st_ino','expected_pairs.get(relative) != row.get("pair_fingerprint_sha256")']:self.assertIn(marker,source)
  self.assertIn('if [[ "$CANONICAL_EMPTY_COMPENSATION_REQUIRED" -eq 1 ]]; then',source)
if __name__=='__main__':unittest.main(verbosity=2)
