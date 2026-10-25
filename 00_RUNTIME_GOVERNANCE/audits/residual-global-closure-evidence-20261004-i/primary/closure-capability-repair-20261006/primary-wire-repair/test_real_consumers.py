"""Actual existing release function, restore reuse block and fixture subprocesses."""
import ast,copy,hashlib,importlib.util,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
ST=D/'consumer-stage';sys.path[:0]=[str(ST/'tests'),str(ST/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts')]
import test_postbuild_resume_native as n
import postbuild_resume as pb
import postbuild_resume_cli as cli
from postbuild_resume_bridge import NativeBridge
r=n.r

class FlowTests(n.NativeTests):
    def test_actual_release_consumer_and_full_lease(self):
        q=self.bind()
        for task in pb.TASKS[:4]:q=self.run_task(q,task)
        q=self.bridge.start('VERIFY-RELEASE',q['revision'],r.sha256_file(self.qpath))
        consumer=NativeBridge(r,self.context).install(consumer_active=True)
        view=r.load_queue(self.qpath)
        self.assertEqual(view['tasks']['VERIFY-RELEASE']['status'],'RUNNING')
        self.assertEqual(set(view['tasks']['VERIFY-RELEASE']['lease']),{'worker','token','claimed_at','expires_at'})
        self.assertEqual(self.bridge.load(self.qpath)['tasks']['VERIFY-RELEASE']['status'],'BLOCKED')
        r.validate_queue_data(view,path=self.qpath)
        s=(D/'final_release_check.candidate.sh').read_text();block=s.split('# BEGIN CURRENT PROFILE RELEASE GUARD\n',1)[1].split('# END CURRENT PROFILE RELEASE GUARD',1)[0]
        namespace={'Path':Path};exec(compile(block,'actual-release-guard','exec'),namespace)
        result=namespace['release_current_profile'](self.root,self.qpath,'PAISHU-Codex-Current',engine=r)
        self.assertFalse(result['raw_memory_parity']);self.assertTrue(result['synthetic_new_binding'])
        before=self.qpath.read_bytes()
        with self.assertRaisesRegex(ValueError,'consumer_readonly_write_refused'):r.atomic_write(self.qpath,view)
        self.assertEqual(self.qpath.read_bytes(),before)
        # Existing production guard must still reject a missing lease field.
        old=r.load_queue;r.load_queue=lambda p:{**view,'tasks':{**view['tasks'],'VERIFY-RELEASE':{**view['tasks']['VERIFY-RELEASE'],'lease':{'token':'x'}}}}
        try:
            with self.assertRaisesRegex(ValueError,'active_lease_required'):namespace['release_current_profile'](self.root,self.qpath,'PAISHU-Codex-Current',engine=r)
        finally:r.load_queue=old

    def test_unregistered_child_consumer_cannot_write(self):
        q=self.bind();q=self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath))
        before=self.qpath.read_bytes();env=dict(self.env);env['PAISHU_POSTBUILD_CONSUMER_VIEW']='effective-active'
        code=self.child.replace("sys.modules[spec.name]=r;", "").replace("helper.install_synthetic_transports(r,m);", "helper.install_synthetic_transports(r,m);helper.install_synthetic_transports(r.POSTBUILD_NATIVE_BRIDGE.r,m);")
        code += "\ntry:r.atomic_write(Path(m['context']['queue_path']),q)\nexcept ValueError as e:assert str(e)=='consumer_readonly_write_refused';print('UNREGISTERED_WRITE_REFUSED')\nelse:raise AssertionError('consumer write allowed')\n"
        p=subprocess.run([sys.executable,'-I','-S','-B','-c',code],env=env,capture_output=True)
        (D/'unregistered-write.stdout').write_bytes(p.stdout);(D/'unregistered-write.stderr').write_bytes(p.stderr)
        self.assertEqual(p.returncode,0,p.stderr.decode());self.assertIn(b'UNREGISTERED_WRITE_REFUSED',p.stdout);self.assertEqual(self.qpath.read_bytes(),before)

    def test_actual_restore_reuse_block_and_parent_raw(self):
        q=self.bind();q=self.run_task(q,pb.TASKS[0]);q=self.bridge.start('VERIFY-RESTORE',q['revision'],r.sha256_file(self.qpath))
        consumer=NativeBridge(r,self.context).install(consumer_active=True)
        view=r.load_queue(self.qpath);self.assertEqual(view['tasks']['VERIFY-RESTORE']['status'],'RUNNING')
        self.assertEqual(set(view['tasks']['VERIFY-RESTORE']['lease']),{'worker','token','claimed_at','expires_at'})
        self.assertEqual(consumer.load(self.qpath)['tasks']['VERIFY-RESTORE']['status'],'SUCCEEDED')
        # Run the actual shell's embedded consumer unchanged, against the same
        # real bridge view and an explicitly synthetic historical STATUS record.
        s=(D/'verify_restored_runtime.candidate.sh').read_text();block=s.split('python3 -B - "$PAISHU_CURRENT_PROFILE_QUEUE" "$CEO_JSON" <<\'PY\'\n',1)[1].split('\nPY\n',1)[0]
        engine=self.root/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';engine.parent.mkdir(parents=True,exist_ok=True);engine.write_text('# synthetic location marker\n')
        validator=self.root/'scripts/validate_paishu_ceo_agent.py';validator.write_bytes((D/'validate_paishu_ceo_agent.candidate.py').read_bytes())
        view['tasks']['STATUS-AGENT-INTEGRITY']={'status':'SUCCEEDED','command_evidence':{'handler':'validate-ceo-agent','exit_code':0,'argv':[sys.executable,'-B',str(validator)],'stdout_sha256':'b'*64}}
        oldloader=r.load_queue;oldspec=importlib.util.spec_from_file_location;oldmodule=importlib.util.module_from_spec;oldargv=sys.argv[:];oldcwd=Path.cwd()
        class Loader:
            def exec_module(self,module):pass
        class Spec:loader=Loader()
        try:
            r.load_queue=lambda p:copy.deepcopy(view)
            importlib.util.spec_from_file_location=lambda *args:Spec()
            importlib.util.module_from_spec=lambda spec:r
            os.chdir(self.root);sys.argv=['consumer',str(self.qpath),str(self.root/'restore-output.json')]
            exec(compile(block,'actual-restore-reuse-block','exec'),{})
            result=json.loads((self.root/'restore-output.json').read_bytes());self.assertEqual(result['status_stdout_sha256'],'b'*64);self.assertFalse(result['developer_regressions_run_here'])
        finally:
            os.chdir(oldcwd);sys.argv=oldargv;r.load_queue=oldloader;importlib.util.spec_from_file_location=oldspec;importlib.util.module_from_spec=oldmodule

class IsolationTests(unittest.TestCase):
    def test_real_validator_run_tests_removes_production_environment(self):
        with tempfile.TemporaryDirectory(prefix='paishu-env-guard-',dir='/private/tmp') as tmp:
            root=Path(tmp).resolve();agent=root/'agent';(agent/'tests').mkdir(parents=True)
            (agent/'tests/test_environment.py').write_text("import os,unittest\nclass Check(unittest.TestCase):\n def test_clean(self):\n  self.assertFalse(any(k.startswith('PAISHU_POSTBUILD_') for k in os.environ))\n")
            code="import os,sys,importlib.util,json;from pathlib import Path;sys.path.insert(0,"+repr(str(Path.cwd()/'scripts'))+");spec=importlib.util.spec_from_file_location('validator',"+repr(str(D/'validate_paishu_ceo_agent.candidate.py'))+");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.AGENT_RESOURCES=Path("+repr(str(agent))+ ");m.historical_v3_contract_fixture=lambda:None;count,error=m.run_tests();print(json.dumps({'count':count,'error':error}));assert count==1 and error is None"
            env=dict(os.environ);env.update(PAISHU_POSTBUILD_ROOT_CONTEXT='/not-authorized',PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256='f'*64,PAISHU_POSTBUILD_CONSUMER_VIEW='effective-active')
            p=subprocess.run([sys.executable,'-I','-S','-B','-c',code],env=env,capture_output=True);(D/'validator-env.stdout').write_bytes(p.stdout);(D/'validator-env.stderr').write_bytes(p.stderr);self.assertEqual(p.returncode,0,p.stderr.decode())
    def test_real_release_boundary_command_removes_production_environment(self):
        source=(D/'final_release_check.candidate.sh').read_text();block=source[source.index('env -u PAISHU_RIGHTS_SELECTION'):];block=block.split('>/dev/null',1)[0]+'>/dev/null\n'
        tree=ast.parse((D/'validate_paishu_ceo_agent.candidate.py').read_text())
        with tempfile.TemporaryDirectory(prefix='paishu-boundary-env-',dir='/private/tmp') as tmp:
            root=Path(tmp).resolve();(root/'tests').mkdir();(root/'tests/__init__.py').write_text('')
            for name in ['test_package_excluded_ds_store_gate','test_current_package_contract','test_audit_asset_pack_freshness','test_restore_readiness','test_current_only_asset_policy','test_active_consumer_docs_contract','test_asset_pack_restore_contract','test_post_delivery_closeout_contract']:
                (root/'tests'/ (name+'.py')).write_text("import os,unittest\nclass Check(unittest.TestCase):\n def test_clean(self):self.assertFalse(any(k.startswith('PAISHU_POSTBUILD_') for k in os.environ))\n")
            env=dict(os.environ);env.update(PAISHU_POSTBUILD_ROOT_CONTEXT='/not-authorized',PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256='f'*64,PAISHU_POSTBUILD_CONSUMER_VIEW='effective-active')
            p=subprocess.run(['/bin/bash','-c',block],cwd=root,env=env,capture_output=True);(D/'boundary-env.stdout').write_bytes(p.stdout);(D/'boundary-env.stderr').write_bytes(p.stderr);self.assertEqual(p.returncode,0,p.stderr.decode())
if __name__=='__main__':
    suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromName('FlowTests.test_actual_release_consumer_and_full_lease',module=sys.modules[__name__]));suite.addTests(unittest.defaultTestLoader.loadTestsFromName('FlowTests.test_unregistered_child_consumer_cannot_write',module=sys.modules[__name__]));suite.addTests(unittest.defaultTestLoader.loadTestsFromName('FlowTests.test_actual_restore_reuse_block_and_parent_raw',module=sys.modules[__name__]));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(IsolationTests));result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(0 if result.wasSuccessful() else 1)
