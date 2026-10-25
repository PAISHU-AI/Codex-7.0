"""Standalone Agent test: real SDK/CLI/CAS; synthetic package/metadata transports."""
import copy,datetime as dt,hashlib,importlib.util,json,os,subprocess,sys,unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
AGENT=Path(__file__).resolve().parents[1]
SDK=AGENT/'scripts';OWN=Path(__file__).resolve().parent;PROJECT=AGENT.parents[3]
sys.path.insert(0,str(SDK))
import current_profile_v8 as v8
from current_profile_v8 import CurrentProfileV8
import postbuild_terminal_partial as t
import postbuild_resume as pb
from postbuild_resume_bridge import NativeBridge,canonical
import postbuild_resume_cli as cli
spec=importlib.util.spec_from_file_location('terminal_test_runtime',SDK/'task_queue.py')
r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r)

class BaseFixture(unittest.TestCase):
    def setUp(self):
            self.task_temp = tempfile.TemporaryDirectory(prefix='paishu-postbuild-test-', dir=os.environ.get('PAISHU_TERMINAL_TEST_ROOT'))
            self.root = Path(self.task_temp.name).resolve()
            self.qpath = self.root / '00_RUNTIME_GOVERNANCE/queues/queue-synthetic.json'
            self.qpath.parent.mkdir(parents=True)
            self.qpath.write_text('{}'); self.qpath.chmod(0o600)
            self.live = self.root / 'live-projection'
            code = self.root / 'portable-runtime/.codex/agents/example.py'
            code.parent.mkdir(parents=True); code.write_text('synthetic SDK pin\n')
            lc = self.live / 'agents/example.py'; lc.parent.mkdir(parents=True); lc.write_bytes(code.read_bytes())
            self.code, self.livecode = code, lc
            self.currents = {}
            for target in r._current_exact_six({'project_root': str(self.root)}):
                p=Path(target);p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic current6\n')
                self.currents[target] = hashlib.sha256(p.read_bytes()).hexdigest()
            scripts = self.root / 'scripts'; scripts.mkdir()
            for name in ('audit_portable_runtime.py', 'audit_asset_pack_freshness.py'):
                (scripts/name).write_text("import sys,json\nfrom pathlib import Path\nif Path('fail.flag').exists():\n print('synthetic failure',file=sys.stderr);sys.exit(1)\nprint(json.dumps({'synthetic':True,'argv':sys.argv[1:]}))\n")
            for name in ('verify_restored_runtime.sh','verify_colleague_pack_checksum.sh', 'final_release_check.sh'):
                (scripts/name).write_text("#!/bin/sh\nprintf 'synthetic gate passed\\n'\n")
            self.old = self.snapshot('a')
            self.new = self.snapshot('b')
            self.source = {'scope':'current-internal-only','path':str(self.root/'selection.json'),'sha256':'4'*64}
            self.binding = {'contract_sha256':'5'*64,'source_manifest_sha256':'6'*64,
                            'runtime_manifest_sha256':'7'*64,'note_sha256':'8'*64,'note_size':5}
            self.settlement = dict(schema_version=v8.SCHEMA,agent_runtime_mutation=False,
                observed_changes=False,actor_attribution='unknown',before=self.old,after=self.old,
                settlement_status='current_profile_ready',successor_required=False,
                durable_memory_union_authorized=False,audit_evidence_refs=['old-before','old-after'],
                profile_binding=self.binding,source_selection=self.source,current_pre_hashes=self.currents)
            self.q = {'queue_id':'synthetic-exact','project_root':str(self.root),'revision':180,
                'target_mode':'REMEDIATE','current_stage':'VERIFY','state':'RUNNING','cancel_requested':False,
                'events':[{'event':'original-parity-failure'}], 'tasks':{}}
            for i,(task,handler) in enumerate(zip(pb.TASKS,pb.HANDLERS)):
                depends = [pb.BUILD] if i==0 else [pb.TASKS[i-1]]
                if task=='VERIFY-RELEASE': depends += ['VERIFY-RESTORE','VERIFY-REGISTRY-DISCOVERY']
                self.q['tasks'][task] = {'status':'FAILED' if i==0 else ('SUCCEEDED' if task=='VERIFY-RESTORE' else 'BLOCKED'), 'attempts':1 if i==0 or task=='VERIFY-RESTORE' else 0,
                    'lease':None,'result':{'original':'failed'} if i==0 else None,
                    'command_evidence':{'old':'failure'} if i==0 else None,
                    'definition':{'id':task,'stage':'VERIFY','action_class':'A1','handler':handler,
                                  'depends_on':depends,'kind':'command' if handler else 'aggregate',
                                  'max_attempts':2,'timeout_seconds':10,'required':True}}
            for task in (pb.SETTLEMENT,pb.BUILD,'VERIFY-REGISTRY-DISCOVERY'):
                self.q['tasks'][task] = {'status':'SUCCEEDED','attempts':1,'lease':None,
                                        'result':{'outcome':'SUCCEEDED','memory_settlement':self.settlement} if task==pb.SETTLEMENT else {'outcome':'SUCCEEDED','old':'success'}}
            handler_pins={p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in scripts.iterdir()}
            evidence = self.root / '00_RUNTIME_GOVERNANCE/audits/synthetic/evidence';evidence.mkdir(parents=True)
            self.context = dict(evidence_directory=str(evidence),project_root=str(self.root),queue_path=str(self.qpath),queue_id=self.q['queue_id'],
                revision=180,queue_pre_sha256='9'*64,root_profile_sha256='1'*64,
                tasks=list(pb.TASKS),definition_sha256={t:pb.sha(self.q['tasks'][t]['definition']) for t in pb.TASKS},
                current_post_hashes=self.currents,source_code_hashes={**handler_pins,code.relative_to(self.root).as_posix():hashlib.sha256(code.read_bytes()).hexdigest()},
                live_projection_root=str(self.live),live_code_hashes={'agents/example.py':{
                    'source_relative':code.relative_to(self.root).as_posix(),'sha256':hashlib.sha256(code.read_bytes()).hexdigest()}},
                metadata_transport='host-supported-metadata-only',engine_sha256=r.engine_sha256(),
                historical_settlement_sha256=r.sha256_bytes(r.canonical_json(self.settlement)),new_current_pre_hashes=dict(self.currents),historical_current_post_hashes=dict(self.currents),
                authorization_relative_path='00_RUNTIME_GOVERNANCE/audits/synthetic/root-observations/auth.json',
                new_pair_evidence_refs=['new-before','new-after'])
            auth=dict(schema_version=pb.AUTH_SCHEMA,decision='approved',scope='postbuild-fixed-verify-only',
                      context_sha256=pb.sha(self.context),host_memory_write_authorized=False,
                      source_current_write_authorized=False,public_distribution_authorized=False,
                      issued_at='2026-01-01T00:00:00+00:00',expires_at='2027-01-01T00:00:00+00:00')
            ap=self.root/self.context['authorization_relative_path'];ap.parent.mkdir(parents=True);ap.write_bytes(pb.packed(auth));ap.chmod(0o600)
            self.auth = ap
            self.context['authorization_sha256']=hashlib.sha256(ap.read_bytes()).hexdigest()
            class Profile:
                sha256='1'*64
                runtime=r
                envelope={'implementation_hashes':{'scripts/current_package_contract.py':'5'*64}}
                def recheck(p): return p
                def source_binding(p): return self.source
                def policy(p): return {'synthetic':True}
                validate_settlement=v8.CurrentProfileV8.validate_settlement
                profile_binding=v8.CurrentProfileV8.profile_binding
            self.profile=Profile();self.profile.project=self.root
            self.originals={name:getattr(r,name) for name in ('_v8_profile','current_profile_memory_snapshot',
                'v5_profile_binding','validate_v8_profile_live_binding','validate_current_profile_zip','selected_exit_fields')}
            r._v8_profile=lambda queue=None:self.profile
            r.current_profile_memory_snapshot=lambda queue:copy.deepcopy(self.new)
            r.v5_profile_binding=lambda project,policy:copy.deepcopy(self.binding)
            r.validate_v8_profile_live_binding=lambda queue,value: self.assertEqual(value['after'],self.new)
            r.validate_current_profile_zip=lambda queue,value: {'synthetic_package':value['after']==self.new}
            r.selected_exit_fields=lambda queue,value:{'synthetic_new_binding':value['after']==self.new}
            self.ctl=pb.PostbuildResume(r,self.context)
    def tearDown(self):
            for name,value in self.originals.items(): setattr(r,name,value)
            self.task_temp.cleanup()
    def snapshot(self, variant, count=8):
            portable=[dict(path=f'memory-{i:03}.md',kind='file',sha256='0'*64,mode=420,size=1) for i in range(count)]
            live=copy.deepcopy(portable)
            for row in live:row['sha256']='a'*64
            live[0]['sha256']=variant*64
            raw=r.expected_raw_memory_diffs(portable,live)
            return dict(portable_entries=portable,live_entries=live,raw_diff=raw,
                raw_difference_count=len(raw),raw_diff_sha256=r.sha256_bytes(r.canonical_json(raw)),raw_memory_parity=False)

base=SimpleNamespace(r=r,Tests=BaseFixture,OWN=OWN,SDK=SDK,PROJECT=PROJECT)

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
        profile_binding=v8.CurrentProfileV8.profile_binding
    profile=Profile();profile.project=Path(meta['context']['project_root']);profile.runtime=runtime
    runtime._v8_profile=lambda queue=None:profile
    runtime.current_profile_memory_snapshot=lambda queue:copy.deepcopy(meta['snapshot'])
    if hasattr(runtime,'POSTBUILD_NATIVE_BRIDGE'):
        # Explicit synthetic transport for isolated tests; the entrypoint's
        # Root bootstrap and validator are already installed and stay unchanged.
        runtime.POSTBUILD_NATIVE_BRIDGE.ctl.metadata=runtime.current_profile_memory_snapshot
    runtime.v5_profile_binding=lambda project,policy:meta['binding']
    runtime.validate_current_profile_zip=lambda queue,value:{'synthetic':True,'new_epoch':value['after']==meta['snapshot']}
    runtime.selected_exit_fields=lambda queue,value:{'synthetic_new_binding':value['after']==meta['snapshot']}

class NativeFixture(BaseFixture):
    def setUp(self):
            super().setUp()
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
            self.child = "import sys,json,importlib.util;from pathlib import Path;sys.path[:0]="+repr([str(base.OWN),str(base.SDK)])+";import test_postbuild_terminal_partial as helper;spec=importlib.util.spec_from_file_location('child_actual_sdk',"+repr(str(base.SDK/'task_queue.py'))+");r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r);m=json.loads(Path("+repr(str(self.fixture_meta))+").read_text());helper.install_synthetic_transports(r,m);q=r.load_queue(Path(m['context']['queue_path']));result=r.current_profile_exit_gate(Path(m['context']['queue_path']),Path(m['context']['project_root']));print(json.dumps({'revision':q['revision'],'effective_parity_status':q['tasks']['VERIFY-RUNTIME-PARITY']['status'],'result':result,'entry_bootstrap':hasattr(r,'POSTBUILD_NATIVE_BRIDGE'),'root_v8_context':r.V8_ROOT_PROFILE_CONTEXT}))"
            # The actual protected script is the synthetic gate that launches a real
            # child SDK load_queue/current_profile_exit_gate under the Root context.
            script=self.root/'scripts/audit_portable_runtime.py'
            script.write_text('import subprocess,sys\nr=subprocess.run('+repr([sys.executable,'-I','-S','-B','-c',self.child])+',capture_output=True)\nsys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);raise SystemExit(r.returncode)\n')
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
            super().tearDown()
    def bind(self):return self.bridge.rebind(180,r.sha256_file(self.qpath))
    def run_task(self,q,t):
            result=self.bridge.execute(t,q['revision'],r.sha256_file(self.qpath),self.env)
            if result[pb.FIELD]['attempts'][-1]['status']=='FAILED':
                for path in self.bridge.ctl.evidence.glob(t+'-*.stderr'):
                    sys.stderr.write('SYNTHETIC CHILD STDERR: '+path.read_text()+'\n')
            return result

n=SimpleNamespace(r=r,base=base,NativeTests=NativeFixture)

class ExpiryFixture(NativeFixture):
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
    def cli_subprocess(self, operation, q, extra=()):
            import os, subprocess
            self.meta_save()
            argv=['postbuild_resume_cli',operation,'--root-context',str(self.context_path),
                  '--root-context-sha256',hashlib.sha256(self.context_path.read_bytes()).hexdigest(),
                  '--expected-revision',str(q['revision']),'--expected-queue-sha256',r.sha256_file(self.qpath),*extra]
            code=("import sys,json;from pathlib import Path;sys.path[:0]="+repr([str(n.base.OWN),str(n.base.SDK)])+
                  ";import test_postbuild_terminal_partial as n;import postbuild_resume as pb;import postbuild_resume_cli as cli;"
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

e=SimpleNamespace(r=r,ExpirySuccessTests=ExpiryFixture)

class LifecycleFixture(e.ExpirySuccessTests):
    def tearDown(self):
        pb.CurrentProfileV8 = self.saved_readonly_profile
        super().tearDown()
    def setUp(self):
        super().setUp()
        # Synthetic V8 transport is explicit for both child and parent readonly.
        self.saved_readonly_profile = pb.CurrentProfileV8
        pb.CurrentProfileV8 = lambda *args, **kwargs: r._v8_profile()
        audit=self.root/'00_RUNTIME_GOVERNANCE/audits/synthetic/audit';audit.mkdir()
        fp=audit/'FINDINGS.jsonl'
        fp.write_bytes(pb.packed({'id':'G08-DURABLE-MEMORY-PARITY','evidence':['EV-G08-08'],
            'verification':'Exact Portable/Live raw memory bytes accepted.'})+b'\n')
        self.q.update(run_id='synthetic-run',audit_directory=str(audit),finding_snapshot_sha256=r.sha256_file(fp))
        self.q['tasks']['REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF']['definition']['required']=False
        self.qpath.write_bytes(r.canonical_json(self.q))
        self.context.update(queue_pre_sha256=r.sha256_file(self.qpath),original_queue_canonical_sha256=canonical(r,self.q))
        hp=self.root/self.context['historical_acceptance_relative_path'];data=json.loads(hp.read_bytes());data['queue_sha256']=r.sha256_file(self.qpath)
        hp.write_bytes(pb.packed(data));self.context['historical_acceptance_sha256']=r.sha256_file(hp)
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
    def put(self,name,value):
        p=self.auth.parent/name;p.write_bytes(pb.packed(value));p.chmod(0o600)
        return {'relative_path':str(p.relative_to(self.root)),'sha256':r.sha256_file(p)}
    def historical(self,q,tag):
        ctx=self.put(tag+'-old-context.json',self.context)
        archive=self.auth.parent/(tag+'-archive.json');archive.write_bytes(self.qpath.read_bytes());archive.chmod(0o600)
        a={'relative_path':str(archive.relative_to(self.root)),'sha256':r.sha256_file(archive)}
        old_guard=False
        receipt={'argv':[sys.executable,'-B',str(AGENT/'scripts/postbuild_resume_cli.py'),'inspect',
            '--root-context',str(self.root/ctx['relative_path']),'--root-context-sha256',ctx['sha256'],
            '--expected-revision',str(q['revision']),'--expected-queue-sha256',a['sha256']],
            'exit_code':0,'queue_pre_sha256':a['sha256'],'queue_post_sha256':a['sha256'],
            'stdout':json.dumps({'revision':q['revision'],'active_attempt':None,'mutation_authority':False,
                                'package_guard_permitted':old_guard})}
        rr=self.put(tag+'-readonly.json',receipt)
        # This acceptance fixture is independent of the implementation's checks.
        history={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted',
            'queue_id':q['queue_id'],'queue_revision':q['revision'],'queue_raw_sha256':a['sha256'],
            'context_raw_sha256':ctx['sha256'],'epoch_sha256':pb.sha(q[pb.FIELD]),
            'native_base_sha256':canonical(r,self.bridge.base(q)),'readonly_receipt':rr,
            'source_code_hashes':copy.deepcopy(self.context['source_code_hashes']),
            'live_code_hashes':copy.deepcopy(self.context['live_code_hashes']),
            'current_post_hashes':copy.deepcopy(self.context['current_post_hashes']),'mutation_authority':False}
        return {'queue_archive':a,'previous_context':ctx,'readonly_receipt':rr,
                'history_acceptance':self.put(tag+'-history.json',history)}
    def source_pins(self):
        prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
        for name in ('postbuild_terminal_partial.py','postbuild_resume_bridge.py','postbuild_resume_cli.py','task_queue.py','prepare_source_upgrade_draft.py'):
            src=self.root/(prefix+name);src.parent.mkdir(parents=True,exist_ok=True);src.write_bytes((AGENT/'scripts'/name).read_bytes())
            d=r.sha256_file(src);self.context['source_code_hashes'][prefix+name]=d
            lp=self.live/('agents/paishu-ceo-agent/scripts/'+name);lp.parent.mkdir(parents=True,exist_ok=True);lp.write_bytes(src.read_bytes())
            self.context['live_code_hashes']['agents/paishu-ceo-agent/scripts/'+name]={'source_relative':prefix+name,'sha256':d}
        self.context['engine_sha256']=r.engine_sha256()
    def fixture(self):
        q,archive=self.idle_fixture(policy=True,deploy=True)
        q=self.bridge.idle_replace_before_first(q['revision'],r.sha256_file(self.qpath))
        for task in pb.TASKS:q=self.run_task(q,task)
        self.assertEqual(len(q[pb.FIELD]['attempts']),6)
        self.assertIn('idle_replacement_parent',q[pb.FIELD])
        return q
    def setup_action(self,q,op,tag='op',acceptance=None):
        pred=self.historical(q,tag)
        old=copy.deepcopy(self.context)
        if op!='terminal-partial':
            for key in ('idle_replacement','idle_replacement_parent_sha256','source_upgrade_rebind','source_upgrade_parent_sha256',
                        'successful_epoch_rebind','lifecycle_parent','package_host_observation_policy'):
                self.context.pop(key,None)
            self.source_pins()
            self.context['source_epoch_changed']=True
            if op!='terminal-partial':self.context['epoch_history_sha256']=pb.sha([])
            if op!='terminal-partial':
                for path in self.context['current_post_hashes']:Path(path).write_bytes(('new current '+tag).encode())
                self.context['current_post_hashes']={p:r.sha256_file(Path(p)) for p in self.context['current_post_hashes']}
            self.build_command=self.put(tag+'-build-command.json',{'argv':[sys.executable,'-B',str(self.root/'scripts/build_current_package.py'),'--expected-prestate',str(self.auth.parent/'prestate.json')],
                'exit_code':0,'stdout_sha256':hashlib.sha256(b'').hexdigest(),'stderr_sha256':hashlib.sha256(b'').hexdigest()})
            result={'task_id':pb.BUILD,'outcome':'SUCCEEDED','runtime_mutation':True,
                'current_build_settlement_receipt':{'current_post_hashes':self.context['current_post_hashes']}}
            build={'schema_version':'paishu/root-postbuild-new-current-evidence-v1','decision':'accepted','queue_id':q['queue_id'],
                'source_epoch_hashes':self.context['source_code_hashes'],'current_post_hashes':self.context['current_post_hashes'],
                'actual_build_result':result,'actual_build_command_sha256':self.build_command['sha256'],'no_source_or_memory_write':True}
            self.build_ref=self.put(tag+'-build.json',build)
            self.context.update(new_current_acceptance_relative_path=self.build_ref['relative_path'],
                new_current_acceptance_sha256=self.build_ref['sha256'],new_build_evidence={'result':result})
            evidence=self.auth.parent/(tag+'-evidence');evidence.mkdir(exist_ok=True)
            if op!='terminal-partial':self.context['evidence_directory']=str(evidence)
        pair=copy.deepcopy(self.new)
        self.pair_refs={x:self.put(tag+'-'+x+'.json',pair) for x in ('before','after')}
        if op!='terminal-partial':self.context['new_pair_evidence_refs']=[x+':'+self.pair_refs[x]['relative_path']+'#sha256:'+self.pair_refs[x]['sha256'] for x in ('before','after')]
        residuals=[{'finding_id':'G08-DURABLE-MEMORY-PARITY','evidence':['EV-G08-08'],
                    'pending_acceptance_requirements':['Exact Portable/Live raw memory bytes accepted.']}]
        proof={'schema_version':t.PROOF_SCHEMA,'decision':'approved','operation':op,'queue_id':q['queue_id'],
            'queue_path':str(self.qpath),'queue_revision':q['revision'],'queue_sha256':r.sha256_file(self.qpath),
            'predecessor':pred,'new_source_code_hashes':copy.deepcopy(self.context['source_code_hashes']),
            'new_live_code_hashes':copy.deepcopy(self.context['live_code_hashes']),'new_engine_sha256':self.context['engine_sha256'],
            'new_current_post_hashes':copy.deepcopy(self.context['current_post_hashes']),
            'new_current_acceptance_sha256':self.context['new_current_acceptance_sha256'],'new_root_profile_sha256':self.context['root_profile_sha256'],
            'new_caller_environment_sha256':pb.sha(self.context.get('caller_environment_bindings',{})),
            'new_evidence_directory':self.context['evidence_directory'],'fresh_pair':self.pair_refs,
            'memory_delta':{'old_baseline_sha256':pb.sha(t.baseline(q)),'new_snapshot_sha256':pb.sha(pair),
                'stable_pair_sha256':pb.sha({'before':pair,'after':pair}),'full_delta_sha256':pb.sha(pb.delta(t.baseline(q),pair)),
                'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,'memory_settlement_accepted':False,
                'host_memory_write_authorized':False,'canonical_memory_write_authorized':False,'portable_memory_unchanged':True},
            'package_host_observation_policy':None,'residual_findings':residuals,
            'continuation_of':pb.sha(q[t.TERMINAL]) if op=='continue-partial' else None,'acceptance':acceptance,
            'issued_at':'2026-01-01T00:00:00+00:00','expires_at':'2027-01-01T00:00:00+00:00',
            'global_accepted':False,'raw_memory_parity':False,'memory_settlement_accepted':False,
            'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
        self.action_proof=proof;self.tag=tag;self.op=op;self.old_context=old;self.save_action(q)
    def save_action(self,q):
        pr=self.put(self.tag+'-proof.json',self.action_proof)
        if self.op!='terminal-partial':
            self.context['lifecycle_parent']={'schema_version':'paishu/postbuild-lifecycle-parent-v1',
                'predecessor':self.action_proof['predecessor'],'proof':pr,'operation':self.op}
        if self.op!='terminal-partial':
            self.auth=self.auth.with_name(self.tag+'-verify-auth.json')
            self.context['authorization_relative_path']=str(self.auth.relative_to(self.root));self.reauthorize();self.meta_save()
        vr={'relative_path':str(self.context_path.relative_to(self.root)),'sha256':r.sha256_file(self.context_path)}
        ctx={'schema_version':t.CONTEXT_SCHEMA,'operation':self.op,'project_root':str(self.root),'queue_id':q['queue_id'],
            'queue_path':str(self.qpath),'expected_revision':q['revision'],'expected_queue_sha256':r.sha256_file(self.qpath),
            'verification_context':vr,'proof':pr,'authorization_relative_path':str(self.auth.with_name(self.tag+'-lifecycle-auth.json').relative_to(self.root))}
        auth={'schema_version':t.AUTH_SCHEMA,'decision':'approved','scope':self.op,'context_sha256':pb.sha(ctx),
            'issued_at':'2026-01-01T00:00:00+00:00','expires_at':'2027-01-01T00:00:00+00:00',
            'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
        ar=self.put(self.tag+'-lifecycle-auth.json',auth);ctx['authorization_sha256']=ar['sha256']
        self.lifecycle_ref=self.put(self.tag+'-lifecycle-context.json',ctx)
    def action(self):return t.LifecycleSession(r,self.root/self.lifecycle_ref['relative_path'],self.lifecycle_ref['sha256'],self.op).execute()
    def lifecycle_cli(self,q):
        self.meta_save()
        argv=['postbuild_resume_cli',self.op,'--root-context',str(self.root/self.lifecycle_ref['relative_path']),
            '--root-context-sha256',self.lifecycle_ref['sha256'],'--expected-revision',str(q['revision']),
            '--expected-queue-sha256',r.sha256_file(self.qpath)]
        code=("import sys,json;from pathlib import Path;sys.path[:0]="+repr([str(OWN),str(SDK)])+
            ";import test_postbuild_terminal_partial as n;import postbuild_resume as pb;import postbuild_resume_cli as cli;"
            "m=json.loads(Path("+repr(str(self.fixture_meta))+").read_bytes());n.install_synthetic_transports(n.r,m);"
            "n.r.validate_v8_profile_live_binding=lambda q,v:None;pb.CurrentProfileV8=lambda *a,**kw:n.r._v8_profile();sys.modules['task_queue']=n.r;sys.argv="+repr(argv)+";cli.main()")
        env=dict(os.environ)
        for key in (cli.CONTEXT_ENV,cli.HASH_ENV,cli.CONSUMER_ENV):env.pop(key,None)
        result=subprocess.run([sys.executable,'-I','-S','-B','-c',code],env=env,capture_output=True,timeout=60)
        print('LIFECYCLE_CLI_ACTUAL='+json.dumps({'operation':self.op,'exit_code':result.returncode,
            'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),
            'sdk_sha256':r.engine_sha256(),'profile_metadata_transport':'synthetic','SDK_CLI_CAS':'actual'}))
        self.assertEqual(result.returncode,0,result.stderr.decode())
        return r.read_json(self.qpath)
    def acceptance(self,q):
        fixed=[]
        for task in pb.TASKS:
            found=list(Path(self.context['evidence_directory']).glob(task+'-*.COMMAND.json'))
            self.assertEqual(len(found),1)
            raw=found[0].read_bytes();value=json.loads(raw)
            fixed.append({'task_id':task,'command':self.put('accepted-'+task+'.json',value)})
        artifacts={}
        for role in ('fingerprint','record','query','project_hook','summary'):
            artifacts[role]=self.put('same-run-'+role+'.json',{'run_id':q['run_id'],'synthetic':True,'role':role})
        for role,task,outcome in [('route','REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED'),
                                  ('handoff','REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED')]:
            value={'schema_version':r.RESULT_SCHEMA,'task_id':task,'outcome':outcome,
                   'redacted_summary':'Synthetic independent closeout result','evidence_refs':['fixture-evidence'],
                   'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
            if role=='route':value['iteration_route']='knowledge-only'
            ref=self.put('same-run-'+role+'.json',value)
            (self.root/ref['relative_path']).chmod(0o644)
            artifacts[role]=ref
        close=self.put('same-run-closeout.json',{'schema_version':'paishu/root-postbuild-independent-closeout-v1',
            'decision':'accepted','queue_id':q['queue_id'],'run_id':q['run_id'],'artifact_refs':artifacts,
            'global_accepted':False,'mutation_authority':False})
        independent=self.put('new-seven-accepted.json',{'schema_version':'paishu/root-postbuild-current-seven-acceptance-v1',
            'decision':'accepted','queue_id':q['queue_id'],'epoch_sha256':pb.sha(q[pb.FIELD]),
            'context_sha256':q[pb.FIELD]['context_sha256'],'source_code_hashes':self.context['source_code_hashes'],
            'current_post_hashes':self.context['current_post_hashes'],'build':self.build_ref,'build_command':self.build_command,
            'fixed_six':fixed,'scope':'Current-internal-build-plus-fixed-six','global_accepted':False,'raw_memory_parity':False})
        return {'build':self.build_ref,'build_command':self.build_command,'fixed_six':fixed,
                'independent_acceptance':independent,'closeout':close}
class Tests(LifecycleFixture):
    def test_terminal_continue_actual_CLI_and_marker_negatives(self):
        q=self.fixture();self.setup_action(q,'completed-epoch-replace',tag='replace')
        q=self.lifecycle_cli(q)
        self.assertEqual(q[pb.FIELD]['attempts'],[]);self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'],[])
        sealed=q[t.PARENT]['predecessor'];saved=(self.root/sealed['queue_archive']['relative_path']).read_bytes()
        self.bridge=NativeBridge(r,self.context).install()
        for task in pb.TASKS:q=self.run_task(q,task)
        self.assertTrue(all(x['status']=='SUCCEEDED' for x in q[pb.FIELD]['attempts']))
        refs=self.acceptance(q);before_epoch=copy.deepcopy(q[pb.FIELD]);oldcontext=self.context_path.read_bytes()
        self.setup_action(q,'terminal-partial',tag='terminal',acceptance=refs)
        q=self.lifecycle_cli(q)
        self.assertEqual(q['state'],'PARTIAL');self.assertEqual(q['current_stage'],'CLOSEOUT')
        self.assertEqual(q[pb.FIELD],before_epoch);self.assertEqual(self.context_path.read_bytes(),oldcontext)
        self.bridge=NativeBridge(r,self.context,readonly_inspection=True)
        report=self.bridge.inspect()
        self.assertEqual(report['next_action'],'Root-exact-continue-partial-only');self.assertFalse(report['mutation_authority'])
        with patch.object(r,'now',return_value='2028-01-01T00:00:00+00:00'):
            expired=self.bridge.inspect()
            self.assertFalse(expired['authorization_current']);self.assertFalse(expired['mutation_authority'])
            self.assertEqual(expired['next_action'],'Root-exact-continue-partial-only')
            with self.assertRaisesRegex(ValueError,'readonly_execution_refused'):self.bridge.ctl.require_execution()
        self.bridge.validate(q,check_metadata=False)
        for key in q[t.TERMINAL]:
            changed=copy.deepcopy(q)
            if key in ('global_accepted','raw_memory_parity','memory_settlement_accepted'):changed[t.TERMINAL][key]=True
            elif key=='previous_header':changed[t.TERMINAL][key]={**changed[t.TERMINAL][key],'extra':True}
            elif key=='residual_findings':changed[t.TERMINAL][key][0]['evidence']=['wrong-G08-evidence']
            elif key=='proof':changed[t.TERMINAL][key]['sha256']='f'*64
            else:changed[t.TERMINAL][key]='tampered'
            with self.assertRaises((ValueError,r.QueueError)):self.bridge.validate(changed,check_metadata=False)
        with self.assertRaisesRegex(ValueError,'write_barrier'):r.atomic_write(self.qpath,q)
        self.setup_action(q,'continue-partial',tag='continuation')
        q=self.lifecycle_cli(q)
        self.assertNotIn(t.TERMINAL,q);self.assertEqual(q[pb.FIELD]['attempts'],[])
        self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'],[])
        self.assertEqual(saved,(self.root/sealed['queue_archive']['relative_path']).read_bytes())
        self.bridge=NativeBridge(r,self.context).install()
        self.assertTrue(all(self.bridge.effective(q)['tasks'][task]['status']!='SUCCEEDED' for task in pb.TASKS))
    def test_new_epoch_metadata_failure_fresh_delta_renew_no_old_budget(self):
        q=self.fixture();self.setup_action(q,'completed-epoch-replace',tag='renew-replace')
        q=self.lifecycle_cli(q);self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'],[])
        parent=copy.deepcopy(q[t.PARENT]);sealed=self.root/parent['predecessor']['queue_archive']['relative_path']
        sealed_bytes=sealed.read_bytes();self.bridge=NativeBridge(r,self.context).install()
        old_snapshot=copy.deepcopy(self.new);actual=subprocess.run
        def child_then_drift(*args,**kwargs):
            result=actual(*args,**kwargs)
            self.new=copy.deepcopy(old_snapshot)
            next(x for x in self.new['live_entries'] if x['kind']=='file')['sha256']='6'*64
            self.new['raw_diff']=r.expected_raw_memory_diffs(self.new['portable_entries'],self.new['live_entries'])
            self.new['raw_difference_count']=len(self.new['raw_diff'])
            self.new['raw_diff_sha256']=r.sha256_bytes(r.canonical_json(self.new['raw_diff']))
            r.validate_profile_snapshot(self.new)
            self.bridge.ctl.metadata=lambda queue:copy.deepcopy(self.new)
            return result
        with patch('postbuild_resume_bridge.subprocess.run',side_effect=child_then_drift):
            q=self.run_task(q,pb.TASKS[0])
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        old=copy.deepcopy(q[pb.FIELD]);archived=copy.deepcopy(old);archived['native_frame'].pop('epoch_history')
        local=[archived];before=r.sha256_file(self.qpath)
        refs={x:self.put('renew-'+x+'.json',self.new) for x in ('before','after')}
        d={'old_baseline_sha256':pb.sha(old['settlement']['after']),'new_snapshot_sha256':pb.sha(self.new),
           'stable_pair_sha256':pb.sha({'before':self.new,'after':self.new}),
           'full_delta_sha256':pb.sha(pb.delta(old['settlement']['after'],self.new)),
           'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,
           'memory_settlement_accepted':False,'host_memory_write_authorized':False,
           'canonical_memory_write_authorized':False,'portable_memory_unchanged':True}
        approval={'schema_version':'paishu/root-postbuild-lifecycle-renewal-v1','decision':'approved',
           'queue_id':q['queue_id'],'queue_sha256':before,'queue_revision':q['revision'],
           'previous_epoch_sha256':pb.sha(old),'parent_sha256':pb.sha(parent),
           'local_history_sha256':pb.sha(local),'fresh_pair':refs,'memory_delta':d,
           'source_code_hashes':self.context['source_code_hashes'],'current_post_hashes':self.context['current_post_hashes'],
           'actor_attribution':'unknown','raw_memory_parity':False,'global_accepted':False,
           'host_memory_write_authorized':False,'canonical_memory_write_authorized':False}
        self.context.update(previous_epoch_sha256=pb.sha(old),renewal_revision=q['revision'],
          renewal_queue_sha256=before,epoch_history_sha256=pb.sha(local),
          lifecycle_renewal=self.put('renew-approved.json',approval))
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.bridge.renew(q['revision'],before)
        self.assertEqual(len(q[pb.FIELD]['native_frame']['epoch_history']),1)
        self.assertEqual(q[pb.FIELD]['attempts'],[]);self.assertEqual(sealed.read_bytes(),sealed_bytes)
        q=self.run_task(q,pb.TASKS[0]);self.assertEqual(q[pb.FIELD]['attempts'][0]['status'],'SUCCEEDED')
    def test_completed_replacement_real_parent_empty_six_and_no_inheritance(self):
        q=self.fixture();self.setup_action(q,'completed-epoch-replace')
        result=self.action();self.assertEqual(result['tasks'],q['tasks']);self.assertEqual(result['counts'],q['counts'])
        self.assertEqual(result[pb.FIELD]['attempts'],[]);self.assertIn(t.PARENT,result)
        self.bridge=NativeBridge(r,self.context).install()
        self.assertTrue(all(self.bridge.effective(result)['tasks'][task]['status']!='SUCCEEDED' for task in pb.TASKS))
        for task in pb.TASKS:result=self.run_task(result,task)
        self.assertEqual(len(result[pb.FIELD]['attempts']),6)
    def test_missing_delta_expired_authority_and_CAS_no_write(self):
        q=self.fixture();self.setup_action(q,'completed-epoch-replace');before=self.qpath.read_bytes()
        self.action_proof['memory_delta']['full_delta_sha256']='f'*64;self.save_action(q)
        with self.assertRaisesRegex(ValueError,'delta'):self.action()
        self.assertEqual(before,self.qpath.read_bytes())
        self.action_proof['memory_delta']['full_delta_sha256']=pb.sha(pb.delta(t.baseline(q),self.new));self.action_proof['expires_at']='2026-01-02T00:00:00+00:00';self.save_action(q)
        with self.assertRaisesRegex(ValueError,'expired'):self.action()
        self.assertEqual(before,self.qpath.read_bytes())

class ExpiredRecoveryTests(LifecycleFixture):
    def make_active_failure(self):
        q=self.fixture();self.setup_action(q,'completed-epoch-replace',tag='recover-source')
        q=self.lifecycle_cli(q);self.bridge=NativeBridge(r,self.context).install()
        for task in pb.TASKS[:4]:q=self.run_task(q,task)
        q=self.bridge.start(pb.TASKS[4],q['revision'],r.sha256_file(self.qpath))
        active=q[pb.FIELD]['native_frame']['active_attempt'];task=active['task_id']
        view=self.bridge.effective(q,active=True,check_metadata=False)
        argv=self.bridge.ctl.validation_argv(view,task)
        producer={'argv':argv,'exit_code':124,'redacted_exception_class':'TimeoutExpired'}
        for key,data in [('stdout',b'actual timeout partial output'),('stderr',b'synthetic TimeoutExpired')]:
            path=Path(self.context['evidence_directory'])/(task+'-'+active['token']+'.'+key)
            path.write_bytes(data);path.chmod(0o600);producer[key+'_path']=str(path);producer[key+'_sha256']=hashlib.sha256(data).hexdigest()
        command=Path(self.context['evidence_directory'])/(task+'-'+active['token']+'.COMMAND.json')
        command.write_bytes(pb.packed(producer));command.chmod(0o600)
        when=(r.parse_time(active['expires_at'],'expiry')+dt.timedelta(seconds=60)).replace(microsecond=0)
        return q,active,producer,command,when
    def test_expired_failed_normal_finish_and_readonly(self):
        q,active,producer,command,when=self.make_active_failure();before=self.qpath.read_bytes()
        with patch.object(r,'now',return_value=when.isoformat()):
            readonly=NativeBridge(r,self.context,readonly_inspection=True)
            report=readonly.inspect();self.assertTrue(report['active_attempt_expired']);self.assertFalse(report['mutation_authority'])
            with self.assertRaisesRegex(ValueError,'expired_active_attempt'):self.bridge.validate(q)
            with self.assertRaises(ValueError):self.bridge.start(pb.TASKS[4],q['revision'],r.sha256_file(self.qpath))
            with self.assertRaisesRegex(ValueError,'expired_success_refused'):
                self.bridge._finish(pb.TASKS[4],q['revision'],r.sha256_file(self.qpath),b'',b'',0,producer,active['token'])
            self.assertEqual(before,self.qpath.read_bytes())
            value=self.bridge._finish(pb.TASKS[4],q['revision'],r.sha256_file(self.qpath),
                Path(producer['stdout_path']).read_bytes(),Path(producer['stderr_path']).read_bytes(),124,producer,active['token'])
        self.assertIsNone(value[pb.FIELD]['native_frame']['active_attempt']);self.assertEqual(value[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        self.assertEqual(value[pb.FIELD]['attempts'][-1]['command_evidence']['exit_code'],124)
        self.assertEqual(value['tasks'],q['tasks']);self.assertEqual(value[pb.FIELD]['attempts'][:-1],q[pb.FIELD]['attempts'])
    def test_exact_recovery_Source_selfdeployment_failed_archive_and_negatives(self):
        import postbuild_resume_bridge as rb
        q,active,producer,command,when=self.make_active_failure();before=self.qpath.read_bytes()
        previous=self.put('recovery-old-context.json',self.context)
        raw_archive=self.auth.parent/'recovery-original-queue.json';raw_archive.write_bytes(before);raw_archive.chmod(0o600)
        archive={'relative_path':raw_archive.relative_to(self.root).as_posix(),'sha256':r.sha256_file(raw_archive)}
        self.assertEqual(archive['sha256'],r.sha256_file(self.qpath))
        newsource=copy.deepcopy(self.context['source_code_hashes']);newlive=copy.deepcopy(self.context['live_code_hashes'])
        prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
        path=self.root/(prefix+'postbuild_resume_bridge.py');path.write_bytes(path.read_bytes()+b'\n# synthetic approved recovery deployment\n')
        livepath=self.live/'agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py';livepath.write_bytes(path.read_bytes())
        newsource[prefix+'postbuild_resume_bridge.py']=r.sha256_file(path)
        newlive['agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py']['sha256']=r.sha256_file(path)
        packet={'schema_version':rb.RECOVERY_SCHEMA,'decision':'approved','scope':'recover-expired-attempt',
            'issued_at':when.isoformat(),'expires_at':(when+dt.timedelta(hours=1)).isoformat(),
            'project_root':str(self.root),'queue_id':q['queue_id'],'queue_path':str(self.qpath),
            'queue_revision':q['revision'],'queue_sha256':r.sha256_file(self.qpath),'queue_archive':archive,
            'previous_context':previous,'command':{'relative_path':command.relative_to(self.root).as_posix(),'sha256':r.sha256_file(command)},
            'active_attempt_sha256':pb.sha(active),'source_code_hashes':newsource,'live_code_hashes':newlive,
            'engine_sha256':r.engine_sha256(),'current_post_hashes':self.context['current_post_hashes'],
            'fresh_pair':{key:self.put('recovery-fresh-'+key+'.json',self.new) for key in ('before','after')},
            'host_memory_write_authorized':False,'source_current_write_authorized':False,
            'public_distribution_authorized':False,'raw_memory_parity':False,'global_accepted':False}
        def call(value):
            ref=self.put('recovery-packet.json',value)
            return rb.recover_expired_from_file(r,self.root/ref['relative_path'],ref['sha256'])
        with patch.object(r,'now',return_value=when.isoformat()):
            for key,value in [('decision','unapproved'),('queue_revision',q['revision']+1),('queue_sha256','f'*64),
                    ('active_attempt_sha256','f'*64),('engine_sha256','f'*64),('expires_at',when.isoformat())]:
                bad=copy.deepcopy(packet);bad[key]=value
                with self.assertRaises(ValueError):call(bad)
                self.assertEqual(before,self.qpath.read_bytes())
            changed=copy.deepcopy(packet);changed['source_code_hashes']['scripts/final_release_check.sh']='f'*64
            with self.assertRaisesRegex(ValueError,'source_delta'):call(changed)
            bad=copy.deepcopy(packet);bad['command']['sha256']='f'*64
            with self.assertRaises(ValueError):call(bad)
            wrong=copy.deepcopy(producer);wrong['exit_code']=0;command.write_bytes(pb.packed(wrong))
            bad=copy.deepcopy(packet);bad['command']['sha256']=r.sha256_file(command)
            with self.assertRaisesRegex(ValueError,'success_receipt_refused'):call(bad)
            command.write_bytes(pb.packed(producer));self.assertEqual(before,self.qpath.read_bytes())
            # Authority may expire during final physical reads; no commit is allowed.
            original_bound=rb.read_bound;current_reads=[0];clock=[when.isoformat()]
            def slow_bound(project,relative,digest,**kwargs):
                value=original_bound(project,relative,digest,**kwargs)
                if str(relative).startswith('输出/'):
                    current_reads[0]+=1
                    if current_reads[0]>6:clock[0]=packet['expires_at']
                return value
            with patch.object(rb,'read_bound',side_effect=slow_bound),patch.object(r,'now',side_effect=lambda:clock[0]):
                with self.assertRaisesRegex(ValueError,'expired_authority'):call(packet)
            self.assertEqual(before,self.qpath.read_bytes());self.assertGreater(current_reads[0],6)
            ref=self.put('recovery-packet.json',packet)
            argv=['postbuild_resume_cli','recover-expired-attempt','--root-context',str(self.root/ref['relative_path']),
                '--root-context-sha256',ref['sha256'],'--expected-revision',str(q['revision']),
                '--expected-queue-sha256',packet['queue_sha256']]
            self.meta_save()
            code=("import sys,json;from pathlib import Path;sys.path[:0]="+repr([str(OWN),str(SDK)])+
              ";import test_postbuild_terminal_partial as n;import postbuild_resume as pb;import postbuild_resume_cli as cli;"
              "m=json.loads(Path("+repr(str(self.fixture_meta))+").read_bytes());n.install_synthetic_transports(n.r,m);"
              "n.r.validate_v8_profile_live_binding=lambda q,v:None;pb.CurrentProfileV8=lambda *a,**kw:n.r._v8_profile();"
              "n.r.now=lambda:"+repr(when.isoformat())+";sys.modules['task_queue']=n.r;sys.argv="+repr(argv)+";cli.main()")
            actual=subprocess.run([sys.executable,'-I','-S','-B','-c',code],capture_output=True,timeout=60)
            self.assertEqual(actual.returncode,0,actual.stderr.decode());report=json.loads(actual.stdout)
        inspect_argv=['postbuild_resume_cli','inspect','--historical-archive','--root-context',str(self.root/previous['relative_path']),
            '--root-context-sha256',previous['sha256'],'--expected-revision',str(r.read_json(self.qpath)['revision']),
            '--expected-queue-sha256',r.sha256_file(self.qpath)]
        inspect_code=code.replace('sys.argv='+repr(argv),'sys.argv='+repr(inspect_argv))
        inspected=subprocess.run([sys.executable,'-I','-S','-B','-c',inspect_code],capture_output=True,timeout=60)
        self.assertEqual(inspected.returncode,0,inspected.stderr.decode());read_report=json.loads(inspected.stdout)
        self.assertTrue(read_report['historical_archive']);self.assertFalse(read_report['physical_source_live_current_verified'])
        self.assertFalse(read_report['mutation_authority']);self.assertIsNone(read_report['active_attempt'])
        value=r.read_json(self.qpath);self.assertIsNone(value[pb.FIELD]['native_frame']['active_attempt'])
        self.assertEqual(value[pb.FIELD]['attempts'][-1]['status'],'FAILED');self.assertTrue(report['source_changed_old_Current_stale'])
        self.assertEqual(value['tasks'],q['tasks']);self.assertEqual((self.root/archive['relative_path']).read_bytes(),before)
        receipt=self.put('recovery-actual.json',{'argv':[sys.executable,'-B',str(AGENT/'scripts/postbuild_resume_cli.py'),*argv[1:]],
            'exit_code':0,'queue_pre_sha256':packet['queue_sha256'],'queue_post_sha256':r.sha256_file(self.qpath),'stdout':actual.stdout.decode()})
        def failed_history(old,tag):
            archive_path=self.auth.parent/(tag+'-failed-archive.json');archive_path.write_bytes(self.qpath.read_bytes());archive_path.chmod(0o600)
            archived={'relative_path':archive_path.relative_to(self.root).as_posix(),'sha256':r.sha256_file(archive_path)}
            h={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted',
                'queue_id':old['queue_id'],'queue_revision':old['revision'],'queue_raw_sha256':archived['sha256'],
                'context_raw_sha256':previous['sha256'],'epoch_sha256':pb.sha(old[pb.FIELD]),
                'native_base_sha256':canonical(r,self.bridge.base(old)),'readonly_receipt':receipt,
                'source_code_hashes':copy.deepcopy(self.context['source_code_hashes']),
                'live_code_hashes':copy.deepcopy(self.context['live_code_hashes']),
                'current_post_hashes':copy.deepcopy(self.context['current_post_hashes']),'mutation_authority':False}
            return {'queue_archive':archived,'previous_context':previous,'readonly_receipt':receipt,'history_acceptance':self.put(tag+'-history.json',h)}
        with patch.object(self,'historical',side_effect=failed_history):
            self.setup_action(value,'completed-epoch-replace',tag='after-recovered-failure')
        value=self.lifecycle_cli(value)
        self.assertEqual(value[pb.FIELD]['attempts'],[]);self.assertEqual(value[pb.FIELD]['native_frame']['epoch_history'],[])
        self.assertEqual((self.root/archive['relative_path']).read_bytes(),before)

class NormalFailedArchiveTests(unittest.TestCase):
    def test_normal_nonzero_FAILED_and_tamper_rejection(self):
        with tempfile.TemporaryDirectory() as temporary:
            project=Path(temporary);evidence=project/'evidence';evidence.mkdir()
            task='VERIFY-RESTORE';label=task+'-'+'a'*32;argv=['bash',str(project/'scripts/verify_restored_runtime.sh')]
            command={'argv':argv,'exit_code':1}
            for stream in ('stdout','stderr'):
                path=evidence/(label+'.'+stream);path.write_bytes(b'actual-fixture');path.chmod(0o600)
                command[stream+'_path']=str(path);command[stream+'_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
            command_ref={'relative_path':'evidence/'+label+'.COMMAND.json','sha256':'d'*64}
            row={'task_id':task,'status':'FAILED','post_command_guard':'matched','command_evidence':copy.deepcopy(command)}
            prior={'queue_id':'fixture','revision':240,'state':'RUNNING','counts':{},'updated_at':'2026-01-01T01:00:02+00:00',
                   'events':[{'event':'POSTBUILD_VERIFY_ATTEMPT_STARTED','task_id':task,'timestamp':'2026-01-01T01:00:00+00:00'},
                             {'event':'POSTBUILD_VERIFY_ATTEMPT_SETTLED','task_id':task,'timestamp':'2026-01-01T01:00:01+00:00'}],
                   pb.FIELD:{'attempts':[{'task_id':pb.TASKS[0],'status':'SUCCEEDED'},row]}}
            previous={'authorization_relative_path':'authority.json','authorization_sha256':'b'*64}
            binding={'queue_archive':{'sha256':'c'*64},'previous_context':{'relative_path':'old.json','sha256':'e'*64}}
            tail=['attempt','--root-context',str(project/'old.json'),'--root-context-sha256','e'*64,
                  '--expected-revision','238','--expected-queue-sha256','f'*64,'--task-id',task]
            report={'queue_id':'fixture','revision':240,'queue_sha256':'c'*64,'native_state':'RUNNING','native_counts':{},
                'host_memory_mutation':False,'global_accepted':False,
                'dedicated_attempts':[{'task_id':pb.TASKS[0],'status':'SUCCEEDED'},{'task_id':task,'status':'FAILED'}]}
            actual={'argv':[sys.executable,'-B','cli.py',*tail],'stdout':json.dumps(report),'queue_pre_sha256':'f'*64,
                    'queue_post_sha256':'c'*64,'command':command_ref}
            history=SimpleNamespace(ctl=SimpleNamespace(evidence=evidence,view_for_validation=lambda *a:{},validation_argv=lambda *a:argv))
            authority={'issued_at':'2026-01-01T00:00:00+00:00','expires_at':'2026-01-01T02:00:00+00:00'}
            def read(project,ref,**kw):return authority if ref['relative_path']=='authority.json' else command
            with patch.object(t,'reference',side_effect=read):
                self.assertEqual(t.validate_normal_failed_attempt(r,project,prior,previous,binding,history,actual),actual)
                for code in [0,-1]:
                    command['exit_code']=code
                    with self.assertRaisesRegex(ValueError,'nonzero_COMMAND'):
                        t.validate_normal_failed_attempt(r,project,prior,previous,binding,history,actual)
                command['exit_code']=1
                bad=copy.deepcopy(actual);bad['argv'][-1]='VERIFY-RELEASE'
                with self.assertRaisesRegex(ValueError,'actual_CLI'):
                    t.validate_normal_failed_attempt(r,project,prior,previous,binding,history,bad)
                prior[pb.FIELD]['attempts'][-1]['post_command_guard']='metadata_drift'
                with self.assertRaisesRegex(ValueError,'nonmetadata_failure'):
                    t.validate_normal_failed_attempt(r,project,prior,previous,binding,history,actual)

class PublicationGuards(unittest.TestCase):
    def test_full_233_234_snapshot_raw_and_delta_semantics(self):
        fixture=BaseFixture()
        baseline=fixture.snapshot('a',count=233);r.validate_profile_snapshot(baseline)
        self.assertEqual(baseline['raw_difference_count'],233)
        current=copy.deepcopy(baseline)
        current['live_entries'].append({'path':'z-host-only.md','kind':'file','sha256':'f'*64,'mode':420,'size':8})
        current['raw_diff']=r.expected_raw_memory_diffs(current['portable_entries'],current['live_entries'])
        current['raw_difference_count']=len(current['raw_diff']);current['raw_diff_sha256']=r.sha256_bytes(r.canonical_json(current['raw_diff']))
        r.validate_profile_snapshot(current);self.assertEqual(current['raw_difference_count'],234)
        change=pb.delta(baseline,current)
        self.assertEqual(change['portable_entries'],[]);self.assertEqual(len(change['live_entries']),1)
        self.assertIsNone(change['live_entries'][0]['before']);self.assertFalse(current['raw_memory_parity'])
    def test_unregistered_importlib_terminal_write_barrier(self):
        name='terminal_unregistered_runtime'
        self.assertNotIn(name,sys.modules)
        spec=importlib.util.spec_from_file_location(name,SDK/'task_queue.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'queue.json'
            value={t.TERMINAL:{'synthetic':True}}
            path.write_bytes(pb.packed(value));before=path.read_bytes()
            with self.assertRaisesRegex(ValueError,'terminal_write_barrier'):
                module.atomic_write(path,value)
            self.assertEqual(before,path.read_bytes())
    def test_proof_expiry_at_publication_no_queue_write(self):
        from contextlib import nullcontext
        q={'revision':1,'updated_at':'old','tasks':{},'counts':{},'events':[],
           pb.FIELD:{'attempts':[],'native_frame':{'epoch_history':[],
                     'original_header':{'state':'RUNNING'}}}}
        now=['2026-01-01T00:00:00+00:00'];writes=[]
        fake=SimpleNamespace(locked=lambda path:nullcontext(),read_json=lambda path:copy.deepcopy(q),
             sha256_file=lambda path:'a'*64,parse_time=r.parse_time,now=lambda:now[0],
             append_event=lambda *args:now.__setitem__(0,'2026-01-01T00:00:02+00:00'),
             atomic_write=lambda *args:writes.append(args))
        session=t.LifecycleSession.__new__(t.LifecycleSession)
        session.r=fake;session.project=Path('/synthetic');session.qpath=Path('/synthetic/queue.json')
        session.c={'operation':'completed-epoch-replace','expected_revision':1,
                   'expected_queue_sha256':'a'*64,'proof':{'synthetic':True}}
        session.auth={'issued_at':now[0],'expires_at':'2026-01-01T00:00:03+00:00'}
        session.proof={'issued_at':now[0],'expires_at':'2026-01-01T00:00:01+00:00',
               'residual_findings':[],'memory_delta':{},'fresh_pair':{},'continuation_of':None,
               'predecessor':{'queue_archive':{'sha256':'a'*64}}}
        parent={'schema_version':'paishu/postbuild-lifecycle-parent-v1',
                'predecessor':session.proof['predecessor'],'proof':session.c['proof'],
                'operation':'completed-epoch-replace'}
        session.verify={'queue_pre_sha256':'a'*64,'source_code_hashes':{},'live_code_hashes':{},
                        'lifecycle_parent':parent}
        ctl=SimpleNamespace(require_execution=lambda:None,snapshot=lambda queue:{},
                            rebind=lambda *args:copy.deepcopy(q))
        session.bridge=SimpleNamespace(ctl=ctl,validate=lambda *args,**kwargs:None)
        history=SimpleNamespace(base=lambda value:value)
        with patch.object(t,'validate_residual_origin'),patch.object(t,'validate_delta'), \
             patch.object(t,'read_pair',return_value={}),patch.object(t,'baseline',return_value={}), \
             patch.object(t,'validate_archive',return_value=(q,session.verify,history)):
            with self.assertRaisesRegex(ValueError,'expired'):
                session.execute()
        self.assertEqual(writes,[])

if __name__=='__main__':
    unittest.main(verbosity=2)
