from __future__ import annotations
import importlib.util,json,tempfile,unittest
from pathlib import Path
SOURCE=Path(__file__).with_name('apply_current_exact6.py');SPEC=importlib.util.spec_from_file_location('current6',SOURCE);MODULE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MODULE)
class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.stage=self.root/'stage';self.current=self.root/'Current';self.stage.mkdir();self.current.mkdir();self.rows=[]
  for i,name in enumerate(MODULE.NAMES):
   s=self.stage/name;t=self.current/name;s.write_bytes(f'new{i}\n'.encode());t.write_bytes(f'old{i}\n'.encode());s.chmod(0o755 if name.endswith('.install.sh') else 0o644);t.chmod(0o600)
   self.rows.append({'name':name,'candidate_path':str(s),'candidate_sha256':MODULE.sha_file(s),'candidate_mode':format(s.stat().st_mode&0o777,'04o'),'candidate_size':s.stat().st_size,'target_path':str(t),'target_pre_sha256':MODULE.sha_file(t),'target_pre_mode':'0600','target_pre_size':t.stat().st_size,'operation':'preimage_bound_atomic_replace'})
  closure={'fixture':True};lineage={'fixture':True};proposal={'schema_version':'paishu-current/exact6-a2-proposal-v1','status':'waiting_independent_A2_consumption','mutation_authority':False,'targets':self.rows,'target_digest':MODULE.sha_bytes(MODULE.canonical([r['target_path'] for r in self.rows])),'apply_digest':MODULE.sha_bytes(MODULE.canonical(self.rows)),'closure_contract':closure,'closure_digest':MODULE.sha_bytes(MODULE.canonical(closure)),'lineage':lineage};proposal['plan_digest']=MODULE.sha_bytes(MODULE.canonical({'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'lineage':lineage}));self.proposal=self.root/'proposal.json';self.proposal.write_text(json.dumps(proposal));self.proposal.chmod(0o600)
  self.old={k:getattr(MODULE,k) for k in ('ROOT','PROPOSAL','CANDIDATES','CURRENT','LOCK')};MODULE.ROOT=self.root;MODULE.PROPOSAL=self.proposal;MODULE.CANDIDATES=self.stage;MODULE.CURRENT=self.current;MODULE.LOCK=self.root/'.lock'
 def tearDown(self):
  for k,v in self.old.items():setattr(MODULE,k,v)
  self.temp.cleanup()
 def auth(self):
  proposal=json.loads(self.proposal.read_text());p=self.root/'auth.json';p.write_text(json.dumps(MODULE.expected_authorization(proposal,approved=True,mutation_authority=True)));p.chmod(0o600);return p
 def test_success_and_private_receipt(self):
  receipt=self.root/'receipt.json';result=MODULE.apply_transaction(self.rows,self.auth(),receipt);self.assertTrue(result['ok']);self.assertEqual(6,result['replaced_count']);self.assertEqual(0o600,receipt.stat().st_mode&0o777)
  for row in self.rows:self.assertEqual(row['candidate_sha256'],MODULE.sha_file(Path(row['target_path'])))
 def test_prehash_drift_zero_write(self):
  first=Path(self.rows[0]['target_path']);before=first.read_bytes();Path(self.rows[-1]['target_path']).write_bytes(b'drift')
  with self.assertRaises(MODULE.TransactionError):MODULE.validate_targets(self.rows)
  self.assertEqual(before,first.read_bytes())
 def test_failure_restores_all_six(self):
  before={r['name']:(Path(r['target_path']).read_bytes(),Path(r['target_path']).stat().st_mode&0o777) for r in self.rows}
  with self.assertRaisesRegex(MODULE.TransactionError,'rolled_back'):MODULE.apply_transaction(self.rows,self.auth(),self.root/'receipt.json',fail_after=3)
  for row in self.rows:
   p=Path(row['target_path']);payload,mode=before[row['name']];self.assertEqual(payload,p.read_bytes());self.assertEqual(mode,p.stat().st_mode&0o777)
 def test_authorization_drift(self):
  p=self.auth();d=json.loads(p.read_text());d['target_count']=7;p.write_text(json.dumps(d));p.chmod(0o600)
  with self.assertRaises(MODULE.TransactionError):MODULE.validate_authorization(p,json.loads(self.proposal.read_text()))
 def test_seventh_file_untouched(self):
  seventh=self.current/'unrelated.txt';seventh.write_bytes(b'keep');MODULE.apply_transaction(self.rows,self.auth(),self.root/'receipt.json');self.assertEqual(b'keep',seventh.read_bytes())
if __name__=='__main__':unittest.main()
