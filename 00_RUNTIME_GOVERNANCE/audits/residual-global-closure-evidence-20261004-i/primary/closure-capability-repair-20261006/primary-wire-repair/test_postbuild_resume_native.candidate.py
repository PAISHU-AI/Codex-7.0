import copy,hashlib,json,os,subprocess,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_postbuild_resume as base
import postbuild_resume as pb
from postbuild_resume_bridge import NativeBridge,canonical
import postbuild_resume_cli as cli
r=base.r

def install_synthetic_transports(runtime,meta):
    # Synthetic transport only; production sampler remains the original SDK API.
    import current_profile_v8 as v8
    class Profile:
        sha256=meta['context']['root_profile_sha256'];runtime=base.r
        envelope={'implementation_hashes':{'scripts/current_package_contract.py':'5'*64}}
        def recheck(self):return self
        def policy(self):return {'synthetic':True}
        def source_binding(self):return meta['source']
        validate_settlement=v8.CurrentProfileV8.validate_settlement
    runtime._v8_profile=lambda queue=None:Profile()
    runtime.current_profile_memory_snapshot=lambda queue:copy.deepcopy(meta['snapshot'])
    if hasattr(runtime,'POSTBUILD_NATIVE_BRIDGE'):
        # Explicit synthetic transport for isolated tests; the entrypoint's
        # Root bootstrap and validator are already installed and stay unchanged.
        runtime.POSTBUILD_NATIVE_BRIDGE.ctl.metadata=runtime.current_profile_memory_snapshot
    runtime.v5_profile_binding=lambda project,policy:meta['binding']
    runtime.validate_current_profile_zip=lambda queue,value:{'synthetic':True,'new_epoch':value['after']==meta['snapshot']}
    runtime.selected_exit_fields=lambda queue,value:{'synthetic_new_binding':value['after']==meta['snapshot']}

class NativeTests(unittest.TestCase):
    snapshot = base.Tests.snapshot
    def setUp(self):
        base.Tests.setUp(self)
        self.original_hooks={k:getattr(r,k) for k in ('load_queue','handler_argv','validate_queue_data','current_profile_exit_gate','atomic_write')}
        self.q.update(updated_at=r.now(),counts={})
        for task,rec in self.q['tasks'].items():
            rec.setdefault('definition',{'id':task,'stage':'VERIFY','action_class':'A1','handler':None,'kind':'agent-inspection','depends_on':[],'required':True,'timeout_seconds':10,'max_attempts':2})
        names=['REMEDIATE-CLOSEOUT-FINGERPRINT','REMEDIATE-CLOSEOUT-REPETITION-RECORD','REMEDIATE-CLOSEOUT-REPETITION-QUERY','REMEDIATE-CLOSEOUT-ITERATION-ROUTE','REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','REMEDIATE-CLOSEOUT']
        for i,t in enumerate(names):
            self.q['tasks'][t]={'status':'BLOCKED','attempts':0,'lease':None,'result':None,'command_evidence':None,
                'definition':{'id':t,'stage':'CLOSEOUT','action_class':'A1','handler':None,'kind':'aggregate','depends_on':[pb.TASKS[-1] if i==0 else names[i-1]],'required':True,'timeout_seconds':10,'max_attempts':2}}
        self.q['events'] = [{'seq':1,'timestamp':r.now(),'event':'original-parity-failure','task_id':pb.TASKS[0],'detail':{}}]
        r.refresh_failure_summary(self.q)
        self.qpath.write_bytes(r.canonical_json(self.q));self.original_bytes=self.qpath.read_bytes()
        self.context.update(queue_pre_sha256=r.sha256_file(self.qpath),original_queue_canonical_sha256=canonical(r,self.q),source_epoch_changed=False,new_build_evidence=None)
        proof=self.root/'00_RUNTIME_GOVERNANCE/audits/synthetic/root-observations/historical.json'
        proof.write_bytes(pb.packed({'schema':'root/r180-scoped-partial-delivery-acceptance-v1','queue_sha256':r.sha256_file(self.qpath),'queue_revision':180,'leases':0,'native_failure_preserved':True,'all7_accepted':False}));proof.chmod(0o600)
        self.context.update(historical_acceptance_relative_path=str(proof.relative_to(self.root)),historical_acceptance_sha256=hashlib.sha256(proof.read_bytes()).hexdigest())
        self.reauthorize()
        self.fixture_meta=self.root/'synthetic-transport.json'
        self.child = "import sys,json,importlib.util;from pathlib import Path;sys.path[:0]="+repr([str(base.OWN),str(base.SDK)])+";import test_postbuild_resume_native as helper;spec=importlib.util.spec_from_file_location('child_actual_sdk',"+repr(str(base.SDK/'task_queue.py'))+");r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r);m=json.loads(Path("+repr(str(self.fixture_meta))+").read_text());helper.install_synthetic_transports(r,m);q=r.load_queue(Path(m['context']['queue_path']));result=r.current_profile_exit_gate(Path(m['context']['queue_path']),Path(m['context']['project_root']));print(json.dumps({'revision':q['revision'],'effective_parity_status':q['tasks']['VERIFY-RUNTIME-PARITY']['status'],'result':result,'entry_bootstrap':hasattr(r,'POSTBUILD_NATIVE_BRIDGE'),'root_v8_context':r.V8_ROOT_PROFILE_CONTEXT}))"
        # The actual protected script is the synthetic gate that launches a real
        # child SDK load_queue/current_profile_exit_gate under the Root context.
        script=self.root/'scripts/audit_portable_runtime.py'
        script.write_text('import subprocess,sys\nr=subprocess.run('+repr(['/opt/homebrew/bin/python3','-I','-S','-B','-c',self.child])+',capture_output=True)\nsys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);raise SystemExit(r.returncode)\n')
        self.context['source_code_hashes']['scripts/audit_portable_runtime.py']=hashlib.sha256(script.read_bytes()).hexdigest()
        self.reauthorize();self.meta_save()
        self.bridge=NativeBridge(r,self.context).install()
        self.env=dict(os.environ);self.env[cli.CONTEXT_ENV]=str(self.context_path);self.env[cli.HASH_ENV]=hashlib.sha256(self.context_path.read_bytes()).hexdigest()
    def reauthorize(self):
        self.context['root_profile_context']={'project_root':str(self.root),'queue_id':self.q['queue_id'],'envelope_relative_path':'synthetic-new-envelope.json','envelope_sha256':self.context['root_profile_sha256']}
        self.context.pop('authorization_sha256',None)
        auth=dict(schema_version=pb.AUTH_SCHEMA,decision='approved',scope='postbuild-fixed-verify-only',context_sha256=pb.sha(self.context),host_memory_write_authorized=False,source_current_write_authorized=False,public_distribution_authorized=False,issued_at='2026-01-01T00:00:00+00:00',expires_at='2027-01-01T00:00:00+00:00')
        self.auth.write_bytes(pb.packed(auth));self.auth.chmod(0o600);self.context['authorization_sha256']=hashlib.sha256(self.auth.read_bytes()).hexdigest()
        self.context_path=self.auth.with_name('context.json');self.context_path.write_bytes(pb.packed(self.context));self.context_path.chmod(0o600)
        if hasattr(self, 'env'):self.env[cli.HASH_ENV]=hashlib.sha256(self.context_path.read_bytes()).hexdigest()
    def meta_save(self):
        self.fixture_meta.write_bytes(pb.packed({'context':self.context,'snapshot':self.new,'source':self.source,'binding':self.binding}))
    def tearDown(self):
        for k,v in self.original_hooks.items():setattr(r,k,v)
        base.Tests.tearDown(self)
    def bind(self):return self.bridge.rebind(180,r.sha256_file(self.qpath))
    def run_task(self,q,t):
        result=self.bridge.execute(t,q['revision'],r.sha256_file(self.qpath),self.env)
        if result[pb.FIELD]['attempts'][-1]['status']=='FAILED':
            for path in self.bridge.ctl.evidence.glob(t+'-*.stderr'):
                sys.stderr.write('SYNTHETIC CHILD STDERR: '+path.read_text()+'\n')
        return result
    def test_child_load_and_effective_aggregate(self):
        q=self.bind()
        for task in pb.TASKS:
            q=self.run_task(q,task)
        result=self.bridge.aggregate(q)
        self.assertEqual(q['tasks'],self.q['tasks']);self.assertEqual(q['tasks'][pb.TASKS[0]]['status'],'FAILED');self.assertFalse(result['raw_memory_parity'])
        self.assertEqual(result['view_next_stage'],'CLOSEOUT');self.assertIn('REMEDIATE-CLOSEOUT-FINGERPRINT',result['view_ready'])
        self.assertEqual(canonical(r,self.bridge.base(q)),self.context['original_queue_canonical_sha256'])
        first=q[pb.FIELD]['attempts'][0]['command_evidence'];raw=next(self.bridge.ctl.evidence.glob('VERIFY-RUNTIME-PARITY-*.stdout')).read_bytes();data=json.loads(raw)
        self.assertTrue(data['entry_bootstrap']);self.assertEqual(data['root_v8_context'],self.context['root_profile_context']);self.assertEqual(data['effective_parity_status'],'RUNNING');self.assertTrue(data['result']['synthetic_new_binding']);self.assertFalse(data['result']['raw_memory_parity'])
    def test_no_context_child_rejects(self):
        q=self.bind();q=self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath));env=dict(self.env);env.pop(cli.CONTEXT_ENV);env.pop(cli.HASH_ENV)
        p=subprocess.run(['/opt/homebrew/bin/python3','-I','-S','-B','-c',self.child],env=env,capture_output=True)
        (self.bridge.ctl.evidence/'no-context.stdout').write_bytes(p.stdout);(self.bridge.ctl.evidence/'no-context.stderr').write_bytes(p.stderr)
        self.assertNotEqual(p.returncode,0);self.assertTrue(b'postbuild Root context absent' in p.stderr or b'consumer_Root_context_required' in p.stderr)
    def test_source_upgrade_same_host_pair(self):
        self.new=copy.deepcopy(self.old);self.source={**self.source,'sha256':'a'*64};self.profile.sha256='2'*64
        self.context['root_profile_sha256']='2'*64;self.context['source_epoch_changed']=True
        result={'task_id':pb.BUILD,'outcome':'SUCCEEDED','runtime_mutation':True,'current_build_settlement_receipt':{'current_post_hashes':self.currents}}
        evidence={'schema_version':'paishu/root-postbuild-new-current-evidence-v1','decision':'accepted','queue_id':self.q['queue_id'],'source_epoch_hashes':self.context['source_code_hashes'],'current_post_hashes':self.currents,'actual_build_result':result,'actual_build_command_sha256':'c'*64,'no_source_or_memory_write':True}
        ep=self.auth.with_name('new-current.json');ep.write_bytes(pb.packed(evidence));ep.chmod(0o600)
        self.context.update(new_current_acceptance_relative_path=str(ep.relative_to(self.root)),new_current_acceptance_sha256=hashlib.sha256(ep.read_bytes()).hexdigest(),new_build_evidence={'result':result})
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install();self.env[cli.HASH_ENV]=hashlib.sha256(self.context_path.read_bytes()).hexdigest()
        q=self.bind();self.assertEqual(q[pb.FIELD]['settlement']['before'],self.old);self.assertEqual(q[pb.FIELD]['old_new_delta']['live_entries'],[])
        self.assertEqual(q['tasks'][pb.SETTLEMENT]['result']['memory_settlement'],self.settlement)
        for t in pb.TASKS:q=self.run_task(q,t)
        self.assertTrue(all(x['status']=='SUCCEEDED' for x in q[pb.FIELD]['attempts']));self.assertEqual(q['tasks']['VERIFY-RESTORE']['status'],'SUCCEEDED')
        self.assertEqual(q[pb.FIELD]['attempts'][1]['task_id'],'VERIFY-RESTORE')
    def test_actual_nonzero_preserves_failure(self):
        script=self.root/'scripts/audit_portable_runtime.py';script.write_text('import sys;print("bounded failure",file=sys.stderr);sys.exit(3)')
        self.context['source_code_hashes']['scripts/audit_portable_runtime.py']=hashlib.sha256(script.read_bytes()).hexdigest();self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.run_task(self.bind(),pb.TASKS[0]);self.assertEqual(q[pb.FIELD]['attempts'][0]['status'],'FAILED');self.assertEqual(q['tasks'],self.q['tasks'])
        with self.assertRaises(ValueError):self.run_task(q,pb.TASKS[1])
    def test_timeout_original_stdio_saved(self):
        script=self.root/'scripts/audit_portable_runtime.py';script.write_text('import time;print("started",flush=True);time.sleep(2)')
        self.q['tasks'][pb.TASKS[0]]['definition']['timeout_seconds']=0.1
        self.context['definition_sha256'][pb.TASKS[0]]=pb.sha(self.q['tasks'][pb.TASKS[0]]['definition']);self.context['source_code_hashes']['scripts/audit_portable_runtime.py']=hashlib.sha256(script.read_bytes()).hexdigest()
        self.qpath.write_bytes(r.canonical_json(self.q));self.context['queue_pre_sha256']=r.sha256_file(self.qpath);self.context['original_queue_canonical_sha256']=canonical(r,self.q)
        hp=self.root/self.context['historical_acceptance_relative_path'];j=json.loads(hp.read_bytes());j['queue_sha256']=r.sha256_file(self.qpath);hp.write_bytes(pb.packed(j));self.context['historical_acceptance_sha256']=hashlib.sha256(hp.read_bytes()).hexdigest()
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install();q=self.run_task(self.bind(),pb.TASKS[0]);self.assertEqual(q[pb.FIELD]['attempts'][0]['command_evidence']['exit_code'],124)
        receipts=[json.loads(p.read_bytes()) for p in self.bridge.ctl.evidence.glob('*.COMMAND.json')];self.assertEqual(receipts[0]['redacted_exception_class'],'TimeoutExpired');self.assertEqual(Path(receipts[0]['stdout_path']).read_bytes(),b'started\n')
    def test_authority_and_source_current_rejections(self):
        q=self.bind();pre=r.sha256_file(self.qpath)
        bad=dict(self.env);bad[cli.HASH_ENV]='f'*64
        with self.assertRaisesRegex(ValueError,'child_context_binding'):self.bridge.execute(pb.TASKS[0],q['revision'],pre,bad)
        self.assertEqual(r.sha256_file(self.qpath),pre)
        self.code.write_text('unapproved source drift')
        with self.assertRaisesRegex(ValueError,'hash drift'):self.bridge.validate(q)
        self.code.write_text('synthetic SDK pin\n')
        target=Path(next(iter(self.currents)));target.write_text('unapproved current drift')
        with self.assertRaisesRegex(ValueError,'current|hash drift'):self.bridge.validate(q)
        target.write_text('synthetic current6\n')
        self.auth.write_text('{}')
        with self.assertRaises((ValueError,KeyError)):self.bridge.validate(q)
    def test_unknown_child_authority_rejects(self):
        q=self.bind();q=self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath))
        env=dict(self.env);env[cli.HASH_ENV]='f'*64
        p=subprocess.run(['/opt/homebrew/bin/python3','-I','-S','-B','-c',self.child],env=env,capture_output=True)
        (self.bridge.ctl.evidence/'unknown-context.stdout').write_bytes(p.stdout)
        (self.bridge.ctl.evidence/'unknown-context.stderr').write_bytes(p.stderr)
        self.assertNotEqual(p.returncode,0);self.assertIn(b'independent_context_sha',p.stderr)
    def test_metadata_drift_after_real_command(self):
        from unittest.mock import patch
        q=self.bind();real=subprocess.run
        def completed_then_drift(*args,**kwargs):
            result=real(*args,**kwargs)
            self.new=copy.deepcopy(self.new);self.new['live_entries'][0]['sha256']='c'*64
            raw=r.expected_raw_memory_diffs(self.new['portable_entries'],self.new['live_entries'])
            self.new.update(raw_diff=raw,raw_difference_count=len(raw),raw_diff_sha256=r.sha256_bytes(r.canonical_json(raw)))
            return result
        with patch('postbuild_resume_bridge.subprocess.run',side_effect=completed_then_drift):
            q=self.run_task(q,pb.TASKS[0])
        self.assertEqual(q[pb.FIELD]['attempts'][0]['status'],'FAILED')
        self.assertEqual(q[pb.FIELD]['attempts'][0]['command_evidence']['exit_code'],0)
        self.assertEqual(q[pb.FIELD]['attempts'][0]['post_command_guard'],'metadata_drift')
        self.assertIsNone(q[pb.FIELD]['native_frame']['active_attempt'])
        self.assertFalse(self.bridge.inspect()['metadata_matches_epoch'])
        self.assertEqual(q['tasks'],self.q['tasks'])
        with self.assertRaisesRegex(ValueError,'metadata_drift'):self.bridge.aggregate(q)
    def test_failed_epoch_renewal_preserves_entire_previous_commitment(self):
        script=self.root/'scripts/audit_portable_runtime.py'
        script.write_text('import sys;sys.exit(3)')
        self.context['source_code_hashes']['scripts/audit_portable_runtime.py']=hashlib.sha256(script.read_bytes()).hexdigest()
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.run_task(self.bind(),pb.TASKS[0]);previous=copy.deepcopy(q[pb.FIELD]);old_events=copy.deepcopy(q['events'])
        self.new=self.snapshot('c')
        archived=copy.deepcopy(previous);archived['native_frame'].pop('epoch_history')
        self.context.update(previous_epoch_sha256=pb.sha(previous),renewal_revision=q['revision'],
            renewal_queue_sha256=r.sha256_file(self.qpath),epoch_history_sha256=pb.sha([archived]))
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'],[archived])
        self.assertEqual(q['events'][:len(old_events)],old_events)
        self.assertEqual(q['tasks'],self.q['tasks']);self.assertEqual(q[pb.FIELD]['attempts'],[])
        self.assertEqual(archived['attempts'][0]['status'],'FAILED')
        self.assertEqual(self.bridge.inspect()['next_action'],'continue-fixed-attempt')
        with self.assertRaisesRegex(ValueError,'renewal_prestate'):self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
    def test_full_base_and_lease_rejections(self):
        q=self.bind();bad=copy.deepcopy(q);bad['tasks'][pb.BUILD]['result']={'forged':True}
        with self.assertRaisesRegex(ValueError,'whole_base_queue_changed'):self.bridge.validate(bad)
        q=self.bridge.start(pb.TASKS[0],q['revision'],r.sha256_file(self.qpath));q[pb.FIELD]['native_frame']['active_attempt']['expires_at']='2000-01-01T00:00:00+00:00'
        with self.assertRaisesRegex(ValueError,'expired_active_attempt'):self.bridge.validate(q)
if __name__=='__main__':unittest.main(verbosity=2)
