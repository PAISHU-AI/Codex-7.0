"""Synthetic public dependencies; actual bridge, child entry and persistence."""
import copy,hashlib,json,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent;S=D/'stage'
sys.path[:0]=[str(S/'tests'),str(S/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts')]
import test_postbuild_resume_native as n
import postbuild_resume as pb
from postbuild_resume_bridge import NativeBridge
r=n.r

class DependencyTests(n.NativeTests):
    def environment(self):
        c=self.context;v=c['root_profile_context']
        return {'PYTHONPATH':str(self.root/'scripts'),
          'PAISHU_CURRENT_PROFILE_QUEUE':str(self.qpath),
          'PAISHU_CURRENT_PROFILE_PROJECT':str(self.root),
          'PAISHU_CURRENT_PROFILE_QUEUE_ID':c['queue_id'],
          'PAISHU_CURRENT_PROFILE_ENVELOPE':v['envelope_relative_path'],
          'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256':v['envelope_sha256'],
          'PAISHU_RIGHTS_SELECTION':self.source['path'],
          'PAISHU_RIGHTS_SELECTION_SHA256':self.source['sha256'],
          'PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only',
          'PAISHU_PACKAGE_SOURCE_SHA256':self.manifest_sha}

    def setup_failed_epoch(self, existing_bindings=False):
        manifest=self.root/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
        manifest.parent.mkdir(parents=True);manifest.write_bytes(b'{"synthetic":true}\n');manifest.chmod(0o644)
        self.manifest_sha=hashlib.sha256(manifest.read_bytes()).hexdigest()
        script=self.root/'scripts/verify_restored_runtime.sh'
        script.write_text("#!/bin/sh\nif [ -z \"${PAISHU_PACKAGE_SOURCE_SHA256:-}\" ] || [ -f force_failure.flag ]; then echo dynamic_preservation_expected_dry_run_ready=1 >&2;exit 1;fi\npython3 -B - <<'PY'\nimport os,json\nexpected="+repr(self.environment())+"\nassert {k:os.environ.get(k) for k in expected}==expected\nprint(json.dumps({'fixed_environment_count':len(expected)}))\nPY\n")
        self.context['source_code_hashes'][script.relative_to(self.root).as_posix()]=hashlib.sha256(script.read_bytes()).hexdigest()
        if existing_bindings:
            self.context['caller_environment_bindings']=self.environment()
            (self.root/'force_failure.flag').write_text('synthetic explicit failure\n')
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.run_task(self.bind(),pb.TASKS[0]);q=self.run_task(q,pb.TASKS[1])
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        self.old=copy.deepcopy(q[pb.FIELD]);self.old_raw=self.qpath.read_bytes();self.same_snapshot=copy.deepcopy(self.new)
        previous=self.root/'00_RUNTIME_GOVERNANCE/audits/synthetic/root-observations/previous-context.json'
        previous.write_bytes(pb.packed(self.context));previous.chmod(0o600)
        self.previous_context=previous
        frame=copy.deepcopy(self.old);frame['native_frame'].pop('epoch_history')
        self.context.update(renewal_revision=q['revision'],renewal_queue_sha256=r.sha256_file(self.qpath),
          previous_epoch_sha256=pb.sha(self.old),epoch_history_sha256=pb.sha([frame]),
          caller_environment_bindings=self.environment())
        proof=previous.with_name('repair-approval.json')
        self.repair_proof={'schema_version':'paishu/root-postbuild-caller-dependency-repair-v1',
          'decision':'approved','scope':'fixed-restore-caller-dependency-repair','queue_id':self.context['queue_id'],
          'queue_sha256':r.sha256_file(self.qpath),'previous_epoch_sha256':pb.sha(self.old),
          'previous_context_sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),
          'failed_command_evidence_sha256':pb.sha(self.old['attempts'][-1]['command_evidence']),
          'corrected_environment_sha256':pb.sha(self.environment()),
          'host_memory_write_authorized':False,'source_current_write_authorized':False}
        self.context['caller_dependency_repair']={'approval_relative_path':str(proof.relative_to(self.root)),
          'approval_sha256':'pending','previous_context_relative_path':str(previous.relative_to(self.root)),
          'previous_context_sha256':self.repair_proof['previous_context_sha256']}
        self.repair_path=proof;self.freeze_repair()
        return q

    def freeze_repair(self):
        self.repair_path.write_bytes(pb.packed(self.repair_proof));self.repair_path.chmod(0o600)
        self.context['caller_dependency_repair']['approval_sha256']=hashlib.sha256(self.repair_path.read_bytes()).hexdigest()
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()

    def renew(self,q):return self.bridge.renew(q['revision'],r.sha256_file(self.qpath))

    def test_same_pair_repair_actual_child_and_history(self):
        q=self.setup_failed_epoch();new=self.renew(q)
        self.assertEqual(new[pb.FIELD]['settlement']['after'],self.same_snapshot)
        self.assertEqual(new[pb.FIELD]['native_frame']['epoch_history'][0]['attempts'],self.old['attempts'])
        self.assertEqual(new['tasks'],self.q['tasks'])
        new=self.run_task(new,pb.TASKS[0]);new=self.run_task(new,pb.TASKS[1])
        self.assertEqual(new[pb.FIELD]['attempts'][-1]['status'],'SUCCEEDED')
        self.assertFalse(new[pb.FIELD]['settlement']['after']['raw_memory_parity'])
        self.assertEqual(new['tasks'][pb.TASKS[0]]['status'],'FAILED')

    def test_unknown_environment_and_manifest_digest_rejected(self):
        q=self.setup_failed_epoch()
        for key,value in [('ARBITRARY_NOT_APPROVED','x'),('PAISHU_PACKAGE_SOURCE_SHA256','f'*64)]:
            with self.subTest(key=key):
                original=copy.deepcopy(self.context['caller_environment_bindings'])
                self.context['caller_environment_bindings'][key]=value;self.freeze_repair()
                with self.assertRaises(Exception):self.renew(q)
                self.assertEqual(self.qpath.read_bytes(),self.old_raw)
                self.context['caller_environment_bindings']=original

    def test_execute_invalid_environment_before_active_lease(self):
        manifest=self.root/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
        manifest.parent.mkdir(parents=True);manifest.write_bytes(b'{"synthetic":true}\n');manifest.chmod(0o644)
        self.manifest_sha=hashlib.sha256(manifest.read_bytes()).hexdigest()
        self.context['caller_environment_bindings']={**self.environment(),'ARBITRARY_NOT_APPROVED':'x'}
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.bind();before=self.qpath.read_bytes()
        with self.assertRaisesRegex(ValueError,'fixed_caller_environment_binding'):
            self.bridge.execute(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath),self.env)
        self.assertEqual(before,self.qpath.read_bytes())
        self.assertIsNone(q[pb.FIELD]['native_frame']['active_attempt'])

    def test_wrong_independent_proof_rejected(self):
        q=self.setup_failed_epoch();self.repair_proof['corrected_environment_sha256']='f'*64;self.freeze_repair()
        with self.assertRaisesRegex(ValueError,'independent_approval'):self.renew(q)
        self.assertEqual(self.qpath.read_bytes(),self.old_raw)

    def test_no_new_dependency_rejected(self):
        q=self.setup_failed_epoch(existing_bindings=True)
        with self.assertRaisesRegex(ValueError,'no_new_dependency'):self.renew(q)
        self.assertEqual(self.qpath.read_bytes(),self.old_raw)

    def test_non_restore_failure_and_unapproved_repair_rejected(self):
        q=self.setup_failed_epoch();original=self.qpath.read_bytes()
        bad=copy.deepcopy(q);bad[pb.FIELD]['attempts'][-1]['task_id']='VERIFY-CHECKSUM'
        with self.assertRaisesRegex(ValueError,'failed_restore_required'):
            self.bridge.caller_dependency_repair(bad[pb.FIELD],self.context['renewal_queue_sha256'])
        self.context.pop('caller_dependency_repair');self.reauthorize();self.bridge=NativeBridge(r,self.context).install()
        with self.assertRaisesRegex(ValueError,'unchanged_epoch'):self.renew(q)
        self.assertEqual(self.qpath.read_bytes(),original)

# This module owns only the six new cases; inherited legacy cases run once
# through their unchanged canonical module.
for _name in n.NativeTests.__dict__:
    if _name.startswith('test_'):setattr(DependencyTests,_name,None)

if __name__=='__main__':
    names=[name for name,value in DependencyTests.__dict__.items() if name.startswith('test_') and callable(value)]
    suite=unittest.TestSuite(DependencyTests(n) for n in names)
    result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not result.wasSuccessful())
