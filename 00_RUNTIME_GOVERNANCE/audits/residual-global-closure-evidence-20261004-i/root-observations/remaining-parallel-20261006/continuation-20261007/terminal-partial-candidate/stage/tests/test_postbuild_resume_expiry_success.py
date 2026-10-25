"""Synthetic metadata transports; actual pinned SDK and transaction paths."""
import copy, hashlib, json, sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_postbuild_resume_native as n
import postbuild_resume as pb
import postbuild_resume_cli as cli
from postbuild_resume_bridge import NativeBridge
from current_profile_v8 import CurrentProfileV8, ENVELOPE_SCHEMA, IMPLEMENTATIONS
r = n.r

class ExpirySuccessTests(n.NativeTests):
    def setUp(self):
        # Bind synthetic producer and isolated consumer to the same real Python
        # executable path. Production argv comparison remains byte-exact.
        self.original_executable = sys.executable
        sys.executable = str(Path(sys.executable).resolve())
        super().setUp()

    def tearDown(self):
        try:super().tearDown()
        finally:sys.executable = self.original_executable

    def complete(self):
        q = self.bind()
        for task in pb.TASKS:q = self.run_task(q, task)
        return q

    def expire(self):
        auth = json.loads(self.auth.read_bytes())
        auth['expires_at'] = '2026-01-02T00:00:00+00:00'
        self.auth.write_bytes(pb.packed(auth)); self.auth.chmod(0o600)
        self.context['authorization_sha256'] = hashlib.sha256(self.auth.read_bytes()).hexdigest()
        self.context_path.write_bytes(pb.packed(self.context))

    def inspection(self):
        # Only the profile's synthetic source/metadata transport is replaced.
        # The readonly bridge, pins, time and all persistence guards are real.
        with patch('postbuild_resume.CurrentProfileV8', return_value=self.profile):
            bridge = NativeBridge(r, self.context, readonly_inspection=True)
            return bridge, bridge.inspect()

    def test_expired_inspect_has_no_hooks_and_refuses_all_writes(self):
        self.expire(); hooks = {key:getattr(r,key) for key in self.original_hooks}
        before = self.qpath.read_bytes()
        bridge, report = self.inspection()
        self.assertFalse(report['authorization_current']);self.assertFalse(report['mutation_authority'])
        self.assertEqual(report['next_action'], 'Root-exact-new-authorization-required')
        for key, value in hooks.items():self.assertIs(getattr(r,key),value)
        calls = [lambda:bridge.install(),lambda:bridge.publish(self.q,180,r.sha256_file(self.qpath)),
                 lambda:bridge.start(pb.TASKS[0],180,r.sha256_file(self.qpath)),
                 lambda:bridge.execute(pb.TASKS[0],180,r.sha256_file(self.qpath),self.env),
                 lambda:bridge.renew(180,r.sha256_file(self.qpath)),
                 lambda:bridge.success_rebind(180,r.sha256_file(self.qpath)),
                 lambda:bridge._finish(pb.TASKS[0],180,'x',b'',b'',0,{},'x'),
                 lambda:bridge.ctl.rebind(self.q,'x'), lambda:bridge.ctl.attempt(self.q,pb.TASKS[0])]
        for call in calls:
            with self.assertRaisesRegex(ValueError,'readonly'):call()
        self.assertEqual(before,self.qpath.read_bytes())
        with self.assertRaisesRegex(ValueError,'expired'):NativeBridge(r,self.context)

    def test_expired_inspect_source_current_auth_context_history_drift_refused(self):
        q=self.bind();self.expire()
        # Expire the already bound context in a pinned, non-production fixture.
        q[pb.FIELD]['context_sha256']=pb.sha(self.context)
        q[pb.FIELD]['authorization_sha256']=self.context['authorization_sha256']
        self.qpath.write_bytes(r.canonical_json(q));before=self.qpath.read_bytes()
        for target in [self.code,self.livecode,Path(next(iter(self.currents))),self.auth]:
            raw=target.read_bytes();target.write_bytes(raw+b'drift')
            with self.assertRaises(Exception):self.inspection()
            target.write_bytes(raw)
        bad=copy.deepcopy(q);bad[pb.FIELD]['native_frame']['epoch_history']=[{'forged':True}]
        self.qpath.write_bytes(r.canonical_json(bad))
        with self.assertRaisesRegex(ValueError,'epoch_history'):self.inspection()
        self.qpath.write_bytes(before)
        badsha='f'*64
        with self.assertRaisesRegex(ValueError,'independent_context_sha'):
            cli.configure_from_file(r,self.context_path,badsha,readonly_inspection=True)
        self.assertEqual(self.qpath.read_bytes(),before)

    def prepare_success(self):
        q=self.complete();old=copy.deepcopy(q[pb.FIELD]);prior=self.auth.with_name('previous-success-context.json')
        prior.write_bytes(pb.packed(self.context));prior.chmod(0o600)
        proof=self.auth.with_name('success-proof.json')
        self.success_proof={'schema_version':'paishu/root-postbuild-success-rebind-v1','decision':'approved',
            'scope':'completed-fixed-six-authorization-only','queue_id':self.context['queue_id'],
            'queue_sha256':r.sha256_file(self.qpath),'queue_revision':q['revision'],
            'previous_epoch_sha256':pb.sha(old),'previous_context_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),
            'successful_attempts_sha256':pb.sha(old['attempts']),
            'historical_success_preserved':True,'host_memory_write_authorized':False,
            'source_current_write_authorized':False,'public_distribution_authorized':False}
        self.context['successful_epoch_rebind']={'approval_relative_path':str(proof.relative_to(self.root)),
            'approval_sha256':'pending','previous_context_relative_path':str(prior.relative_to(self.root)),
            'previous_context_sha256':self.success_proof['previous_context_sha256']}
        self.proof_path=proof;self.freeze_success();return q,old

    def freeze_success(self):
        self.proof_path.write_bytes(pb.packed(self.success_proof));self.proof_path.chmod(0o600)
        self.context['successful_epoch_rebind']['approval_sha256']=hashlib.sha256(self.proof_path.read_bytes()).hexdigest()
        self.auth=self.auth.with_name('fresh-success-auth.json')
        self.context['authorization_relative_path']=str(self.auth.relative_to(self.root))
        self.reauthorize();self.bridge=NativeBridge(r,self.context)

    def test_expired_completed_inspect_never_uses_global_profile_or_installs_hooks(self):
        q=self.complete();self.expire()
        q[pb.FIELD]['context_sha256']=pb.sha(self.context)
        q[pb.FIELD]['authorization_sha256']=self.context['authorization_sha256']
        self.qpath.write_bytes(r.canonical_json(q));before=self.qpath.read_bytes()
        globals_before={key:getattr(r,key,None) for key in ('V8_ROOT_PROFILE_CONTEXT','POSTBUILD_NATIVE_BRIDGE')}
        hooks={key:getattr(r,key) for key in self.original_hooks}
        with patch.object(r,'_v8_profile',side_effect=AssertionError('global executable profile must not run')):
            bridge,report=self.inspection()
        self.assertFalse(report['authorization_current']);self.assertTrue(report['metadata_matches_epoch'])
        for key,value in globals_before.items():self.assertIs(getattr(r,key,None),value)
        for key,value in hooks.items():self.assertIs(getattr(r,key),value)
        self.assertEqual(before,self.qpath.read_bytes())

    def test_success_rebind_preserves_attempts_history_native_and_replay_refused(self):
        q,old=self.prepare_success();native=copy.deepcopy(q['tasks']);events=copy.deepcopy(q['events'])
        with patch('postbuild_resume.CurrentProfileV8', return_value=self.profile), patch('postbuild_resume_bridge.subprocess.run',side_effect=AssertionError('must not rerun')):
            rebound=self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
        expected=copy.deepcopy(old);expected['context_sha256']=pb.sha(self.context)
        expected['authorization_sha256']=self.context['authorization_sha256']
        self.assertEqual(rebound[pb.FIELD],expected);self.assertEqual(rebound['tasks'],native)
        self.assertEqual(rebound['events'][:len(events)],events)
        self.assertEqual(rebound[pb.FIELD]['native_frame']['epoch_history'],old['native_frame']['epoch_history'])
        self.assertEqual(self.bridge.aggregate(rebound)['view_next_stage'],'CLOSEOUT')
        self.assertFalse(self.bridge.aggregate(rebound)['raw_memory_parity'])
        with self.assertRaisesRegex(ValueError,'success_rebind_prestate'):
            self.bridge.success_rebind(rebound['revision'],r.sha256_file(self.qpath))
        with self.assertRaisesRegex(ValueError,'fixed_task_order'):
            self.bridge.start(pb.TASKS[0],rebound['revision'],r.sha256_file(self.qpath))

    def test_success_rebind_wrong_proof_extra_authority_source_and_queue_rejected(self):
        q,old=self.prepare_success();before=self.qpath.read_bytes()
        for key,value in [('queue_sha256','f'*64),('source_current_write_authorized',True),('arbitrary_task','X')]:
            original=copy.deepcopy(self.success_proof);self.success_proof[key]=value;self.freeze_success()
            with self.assertRaisesRegex(ValueError,'independent_approval|prestate'):
                self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(before,self.qpath.read_bytes());self.success_proof=original
        self.freeze_success();raw=self.code.read_bytes();self.code.write_bytes(raw+b'drift')
        with self.assertRaisesRegex(ValueError,'hash drift'):self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
        self.code.write_bytes(raw)
        with self.assertRaisesRegex(ValueError,'prestate'):self.bridge.success_rebind(q['revision']+1,r.sha256_file(self.qpath))
        self.context['tasks'].append('ARBITRARY')
        with self.assertRaisesRegex(ValueError,'task_family'):self.freeze_success()
        self.assertEqual(before,self.qpath.read_bytes())

    def test_success_rebind_lease_incomplete_and_context_expansion_rejected(self):
        q,old=self.prepare_success();before=self.qpath.read_bytes()
        bad=copy.deepcopy(q);bad[pb.FIELD]['native_frame']['active_attempt']={'forged':True}
        # Pin the changed queue/epoch to ensure the lease guard owns rejection.
        self.success_proof.update(queue_sha256=hashlib.sha256(r.canonical_json(bad)).hexdigest(),previous_epoch_sha256=pb.sha(bad[pb.FIELD]))
        self.qpath.write_bytes(r.canonical_json(bad));self.freeze_success()
        with self.assertRaisesRegex(ValueError,'complete_unleased'):self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
        self.qpath.write_bytes(before);self.success_proof.update(queue_sha256=r.sha256_file(self.qpath),previous_epoch_sha256=pb.sha(old))
        self.context['arbitrary_authority']=True;self.freeze_success()
        with self.assertRaisesRegex(ValueError,'context_delta'):self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(before,self.qpath.read_bytes())

    def test_actual_cli_inspect_expired_is_readonly_and_wrong_args_reject(self):
        import contextlib, io
        self.expire();before=self.qpath.read_bytes();hooks={k:getattr(r,k) for k in self.original_hooks}
        args=['postbuild_resume_cli','inspect','--root-context',str(self.context_path),
              '--root-context-sha256',hashlib.sha256(self.context_path.read_bytes()).hexdigest(),
              '--expected-revision','180','--expected-queue-sha256',r.sha256_file(self.qpath)]
        output=io.StringIO()
        with patch.dict(sys.modules,{'task_queue':r}),patch.object(sys,'argv',args),patch('postbuild_resume.CurrentProfileV8',return_value=self.profile),contextlib.redirect_stdout(output):
            cli.main()
        report=json.loads(output.getvalue());self.assertFalse(report['mutation_authority']);self.assertFalse(report['authorization_current'])
        for key,value in hooks.items():self.assertIs(getattr(r,key),value)
        for tail in [['--task-id','ARBITRARY'],['--expected-queue-sha256','f'*64]]:
            with patch.dict(sys.modules,{'task_queue':r}),patch.object(sys,'argv',args+tail),patch('postbuild_resume.CurrentProfileV8',return_value=self.profile):
                with self.assertRaises(ValueError):cli.main()
        self.assertEqual(before,self.qpath.read_bytes())

    def test_actual_cli_success_rebind_and_unapproved_context_change_refused(self):
        import contextlib, io
        q,old=self.prepare_success();before=self.qpath.read_bytes()
        args=['postbuild_resume_cli','success-rebind','--root-context',str(self.context_path),
              '--root-context-sha256',hashlib.sha256(self.context_path.read_bytes()).hexdigest(),
              '--expected-revision',str(q['revision']),'--expected-queue-sha256',r.sha256_file(self.qpath)]
        with patch.dict(sys.modules,{'task_queue':r}),patch.object(sys,'argv',args+['--task-id','ARBITRARY']):
            with self.assertRaisesRegex(ValueError,'no_arbitrary_task'):cli.main()
        self.assertEqual(before,self.qpath.read_bytes())
        output=io.StringIO()
        with patch.dict(sys.modules,{'task_queue':r}),patch.object(sys,'argv',args),patch('postbuild_resume.CurrentProfileV8',return_value=self.profile),patch('postbuild_resume_bridge.subprocess.run',side_effect=AssertionError('must not rerun')),contextlib.redirect_stdout(output):
            cli.main()
        report=json.loads(output.getvalue());self.assertEqual(len(report['dedicated_attempts']),6)
        self.assertEqual(report['revision'],q['revision']+1)
        after=json.loads(self.qpath.read_bytes());self.assertEqual(after[pb.FIELD]['attempts'],old['attempts'])
        self.assertEqual(after['tasks'],q['tasks'])

    def cli_subprocess(self, operation, q, extra=()):
        import os, subprocess
        self.meta_save()
        argv=['postbuild_resume_cli',operation,'--root-context',str(self.context_path),
              '--root-context-sha256',hashlib.sha256(self.context_path.read_bytes()).hexdigest(),
              '--expected-revision',str(q['revision']),'--expected-queue-sha256',r.sha256_file(self.qpath),*extra]
        code=("import sys,json;from pathlib import Path;sys.path[:0]="+repr([str(n.base.OWN),str(n.base.SDK)])+
              ";import test_postbuild_resume_native as n;import postbuild_resume as pb;import postbuild_resume_cli as cli;"
              "m=json.loads(Path("+repr(str(self.fixture_meta))+").read_bytes());n.install_synthetic_transports(n.r,m);"
              "n.r.validate_v8_profile_live_binding=lambda q,v:None;pb.CurrentProfileV8=lambda *a,**kw:n.r._v8_profile();sys.modules['task_queue']=n.r;sys.argv="+repr(argv)+";cli.main()")
        env=dict(os.environ)
        for key in (cli.CONTEXT_ENV,cli.HASH_ENV,cli.CONSUMER_ENV):env.pop(key,None)
        result=subprocess.run([sys.executable,'-I','-S','-B','-c',code],env=env,capture_output=True,timeout=30)
        receipt={'operation':operation,'exit_code':result.returncode,'launcher_sha256':hashlib.sha256(code.encode()).hexdigest(),
                 'sdk_sha256':hashlib.sha256((n.base.SDK/'task_queue.py').read_bytes()).hexdigest(),
                 'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),
                 'profile_and_metadata_transport':'synthetic','engine_and_cli':'actual-pinned-candidate'}
        print('CLI_SUBPROCESS_RECEIPT='+json.dumps(receipt,sort_keys=True))
        return result

    def test_isolated_actual_cli_success_expired_and_wrong_context(self):
        self.expire();before=self.qpath.read_bytes()
        result=self.cli_subprocess('inspect',self.q)
        self.assertEqual(result.returncode,0,result.stderr.decode());self.assertFalse(json.loads(result.stdout)['mutation_authority'])
        rejected=self.cli_subprocess('attempt',self.q,['--task-id',pb.TASKS[0]])
        self.assertNotEqual(rejected.returncode,0);self.assertIn(b'postbuild_expired',rejected.stderr)
        bad=self.cli_subprocess('inspect',self.q,['--root-context-sha256','f'*64])
        self.assertNotEqual(bad.returncode,0);self.assertIn(b'independent_context_sha',bad.stderr)
        self.assertEqual(before,self.qpath.read_bytes())
        # Reset only synthetic fixture auth to obtain a complete native epoch.
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q,old=self.prepare_success();result=self.cli_subprocess('success-rebind',q)
        self.assertEqual(result.returncode,0,result.stderr.decode())
        saved=json.loads(self.qpath.read_bytes());self.assertEqual(saved[pb.FIELD]['attempts'],old['attempts']);self.assertEqual(saved['tasks'],q['tasks'])
        replay=self.cli_subprocess('success-rebind',saved)
        self.assertNotEqual(replay.returncode,0);self.assertIn(b'success_rebind_prestate',replay.stderr)

    def prepare_upgrade(self, with_failed_history=False):
        import subprocess
        if with_failed_history:
            q=self.bind()
            for variant in ('c','f'):
                actual=subprocess.run
                def command_then_drift(*args,**kwargs):
                    completed=actual(*args,**kwargs)
                    self.new=self.snapshot(variant)
                    return completed
                with patch('postbuild_resume_bridge.subprocess.run',side_effect=command_then_drift):
                    q=self.run_task(q,pb.TASKS[0])
                prior=copy.deepcopy(q[pb.FIELD]);history=copy.deepcopy(prior['native_frame']['epoch_history'])
                archived=copy.deepcopy(prior);archived['native_frame'].pop('epoch_history');history.append(archived)
                self.context.update(previous_epoch_sha256=pb.sha(prior),renewal_revision=q['revision'],
                    renewal_queue_sha256=r.sha256_file(self.qpath),epoch_history_sha256=pb.sha(history))
                self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
                q=self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
            for task in pb.TASKS:q=self.run_task(q,task)
        else:q=self.complete()
        old=copy.deepcopy(q[pb.FIELD])
        prior=self.auth.with_name('before-source-upgrade-context.json')
        prior.write_bytes(pb.packed(self.context));prior.chmod(0o600)
        self.upgrade_previous=prior
        for key in ('caller_dependency_repair','release_source_applicability_repair','previous_epoch_sha256','renewal_revision','renewal_queue_sha256'):self.context.pop(key,None)
        self.code.write_bytes(b'synthetic new Source engine content\n');self.livecode.write_bytes(self.code.read_bytes())
        rel=self.code.relative_to(self.root).as_posix();newsha=hashlib.sha256(self.code.read_bytes()).hexdigest()
        self.context['source_code_hashes'][rel]=newsha;self.context['live_code_hashes']['agents/example.py']['sha256']=newsha
        self.source={**self.source,'sha256':'d'*64};self.context['root_profile_sha256']='e'*64;self.profile.sha256='e'*64
        # Real bounded synthetic builder writes its six synthetic Current files.
        targets=list(self.currents)
        code="from pathlib import Path;targets="+repr(targets)+";[Path(p).write_bytes(b'synthetic newly built Current6\\n') for p in targets]"
        argv=[sys.executable,'-I','-S','-B','-c',code]
        completed=subprocess.run(argv,capture_output=True,timeout=10)
        self.assertEqual(completed.returncode,0,completed.stderr.decode())
        self.context['current_post_hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets}
        result={'task_id':pb.BUILD,'outcome':'SUCCEEDED','runtime_mutation':True,
                'current_build_settlement_receipt':{'current_post_hashes':self.context['current_post_hashes']}}
        evidence={'schema_version':'paishu/root-postbuild-new-current-evidence-v1','decision':'accepted',
                  'queue_id':self.q['queue_id'],'source_epoch_hashes':self.context['source_code_hashes'],
                  'current_post_hashes':self.context['current_post_hashes'],'actual_build_result':result,
                  'actual_build_command_sha256':pb.sha({'argv':argv,'exit_code':completed.returncode}),
                  'no_source_or_memory_write':True}
        ep=self.auth.with_name('source-upgrade-new-build.json');ep.write_bytes(pb.packed(evidence));ep.chmod(0o600)
        self.context.update(source_epoch_changed=True,new_build_evidence={'result':result},
            new_current_acceptance_relative_path=str(ep.relative_to(self.root)),
            new_current_acceptance_sha256=hashlib.sha256(ep.read_bytes()).hexdigest())
        proof=self.auth.with_name('source-upgrade-proof.json')
        binding={'previous_context_relative_path':str(prior.relative_to(self.root)),
            'previous_context_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),
            'approval_relative_path':str(proof.relative_to(self.root)),'approval_sha256':'pending'}
        self.upgrade_proof={'schema_version':'paishu/root-postbuild-source-upgrade-rebind-v1','decision':'approved',
            'scope':'one-source-upgrade-new-fixed-six','queue_id':self.q['queue_id'],
            'issued_at':'2026-01-01T00:00:00+00:00','expires_at':'2027-01-01T00:00:00+00:00',
            'queue_sha256':r.sha256_file(self.qpath),'queue_revision':q['revision'],
            'previous_epoch_sha256':pb.sha(old),'previous_context_sha256':binding['previous_context_sha256'],
            'successful_attempts_sha256':pb.sha(old['attempts']),'failed_history_sha256':pb.sha(old['native_frame']['epoch_history']),
            'new_source_code_hashes':self.context['source_code_hashes'],'new_live_code_hashes':self.context['live_code_hashes'],
            'new_engine_sha256':self.context['engine_sha256'],'new_root_profile_sha256':self.context['root_profile_sha256'],
            'new_caller_environment_sha256':pb.sha(self.context.get('caller_environment_bindings',{})),
            'new_current_post_hashes':self.context['current_post_hashes'],
            'new_current_acceptance_sha256':self.context['new_current_acceptance_sha256'],
            'historical_success_only':True,'new_fixed_six_success_inherited':False,
            'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
        self.context['source_upgrade_rebind']=binding
        self.upgrade_old=old;self.upgrade_proof_path=proof;self.bind_metadata_rebind_proof(old)
        return q,old

    def freeze_upgrade(self):
        self.upgrade_proof_path.write_bytes(pb.packed(self.upgrade_proof));self.upgrade_proof_path.chmod(0o600)
        binding=self.context['source_upgrade_rebind']
        binding['approval_sha256']=hashlib.sha256(self.upgrade_proof_path.read_bytes()).hexdigest()
        parent={'schema_version':'paishu/postbuild-source-upgrade-parent-v1','epoch':self.upgrade_old,**binding}
        self.context['source_upgrade_parent_sha256']=pb.sha(parent)
        self.auth=self.auth.with_name('source-upgrade-fresh-auth.json')
        self.context['authorization_relative_path']=str(self.auth.relative_to(self.root))
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()

    def test_source_upgrade_real_cli_new_fixed_six_parent_and_two_success_renewals(self):
        q,old=self.prepare_upgrade(with_failed_history=True);events=copy.deepcopy(q['events']);native=copy.deepcopy(q['tasks'])
        result=self.cli_subprocess('source-upgrade-rebind',q)
        self.assertEqual(result.returncode,0,result.stderr.decode())
        q=json.loads(self.qpath.read_bytes());parent=copy.deepcopy(q[pb.FIELD]['source_upgrade_parent'])
        self.assertEqual(parent['epoch'],old);self.assertEqual(q[pb.FIELD]['attempts'],[])
        self.assertEqual(len(parent['epoch']['native_frame']['epoch_history']),2)
        self.assertTrue(all(epoch['attempts'][-1]['status']=='FAILED' for epoch in parent['epoch']['native_frame']['epoch_history']))
        self.assertEqual(q['tasks'],native);self.assertEqual(q['events'][:len(events)],events)
        self.assertTrue(all(self.bridge.effective(q)['tasks'][task]['status']!='SUCCEEDED' for task in pb.TASKS))
        with self.assertRaisesRegex(ValueError,'seven_incomplete'):self.bridge.aggregate(q)
        for task in pb.TASKS:q=self.run_task(q,task)
        self.assertEqual(q[pb.FIELD]['source_upgrade_parent'],parent)
        self.assertFalse(self.bridge.aggregate(q)['raw_memory_parity'])
        # The old migration approval is now history; a current Root authorization
        # still gates both writes. Expiry is not retroactively changed in proof.
        with patch.object(r,'now',return_value='2027-01-02T00:00:00+00:00'):
            for index in range(2):
                previous=self.auth.with_name('after-upgrade-context-'+str(index)+'.json')
                previous.write_bytes(pb.packed(self.context));previous.chmod(0o600)
                old_active=copy.deepcopy(q[pb.FIELD]);proof=self.auth.with_name('after-upgrade-success-'+str(index)+'.json')
                a={'schema_version':'paishu/root-postbuild-success-rebind-v1','decision':'approved',
                    'scope':'completed-fixed-six-authorization-only','queue_id':self.context['queue_id'],
                    'queue_sha256':r.sha256_file(self.qpath),'queue_revision':q['revision'],
                    'previous_epoch_sha256':pb.sha(old_active),'previous_context_sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),
                    'successful_attempts_sha256':pb.sha(old_active['attempts']),'historical_success_preserved':True,
                    'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
                proof.write_bytes(pb.packed(a));proof.chmod(0o600)
                self.context['successful_epoch_rebind']={'approval_relative_path':str(proof.relative_to(self.root)),
                    'approval_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),
                    'previous_context_relative_path':str(previous.relative_to(self.root)),
                    'previous_context_sha256':a['previous_context_sha256']}
                self.auth=self.auth.with_name('after-upgrade-current-auth-'+str(index)+'.json')
                self.context['authorization_relative_path']=str(self.auth.relative_to(self.root));self.reauthorize()
                # Fresh caller authorization only; the Source parent/proof stay frozen.
                auth=json.loads(self.auth.read_bytes());auth['expires_at']='2028-01-01T00:00:00+00:00'
                self.auth.write_bytes(pb.packed(auth));self.context['authorization_sha256']=hashlib.sha256(self.auth.read_bytes()).hexdigest()
                self.context_path.write_bytes(pb.packed(self.context));self.context_path.chmod(0o600)
                self.bridge=NativeBridge(r,self.context)
                with patch('postbuild_resume.CurrentProfileV8',return_value=self.profile),patch('postbuild_resume_bridge.subprocess.run',side_effect=AssertionError('must not rerun')):
                    q=self.bridge.success_rebind(q['revision'],r.sha256_file(self.qpath))
                self.assertEqual(q[pb.FIELD]['source_upgrade_parent'],parent)
                self.assertEqual(q[pb.FIELD]['attempts'],old_active['attempts'])
                self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'],old_active['native_frame']['epoch_history'])
            with self.assertRaisesRegex(ValueError,'single_parent'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))

    def test_source_upgrade_source_current_metadata_proof_and_history_rejections(self):
        q,old=self.prepare_upgrade();before=self.qpath.read_bytes()
        for target in [self.code,self.livecode,Path(next(iter(self.context['current_post_hashes'])))]:
            raw=target.read_bytes();target.write_bytes(raw+b'drift')
            with self.assertRaisesRegex(ValueError,'hash drift'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
            target.write_bytes(raw);self.assertEqual(before,self.qpath.read_bytes())
        snapshot=copy.deepcopy(self.new);self.new=self.snapshot('f')
        with self.assertRaisesRegex(ValueError,'fresh_pair_snapshot_drift|memory_drift'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.new=snapshot
        for key,value in [('new_fixed_six_success_inherited',True),('host_memory_write_authorized',True),('expires_at','2026-01-02T00:00:00+00:00')]:
            original=copy.deepcopy(self.upgrade_proof);self.upgrade_proof[key]=value;self.freeze_upgrade()
            with self.assertRaisesRegex(ValueError,'independent_approval|expired_approval'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(before,self.qpath.read_bytes());self.upgrade_proof=original
        self.freeze_upgrade()
        with self.assertRaisesRegex(ValueError,'prestate'):self.bridge.source_upgrade_rebind(q['revision']+1,r.sha256_file(self.qpath))
        forged=copy.deepcopy(q);forged[pb.FIELD]['attempts'][0]['status']='FAILED'
        self.qpath.write_bytes(r.canonical_json(forged))
        with self.assertRaisesRegex(ValueError,'parent_binding|complete_unleased'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.qpath.write_bytes(before)
        forged=copy.deepcopy(q);forged[pb.FIELD]['native_frame']['active_attempt']={'forged':True};self.qpath.write_bytes(r.canonical_json(forged))
        with self.assertRaisesRegex(ValueError,'lease'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.qpath.write_bytes(before)
        proofraw=self.upgrade_proof_path.read_bytes();self.upgrade_proof_path.write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'hash drift'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.upgrade_proof_path.write_bytes(proofraw)
        self.assertEqual(before,self.qpath.read_bytes())

    def test_real_v8_expired_inspection_rejects_execution_and_future_envelope(self):
        scripts=self.root/'scripts';pins={}
        for relative in IMPLEMENTATIONS:
            p=self.root/relative;p.write_bytes(b'# synthetic pinned implementation\n');pins[relative]=hashlib.sha256(p.read_bytes()).hexdigest()
        policy=scripts/'synthetic-policy.json';policy.write_bytes(b'{}');policy.chmod(0o644)
        envelope={'schema_version':ENVELOPE_SCHEMA,'scope':'current-internal-only',
            'policy_relative_path':str(policy.relative_to(self.root)),'policy_sha256':hashlib.sha256(policy.read_bytes()).hexdigest(),
            'selected_inventory_sha256':'a'*64,'selected_skill_count':1,'implementation_hashes':pins,
            'issued_at':'2026-01-01T00:00:00+00:00','expires_at':'2026-01-02T00:00:00+00:00',
            'mutation_authority':False,'approval_evidence_sha256':'b'*64,
            'public_distribution_authorized':False,'host_memory_write_authorized':False}
        ep=self.auth.with_name('expired-envelope.json');ep.write_bytes(pb.packed(envelope));ep.chmod(0o600)
        def profile(readonly):return CurrentProfileV8(r,self.root,str(ep.relative_to(self.root)),hashlib.sha256(ep.read_bytes()).hexdigest(),readonly_inspection=readonly)
        with self.assertRaisesRegex(ValueError,'expired'):profile(False)
        view=profile(True);view.recheck()
        for call in [lambda:view.prestate({}, {}, {}),lambda:view.build_arguments({}),lambda:view.zip_validation({},{}),lambda:view.live_binding({},{})]:
            with self.assertRaisesRegex(ValueError,'readonly'):call()
        envelope['issued_at']='2099-01-01T00:00:00+00:00';envelope['expires_at']='2100-01-01T00:00:00+00:00';ep.write_bytes(pb.packed(envelope))
        with self.assertRaisesRegex(ValueError,'not yet'):profile(True)

    def host_shape_snapshot(self, nested_files):
        portable = self.snapshot('a')['portable_entries'][:232]
        live = copy.deepcopy(portable[:214])
        for item in live:item['sha256'] = 'a'*64
        live += [dict(path='extensions',kind='directory',mode=493,size=0,sha256=None),
                 dict(path='extensions/skysight',kind='directory',mode=493,size=0,sha256=None)]
        live += [dict(path=f'extensions/skysight/item-{i:03}.md',kind='file',mode=420,size=1,sha256='b'*64)
                 for i in range(nested_files)]
        live.sort(key=lambda item:item['path'])
        raw = r.expected_raw_memory_diffs(portable,live)
        return dict(portable_entries=portable,live_entries=live,raw_diff=raw,
                    raw_difference_count=len(raw),raw_diff_sha256=r.sha256_bytes(r.canonical_json(raw)),raw_memory_parity=False)

    def bind_metadata_rebind_proof(self, old):
        before = old['settlement']['after'];after = self.new
        change = pb.delta(before,after)
        refs = {}; evidence_refs = []
        for side in ('before','after'):
            p = self.auth.with_name('fresh-memory-' + side + '-upgrade.json')
            p.write_bytes(pb.packed(after));p.chmod(0o600)
            refs[side] = {'relative_path':str(p.relative_to(self.root)),
                          'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
            evidence_refs.append(side + ':' + refs[side]['relative_path'] + '#sha256:' + refs[side]['sha256'])
        previous = json.loads(self.upgrade_previous.read_bytes())
        if self.context['evidence_directory'] == previous['evidence_directory']:
            directory = self.root / '00_RUNTIME_GOVERNANCE/audits/synthetic/new-active-evidence'
            directory.mkdir(exist_ok=True)
            self.context['evidence_directory'] = str(directory)
        self.context['new_pair_evidence_refs'] = evidence_refs
        self.upgrade_proof['schema_version'] = 'paishu/root-postbuild-source-upgrade-rebind-v2'
        self.upgrade_proof['new_evidence_directory'] = self.context['evidence_directory']
        self.upgrade_proof['memory_snapshot_rebind'] = dict(
            old_snapshot_sha256=pb.sha(before),new_snapshot_sha256=pb.sha(after),
            stable_pair_sha256=pb.sha({'before':after,'after':after}),
            metadata_delta_sha256=pb.sha(change),
            observed_metadata_changes=bool(change['portable_entries'] or change['live_entries']),
            actor_attribution='unknown',portable_memory_unchanged=True,
            host_memory_write_authorized=False,canonical_memory_write_authorized=False,
            fresh_pair_evidence=refs)
        self.freeze_upgrade()

    def test_root_bound_host228_to242_stable_pair_and_233_raw_allowed(self):
        self.new = self.host_shape_snapshot(12)
        self.meta_save()
        q,old = self.prepare_upgrade()
        self.assertEqual(len(old['settlement']['after']['live_entries']),228)
        self.new = self.host_shape_snapshot(26)
        self.assertEqual(len(self.new['live_entries']),242)
        self.assertEqual(old['settlement']['after']['raw_difference_count'],233)
        self.assertEqual(self.new['raw_difference_count'],233)
        self.bind_metadata_rebind_proof(old)
        rebound = self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(rebound[pb.FIELD]['source_upgrade_parent']['epoch'],old)
        self.assertEqual(rebound[pb.FIELD]['settlement']['after'],self.new)
        self.assertEqual(rebound[pb.FIELD]['attempts'],[])
        self.assertTrue(all(self.bridge.effective(rebound)['tasks'][t]['status']!='SUCCEEDED' for t in pb.TASKS))

    def test_same_revision_event_append_during_command_rejected(self):
        q = self.bind();actual = n.subprocess.run;observed = {}
        def run_then_queue_drift(*args,**kwargs):
            result = actual(*args,**kwargs)
            current = r.read_json(self.qpath)
            r.append_event(current,'SYNTHETIC_EXTERNAL_EVENT',None,'same revision external byte change')
            self.qpath.write_bytes(r.canonical_json(current));observed['raw'] = self.qpath.read_bytes()
            return result
        with patch('postbuild_resume_bridge.subprocess.run',side_effect=run_then_queue_drift):
            with self.assertRaisesRegex(ValueError,'atomic_revision_prestate'):
                self.bridge.execute(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath),self.env)
        self.assertEqual(self.qpath.read_bytes(),observed['raw'])
        self.assertEqual(r.read_json(self.qpath)[pb.FIELD]['attempts'],[])

    def test_metadata_delta_missing_approval_unstable_pair_and_portable_drift_reject(self):
        self.new = self.host_shape_snapshot(12);self.meta_save()
        q,old = self.prepare_upgrade();initial = self.qpath.read_bytes()
        self.new = self.host_shape_snapshot(26)
        with self.assertRaisesRegex(ValueError,'fresh_pair_snapshot_drift'):
            self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.bind_metadata_rebind_proof(old)
        approved = copy.deepcopy(self.upgrade_proof)
        for mutation in ('missing','delta','actor','write','refs'):
            self.upgrade_proof = copy.deepcopy(approved)
            if mutation=='missing':self.upgrade_proof.pop('memory_snapshot_rebind')
            elif mutation=='delta':self.upgrade_proof['memory_snapshot_rebind']['metadata_delta_sha256']='f'*64
            elif mutation=='actor':self.upgrade_proof['memory_snapshot_rebind']['actor_attribution']='host'
            elif mutation=='write':self.upgrade_proof['memory_snapshot_rebind']['host_memory_write_authorized']=True
            else:self.context['new_pair_evidence_refs']=['old-stale-before','old-stale-after']
            self.freeze_upgrade()
            with self.assertRaisesRegex(ValueError,'memory_delta|fresh_pair_refs'):
                self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(initial,self.qpath.read_bytes())
            self.context['new_pair_evidence_refs']=[side+':'+approved['memory_snapshot_rebind']['fresh_pair_evidence'][side]['relative_path']+'#sha256:'+approved['memory_snapshot_rebind']['fresh_pair_evidence'][side]['sha256'] for side in ('before','after')]
        self.upgrade_proof=approved;self.freeze_upgrade()
        different=copy.deepcopy(self.new);different['live_entries'][-1]['mode']=384
        with patch.object(self.bridge.ctl,'metadata',side_effect=[self.new,different]):
            with self.assertRaisesRegex(ValueError,'stable_new_pair'):
                self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.new=copy.deepcopy(self.new);self.new['portable_entries'][0]['sha256']='e'*64
        raw=r.expected_raw_memory_diffs(self.new['portable_entries'],self.new['live_entries'])
        self.new.update(raw_diff=raw,raw_difference_count=len(raw),raw_diff_sha256=r.sha256_bytes(r.canonical_json(raw)))
        self.bind_metadata_rebind_proof(old)
        with self.assertRaisesRegex(ValueError,'canonical_memory_drift'):
            self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(initial,self.qpath.read_bytes())

    def test_source_upgrade_old_repair_keys_refused_in_new_active_context(self):
        q,old=self.prepare_upgrade();before=self.qpath.read_bytes()
        for key in ('caller_dependency_repair','release_source_applicability_repair','previous_epoch_sha256','renewal_revision','renewal_queue_sha256'):
            self.context[key]={};self.freeze_upgrade()
            with self.assertRaisesRegex(ValueError,'active_historical_repair_refused'):
                self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
            self.context.pop(key)
        self.assertEqual(before,self.qpath.read_bytes())

    def test_source_upgraded_expired_inspect_observes_metadata_drift_fresh_write_refuses(self):
        q,old=self.prepare_upgrade();q=self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        for task in pb.TASKS:q=self.run_task(q,task)
        self.new=self.snapshot('f');before=self.qpath.read_bytes()
        with patch.object(r,'now',return_value='2027-01-02T00:00:00+00:00'),patch('postbuild_resume.CurrentProfileV8',return_value=self.profile):
            bridge=NativeBridge(r,self.context,readonly_inspection=True);report=bridge.inspect()
            self.assertFalse(report['authorization_current']);self.assertFalse(report['metadata_matches_epoch'])
            self.assertFalse(report['mutation_authority'])
            with self.assertRaisesRegex(ValueError,'readonly'):bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath))
            previous=self.auth.with_name('drift-previous-context.json');previous.write_bytes(pb.packed(self.context));previous.chmod(0o600)
            proof=self.auth.with_name('drift-success-proof.json')
            approval={'schema_version':'paishu/root-postbuild-success-rebind-v1','decision':'approved','scope':'completed-fixed-six-authorization-only',
                'queue_id':self.context['queue_id'],'queue_sha256':r.sha256_file(self.qpath),'queue_revision':q['revision'],
                'previous_epoch_sha256':pb.sha(q[pb.FIELD]),'previous_context_sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),
                'successful_attempts_sha256':pb.sha(q[pb.FIELD]['attempts']),'historical_success_preserved':True,
                'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
            proof.write_bytes(pb.packed(approval));proof.chmod(0o600)
            self.context['successful_epoch_rebind']={'approval_relative_path':str(proof.relative_to(self.root)),
                'approval_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),'previous_context_relative_path':str(previous.relative_to(self.root)),
                'previous_context_sha256':approval['previous_context_sha256']}
            self.auth=self.auth.with_name('drift-fresh-auth.json');self.context['authorization_relative_path']=str(self.auth.relative_to(self.root));self.reauthorize()
            auth=json.loads(self.auth.read_bytes());auth['expires_at']='2028-01-01T00:00:00+00:00'
            self.auth.write_bytes(pb.packed(auth));self.context['authorization_sha256']=hashlib.sha256(self.auth.read_bytes()).hexdigest()
            self.context_path.write_bytes(pb.packed(self.context));self.context_path.chmod(0o600)
            fresh=NativeBridge(r,self.context)
            with self.assertRaisesRegex(ValueError,'metadata_drift'):fresh.success_rebind(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(before,self.qpath.read_bytes())

    def test_v2_draft_prepare_requires_new_pair_refs_and_does_not_authorize_or_mutate(self):
        import subprocess
        q,old=self.prepare_upgrade();before=self.qpath.read_bytes()
        sdk_file=self.root/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
        sdk_file.parent.mkdir(parents=True,exist_ok=True)
        sdk_file.write_bytes((n.base.SDK/'task_queue.py').read_bytes())
        profile_file=self.auth.with_name('draft-profile-context.json')
        profile_file.write_bytes(pb.packed(self.context['root_profile_context']));profile_file.chmod(0o600)
        pair=self.upgrade_proof['memory_snapshot_rebind']['fresh_pair_evidence']
        build=self.root/self.context['new_current_acceptance_relative_path']
        output=self.auth.parent/'draft-v2-only'
        helper=n.base.SDK/'prepare_source_upgrade_draft.py'
        argv=[sys.executable,'-I','-S','-B',str(helper),
            '--previous-context',str(self.upgrade_previous),'--previous-context-sha256',hashlib.sha256(self.upgrade_previous.read_bytes()).hexdigest(),
            '--queue-sha256',r.sha256_file(self.qpath),'--queue-revision',str(q['revision']),
            '--new-profile-context',str(profile_file),'--new-profile-context-sha256',hashlib.sha256(profile_file.read_bytes()).hexdigest(),
            '--new-current-acceptance',str(build),'--new-current-acceptance-sha256',hashlib.sha256(build.read_bytes()).hexdigest(),
            '--fresh-memory-before',str(self.root/pair['before']['relative_path']),'--fresh-memory-before-sha256',pair['before']['sha256'],
            '--fresh-memory-after',str(self.root/pair['after']['relative_path']),'--fresh-memory-after-sha256',pair['after']['sha256'],
            '--new-evidence-directory',self.context['evidence_directory'],'--output-directory',str(output),
            '--final-context-name','ROOT-CONTEXT.json','--final-migration-proof-name','ROOT-MIGRATION.json','--final-root-authorization-name','ROOT-AUTH.json']
        protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*') if p.is_file()}
        completed=subprocess.run(argv,capture_output=True,timeout=10)
        self.assertEqual(completed.returncode,0,completed.stderr.decode())
        emitted=json.loads(completed.stdout)
        self.assertEqual(emitted['status'],'draft-unapproved')
        for field in ('queue_write','Source_write','Current_write','Live_write','memory_write'):self.assertFalse(emitted[field])
        self.assertEqual(protected,{path:hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in protected})
        self.assertEqual({p.name for p in output.iterdir()},{'DRAFT-CONTEXT.json','DRAFT-MIGRATION-PROOF.json','ROOT-FINALIZATION-INSTRUCTIONS.json'})
        proof=json.loads((output/'DRAFT-MIGRATION-PROOF.json').read_bytes())
        context=json.loads((output/'DRAFT-CONTEXT.json').read_bytes())
        self.assertEqual(proof['decision'],'draft-unapproved')
        self.assertEqual(proof['memory_snapshot_rebind']['fresh_pair_evidence'],pair)
        self.assertEqual(context['new_pair_evidence_refs'],self.context['new_pair_evidence_refs'])
        self.assertEqual(context['evidence_directory'],self.context['evidence_directory'])
        self.assertNotEqual(context['evidence_directory'],json.loads(self.upgrade_previous.read_bytes())['evidence_directory'])
        self.assertFalse((self.auth.parent/'ROOT-AUTH.json').exists())
        self.assertEqual(before,self.qpath.read_bytes())

    def idle_fixture(self,policy=True,deploy=True):
        import subprocess
        q,old=self.prepare_upgrade(with_failed_history=True)
        q=self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(q[pb.FIELD]['attempts'],[]);self.assertEqual(len(q[pb.FIELD]['native_frame']['epoch_history']),2)
        self.idle_old_queue=copy.deepcopy(q);self.idle_old_context=copy.deepcopy(self.context)
        previous=self.auth.with_name('idle-previous-context.json');previous.write_bytes(pb.packed(self.context));previous.chmod(0o600)
        archive=self.auth.with_name('idle-original-raw-queue.json');archive.write_bytes(self.qpath.read_bytes());archive.chmod(0o600)
        # Actual readonly CLI on the old SDK pins before self-deployment.
        self.context_path=previous
        inspected=self.cli_subprocess('inspect',q);self.assertEqual(inspected.returncode,0,inspected.stderr.decode())
        receipt={'argv':[sys.executable,'-B',str(n.base.SDK/'postbuild_resume_cli.py'),'inspect',
            '--root-context',str(self.context_path),'--root-context-sha256',hashlib.sha256(self.context_path.read_bytes()).hexdigest(),
            '--expected-revision',str(q['revision']),'--expected-queue-sha256',r.sha256_file(self.qpath)],
            'exit_code':0,'stdout':inspected.stdout.decode(),'stderr':inspected.stderr.decode(),
            'queue_pre_sha256':r.sha256_file(self.qpath),'queue_post_sha256':r.sha256_file(self.qpath),
            'context_sha256':hashlib.sha256(self.context_path.read_bytes()).hexdigest(),'Source_pins':copy.deepcopy(self.context['source_code_hashes']),'inspection_mutated_Queue':False}
        # Preserve exact actual argv/context bytes used by the readonly subprocess.
        rp=self.auth.with_name('idle-readonly-actual.json');rp.write_bytes(pb.packed(receipt));rp.chmod(0o600)
        if deploy:
            self.code.write_bytes(b'synthetic second Source deployment\n');self.livecode.write_bytes(self.code.read_bytes())
            rel=self.code.relative_to(self.root).as_posix();h=hashlib.sha256(self.code.read_bytes()).hexdigest()
            self.context['source_code_hashes'][rel]=h;self.context['live_code_hashes']['agents/example.py']['sha256']=h
            targets=list(self.currents);command=[sys.executable,'-I','-S','-B','-c',"from pathlib import Path;[Path(p).write_bytes(b'synthetic idle build\\n') for p in "+repr(targets)+"]"]
            built=subprocess.run(command,capture_output=True);self.assertEqual(built.returncode,0,built.stderr.decode())
            self.context['current_post_hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets}
            result={'task_id':pb.BUILD,'outcome':'SUCCEEDED','runtime_mutation':True,'current_build_settlement_receipt':{'current_post_hashes':self.context['current_post_hashes']}}
            acceptance={'schema_version':'paishu/root-postbuild-new-current-evidence-v1','decision':'accepted','queue_id':q['queue_id'],
                'source_epoch_hashes':self.context['source_code_hashes'],'current_post_hashes':self.context['current_post_hashes'],
                'actual_build_result':result,'actual_build_command_sha256':pb.sha({'argv':command,'exit_code':0}),'no_source_or_memory_write':True}
            ep=self.auth.with_name('idle-built-current.json');ep.write_bytes(pb.packed(acceptance));ep.chmod(0o600)
        else:ep=self.root/self.context['new_current_acceptance_relative_path']
        for key in ('successful_epoch_rebind','source_upgrade_rebind','source_upgrade_parent_sha256'):self.context.pop(key,None)
        # Root independently accepts fresh metadata including an existing resource directory.
        self.new=copy.deepcopy(self.new)
        for path in ('extensions','extensions/skysight','extensions/skysight/resources'):
            self.new['live_entries'].append(dict(path=path,kind='directory',sha256=None,mode=493,size=0))
        self.new['live_entries'].sort(key=lambda x:x['path']);self.refresh_raw(self.new)
        freshpaths=[]
        for side in ('before','after'):
            fp=self.auth.with_name('idle-fresh-'+side+'.json');fp.write_bytes(pb.packed(self.new));fp.chmod(0o600);freshpaths.append(fp)
        engine_target=self.root/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
        engine_target.parent.mkdir(parents=True,exist_ok=True);engine_target.write_bytes((n.base.SDK/'task_queue.py').read_bytes())
        profile=self.auth.with_name('idle-profile.json');profile.write_bytes(pb.packed(self.context['root_profile_context']))
        evidence=Path(self.context['evidence_directory']).with_name('idle-evidence');evidence.mkdir()
        draft=self.auth.parent/'idle-drafts'
        argv=[sys.executable,'-B',str(n.base.SDK/'prepare_source_upgrade_draft.py'),'--idle-replace',
            '--previous-context',str(previous),'--previous-context-sha256',hashlib.sha256(previous.read_bytes()).hexdigest(),
            '--queue-sha256',r.sha256_file(self.qpath),'--queue-revision',str(q['revision']),
            '--queue-archive',str(archive),'--queue-archive-sha256',r.sha256_file(archive),
            '--readonly-receipt',str(rp),'--readonly-receipt-sha256',r.sha256_file(rp),'--final-history-acceptance-name','idle-history.json',
            '--new-profile-context',str(profile),'--new-profile-context-sha256',r.sha256_file(profile),
            '--new-current-acceptance',str(ep),'--new-current-acceptance-sha256',r.sha256_file(ep),
            '--fresh-memory-before',str(freshpaths[0]),'--fresh-memory-before-sha256',r.sha256_file(freshpaths[0]),
            '--fresh-memory-after',str(freshpaths[1]),'--fresh-memory-after-sha256',r.sha256_file(freshpaths[1]),
            '--new-evidence-directory',str(evidence),'--output-directory',str(draft),
            '--final-context-name','idle-context.json','--final-migration-proof-name','idle-proof.json','--final-root-authorization-name','idle-auth.json']
        if policy:argv.append('--package-append-observation')
        before=self.qpath.read_bytes();prepared=subprocess.run(argv,capture_output=True);self.assertEqual(prepared.returncode,0,prepared.stderr.decode());self.assertEqual(before,self.qpath.read_bytes())
        self.assertEqual(len(list(draft.glob('*.json'))),4)
        history=json.loads((draft/'DRAFT-HISTORY-ACCEPTANCE.json').read_bytes());self.assertEqual(history['decision'],'draft-unapproved');history['decision']='accepted'
        hp=self.auth.with_name('idle-history.json');hp.write_bytes(pb.packed(history));hp.chmod(0o600)
        self.context=json.loads((draft/'DRAFT-CONTEXT.json').read_bytes());proof=json.loads((draft/'DRAFT-MIGRATION-PROOF.json').read_bytes())
        proof.update(decision='approved',issued_at='2026-01-01T00:00:00+00:00',expires_at='2027-01-01T00:00:00+00:00',history_acceptance_sha256=r.sha256_file(hp))
        self.idle_proof=proof;self.idle_proof_path=self.auth.with_name('idle-proof.json')
        self.context['idle_replacement']['history_acceptance_sha256']=r.sha256_file(hp)
        self.auth=self.auth.with_name('idle-auth.json');self.context['authorization_relative_path']=str(self.auth.relative_to(self.root))
        self.freeze_idle();return q,archive

    def freeze_idle(self):
        self.idle_proof_path.write_bytes(pb.packed(self.idle_proof));self.idle_proof_path.chmod(0o600)
        self.context['idle_replacement']['approval_sha256']=r.sha256_file(self.idle_proof_path)
        self.context['idle_replacement_parent_sha256']=pb.sha({'schema_version':'paishu/postbuild-idle-parent-v1',**self.context['idle_replacement']})
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()

    def refresh_raw(self,snapshot):
        snapshot['raw_diff']=r.expected_raw_memory_diffs(snapshot['portable_entries'],snapshot['live_entries'])
        snapshot['raw_difference_count']=len(snapshot['raw_diff']);snapshot['raw_diff_sha256']=r.sha256_bytes(r.canonical_json(snapshot['raw_diff']));snapshot['raw_memory_parity']=False

    def append_resource(self):
        self.new['live_entries'].append(dict(path='extensions/skysight/resources/new.md',kind='file',sha256='f'*64,mode=420,size=5))
        self.new['live_entries'].sort(key=lambda x:x['path']);self.refresh_raw(self.new);self.meta_save()

    def test_idle_self_deployment_source_parent_failed2_full_child_chain(self):
        q,archive=self.idle_fixture();oldraw=archive.read_bytes();result=self.cli_subprocess('idle-replace',q)
        self.assertEqual(result.returncode,0,result.stderr.decode());q=json.loads(self.qpath.read_bytes())
        self.assertEqual(archive.read_bytes(),oldraw);self.assertEqual(q['tasks'],self.idle_old_queue['tasks']);self.assertEqual(q[pb.FIELD]['attempts'],[])
        self.assertEqual(len(json.loads(oldraw)[pb.FIELD]['native_frame']['epoch_history']),2)
        self.assertTrue(all(self.bridge.effective(q)['tasks'][t]['status']!='SUCCEEDED' for t in pb.TASKS))
        self.append_resource()
        # Exercise actual V8 method, not the transport's equality stub.
        from types import SimpleNamespace
        fake=SimpleNamespace(runtime=r,project=self.root,_execution_authority=lambda:None,
            validate_settlement=lambda v,o:None,policy=lambda:{'synthetic':True})
        r.POSTBUILD_NATIVE_BRIDGE=self.bridge
        CurrentProfileV8.live_binding(fake,q,q[pb.FIELD]['settlement'])
        # Child script and SDK bootstrap remain real; V8 call is additionally covered above.
        r.validate_v8_profile_live_binding=lambda queue,value:CurrentProfileV8.live_binding(fake,queue,value)
        for t in pb.TASKS:q=self.run_task(q,t)
        self.assertTrue(all(x['status']=='SUCCEEDED' for x in q[pb.FIELD]['attempts']))
        self.assertTrue(q[pb.FIELD]['attempts'][0]['pre_command_observation']['observed_drift'])
        self.assertEqual(q[pb.FIELD]['attempts'][0]['post_command_guard'],'package_append_observed')
        self.assertFalse(self.bridge.aggregate(q)['raw_memory_parity']);self.assertFalse(self.bridge.aggregate(q)['global_accepted'])
        with self.assertRaisesRegex(ValueError,'idle_zero_attempt'):self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath))
        with self.assertRaisesRegex(ValueError,'single_parent'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))

    def test_idle_policy_scope_old_file_kind_mode_hash_delete_portable_reject(self):
        q,archive=self.idle_fixture();q=self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath));baseline=copy.deepcopy(self.new)
        file_index=next(i for i,x in enumerate(baseline['live_entries']) if x['kind']=='file')
        mutations=[lambda s:s['live_entries'].append(dict(path='other.md',kind='file',sha256='a'*64,mode=420,size=1)),
            lambda s:s['live_entries'].append(dict(path='extensions/skysight/resources/newdir',kind='directory',sha256=None,mode=493,size=0)),
            lambda s:s['live_entries'][file_index].update(kind='directory',sha256=None,size=0),lambda s:s['live_entries'][0].update(mode=384),lambda s:s['live_entries'][file_index].update(sha256='e'*64),
            lambda s:s['live_entries'].pop(),lambda s:s['portable_entries'][0].update(size=8)]
        for case_index,mutate in enumerate(mutations):
            print("IDLE_POLICY_NEGATIVE_CASE="+str(case_index))
            self.new=copy.deepcopy(baseline);mutate(self.new);self.new['live_entries'].sort(key=lambda x:x['path'])
            try:self.refresh_raw(self.new)
            except r.QueueError:pass  # Deliberate file/directory mismatch is rejected by actual sampler validation.
            before=self.qpath.read_bytes()
            with self.assertRaisesRegex((ValueError,r.QueueError),'metadata_drift|type drift'):self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(before,self.qpath.read_bytes())
        self.new=baseline

    def test_idle_no_policy_strict_and_proof_parent_CAS_reject(self):
        q,archive=self.idle_fixture(policy=False);before=self.qpath.read_bytes();proof=copy.deepcopy(self.idle_proof)
        self.idle_proof['host_memory_write_authorized']=True;self.freeze_idle()
        with self.assertRaisesRegex(ValueError,'independent_approval'):self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(before,self.qpath.read_bytes());self.idle_proof=proof;self.freeze_idle()
        with self.assertRaisesRegex(ValueError,'prestate'):self.bridge.idle_replace_before_first(q['revision']+1,r.sha256_file(self.qpath))
        q=self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath));self.append_resource()
        with self.assertRaisesRegex((ValueError,r.QueueError),'metadata_drift|type drift'):self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath))
        raw=archive.read_bytes();archive.write_bytes(raw+b' ')
        with self.assertRaisesRegex(ValueError,'hash drift'):self.bridge.inspect()
        archive.write_bytes(raw)



    def test_idle_already_observed_append_cannot_change_or_disappear(self):
        q,archive=self.idle_fixture();q=self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath))
        self.append_resource();r.validate_v8_profile_live_binding=lambda q,v:None
        q=self.run_task(q,pb.TASKS[0]);self.assertEqual(q[pb.FIELD]['attempts'][0]['status'],'SUCCEEDED')
        baseline=copy.deepcopy(self.new);idx=next(i for i,x in enumerate(self.new['live_entries']) if x['path'].endswith('/new.md'))
        for mutate in (lambda:self.new['live_entries'][idx].update(sha256='e'*64),lambda:self.new['live_entries'].pop(idx)):
            self.new=copy.deepcopy(baseline);mutate();self.refresh_raw(self.new);before=self.qpath.read_bytes()
            with self.assertRaisesRegex(ValueError,'metadata_drift'):self.bridge.start(pb.TASKS[1],q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(before,self.qpath.read_bytes())
        self.new=baseline;self.meta_save()
        # An observed file changing during a real command makes the attempt FAILED.
        import subprocess
        actual=subprocess.run
        def modify_after_command(*args,**kwargs):
            completed=actual(*args,**kwargs);self.new['live_entries'][idx]['size']=99;self.refresh_raw(self.new);return completed
        with patch('postbuild_resume_bridge.subprocess.run',side_effect=modify_after_command):q=self.run_task(q,pb.TASKS[1])
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['post_command_guard'],'metadata_drift')
        self.assertFalse(q[pb.FIELD]['attempts'][-1]['metadata_observation']['package_guard_permitted'])


    def test_idle_final_status_drift_settles_failed_and_releases_lease(self):
        q,archive=self.idle_fixture();q=self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath));self.append_resource()
        r.validate_v8_profile_live_binding=lambda q,v:None
        for task in pb.TASKS[:-1]:q=self.run_task(q,task)
        # Completed observation checkpoints do not make the original epoch equal.
        with patch('postbuild_resume.CurrentProfileV8',return_value=self.profile):
            readonly=NativeBridge(r,self.context,readonly_inspection=True);report=readonly.inspect()
        self.assertFalse(report['metadata_matches_epoch']);self.assertTrue(report['package_guard_permitted'])
        self.assertEqual(report['next_action'],'continue-fixed-attempt')
        original=self.bridge._finish
        def mutate_just_before_finish(*args,**kwargs):
            item=next(x for x in self.new['live_entries'] if x['path'].endswith('/new.md'));item['sha256']='e'*64;self.refresh_raw(self.new)
            return original(*args,**kwargs)
        with patch.object(self.bridge,'_finish',side_effect=mutate_just_before_finish):q=self.run_task(q,pb.TASKS[-1])
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['result']['outcome'],'FAILED')
        self.assertIsNone(q[pb.FIELD]['native_frame']['active_attempt'])
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['post_command_guard'],'metadata_drift')
        self.assertEqual(q['tasks'],self.idle_old_queue['tasks'])


for _name in n.NativeTests.__dict__:
    if _name.startswith('test_'):setattr(ExpirySuccessTests,_name,None)


if __name__=='__main__':
    names=[name for name,value in ExpirySuccessTests.__dict__.items() if name.startswith('test_') and callable(value)]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(ExpirySuccessTests(name) for name in names))
    raise SystemExit(not result.wasSuccessful())
