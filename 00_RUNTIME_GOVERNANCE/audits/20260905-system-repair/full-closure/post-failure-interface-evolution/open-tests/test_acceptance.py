import datetime as dt
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys

MODULE=Path(__file__).resolve().parents[1]/'candidate/post_failure_acceptance.py'
spec=importlib.util.spec_from_file_location('acceptance',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();self.audit=self.root/'00_RUNTIME_GOVERNANCE/audits';self.audit.mkdir(parents=True)
        self.paths={}
        def put(name,value):
            p=self.audit/name;p.write_bytes(value if isinstance(value,bytes) else m.canonical(value));return {'path':str(p),'sha256':m.digest(p.read_bytes())}
        self.put=put
        tasks={k:dict(status='SUCCEEDED',lease=None) for k in ['VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RUNTIME-PARITY','VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-POST-FRESH-MEMORY-SETTLEMENT']}
        tasks['VERIFY-RELEASE']=dict(status='FAILED',lease=None,attempts=1,result={'outcome':'FAILED'},command_evidence={'exit_code':1})
        deps={'queue':put('queue.json',dict(project_root=str(self.root),revision=178,state='PARTIAL',current_stage='CLOSEOUT',target_mode='REMEDIATE',queue_id='q',tasks=tasks))}
        for name in ['engine','promoter','g09_helper']:deps[name]=put(name,b'fixture')
        deps['release']=put('release',b'abcdef');deps['harness']=put('harness',b'ABCDEF')
        surface=self.root/'输出/资产包工作区/Current';surface.mkdir(parents=True)
        for name in ['PAISHU-Codex-Current.zip','PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.system-prompt-runtime.txt']:
            (surface/name).write_bytes(b'fixture');side=name.replace('.zip','')+'.SHA256.txt';(surface/side).write_text(m.digest(b'fixture')+'  '+name+'\n')
        current=[{'path':str(p),'sha256':m.digest(p.read_bytes())} for p in sorted(surface.iterdir())]
        source=put('test.py',b'test')
        g=dict(evidence_id='ev',source=str(Path(source['path']).relative_to(self.root)),old_source_sha256='0'*64,new_source_sha256=source['sha256'],bindings={source['path']:source['sha256']},original_audit_ok=False,original_audit_exit=1,runtime_mutation=False)
        deps['g09']=put('g09.json',g);deps['g09_raw']=put('raw.json',dict(ok=False,error_count=1,warning_count=0,findings=[dict(severity='error',id='ev',source=g['source'],error='source hash mismatch')]))
        out=[dict(g09_supplement_accepted=True,original_audit_ok=False,original_audit_exit=1,raw_sha256=deps['g09_raw']['sha256'],supplement_sha256=deps['g09']['sha256']),dict(raw_audit_ok=False,current_profile_release=dict(actor_attribution='unknown',raw_memory_parity=False,memory_mutation_authority=False,package={'zip_sha256':m.digest(b'fixture')},queue_id='q'))]
        stdout=b'\n'.join(m.canonical(x) for x in out)+b'\npackage_excluded_ds_store_gate=blocked error_code=RESIDUE_NOT_DS_STORE\nPASS: PAISHU Codex V6.0.4 independent post-failure Current-profile acceptance checks passed; native Queue release remains FAILED and raw memory divergence is reported separately.\n'
        deps['stdout']=put('stdout',stdout);deps['stderr']=put('stderr',b'')
        now=dt.datetime.now(dt.timezone.utc);deps['execution']=put('execution.json',dict(exit_code=0,queue_mutation=False,runtime_mutation=False,started_at=(now-dt.timedelta(minutes=2)).isoformat(),completed_at=(now-dt.timedelta(minutes=1)).isoformat(),**{k+'_sha256':deps[k]['sha256'] for k in ['harness','stdout','stderr']}))
        deps['spec']=put('spec.json',dict(schema='root-post-failure-interface-evaluation-freeze-v1',bindings={**{k:deps[k] for k in ['queue','engine','promoter','release','harness','execution','stdout','stderr','g09']},'zip':next(r for r in current if r['path'].endswith('.zip'))}))
        self.b=dict(schema='post-failure-acceptance-binding-v1',project_root=str(self.root),request_id='fixture_request',issued_at=now.isoformat(),expires_at=(now+dt.timedelta(hours=1)).isoformat(),output_path=str(self.audit/'receipt.json'),dependencies=deps,current_targets=current,source_snapshot=[deps[k] for k in ['engine','promoter','release','g09_helper']],approved_harness_changes=[{'old':c,'new':c.upper()} for c in 'abcdef'])
        att=dict(schema='root-post-failure-provenance-v1',request_id=self.b['request_id'],project_root=str(self.root),reviewed_bindings={k:r['sha256'] for k,r in deps.items()},current_targets_sha256=m.digest(m.canonical(current)),source_snapshot_sha256=m.digest(m.canonical(self.b['source_snapshot'])),harness_changes_sha256=m.digest(m.canonical(self.b['approved_harness_changes'])),observed_and_reviewed=True,approved=True,cryptographic_identity_authenticated=False,trust_basis='parent-reviewed-local-artifacts',actor='root-rule-governor',residuals=m.RESIDUALS)
        self.b['attestation']=put('att.json',att);self.bind=self.audit/'binding.json';self.save()
    def save(self):self.bind.write_bytes(m.canonical(self.b));self.sha=m.digest(self.bind.read_bytes())
    def inspect(self):return m.inspect(str(self.root),str(self.bind),self.sha)
    def cli(self,command,*extra):
        return subprocess.run([sys.executable,'-B',str(MODULE),command,'--project-root',str(self.root),'--binding',str(self.bind),'--binding-sha256',self.sha,*extra],capture_output=True).returncode
    def test_accept_validate_replay(self):
        self.assertEqual(self.cli('accept','--output',self.b['output_path']),0)
        self.assertEqual(self.cli('validate','--receipt',self.b['output_path']),0)
        self.assertEqual(self.cli('accept','--output',self.b['output_path']),1)
        p=Path(self.b['output_path']);r=json.loads(p.read_text());r['whole_system_all_green']=True;p.write_text(json.dumps(r))
        self.assertEqual(self.cli('validate','--receipt',self.b['output_path']),1)
    def test_receipt_future_time(self):
        self.assertEqual(self.cli('accept','--output',self.b['output_path']),0)
        p=Path(self.b['output_path']);r=json.loads(p.read_text());r['accepted_at']='2999-01-01T00:00:00+00:00';p.write_text(json.dumps(r))
        self.assertEqual(self.cli('validate','--receipt',self.b['output_path']),1)
    def test_inspect_no_acceptance(self):
        import unittest.mock
        from io import StringIO
        stream=StringIO()
        args=['test','inspect','--project-root',str(self.root),'--binding',str(self.bind),'--binding-sha256',self.sha]
        with unittest.mock.patch.object(sys,'argv',args),unittest.mock.patch('sys.stdout',stream):
            self.assertEqual(m.main(),0)
        r=json.loads(stream.getvalue());self.assertEqual(r['independent_acceptance'],'eligible_with_residuals');self.assertNotIn('accepted_at',r)
    def test_positive(self):self.assertEqual(self.inspect()[1]['independent_acceptance'],'accepted_with_residuals')
    def test_binding_hash(self):self.bind.write_bytes(self.bind.read_bytes()+b' ');self.assertRaises(ValueError,self.inspect)
    def test_queue_changed(self):Path(self.b['dependencies']['queue']['path']).write_bytes(b'{}');self.assertRaises(ValueError,self.inspect)
    def test_extra_harness_command(self):Path(self.b['dependencies']['harness']['path']).write_bytes(b'ABCDEF\ntrue');self.assertRaises(ValueError,self.inspect)
    def test_expired(self):self.b['expires_at']='2000-01-01T00:00:00+00:00';self.save();self.assertRaises(ValueError,self.inspect)
    def test_symlink(self):p=Path(self.b['dependencies']['stderr']['path']);p.unlink();p.symlink_to('stdout');self.assertRaises(ValueError,self.inspect)
    def test_hardlink(self):p=Path(self.b['dependencies']['stderr']['path']);p.unlink();p.hardlink_to(Path(self.b['dependencies']['stdout']['path']));self.assertRaises(ValueError,self.inspect)
    def test_duplicate_json(self):self.bind.write_bytes(b'{"schema":1,"schema":2}');self.sha=m.digest(self.bind.read_bytes());self.assertRaises(ValueError,self.inspect)
    def test_output_source_missing(self):self.b['output_path']=str(self.root/'new.py');self.save();self.assertRaises(ValueError,self.inspect)
    def test_output_input(self):self.b['output_path']=str(self.bind);self.save();self.assertRaises(ValueError,self.inspect)

if __name__=='__main__':unittest.main()
