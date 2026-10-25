import runpy,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'NATIVE-TRUSTED-V8.py'));e=n['engine'];q=n['queue']();tid=sys.argv[1];outcome=sys.argv[2];summary=sys.argv[3];refs=sys.argv[4:];assert refs
for ref in refs:assert (n['PROJECT']/ref).is_file()
q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision']);v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':outcome,'redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};
if tid.endswith('-ITERATION-ROUTE'):v['iteration_route']='knowledge-only'
p=HERE/(tid+'.json');p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');q=e.complete_task(n['QUEUE'],tid,p,q['revision']);print(json.dumps({'revision':q['revision'],'task_id':tid,'status':q['tasks'][tid]['status'],'stage':q['current_stage']}))
