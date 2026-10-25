"""Synthetic Queue, metadata and script bodies; real SDK handlers/preflight/results."""
import copy
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest
import tempfile

OWN = Path(__file__).resolve().parent
PROJECT = OWN.parent
SDK = PROJECT / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts'
sys.path[:0] = [str(OWN), str(SDK)]
import current_profile_v8 as v8
import postbuild_resume as pb
spec = importlib.util.spec_from_file_location('candidate_sdk', SDK / 'task_queue.py')
r = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r
spec.loader.exec_module(r)

class Tests(unittest.TestCase):
    def setUp(self):
        self.task_temp = tempfile.TemporaryDirectory(prefix='paishu-postbuild-test-', dir=str(PROJECT / 'test-workspace'))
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
        self.profile=Profile()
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

    def snapshot(self, variant):
        portable=[dict(path=f'memory-{i:03}.md',kind='file',sha256='0'*64,mode=420,size=1) for i in range(233)]
        live=copy.deepcopy(portable)
        for row in live:row['sha256']='a'*64
        live[0]['sha256']=variant*64
        raw=r.expected_raw_memory_diffs(portable,live)
        return dict(portable_entries=portable,live_entries=live,raw_diff=raw,
            raw_difference_count=len(raw),raw_diff_sha256=r.sha256_bytes(r.canonical_json(raw)),raw_memory_parity=False)

    def rebound(self):return self.ctl.rebind(self.q,'9'*64)

    def test_e2e_handlers_and_original_history(self):
        q=self.rebound()
        self.assertEqual(q['tasks'],self.q['tasks'])
        for task in pb.TASKS[:-1]:
            q,out,err=self.ctl.attempt(q,task)
            self.assertEqual(err,b'');self.assertTrue(out)
        self.assertEqual(q['tasks'][pb.TASKS[0]]['status'],'FAILED')
        self.assertEqual(q['tasks'][pb.SETTLEMENT]['result']['memory_settlement']['after']['raw_difference_count'],233)
        self.assertFalse(q[pb.FIELD]['settlement']['after']['raw_memory_parity'])
        self.assertEqual(len(q[pb.FIELD]['old_new_delta']['live_entries']),1)
        # Actual SDK exit gate consumes the derived active record/new settlement.
        active=self.ctl.view(self.rebound(),pb.TASKS[0])
        old=r.load_queue;r.load_queue=lambda path:active
        try: gate=r.current_profile_exit_gate(self.qpath,self.root)
        finally:r.load_queue=old
        self.assertFalse(gate['raw_memory_parity']);self.assertTrue(gate['synthetic_new_binding'])
        self.assertEqual(gate['actor_attribution'],'unknown')

    def test_negative_revision_queue_and_lease(self):
        for field,value in [('revision',181),('queue_id','wrong'),('state','COMPLETE')]:
            q=copy.deepcopy(self.q);q[field]=value
            with self.assertRaises(ValueError):self.ctl.rebind(q,'9'*64)
        with self.assertRaises(ValueError):self.ctl.rebind(self.q,'a'*64)
        q=copy.deepcopy(self.q);q['tasks'][pb.TASKS[0]]['lease']={'token':'foreign'}
        with self.assertRaises(ValueError):self.ctl.rebind(q,'9'*64)

    def test_negative_unstable_and_rawparity(self):
        self.ctl.metadata=lambda queue:{**self.new,'raw_memory_parity':True}
        with self.assertRaises((ValueError,r.QueueError)):self.rebound()
        seq=iter([self.old,self.new]);self.ctl.metadata=lambda queue:next(seq)
        with self.assertRaises(ValueError):self.rebound()

    def test_negative_source_current_live_and_auth_drift(self):
        for target in (self.code,self.livecode,Path(next(iter(self.currents))),self.auth):
            data=target.read_bytes();target.write_bytes(data+b'drift')
            with self.assertRaises(ValueError):self.rebound()
            target.write_bytes(data)

    def test_negative_order_history_and_failed_attempt(self):
        q=self.rebound()
        with self.assertRaises(ValueError):self.ctl.attempt(q,'ARBITRARY-TASK')
        changed=copy.deepcopy(q);changed['tasks'][pb.TASKS[0]]['result']={}
        with self.assertRaises(ValueError):self.ctl.validate(changed)
        (self.root/'fail.flag').write_text('synthetic gate failure')
        failed,out,err=self.ctl.attempt(q,pb.TASKS[0]);self.assertEqual(err,b'synthetic failure\n')
        self.assertEqual(failed[pb.FIELD]['attempts'][0]['status'],'FAILED')
        with self.assertRaises(ValueError):self.ctl.attempt(failed,pb.TASKS[1])
        self.assertEqual(failed['tasks'],self.q['tasks'])

if __name__=='__main__':unittest.main(verbosity=2)
