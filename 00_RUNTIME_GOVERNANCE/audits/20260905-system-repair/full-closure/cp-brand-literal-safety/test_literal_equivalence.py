from pathlib import Path
import ast,hashlib,json,tempfile,unittest,zipfile
ROOT=Path.cwd();WAVE=Path(__file__).resolve().parent
BEFORE=(ROOT/'scripts/current_package_contract.py').read_bytes()
AFTER=(WAVE/'candidate/scripts/current_package_contract.py').read_bytes()
def module(raw):
 ns={'__name__':'literal_equivalence'};exec(compile(raw,'cp.py','exec'),ns);return ns
class LiteralTests(unittest.TestCase):
 def test_full_ast_and_runtime_tuples_equal(self):
  self.assertEqual(ast.dump(ast.parse(BEFORE)),ast.dump(ast.parse(AFTER)));a,b=module(BEFORE),module(AFTER)
  for name in ['PACKAGE_BRAND_SCRUB_REPLACEMENTS','RETIRED_PACKAGE_BRAND_TOKENS']:self.assertEqual(a[name],b[name])
 def test_source_is_invariant_under_real_scrub(self):
  original=module(BEFORE);self.assertEqual(original['scrub_package_brand_bytes'](AFTER),AFTER)
  for token in original['RETIRED_PACKAGE_BRAND_TOKENS']:self.assertNotIn(token.encode(),AFTER)
 def test_scrubbed_code_still_rejects_retired_and_accepts_paihang(self):
  original=module(BEFORE);scrubbed=original['scrub_package_brand_bytes'](AFTER);active=module(scrubbed)
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);archive=root/active['CURRENT_DELIVERY_DIR']/(active['PACKAGE_NAME']+'.zip');archive.parent.mkdir(parents=True)
   for text in [*original['RETIRED_PACKAGE_BRAND_TOKENS'],'PAIHANG']:
    with zipfile.ZipFile(archive,'w') as z:z.writestr(active['PACKAGE_NAME']+'/README.md',text)
    errors=active['validate_delivery_package_brand_residue'](root)
    self.assertEqual(bool(errors),text!='PAIHANG')
 def test_hash_consumers_are_exact_one_literal_change(self):
  info=json.loads((WAVE/'PIN-CONSUMERS.json').read_text())
  for row in info['consumers']:
   source=(ROOT/row['path']).read_bytes();candidate=(WAVE/'pin-consumers/candidate'/row['path']).read_bytes()
   self.assertEqual(candidate.replace(info['new_cp_sha256'].encode(),info['old_cp_sha256'].encode()),source)
if __name__=='__main__':unittest.main(verbosity=2)
