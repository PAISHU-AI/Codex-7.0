from pathlib import Path
import importlib.util
import json
import hashlib
import unittest
import os

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fixture_support', BASE/'open-tests/test_acceptance.py')
support = importlib.util.module_from_spec(spec); spec.loader.exec_module(support)
m = support.m
assert hashlib.sha256((BASE/'candidate/post_failure_acceptance.py').read_bytes()).hexdigest() == 'd79ad2a1acd76026a94e6a9a85994a52edb81cfc199af90a6d50e05c49901ed3'

class IndependentTests(unittest.TestCase):
    def setUp(self):
        self.f = support.AcceptanceTests('test_positive'); self.f.setUp()
        self.addCleanup(self.f.doCleanups)
    def edit(self, role, update):
        p=Path(self.f.b['dependencies'][role]['path']); value=json.loads(p.read_text())
        update(value); p.write_bytes(m.canonical(value))
    def resign(self):
        b=self.f.b
        for role,row in b['dependencies'].items():
            row['sha256']=m.digest(Path(row['path']).read_bytes())
        for row in b['current_targets']+b['source_snapshot']:
            row['sha256']=m.digest(Path(row['path']).read_bytes())
        p=Path(b['dependencies']['spec']['path']); s=json.loads(p.read_text())
        for role in s['bindings']:
            s['bindings'][role]=(next(r for r in b['current_targets'] if r['path'].endswith('.zip')) if role=='zip' else b['dependencies'][role])
        p.write_bytes(m.canonical(s));b['dependencies']['spec']['sha256']=m.digest(p.read_bytes())
        p=Path(b['attestation']['path']);a=json.loads(p.read_text())
        a['reviewed_bindings']={k:r['sha256'] for k,r in b['dependencies'].items()}
        for k,v in [('current_targets_sha256','current_targets'),('source_snapshot_sha256','source_snapshot'),('harness_changes_sha256','approved_harness_changes')]:a[k]=m.digest(m.canonical(b[v]))
        p.write_bytes(m.canonical(a));b['attestation']['sha256']=m.digest(p.read_bytes());self.f.save()
    def reject(self):
        before={str(p):p.read_bytes() for p in self.f.root.rglob('*') if p.is_file() and not p.is_symlink()}
        self.assertEqual(self.f.cli('inspect'),1)
        after={str(p):p.read_bytes() for p in self.f.root.rglob('*') if p.is_file() and not p.is_symlink()}
        self.assertEqual(before,after)
    def test_positive_immutable(self):
        before={str(p):p.read_bytes() for p in self.f.root.rglob('*') if p.is_file()}
        self.assertEqual(self.f.cli('accept','--output',self.f.b['output_path']),0)
        for p,data in before.items():self.assertEqual(Path(p).read_bytes(),data)
        self.assertEqual(self.f.cli('validate','--receipt',self.f.b['output_path']),0)
    def test_queue_corrupt(self):
        Path(self.f.b['dependencies']['queue']['path']).write_bytes(b'{}');self.reject()
    def test_native_success_resigned(self):
        self.edit('queue',lambda q:q['tasks']['VERIFY-RELEASE'].update(status='SUCCEEDED'));self.resign();self.reject()
    def test_active_lease_resigned(self):
        self.edit('queue',lambda q:q['tasks']['VERIFY-RELEASE'].update(lease={'worker':'injected'}));self.resign();self.reject()
    def test_nonzero_exit_resigned(self):
        self.edit('execution',lambda x:x.update(exit_code=2));self.resign();self.reject()
    def test_wrong_output_hash_resigned(self):
        self.edit('execution',lambda x:x.update(stdout_sha256='0'*64));self.resign();self.reject()
    def test_extra_g09_resigned(self):
        self.edit('g09_raw',lambda x:x.update(error_count=2));self.resign();self.reject()
    def test_g09_relabel_resigned(self):
        self.edit('g09',lambda x:x.update(original_audit_ok=True));self.resign();self.reject()
    def test_extra_harness_resigned(self):
        p=Path(self.f.b['dependencies']['harness']['path']);p.write_bytes(p.read_bytes()+b'\necho unchecked\n');self.resign();self.reject()
    def test_missing_completion_resigned(self):
        p=Path(self.f.b['dependencies']['stdout']['path']);p.write_bytes(p.read_bytes().split(b'PASS:')[0]);self.edit('execution',lambda x:x.update(stdout_sha256=m.digest(p.read_bytes())));self.resign();self.reject()
    def test_raw_risk_resigned(self):
        p=Path(self.f.b['dependencies']['stdout']['path']);p.write_bytes(p.read_bytes().replace(b'"raw_memory_parity":false',b'"raw_memory_parity":true'));self.edit('execution',lambda x:x.update(stdout_sha256=m.digest(p.read_bytes())));self.resign();self.reject()
    def test_sidecar_alias_resigned(self):
        rows=[r for r in self.f.b['current_targets'] if r['path'].endswith('.SHA256.txt')];Path(rows[1]['path']).write_bytes(Path(rows[0]['path']).read_bytes());self.resign();self.reject()
    def test_outside_output(self):
        self.f.b['output_path']=str(self.f.root/'new-source.py');self.resign();self.reject()
    def test_overlap_output(self):
        self.f.b['output_path']=str(self.f.bind);self.resign();self.reject()
    def test_hardlink(self):
        p=Path(self.f.b['dependencies']['engine']['path']);alias=p.with_name('alias');alias.hardlink_to(p);self.reject()
    def test_parent_symlink(self):
        directory=self.f.root/'alias';directory.symlink_to(self.f.audit,target_is_directory=True);self.f.b['dependencies']['stderr']['path']=str(directory/'stderr');self.f.save();self.reject()
    def test_duplicate_key(self):
        self.f.bind.write_bytes(b'{"a":1,"a":2}');self.f.sha=m.digest(self.f.bind.read_bytes());self.reject()
    def test_nonfinite(self):
        self.f.bind.write_bytes(b'{"a":NaN}');self.f.sha=m.digest(self.f.bind.read_bytes());self.reject()
    def test_expired(self):
        self.f.b['expires_at']='2001-01-01T00:00:00+00:00';self.f.save();self.reject()
    def accepted(self):
        self.assertEqual(self.f.cli('accept','--output',self.f.b['output_path']),0);return Path(self.f.b['output_path'])
    def test_replay(self):
        p=self.accepted();before=p.read_bytes();self.assertEqual(self.f.cli('accept','--output',str(p)),1);self.assertEqual(p.read_bytes(),before)
    def test_receipt_risk_relabel(self):
        p=self.accepted();r=json.loads(p.read_text());r['residuals']=[];p.write_bytes(m.canonical(r));self.assertEqual(self.f.cli('validate','--receipt',str(p)),1)
    def test_future_timestamp(self):
        p=self.accepted();r=json.loads(p.read_text());r['accepted_at']='2999-01-01T00:00:00+00:00';p.write_bytes(m.canonical(r));self.assertEqual(self.f.cli('validate','--receipt',str(p)),1)

if __name__=='__main__':
    with (BASE/'ROOT-HOLDOUT-RESULT.txt').open('w') as out:
        result=unittest.TextTestRunner(stream=out,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IndependentTests))
    print(json.dumps({'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful()}))
    raise SystemExit(not result.wasSuccessful())
