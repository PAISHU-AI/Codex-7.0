import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import recovery_proposal_adapter as adapter

class RecoveryTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve();self.paths={}
  for name in ['catalog','registry','engine','historical','poststate']:
   self.put(name,name.encode())
  self.put('validator',Path(__file__).with_name('fixture_exhaustive_validator.py').read_bytes())
  self.source={'schema_version':'TEST-ONLY-complete-ledger-v1','state':'PARTIAL','current_stage':'CLOSEOUT','target_mode':'REMEDIATE','revision':1,'queue_id':'q-1','run_id':'r-1','catalog_sha256':self.hash('catalog'),'tasks':{'FIXED':{'lease':None,'status':'SUCCEEDED'}},'fixture_proof':{'kind':'successor','historical_sha256':self.hash('historical'),'registry_sha256':self.hash('registry'),'recorded_engine_sha256':'old','recorded_poststate_sha256':self.hash('poststate')}}
  self.put('source',json.dumps(self.source).encode());self.paths['source'].chmod(0o600)
  self.put('pointer',json.dumps({'queue_id':'q-1','source_path':str(self.paths['source'])}).encode())
  self.policy={'schema':'paishu-recovery/reviewer-policy-v1','validator_profile':'exhaustive-readonly-v1','evaluation_scope':'fixture-only','bindings':{},'source_identity':{'queue_id':'q-1','run_id':'r-1','revision':1},'proposal_identity':{'run_id':'r-2','audit_id':'a-2','queue_path':str(self.root/'new-queue.json'),'audit_directory':str(self.root/'new-audit')},'known_run_ids':['r-1'],'known_audit_ids':['a-1']}
  self.freeze()
 def tearDown(self):self.temp.cleanup()
 def put(self,name,data):
  p=self.root/name;p.write_bytes(data);self.paths[name]=p
 def hash(self,name):return hashlib.sha256(self.paths[name].read_bytes()).hexdigest()
 def freeze(self):
  self.policy['bindings']={n:{'path':str(p),'sha256':self.hash(n)} for n,p in self.paths.items() if n!='policy'}
  self.put('policy',json.dumps(self.policy).encode())
 def save_source(self):self.paths['source'].write_text(json.dumps(self.source));self.freeze()
 def run_review(self):return adapter.review(self.paths['policy'],self.hash('policy'))
 def assert_rejected(self):
  with self.assertRaises((adapter.Rejected,ValueError,OSError)):self.run_review()
 def snapshot(self):return {str(p):p.read_bytes() for p in self.root.iterdir() if p.is_file()}
 def test_three_proven_types_no_writes_or_inherited_authority(self):
  for kind in ['successor','approval','exact14']:
   proof=self.source['fixture_proof'];proof['kind']=kind;proof['recorded_engine_sha256']=self.hash('engine') if kind=='exact14' else 'old';proof['recorded_poststate_sha256']='old' if kind=='exact14' else self.hash('poststate');self.save_source()
   before=self.snapshot();result=self.run_review();self.assertEqual(before,self.snapshot());self.assertEqual(result['stages'],['STATUS','AUDIT']);self.assertFalse(result['executable_queue']);self.assertNotIn('tasks',result);self.assertNotIn('approvals',result)
 def test_additional_error_rejected_despite_allowed_first_error(self):
  self.source['fixture_proof']['recorded_poststate_sha256']='also-stale';self.save_source();self.assert_rejected()
 def test_unknown_extra_source_fields_rejected(self):
  self.source['hidden_error']='unvalidated';self.save_source();self.assert_rejected()
 def test_no_error_rejected(self):
  self.source['fixture_proof']['recorded_engine_sha256']=self.hash('engine');self.save_source();self.assert_rejected()
 def test_lease_and_running_rejected(self):
  for task in [{'lease':{},'status':'SUCCEEDED'},{'lease':None,'status':'RUNNING'}]:
   self.source['tasks']['FIXED']=task;self.save_source();self.assert_rejected()
 def test_pinned_source_catalog_registry_validator_drift(self):
  for name in ['source','catalog','registry','validator']:
   old=self.paths[name].read_bytes();self.paths[name].write_bytes(old+b' ');self.assert_rejected();self.paths[name].write_bytes(old)
 def test_pointer_cas_drift_zero_writes(self):
  self.paths['pointer'].write_text('{}');before=self.snapshot();self.assert_rejected();self.assertEqual(before,self.snapshot())
 def test_occupied_target(self):
  (self.root/'new-queue.json').write_text('occupied');self.assert_rejected()
 def test_duplicate_ids(self):
  self.policy['proposal_identity']['run_id']='r-1';self.freeze();self.assert_rejected()
 def test_symlink_parent_rejected(self):
  (self.root/'alias').symlink_to(self.root,target_is_directory=True);self.policy['bindings']['source']['path']=str(self.root/'alias/source');self.put('policy',json.dumps(self.policy).encode());self.assert_rejected()
 def test_source_race_after_validator(self):
  original=adapter.subprocess.run
  def mutate(*a,**kw):
   result=original(*a,**kw);self.paths['source'].write_bytes(self.paths['source'].read_bytes()+b' ');return result
  with patch.object(adapter.subprocess,'run',mutate):self.assert_rejected()
 def test_fake_receipt_and_incomplete_coverage_rejected(self):
  import subprocess
  for receipt in [{},{'schema':'paishu-recovery/exhaustive-validation-v1','coverage':[]}]:
   with patch.object(adapter.subprocess,'run',return_value=subprocess.CompletedProcess([],0,json.dumps(receipt),'')):self.assert_rejected()
 def test_crashed_validator(self):
  import subprocess
  with patch.object(adapter.subprocess,'run',return_value=subprocess.CompletedProcess([],1,'','crash')):self.assert_rejected()
 def test_publish_not_supported(self):
  with self.assertRaises(adapter.Rejected):adapter.review(self.paths['policy'],self.hash('policy'),dry_run=False)

 def test_production_scope_is_unconditionally_blocked(self):
  self.policy['evaluation_scope']='production';self.freeze()
  with self.assertRaisesRegex(adapter.Rejected,'PRODUCTION_VERIFIER_UNAVAILABLE'):self.run_review()
 def test_production_schema_cannot_masquerade_as_fixture(self):
  self.source['schema_version']='paishu-ceo-agent/task-queue-v1';self.save_source()
  with self.assertRaisesRegex(adapter.Rejected,'PRODUCTION_SOURCE_FORBIDDEN'):self.run_review()
 def test_exec_uses_captured_validator_bytes(self):
  original=adapter.subprocess.run
  def inspect(argv,**kw):
   self.assertEqual(argv[1:4],['-I','-B','-c']);self.assertEqual(argv[4],self.paths['validator'].read_text());return original(argv,**kw)
  with patch.object(adapter.subprocess,'run',inspect):self.run_review()
 def test_rebinding_arbitrary_validator_is_forbidden(self):
  self.paths['validator'].write_text("raise RuntimeError('must never execute')");self.freeze()
  with self.assertRaisesRegex(adapter.Rejected,'UNREGISTERED_VALIDATOR'):self.run_review()

if __name__=='__main__':unittest.main(verbosity=2)
