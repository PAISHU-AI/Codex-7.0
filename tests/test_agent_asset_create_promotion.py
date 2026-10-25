import datetime as dt
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import os

MODULE=Path(__file__).resolve().parents[1]/'scripts/agent_asset_create_promotion.py'
spec=importlib.util.spec_from_file_location('create_promoter',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class CreateTests(unittest.TestCase):
    def setUp(self):
        global m
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();self.tx=self.root/'00_RUNTIME_GOVERNANCE/audits/fixture';self.tx.mkdir(parents=True)
        (self.root/'scripts').mkdir();(self.root/'scripts/agent_asset_create_promotion.py').write_bytes(MODULE.read_bytes());(self.root/'scripts/apply_agent_evolution_promotion.py').write_bytes((MODULE.parent/'apply_agent_evolution_promotion.py').read_bytes())
        fixture_spec=importlib.util.spec_from_file_location('fixture_promoter',self.root/'scripts/agent_asset_create_promotion.py');m=importlib.util.module_from_spec(fixture_spec);fixture_spec.loader.exec_module(m)
        self.agent=self.root/m.AGENT_ROOT
        for parent in ['scripts','contracts','tests']:(self.agent/parent).mkdir(parents=True)
        def put(name,value):
            p=self.tx/name;p.write_bytes(value if isinstance(value,bytes) else m.packed(value));return dict(path=str(p),sha256=m.sha(p.read_bytes()))
        self.put=put;now=dt.datetime.now(dt.timezone.utc)
        rows=[]
        for n,target in enumerate(sorted(m.TARGETS)):
            source=put(f'source{n}',f'candidate {n}'.encode());rows.append(dict(relative_target=target,target_path=str(self.agent/target),source_path=source['path'],source_sha256=source['sha256'],prestate='missing',mode=0o644))
        target_sha=m.sha(m.packed(rows));candidate='fixture_candidate'
        frozen=put('freeze.json',dict(schema='root-create-only-promotion-freeze-v1',owner='root-independent-rule-governor',candidate_may_promote_itself=False,frozen_at=(now-dt.timedelta(minutes=4)).isoformat(),cases=[{'id':'fixture_positive'}]))
        manifest=put('manifest.json',dict(schema_version=m.SCHEMA+'candidate-v1',candidate_id=candidate,targets_sha256=target_sha,created_at=(now-dt.timedelta(minutes=3)).isoformat()))
        evaluation=put('evaluation.json',dict(schema_version=m.SCHEMA+'evaluation-v1',candidate_id=candidate,frozen_spec_sha256=frozen['sha256'],targets_sha256=target_sha,evaluator='root-independent-rule-governor',evaluated_at=(now-dt.timedelta(minutes=2)).isoformat(),cases={'fixture_positive':True},critical_failures=0,passed=True))
        provenance=put('provenance.json',dict(schema_version=m.SCHEMA+'provenance-v1',candidate_id=candidate,targets_sha256=target_sha,evaluation_sha256=evaluation['sha256'],actor='root-rule-governor',observed_and_reviewed=True,cryptographic_identity_authenticated=False,trust_basis='parent-reviewed-local-artifacts'))
        self.b=dict(schema_version=m.SCHEMA+'bundle-v1',transaction_id='fixture_transaction',candidate_id=candidate,project_root=str(self.root),transaction_root=str(self.tx),portable_agent_root=str(self.agent),executor=dict(path=str(self.root/'scripts/agent_asset_create_promotion.py'),sha256=m.sha(MODULE.read_bytes())),dispatcher=dict(path=str(self.root/'scripts/apply_agent_evolution_promotion.py'),sha256=m.sha((MODULE.parent/'apply_agent_evolution_promotion.py').read_bytes())),artifacts=dict(candidate_manifest=manifest,root_frozen_spec=frozen,independent_evaluation=evaluation,root_provenance=provenance),targets=rows,targets_sha256=target_sha,portable_only=True,**{k:False for k in m.DENIED})
        self.bundle=self.tx/'bundle.json';self.bundle.write_bytes(m.packed(self.b));self.bsha=m.sha(self.bundle.read_bytes());self.receipt=self.tx/'receipt.json'
        self.a=dict(schema_version=m.SCHEMA+'authorization-v1',transaction_id=self.b['transaction_id'],candidate_id=candidate,project_root=str(self.root),bundle_sha256=self.bsha,targets_sha256=target_sha,executor_sha256=self.b['executor']['sha256'],dispatcher_sha256=self.b['dispatcher']['sha256'],root_frozen_spec_sha256=frozen['sha256'],independent_evaluation_sha256=evaluation['sha256'],root_provenance_sha256=provenance['sha256'],receipt_path=str(self.receipt),approved=True,action_class='A1',actor='root-rule-governor',issued_at=(now-dt.timedelta(minutes=1)).isoformat(),expires_at=(now+dt.timedelta(hours=1)).isoformat(),portable_only=True,**{k:False for k in m.DENIED})
        self.auth=self.tx/'auth.json';self.auth.write_bytes(m.packed(self.a));self.auth.chmod(0o600);self.asha=m.sha(self.auth.read_bytes())
    def run_command(self,command='create-apply'):
        return m.run(command,str(self.root),str(self.bundle),self.bsha,str(self.auth),self.asha,str(self.receipt))
    def test_positive_verify(self):
        self.assertTrue(self.run_command()['ok']);self.assertTrue(self.run_command('create-verify')['ok'])
    def test_inspect_zero_write(self):
        before=set(self.tx.iterdir());self.assertTrue(self.run_command('create-inspect')['ok']);self.assertEqual(before,set(self.tx.iterdir()));self.assertFalse(self.receipt.exists())
    def test_last_existing_all_zero(self):
        Path(self.b['targets'][-1]['target_path']).write_bytes(b'user');self.assertRaises(ValueError,self.run_command);self.assertFalse(Path(self.b['targets'][0]['target_path']).exists())
    def test_first_existing(self):
        Path(self.b['targets'][0]['target_path']).write_bytes(b'user');self.assertRaises(ValueError,self.run_command)
    def test_authority_true(self):
        self.a['memory_authorized']=True;self.auth.write_bytes(m.packed(self.a));self.auth.chmod(0o600);self.asha=m.sha(self.auth.read_bytes());self.assertRaises(ValueError,self.run_command)
    def test_authorization_actor(self):
        self.a['actor']='candidate';self.auth.write_bytes(m.packed(self.a));self.auth.chmod(0o600);self.asha=m.sha(self.auth.read_bytes());self.assertRaises(ValueError,self.run_command)
    def test_existing_receipt(self):
        self.receipt.write_bytes(b'prior');self.assertRaises(ValueError,self.run_command);self.assertFalse(Path(self.b['targets'][0]['target_path']).exists())
    def test_dispatcher_hash(self):
        Path(self.b['dispatcher']['path']).write_bytes(b'changed');self.assertRaises(ValueError,self.run_command)
    def test_executor_hash(self):
        Path(self.b['executor']['path']).write_bytes(b'changed');self.assertRaises(ValueError,self.run_command)
    def test_manifest_hash(self):
        Path(self.b['artifacts']['candidate_manifest']['path']).write_bytes(b'{}');self.assertRaises(ValueError,self.run_command)
    def test_duplicate_json(self):
        self.auth.write_bytes(b'{"approved":true,"approved":false}');self.asha=m.sha(self.auth.read_bytes());self.assertRaises(ValueError,self.run_command)
    def test_ancestor_symlink(self):
        parent=Path(self.b['targets'][0]['target_path']).parent;parent.rename(parent.with_name('moved'));parent.symlink_to('moved');self.assertRaises(ValueError,self.run_command)
    def test_third_party_replacement_preserved(self):
        original=m.os.link;count=0
        def link(*args,**kwargs):
            nonlocal count
            count+=1
            if count==2:
                first=Path(self.b['targets'][0]['target_path']);first.unlink();first.write_bytes(b'third party');raise OSError('injected')
            return original(*args,**kwargs)
        with patch.object(m.os,'link',link):result=self.run_command()
        self.assertEqual(result['state'],'FAILED_MANUAL_CHECK');self.assertEqual(Path(self.b['targets'][0]['target_path']).read_bytes(),b'third party')
    def test_source_hash(self):
        Path(self.b['targets'][0]['source_path']).write_bytes(b'changed');self.assertRaises(ValueError,self.run_command)
    def test_source_hardlink(self):
        p=Path(self.b['targets'][0]['source_path']);(self.tx/'alias').hardlink_to(p);self.assertRaises(ValueError,self.run_command)
    def test_leaf_symlink(self):
        Path(self.b['targets'][0]['target_path']).symlink_to('absent');self.assertRaises(ValueError,self.run_command)
    def test_expired(self):
        self.a['expires_at']='2000-01-01T00:00:00+00:00';self.auth.write_bytes(m.packed(self.a));self.auth.chmod(0o600);self.asha=m.sha(self.auth.read_bytes());self.assertRaises(ValueError,self.run_command)
    def test_receipt_tamper(self):
        self.assertTrue(self.run_command()['ok']);r=json.loads(self.receipt.read_text());r['live_mutation']=True;self.receipt.write_bytes(m.packed(r));self.assertRaises(ValueError,lambda:self.run_command('create-verify'))
    def test_receipt_mode(self):
        self.assertTrue(self.run_command()['ok']);self.receipt.chmod(0o644);self.assertRaises(ValueError,lambda:self.run_command('create-verify'))
    def test_receipt_future(self):
        self.assertTrue(self.run_command()['ok']);r=json.loads(self.receipt.read_text());r['completed_at']=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=5)).isoformat();self.receipt.write_bytes(m.packed(r));self.assertRaises(ValueError,lambda:self.run_command('create-verify'))
    def test_replay(self):
        self.assertTrue(self.run_command()['ok']);before=self.receipt.read_bytes();self.assertRaises(ValueError,self.run_command);self.assertEqual(before,self.receipt.read_bytes())
    def test_partial_never_deletes(self):
        original=m.os.link;count=0
        def link(*args,**kwargs):
            nonlocal count
            count+=1
            if count==2:raise OSError('injected')
            return original(*args,**kwargs)
        with patch.object(m.os,'link',link):result=self.run_command()
        self.assertEqual(result['state'],'FAILED_MANUAL_CHECK');self.assertEqual(len(result['created']),1);self.assertTrue(Path(result['created'][0]['path']).exists());self.assertEqual(result['targets_removed'],0)
    def test_target_race_no_overwrite(self):
        original=m.os.link
        def link(src,dst,**kwargs):
            fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600,dir_fd=kwargs['dst_dir_fd']);os.write(fd,b'third party');os.close(fd);return original(src,dst,**kwargs)
        with patch.object(m.os,'link',link):result=self.run_command()
        self.assertFalse(result['ok']);self.assertEqual(Path(self.b['targets'][0]['target_path']).read_bytes(),b'third party')

if __name__=='__main__':unittest.main()
