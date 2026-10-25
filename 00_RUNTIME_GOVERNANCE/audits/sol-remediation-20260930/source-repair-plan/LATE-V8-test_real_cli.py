"""Real subprocess CLI on an owned, provenance-consistent isolated Queue copy."""
import copy,datetime,hashlib,importlib.util,json,os,runpy,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
STAGE=Path('/private/tmp/paishu-sol-v8-claim-correction-20260930')
spec=importlib.util.spec_from_file_location('late_native_fixture',STAGE/'test_late_native.py');T=importlib.util.module_from_spec(spec);sys.modules[spec.name]=T;spec.loader.exec_module(T)
E=T.E;L=T.L;BASE=T.BASE
class ActualCliTest(unittest.TestCase):
 def test_actual_cli_after_handover_and_bundle_removed(self):
  with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
   root=Path(tmp);qp=root/'queue.json';q=copy.deepcopy(BASE);first=q['engine_transitions'][0]
   first_auth=json.loads(Path(first['authorization_path']).read_text());first_receipt=json.loads(Path(first_auth['acceptance_receipt_path']).read_text())
   q['continuation']['queue_path']=str(qp)
   first_receipt['old_queue_proof']['continuation']['queue_path']=str(qp)
   oldproof=first_receipt['old_queue_proof']
   first_receipt['old_queue_canonical_sha256']=L.sha(L.packed(oldproof))
   first_auth['immutable_lineage_sha256']=L.sha(L.packed(L.lineage(oldproof)))
   first_auth['queue_path']=str(qp);first_auth['acceptance_receipt_path']=str(root/'first-acceptance.json')
   a=root/'first-authorization.json';a.write_text(json.dumps(first_auth,indent=2)+'\n');a.chmod(0o600)
   first_receipt['authorization_sha256']=L.sha(a.read_bytes());ar=root/'first-acceptance.json';ar.write_text(json.dumps(first_receipt,indent=2)+'\n');ar.chmod(0o600)
   first.update(first_auth);first.update(authorization_path=str(a),authorization_sha256=L.sha(a.read_bytes()),acceptance_receipt_sha256=L.sha(ar.read_bytes()))
   from scope_engine_handover import EVENT
   for event in q['events']:
    if event['event']==EVENT:event['detail']=f"authorization_sha256={first['authorization_sha256']}; old_engine={first['old_engine_sha256']}; new_engine={first['new_engine_sha256']}"
   qp.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');qp.chmod(0o600)
   own_bundle=root/'old-engine';shutil.copytree(STAGE/'old-engine',own_bundle)
   packet=T.LateNativeTests().setup_packet(root);packet['queue_path']=str(qp);packet['queue_pre_sha256']=L.sha(qp.read_bytes());packet['first_marker_sha256']=L.sha(L.packed(first));packet['old_queue_proof_path']=str(root/'late-prequeue.json');Path(packet['old_queue_proof_path']).write_bytes(qp.read_bytes());Path(packet['old_queue_proof_path']).chmod(0o600);packet['old_engine_path']=str(own_bundle/'task_queue.py')
   rows=[{'path':str(p.relative_to(own_bundle)),'sha256':L.sha(p.read_bytes())} for p in sorted(own_bundle.rglob('*')) if p.is_file() and '__pycache__' not in p.parts];packet['old_engine_bundle_sha256']=L.sha(L.packed(rows))
   auth=root/'late-auth.json';auth.write_text(json.dumps(packet,indent=2)+'\n');auth.chmod(0o600)
   from unittest.mock import patch
   original=L.read_bound
   def stage_bytes(project,relative,expected,*args,**kwargs):
    if relative.startswith(T.SOURCE_REL):
     raw=(STAGE/'scripts'/relative.removeprefix(T.SOURCE_REL)).read_bytes();L.need(L.sha(raw)==expected,'staged byte drift');return raw
    return original(project,relative,expected,*args,**kwargs)
   with patch.object(L,'read_bound',side_effect=stage_bytes):L.handover(E,qp,auth,L.sha(auth.read_bytes()))
   shutil.rmtree(own_bundle) # Only this test-owned bundle; production/shared bytes untouched.
   env=os.environ.copy();env['PYTHONPATH']=str(T.PROJECT/'scripts')
   def cli(*args):
    proc=subprocess.run([sys.executable,'-B',str(T.ENTRY),*args],cwd=T.PROJECT,env=env,capture_output=True,text=True)
    self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr);return json.loads(proc.stdout)
   cli('validate-queue','--queue',str(qp))
   # Recreate successful settlement and new-engine approval through real CLI.
   revision=lambda:json.loads(qp.read_text())['revision']
   cli('claim','--queue',str(qp),'--task-id',L.SETTLE,'--worker','real-cli-fixture','--lease-seconds','180','--expected-revision',str(revision()))
   result=root/'fresh-result.json';result.write_text(json.dumps(BASE['tasks'][L.SETTLE]['result']))
   cli('complete','--queue',str(qp),'--task-id',L.SETTLE,'--result',str(result),'--expected-revision',str(revision()))
   approval=copy.deepcopy(BASE['tasks'][L.BUILD]['approval']);approval.update(binding_revision=revision(),engine_sha256=E.engine_sha256(),issued_at=E.now())
   ap=root/'new-approval.json';ap.write_text(json.dumps(approval))
   cli('approve','--queue',str(qp),'--task-id',L.BUILD,'--approval',str(ap),'--expected-revision',str(revision()))
   cli('claim','--queue',str(qp),'--task-id',L.BUILD,'--worker','real-cli-fixture','--lease-seconds','180','--expected-revision',str(revision()))
   cli('validate-queue','--queue',str(qp))
   current=json.loads(qp.read_text())
   self.assertEqual(current['tasks'][L.BUILD]['status'],'RUNNING')
   self.assertEqual(E._delegated_current_build_records(current),[])
   shape={'schema_version':E.RESULT_SCHEMA,'task_id':L.BUILD,'outcome':'SUCCEEDED',
          'redacted_summary':'Fixture result structure only; no package ZIP exists or was verified by this test.',
          'evidence_refs':['00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/source-repair-plan/V8-EXIT-LABEL-FREEZE.json'],
          'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':True}
   E.validate_result(shape,L.BUILD,current['tasks'][L.BUILD],current)
   illegal=dict(shape,current_build_settlement_receipt={})
   with self.assertRaises(E.QueueError):E.validate_result(illegal,L.BUILD,current['tasks'][L.BUILD],current)
if __name__=='__main__':unittest.main()
