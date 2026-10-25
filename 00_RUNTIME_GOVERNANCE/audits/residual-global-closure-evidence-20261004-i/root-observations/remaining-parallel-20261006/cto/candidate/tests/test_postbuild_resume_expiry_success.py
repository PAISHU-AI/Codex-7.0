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
        self.upgrade_old=old;self.upgrade_proof_path=proof;self.freeze_upgrade()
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
        with self.assertRaisesRegex(ValueError,'memory_drift'):self.bridge.source_upgrade_rebind(q['revision'],r.sha256_file(self.qpath))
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

for _name in n.NativeTests.__dict__:
    if _name.startswith('test_'):setattr(ExpirySuccessTests,_name,None)
if __name__=='__main__':
    names=[name for name,value in ExpirySuccessTests.__dict__.items() if name.startswith('test_') and callable(value)]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(ExpirySuccessTests(name) for name in names))
    raise SystemExit(not result.wasSuccessful())
