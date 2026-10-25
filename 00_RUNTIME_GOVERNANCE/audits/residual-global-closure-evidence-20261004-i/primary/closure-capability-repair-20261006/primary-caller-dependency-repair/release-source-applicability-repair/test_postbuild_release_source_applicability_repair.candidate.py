"""Exact failed-Release retirement, real children and immutable old epoch."""
import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent
sys.path[:0]=[str(D),str(P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts')]
import test_postbuild_resume_native as n
import postbuild_resume as pb
from postbuild_resume_bridge import NativeBridge
r=n.r

class ReleaseRepairTests(n.NativeTests):
    def setup_failed_release(self):
        script=self.root/'scripts/final_release_check.sh'
        script.write_text('#!/bin/sh\necho historical_source_hash_mismatch >&2\nexit 1\n')
        validator=self.root/'scripts/validate_paishu_ceo_agent.py';validator.write_text('# current isolated validator\n')
        self.context['source_code_hashes'].update({str(x.relative_to(self.root)):hashlib.sha256(x.read_bytes()).hexdigest() for x in (script,validator)})
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()
        q=self.bind()
        for task in pb.TASKS[:5]:q=self.run_task(q,task)
        self.assertEqual(q[pb.FIELD]['attempts'][-1]['status'],'FAILED')
        self.old=copy.deepcopy(q[pb.FIELD]);self.old_raw=self.qpath.read_bytes()
        previous=self.auth.with_name('previous-release-context.json');previous.write_bytes(pb.packed(self.context));previous.chmod(0o600)
        doc=self.root/'docs/memory/invalidations.jsonl';doc.parent.mkdir(parents=True);prefix=b'{"id":"preserved-history"}\n'
        record={'id':'inv.2026-10-06.postbuild-validator-environment-source-applicability.001','target_id':'ev.2026-10-01.validator-inner-budget.001','authority_scope':'project','freshness_status':'historical-evidence'}
        suffix=pb.packed(record)+b'\n';doc.write_bytes(prefix+suffix)
        index=doc.parent/'evidence/index.jsonl';index.parent.mkdir();index.write_bytes(pb.packed({'id':record['target_id'],'source':'scripts/validate_paishu_ceo_agent.py','source_hash':'sha256:'+'f'*64})+b'\n')
        script.write_text('#!/bin/sh\necho repaired_source_applicability\n')
        self.context['source_code_hashes'][str(script.relative_to(self.root))]=hashlib.sha256(script.read_bytes()).hexdigest()
        old_currents=copy.deepcopy(self.context['current_post_hashes']);self.context['current_post_hashes']={}
        for name in old_currents:
            target=Path(name);target.write_bytes(b'actual synthetic rebuilt Current\n');self.context['current_post_hashes'][name]=hashlib.sha256(target.read_bytes()).hexdigest()
        self.context['new_current_pre_hashes']=old_currents
        result={'task_id':pb.BUILD,'outcome':'SUCCEEDED','runtime_mutation':True,'current_build_settlement_receipt':{'current_post_hashes':self.context['current_post_hashes']}}
        evidence={'schema_version':'paishu/root-postbuild-new-current-evidence-v1','decision':'accepted','queue_id':self.q['queue_id'],'source_epoch_hashes':self.context['source_code_hashes'],'current_post_hashes':self.context['current_post_hashes'],'actual_build_result':result,'actual_build_command_sha256':'c'*64,'no_source_or_memory_write':True}
        ep=self.auth.with_name('new-current.json');ep.write_bytes(pb.packed(evidence));ep.chmod(0o600)
        self.context.update(source_epoch_changed=True,new_current_acceptance_relative_path=str(ep.relative_to(self.root)),new_current_acceptance_sha256=hashlib.sha256(ep.read_bytes()).hexdigest(),new_build_evidence={'result':result})
        receipt={'schema_version':'paishu/source-applicability-invalidation-receipt-v1','target_relative_path':str(doc.relative_to(self.root)),'pre_sha256':hashlib.sha256(prefix).hexdigest(),'post_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'prefix_size':len(prefix),'appended_record_sha256':hashlib.sha256(suffix).hexdigest(),'source_index_sha256':hashlib.sha256(index.read_bytes()).hexdigest(),'retired_source_sha256':'f'*64,'original_evidence_record_unchanged':True}
        rp=self.auth.with_name('actual-invalidation-receipt.json');rp.write_bytes(pb.packed(receipt));rp.chmod(0o600)
        item={k:receipt[k] for k in ('pre_sha256','post_sha256','prefix_size','appended_record_sha256','retired_source_sha256')};item.update(path=str(doc.relative_to(self.root)),receipt_relative_path=str(rp.relative_to(self.root)),receipt_sha256=hashlib.sha256(rp.read_bytes()).hexdigest())
        archived=copy.deepcopy(self.old);archived['native_frame'].pop('epoch_history')
        self.context.update(renewal_revision=q['revision'],renewal_queue_sha256=r.sha256_file(self.qpath),previous_epoch_sha256=pb.sha(self.old),epoch_history_sha256=pb.sha([archived]))
        self.proof={'schema_version':'paishu/root-postbuild-release-source-applicability-repair-v1','decision':'approved','scope':'fixed-release-source-applicability-repair','queue_id':self.context['queue_id'],'queue_sha256':r.sha256_file(self.qpath),'previous_epoch_sha256':pb.sha(self.old),'previous_context_sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),'failed_command_evidence_sha256':pb.sha(self.old['attempts'][-1]['command_evidence']),'old_release_source_sha256':json.loads(previous.read_bytes())['source_code_hashes']['scripts/final_release_check.sh'],'new_release_source_sha256':self.context['source_code_hashes']['scripts/final_release_check.sh'],'invalidation':item,'source_index_sha256':receipt['source_index_sha256'],'current_post_hashes':self.context['current_post_hashes'],'host_memory_write_authorized':False,'source_current_write_authorized':False}
        self.proof_path=self.auth.with_name('release-repair-approval.json')
        self.context['release_source_applicability_repair']={'approval_relative_path':str(self.proof_path.relative_to(self.root)),'approval_sha256':'pending','previous_context_relative_path':str(previous.relative_to(self.root)),'previous_context_sha256':self.proof['previous_context_sha256']}
        self.doc,self.index,self.receipt=doc,index,rp;self.freeze();return q

    def freeze(self):
        self.proof_path.write_bytes(pb.packed(self.proof));self.proof_path.chmod(0o600)
        self.context['release_source_applicability_repair']['approval_sha256']=hashlib.sha256(self.proof_path.read_bytes()).hexdigest()
        self.reauthorize();self.meta_save();self.bridge=NativeBridge(r,self.context).install()

    def test_same_pair_real_children_preserve_failed_release(self):
        q=self.setup_failed_release();same=copy.deepcopy(self.new);events=copy.deepcopy(q['events'])
        q=self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(q[pb.FIELD]['settlement']['after'],same)
        self.assertEqual(q[pb.FIELD]['native_frame']['epoch_history'][0]['attempts'],self.old['attempts'])
        for task in pb.TASKS:q=self.run_task(q,task)
        self.assertEqual(q['tasks'],self.q['tasks']);self.assertEqual(q['events'][:len(events)],events)
        self.assertTrue(all(x['status']=='SUCCEEDED' for x in q[pb.FIELD]['attempts']))
        self.assertEqual(self.bridge.aggregate(q)['historical_parity_status'],'FAILED')
        self.assertFalse(self.bridge.aggregate(q)['raw_memory_parity'])

    def test_independent_wrong_proof_rejected_without_write(self):
        q=self.setup_failed_release()
        for field in ('previous_epoch_sha256','queue_sha256','failed_command_evidence_sha256','old_release_source_sha256'):
            with self.subTest(field=field):
                old=self.proof[field];self.proof[field]='e'*64;self.freeze()
                with self.assertRaises(ValueError):self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
                self.assertEqual(self.qpath.read_bytes(),self.old_raw);self.proof[field]=old

    def test_prefix_index_receipt_and_paths_fail_closed(self):
        q=self.setup_failed_release()
        for path in (self.doc,self.index,self.receipt):
            original=path.read_bytes();path.write_bytes(original+b' ')
            with self.assertRaises(ValueError):self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
            self.assertEqual(self.qpath.read_bytes(),self.old_raw);path.write_bytes(original)
        self.proof['invalidation']['path']='../invalidations.jsonl';self.freeze()
        with self.assertRaises(ValueError):self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(self.qpath.read_bytes(),self.old_raw)

    def test_non_release_failure_or_same_current_cannot_repair(self):
        q=self.setup_failed_release();wrong=copy.deepcopy(self.old);wrong['attempts'][-1]['task_id']='VERIFY-RESTORE'
        with self.assertRaisesRegex(ValueError,'failed_release_required'):self.bridge.release_source_applicability_repair(wrong,r.sha256_file(self.qpath))
        self.bridge.current_upgrade=None
        with self.assertRaisesRegex(ValueError,'new_source_current_required'):self.bridge.renew(q['revision'],r.sha256_file(self.qpath))
        self.assertEqual(self.qpath.read_bytes(),self.old_raw)

    def test_dependencies_rechecked_before_each_active_lease(self):
        q=self.setup_failed_release();q=self.bridge.renew(q['revision'],r.sha256_file(self.qpath));before=self.qpath.read_bytes()
        self.index.write_bytes(self.index.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.run_task(q,pb.TASKS[0])
        self.assertEqual(self.qpath.read_bytes(),before);self.assertIsNone(q[pb.FIELD]['native_frame']['active_attempt'])

    def test_failed_producer_json_emitted_by_real_release_block(self):
        source=(P/'scripts/final_release_check.sh').read_text()
        begin=source.index('if ! python3 scripts/audit_project_memory_evidence.py')
        block=source[begin:source.index('\nfi',begin)+3]
        scripts=self.root/'scripts';(scripts/'audit_project_memory_evidence.py').write_text('import json;print(json.dumps({"ok":False,"findings":[{"error":"source hash mismatch"}]}));raise SystemExit(1)')
        argv=['bash','-c','set -euo pipefail; EVIDENCE_JSON=diagnostic.json; fail(){ echo "FAIL: $*" >&2; exit 1; };'+block]
        actual=subprocess.run(argv,cwd=self.root,capture_output=True)
        self.assertEqual(actual.returncode,1);self.assertIn(b'"source hash mismatch"',actual.stderr)
        self.assertIn(b'project memory evidence audit failed',actual.stderr);self.assertEqual(actual.stdout,b'')

for name in n.NativeTests.__dict__:
    if name.startswith('test_'):setattr(ReleaseRepairTests,name,None)
if __name__=='__main__':
    suite=unittest.TestSuite(ReleaseRepairTests(name) for name,value in ReleaseRepairTests.__dict__.items() if name.startswith('test_') and callable(value))
    result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not result.wasSuccessful())
