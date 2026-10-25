#!/usr/bin/env python3
import importlib.util,json,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
R=load("live_r1_executor",HERE/"exact1_live_successor_executor_r1.py")
V=load("live_old_evaluator",HERE.parent/"evaluate_executor.py")
V.E=R;V.HERE=HERE
OLD_AUTH_SCHEMA="sha256:21b5cbc00a3e3dfbe7563f42c6149b24e32acc9da72b2b591487e1c3c91cee9e"
OLD_EXECUTOR="sha256:cc64badf8d694ea9c7f927b11f18f26f77e94015bf7d34322057239bceac13a9"
FAILED_APPROVAL=HERE.parent/"LIVE-APPLY-APPROVAL.txt"
OLD_TEMPLATE=HERE.parent/"AUTHORIZATION-TEMPLATE.json"
def r1_case(case_id,env):
 if case_id=="old-prestate-binding":
  row=dict(env.authv["bindings"][0]);row["prestate"]=row.pop("pre_sha256");env.authv["bindings"]=[row];env.aw();return V.reject(lambda:R.validate_authorization(env.auth,env.contract,env.receipt),"authorization_binding_order")
 if case_id=="old-schema-hash":
  env.authv["authorization_schema_sha256"]=OLD_AUTH_SCHEMA;env.aw();return V.reject(lambda:R.validate_authorization(env.auth,env.contract,env.receipt),"authorization_binding:authorization_schema_sha256")
 if case_id=="old-template-binding":
  old=json.loads(OLD_TEMPLATE.read_text());env.authv["bindings"]=[old["bindings"][0]];env.aw();return V.reject(lambda:R.validate_authorization(env.auth,env.contract,env.receipt),"authorization_binding_order")
 if case_id=="old-executor-hash":
  env.authv["executor_sha256"]=OLD_EXECUTOR;env.aw();return V.reject(lambda:R.validate_authorization(env.auth,env.contract,env.receipt),"authorization_binding:executor_sha256")
 if case_id=="failed-approval-text":
  V.w(env.approval,FAILED_APPROVAL.read_bytes(),0o600);env.authv["approval_text_sha256"]=V.sha(env.approval.read_bytes());env.aw();return V.reject(lambda:R.validate_authorization(env.auth,env.contract,env.receipt),"approval_text_missing_binding")
 return V.case(case_id,env)
def evaluate():
 cases=json.loads((HERE/"evals/frozen-cases.json").read_text());rows=[]
 for case_class in ("positive","negative","adversarial"):
  for case_id in cases[case_class]:
   try:
    with tempfile.TemporaryDirectory(dir=HERE/"evals",prefix="r1-") as temp:env=V.Env(Path(temp).resolve());evidence=r1_case(case_id,env);R.reset_test()
    rows.append({"id":case_id,"class":case_class,"ok":True,"executed":True,"evidence":evidence})
   except Exception as error:R.reset_test();rows.append({"id":case_id,"class":case_class,"ok":False,"executed":True,"evidence":{"error":type(error).__name__,"message":str(error)[:180]}})
 return {"schema_version":"paishu-skill-governance-agent/exact1-live-successor-r1-evaluation-v1","counts":{key:len(cases[key]) for key in cases},"total":len(rows),"executed":len(rows),"passed":sum(row["ok"] for row in rows),"failed":sum(not row["ok"] for row in rows),"results":rows,"real_live_mutation":False}
if __name__=="__main__":
 result=evaluate();print(json.dumps(result,sort_keys=True,indent=2));raise SystemExit(0 if result["failed"]==0 else 1)
