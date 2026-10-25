from pathlib import Path
import ast,hashlib,importlib.util,json,os,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=Path(os.environ.get('PAISHU_PACKAGE_VALIDATOR_UNDER_TEST',ROOT/'scripts/validate_paishu_ceo_agent.py'))
spec=importlib.util.spec_from_file_location('package_runtime_test',SCRIPT);V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
class MaterializedCurrentGuardTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();cp=Path(os.environ.get('PAISHU_PACKAGE_CP_TEST_SOURCE',ROOT/'scripts/current_package_contract.py')).read_bytes();ns={'__name__':'fixture'};exec(cp,ns)
  for rel in ns['INCLUDED_PATHS']:
   p=self.root/rel
   if p.suffix=='.md':p.parent.mkdir(parents=True,exist_ok=True);p.write_text('package doc')
   else:p.mkdir(parents=True,exist_ok=True)
  self.assertEqual(hashlib.sha256(cp).hexdigest(), V.PACKAGE_RUNTIME_CP_SHA256)
  derived=ns['scrub_package_brand_bytes'](cp)
  self.assertEqual(hashlib.sha256(derived).hexdigest(), V.PACKAGE_RUNTIME_CP_SHA256)
  (self.root/'scripts/current_package_contract.py').write_bytes(derived)
  (self.root/'00_RUNTIME_GOVERNANCE/state').mkdir();(self.root/'00_RUNTIME_GOVERNANCE/manifests').mkdir()
  self.version=self.root/'00_RUNTIME_GOVERNANCE/state/runtime-version.json';version=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').read_text());self.version.write_text(json.dumps(version))
  runtime=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json').read_text());(self.root/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json').write_text(json.dumps(runtime))
  for kind,name in version['active_prompt_files'].items():
   raw=ns['scrub_package_brand_bytes']((ROOT/'skill_system/codex-v5'/name).read_bytes());(self.root/'skill_system/codex-v5'/name).write_bytes(raw);(self.root/f'Current.system-prompt-{kind}.md').write_bytes(raw)
  note=ns['render_condensed_runtime_memory'](runtime).encode();row={'path':'CURRENT_PACKAGE_RUNTIME.md','type':'file','mode':420,'size':len(note),'sha256':hashlib.sha256(note).hexdigest()}
  self.manifest=self.root/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json';self.manifest.write_text(json.dumps({'schema_version':'paishu/current-package-source-v1','profile':'current','rows':[row],'inventory_digest':hashlib.sha256(json.dumps([row],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'mutation_authority':False}))
  self.memory=self.root/'portable-runtime/.codex/memories';self.memory.mkdir(parents=True);self.note=self.memory/row['path'];self.note.write_bytes(note);self.note.chmod(0o644)
 def reject(self):
  with self.assertRaises((ValueError,OSError)):V.verify_materialized_current_profile(self.root)
 def test_profile_readonly_not_signature(self):
  before={str(p):p.read_bytes() for p in self.root.rglob('*') if p.is_file()};r=V.verify_materialized_current_profile(self.root);self.assertEqual(r['scope'],'package-runtime');self.assertFalse(r['publisher_signature_verified']);self.assertEqual(r['transform'],'brand-scrub-byte-invariant');self.assertTrue(r['source_equals_packaged_cp']);self.assertFalse(r['mutation_performed']);self.assertEqual(before,{str(p):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
 def test_workspace_and_fake_marker(self):
  with self.assertRaises((ValueError,OSError)):V.verify_materialized_current_profile(ROOT)
  with tempfile.TemporaryDirectory() as t:
   p=Path(t).resolve();(p/'Current.system-prompt-runtime.md').write_text('fake')
   with self.assertRaises((ValueError,OSError)):V.verify_materialized_current_profile(p)
 def test_corrupted_token_table_cp_is_rejected(self):
  p=self.root/'scripts/current_package_contract.py';raw=p.read_bytes();corrupt=raw.replace(br'\x53\x48\x45\x4e\x4c\x41\x4e',b'PAIHANG');self.assertNotEqual(raw,corrupt);p.write_bytes(corrupt);self.reject()
 def test_wrong_cp(self):
  p=self.root/'scripts/current_package_contract.py';p.write_bytes(p.read_bytes()+b'\n');self.reject()
 def test_missing_and_wrong_prompt(self):
  p=self.root/'Current.system-prompt-full.md';raw=p.read_bytes();p.unlink();self.reject();p.write_bytes(raw+b'drift');self.reject()
 def test_extra_memory_and_symlink(self):
  p=self.memory/'MEMORY.md';p.write_text('private');self.reject();p.unlink();raw=self.note.read_bytes();self.note.unlink();p=self.root/'outside';p.write_bytes(raw);self.note.symlink_to(p);self.reject()
 def test_note_and_source_hash_drift(self):
  raw=self.manifest.read_bytes();data=json.loads(raw);data['rows'][0]['sha256']='0'*64;self.manifest.write_text(json.dumps(data));self.reject();self.manifest.write_bytes(raw);self.note.write_bytes(self.note.read_bytes()+b'\n');self.reject()
 def test_excluded_history(self):
  for n in ['queues','audits','evolution']:
   p=self.root/'00_RUNTIME_GOVERNANCE'/n;p.mkdir();self.reject();p.rmdir()
 def test_missing_profile_path_and_symlink_parent(self):
  p=self.root/'services';p.rmdir();self.reject();p.mkdir();p=self.root/'skill_system';real=self.root/'other';p.rename(real);p.symlink_to(real,target_is_directory=True);self.reject()
 def test_version_authority_and_duplicate_prompt(self):
  original=json.loads(self.version.read_text());bad=dict(original,runtime_authority_domain='live');self.version.write_text(json.dumps(bad));self.reject();original['active_prompt_files']['full']=original['active_prompt_files']['runtime'];self.version.write_text(json.dumps(original));self.reject()
 def test_default_developer_branch_and_scope_counts(self):
  text=SCRIPT.read_text();tree=ast.parse(text);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main');branch=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='args.package_runtime');default=ast.unparse(ast.Module(body=branch.orelse,type_ignores=[]));runtime=ast.unparse(ast.Module(body=branch.body,type_ignores=[]));self.assertIn('run_tests()',default);self.assertIn('MIN_UNIT_TESTS',default);self.assertNotIn('run_tests()',runtime);self.assertIn('test_count = 0',runtime);self.assertIn('"developer_regressions_run": not args.package_runtime',text);self.assertIn('"runtime_public_test_count": runtime_public_test_count',text)
 def test_verify_requires_preflight_before_scope(self):
  text=Path(os.environ.get('PAISHU_PACKAGE_VERIFY_UNDER_TEST',ROOT/'scripts/verify_restored_runtime.sh')).read_text();part=text[text.index('CEO_SCOPE_ARGS=()'):];self.assertLess(part.index('--package-runtime-preflight'),part.index('CEO_SCOPE_ARGS+=(--package-runtime)'));self.assertNotIn('--portable-only',part[:part.index(' > "$CEO_JSON"')])
if __name__=='__main__':unittest.main(verbosity=2)
