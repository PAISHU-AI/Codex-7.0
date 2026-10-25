import copy,datetime,hashlib,importlib.util,json,os,runpy,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
N=runpy.run_path('/private/tmp/paishu-sol-native-final.py');PROJECT=N['PROJECT'];QP=N['QUEUE'];BASE=N['queue']()
STAGE=Path('/private/tmp/paishu-sol-v8-claim-correction-20260930');ENTRY=STAGE/'scripts/task_queue.py'
sys.path.insert(0,str(ENTRY.parent));spec=importlib.util.spec_from_file_location('late_candidate_engine',ENTRY);E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E);L=E._late_claim_module()
SOURCE_REL='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
class LateNativeTests(unittest.TestCase):
 def setup_packet(self,root):
  raw=QP.read_bytes();proof=root/'old-queue.json';proof.write_bytes(raw);proof.chmod(0o600)
  files=['task_queue.py','task_queue_parts/part_08.py','task_queue_parts/part_09.py','task_queue_parts/part_17.py','late_claim_correction.py']
  sources=[{'path':SOURCE_REL+rel,'sha256':L.sha((STAGE/'scripts'/rel).read_bytes())} for rel in files]
  rows=[{'path':str(p.relative_to(STAGE/'old-engine')),'sha256':L.sha(p.read_bytes())} for p in sorted((STAGE/'old-engine').rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
  stamp=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(seconds=5)
  return dict(schema_version=L.SCHEMA,operation='late-current-v8-claim-correction',decision='approved',queue_path=str(QP),queue_id=BASE['queue_id'],run_id=BASE['run_id'],queue_revision=185,queue_pre_sha256=L.sha(raw),old_engine_sha256=L.OLD_ENGINE,new_engine_sha256=E.engine_sha256(),catalog_sha256=BASE['catalog_sha256'],capability_registry_sha256=E.capability_registry_sha256(E.load_catalog(Path(BASE['catalog_path']))[0]),audit_artifact_set_sha256=BASE['audit_lineage']['artifact_set_sha256'],post_audit_artifact_set_sha256=BASE['post_audit_lineage']['artifact_set_sha256'],finding_snapshot_sha256=BASE['finding_snapshot_sha256'],plan_digest=BASE['plan_digest'],target_bindings_digest=BASE['target_bindings_digest'],phase_slice_bindings_digest=BASE['phase_slice_bindings_digest'],first_marker_sha256=L.sha(L.packed(BASE['engine_transitions'][0])),old_queue_proof_path=str(proof),old_engine_path=str(STAGE/'old-engine/task_queue.py'),old_engine_bundle_sha256=L.sha(L.packed(rows)),acceptance_receipt_path=str(root/'receipt.json'),source_file_bindings=sources,root_envelope_path=str(PROJECT/N['ENVELOPE']),root_envelope_sha256=os.environ['PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256'],current_pre_hashes=copy.deepcopy(BASE['tasks'][L.BUILD]['approval']['current_pre_hashes']),approval_evidence_sha256='a'*64,issued_at=stamp.isoformat(),expires_at=(stamp+datetime.timedelta(hours=2)).isoformat(),runtime_authority=False,approval_inheritance=False,single_use=True)
 def apply(self,mutator=None,check_future=False):
  with tempfile.TemporaryDirectory(dir="/private/tmp") as tmp:
   root=Path(tmp);packet=self.setup_packet(root)
   if mutator:mutator(packet)
   auth=root/'auth.json';auth.write_text(json.dumps(packet,indent=2)+'\n');auth.chmod(0o600)
   original_read=L.read_bound;original_write=E.atomic_write;captures=[]
   def staged_source(project,relative,expected,*args,**kwargs):
    if relative.startswith(SOURCE_REL):
     file=STAGE/'scripts'/relative.removeprefix(SOURCE_REL);raw=file.read_bytes()
     if L.sha(raw)!=expected:raise ValueError('staged Source hash drift')
     return raw
    return original_read(project,relative,expected,*args,**kwargs)
   def isolated_write(path,value):
    if Path(path)==QP:captures.append(copy.deepcopy(value));return
    return original_write(path,value)
   with patch.object(L,'read_bound',side_effect=staged_source),patch.object(E,'atomic_write',side_effect=isolated_write):
    L.handover(E,QP,auth,L.sha(auth.read_bytes()))
    q=captures[0];E.validate_queue_data(q,path=QP)
    self.assertEqual(q['tasks'][L.BUILD]['status'],'WAITING_APPROVAL');self.assertIsNone(q['tasks'][L.BUILD]['approval'])
    self.assertEqual(q['tasks'][L.SETTLE]['status'],'READY');self.assertIsNone(q['tasks'][L.SETTLE]['result'])
    self.assertEqual(q['engine_transitions'][0],BASE['engine_transitions'][0])
    # Unconsumed old build authority is rejected by the real native approve API.
    old=BASE['tasks'][L.BUILD]['approval']
    with self.assertRaises(E.QueueError):E.validate_approval(old,q,L.BUILD,queue_path=QP)
    replay=copy.deepcopy(old);replay['binding_revision']=q['revision']
    with self.assertRaises(E.QueueError):E.validate_approval(replay,q,L.BUILD,queue_path=QP)
    with self.assertRaises(ValueError):L.handover(E,QP,auth,L.sha(auth.read_bytes()))
    for task_id in (L.BUILD,L.SETTLE):
     bad=copy.deepcopy(q);bad['tasks'][task_id]['definition']['timeout_seconds']+=1
     with self.assertRaises(ValueError):E.validate_queue_data(bad,path=QP)
    if check_future:
     def mutate_current(path,revision,operation,**kwargs):
      self.assertEqual(path,QP);self.assertEqual(revision,q['revision'])
      E.validate_queue_data(q,path=QP);operation(q);E.refresh(q);q['revision']+=1;q['updated_at']=E.now()
      E.validate_queue_data(q,path=QP);return q,None
     with patch.object(E,'mutate',side_effect=mutate_current):
      E.claim_task(QP,L.SETTLE,'fixture-fresh-settlement',180,q['revision'])
      result=copy.deepcopy(BASE['tasks'][L.SETTLE]['result'])
      result_file=root/'fresh-result.json';result_file.write_text(json.dumps(result))
      E.complete_task(QP,L.SETTLE,result_file,q['revision'])
      approval=copy.deepcopy(BASE['tasks'][L.BUILD]['approval'])
      approval['binding_revision']=q['revision'];approval['engine_sha256']=E.engine_sha256();approval['issued_at']=E.now()
      approval_file=root/'fresh-approval.json';approval_file.write_text(json.dumps(approval))
      E.approve_task(QP,L.BUILD,approval_file,q['revision'])
      E.claim_task(QP,L.BUILD,'fixture-actual-native-current-claim',180,q['revision'])
      self.assertEqual(q['tasks'][L.BUILD]['status'],'RUNNING')
    return q
 def test_native_handover_preserves_history_and_withdraws_only_two(self):self.apply()
 def test_fresh_settlement_new_engine_approval_native_current_claim(self):self.apply(check_future=True)
 def test_other_queue_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p.update(queue_id='queue-other'))
 def test_source_drift_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p['source_file_bindings'][0].update(sha256='0'*64))
 def test_current_prestate_drift_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p['current_pre_hashes'].update({next(iter(p['current_pre_hashes'])):'0'*64}))
 def test_old_bundle_symlink_file_rejected(self):
  with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
   root=Path(tmp);packet=self.setup_packet(root)
   import shutil
   bundle=root/'bundle';shutil.copytree(STAGE/'old-engine',bundle)
   (bundle/'unreadable-linked-body').symlink_to(root/'absent-secret-like-fixture')
   packet['old_engine_path']=str(bundle/'task_queue.py')
   with self.assertRaises(ValueError):L.frozen_engine(packet)
 def test_old_bundle_symlink_parent_rejected(self):
  with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
   root=Path(tmp);packet=self.setup_packet(root);alias=root/'alias';alias.symlink_to(STAGE/'old-engine',target_is_directory=True)
   packet['old_engine_path']=str(alias/'task_queue.py')
   with self.assertRaises(ValueError):L.frozen_engine(packet)
 def test_expired_packet_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p.update(expires_at='2026-01-01T00:00:00+00:00'))
 def test_first_marker_hash_drift_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p.update(first_marker_sha256='0'*64))
 def test_extra_source_target_rejected(self):
  with self.assertRaises(ValueError):self.apply(lambda p:p['source_file_bindings'].append({'path':'AGENTS.md','sha256':'0'*64}))
 def test_repeat_second_marker_rejected(self):
  self.apply()
 def test_durable_receipt_needs_no_old_bundle_after_acceptance(self):
  # The positive helper validates the accepted marker without frozen_engine
  # after the Root transaction. Future API calls in check_future use only it.
  self.apply(check_future=True)
 def test_nonlate_two_markers_keep_original_approval_handler(self):
  q={'engine_transitions':[{'schema_version':E.ENGINE_RESUME_SCHEMA},{'schema_version':E.PID_PREHASH_ENGINE_RECOVERY_SCHEMA}]}
  with patch.object(E,'_before_late_stored_approval_engine',return_value='original-handler') as old, patch.object(E,'_late_claim_module',side_effect=AssertionError('late scope entered')):
   self.assertEqual(E.stored_remediation_approval_engine_sha256(q),'original-handler');old.assert_called_once_with(q)
 def test_nonlate_scope_pair_does_not_enter_first_marker_view(self):
  q={'engine_transitions':[{'schema_version':'paishu/root-source-profile-engine-handover-v1'},{'schema_version':E.PID_PREHASH_ENGINE_RECOVERY_SCHEMA}]}
  marker=q['engine_transitions'][0]
  from types import SimpleNamespace
  original=unittest.mock.Mock(return_value='original-marker-handler')
  with patch.object(E,'_v8_scope_module',return_value=SimpleNamespace(marker_old_engine=original)),patch.object(E,'_late_claim_module',side_effect=AssertionError('late scope entered')):
   self.assertEqual(E.v8_scope_marker_old_engine(q,QP,marker),'original-marker-handler')
   self.assertIs(original.call_args.args[1],q)
if __name__=='__main__':unittest.main()

