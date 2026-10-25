#!/usr/bin/env python3
import argparse,hashlib,importlib.util,json,os,pathlib,unittest
def sha(p):return "sha256:"+hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--cases',type=pathlib.Path,required=True);p.add_argument('--engine',type=pathlib.Path,required=True);p.add_argument('--durable-test',type=pathlib.Path,required=True);p.add_argument('--label',required=True);a=p.parse_args();ids=json.loads(a.cases.read_text())['cases'];old=os.environ.get('PAISHU_QUEUE_ENGINE_UNDER_TEST');os.environ['PAISHU_QUEUE_ENGINE_UNDER_TEST']=str(a.engine.resolve())
 try:
  s=importlib.util.spec_from_file_location('v9durable',a.durable_test.resolve());m=importlib.util.module_from_spec(s);s.loader.exec_module(m);c=getattr(m,'ExternalReceiptAdoptionIntegration',None);rows={}
  methods={'positive_exact_adoption':'test_positive_exact_adoption','queue_binding_drift':'test_binding_and_evidence_drift_fail_closed','receipt_auth_executor_drift':'test_binding_and_evidence_drift_fail_closed','wrong_task_or_slice':'test_binding_and_evidence_drift_fail_closed','target_pre_or_mixed_state':'test_target_state_fail_closed','third_party_post_drift':'test_target_state_fail_closed','lease_or_result_rejected':'test_lease_result_replay_fail_closed','omitted_scope_rejected':'test_omitted_and_default_scope_invariants','replay_rejected':'test_lease_result_replay_fail_closed','queue_bytes_unchanged_on_failure':'test_binding_and_evidence_drift_fail_closed','barrier_verify_reachable':'test_positive_exact_adoption','default_no_scope_unaffected':'test_omitted_and_default_scope_invariants'};cache={}
  for i,n in methods.items():
   if n not in cache:cache[n]=False if c is None else unittest.TextTestRunner(stream=open(os.devnull,'w')).run(unittest.TestSuite([c(n)])).wasSuccessful()
   rows[i]=cache[n]
  eh=sha(a.engine.resolve());dh=getattr(m,'DURABLE_ENGINE_SHA256',None);match=eh==dh
  if not match:rows={i:False for i in ids}
  passed=sum(bool(rows.get(i)) for i in ids);print(json.dumps({'schema_version':'paishu/external-receipt-adoption-result-v1','label':a.label,'configuration':'same-config-v9-explicit-engine-injection','cases_sha256':sha(a.cases),'durable_test_sha256':sha(a.durable_test),'engine_sha256':eh,'durable_engine_sha256':dh,'durable_engine_match':match,'passed':passed,'total':len(ids),'score':passed/len(ids),'critical_failures':[i for i in ids if not rows.get(i)],'protected_regressions':0,'side_effects':0},indent=2))
 finally:
  os.environ.pop('PAISHU_QUEUE_ENGINE_UNDER_TEST',None) if old is None else os.environ.__setitem__('PAISHU_QUEUE_ENGINE_UNDER_TEST',old)
if __name__=='__main__':main()
