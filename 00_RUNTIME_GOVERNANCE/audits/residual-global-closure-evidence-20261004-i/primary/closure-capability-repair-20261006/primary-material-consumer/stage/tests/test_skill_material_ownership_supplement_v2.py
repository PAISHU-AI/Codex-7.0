import copy,importlib.util,json,sys,tempfile,unittest,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import skill_material_ownership_supplement as s
import rights_source_selection as source
spec=importlib.util.spec_from_file_location('generator',ROOT/'scripts/generate_skill_source_review.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
class MaterialV2Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='material-v2-');self.p=Path(self.tmp.name).resolve();self.packet=source.decode((ROOT/s.SUPPLEMENT).read_bytes());self.mp=self.p/s.SUPPLEMENT;self.mp.parent.mkdir(parents=True)
  for row in self.packet['members']:
   p=self.p/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/row['path']).read_bytes())
  self.save()
 def tearDown(self):self.tmp.cleanup()
 def save(self):self.mp.write_bytes(source.packed(self.packet))
 def load(self):self.save();return s.load_supplement(self.p)
 def test_actual_two_members_and_natural_relocated_consumer(self):
  packet=self.load();md=s.metadata(packet);self.assertEqual(len(md['members']),2)
  (self.p/source.REVIEW).write_bytes(source.packed({'material_ownership_supplement':md}))
  self.assertEqual(len(s.verify_natural_current(self.p)['members']),2)
  projected=self.p/'relocated';projected.mkdir()
  for rel in ('scripts','portable-runtime','00_RUNTIME_GOVERNANCE'):
   if rel=='scripts':shutil.copytree(ROOT/rel,projected/rel)
   else:shutil.copytree(self.p/rel,projected/rel)
  # Remove original fixture inputs; verification must use relocated relative files only.
  self.mp.unlink();(self.p/packet['members'][1]['path']).unlink()
  self.assertTrue(s.verify_natural_current(projected)['self_contained'])
 def test_real_generator_metadata_consumer_preserves_records(self):
  before=g.PROJECT;g.PROJECT=self.p
  try:
   records=[{'name':'synthetic-original-record','source_status':'manual_review'}];r=g.manifest_payload(records)
   self.assertEqual(r['records'],records);self.assertEqual(r['material_ownership_supplement'],s.metadata(self.load()))
  finally:g.PROJECT=before
 def test_v1_original_values(self):
  v1={k:copy.deepcopy(self.packet[k]) for k in ('declaration_receipt','members','excluded_scope','mutation_authority')};v1['members']=v1['members'][:1];v1['schema_version']=s.SCHEMA;v1['review_receipt']=copy.deepcopy(self.packet['member_review_receipts'][0]['review_receipt']);self.packet=v1
  loaded=self.load();md=s.metadata(loaded);self.assertEqual(md['scope'],'one-exact-reviewed-Markdown-member');self.assertEqual(md['review_sha256'],s.REVIEW_SHA)
 def test_second_material_drift(self):
  (self.p/self.packet['members'][1]['path']).write_bytes(b'drift')
  with self.assertRaisesRegex(ValueError,'material_drift'):self.load()
 def test_second_symlink(self):
  p=self.p/self.packet['members'][1]['path'];data=p.read_bytes();p.unlink();t=self.p/'controlled';t.write_bytes(data);p.symlink_to(t)
  with self.assertRaisesRegex(ValueError,'symlink'):self.load()
 def test_receipt_hash_or_payload_drift(self):
  self.packet['member_review_receipts'][1]['review_receipt']['raw_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'review_binding'):self.load()
 def test_duplicate_member(self):
  self.packet['members'][1]=copy.deepcopy(self.packet['members'][0])
  with self.assertRaisesRegex(ValueError,'forbidden_or_unreviewed'):self.load()
 def test_missing_receipt(self):
  self.packet['member_review_receipts'].pop()
  with self.assertRaisesRegex(ValueError,'receipt_count'):self.load()
 def test_receipt_member_mismatch(self):
  self.packet['member_review_receipts'][1]['path']=self.packet['members'][0]['path']
  with self.assertRaisesRegex(ValueError,'receipt_member_mismatch'):self.load()
 def test_unknown_held_license_code_or_traversal(self):
  for rel in ['portable-runtime/.codex/skills/26-database-pro/references/unknown.md','portable-runtime/.codex/skills/26-database-pro/LICENSE.md','portable-runtime/.codex/skills/26-database-pro/held.md','portable-runtime/.codex/skills/26-database-pro/tool.py','../outside.md']:
   old=copy.deepcopy(self.packet);self.packet['members'][1]['path']=rel
   with self.assertRaises(ValueError):self.load()
   self.packet=old
 def test_license_grants_or_authorship_not_upgraded(self):
  for key,value in [('license_selected','MIT'),('rights_holder','ThirdParty'),('third_party_rights_granted',True),('whole_package_rights_closed',True),('independent_historical_authorship',True)]:
   old=copy.deepcopy(self.packet);self.packet['members'][1][key]=value
   with self.assertRaisesRegex(ValueError,'rights_or_license'):self.load()
   self.packet=old
 def test_review_metadata_drift(self):
  md=s.metadata(self.load());md['members'][1]['rights_holder']='other';(self.p/source.REVIEW).write_bytes(source.packed({'material_ownership_supplement':md}))
  with self.assertRaisesRegex(ValueError,'review_metadata_drift'):s.verify_natural_current(self.p)
if __name__=='__main__':unittest.main(verbosity=2)
