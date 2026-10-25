from pathlib import Path
import importlib.util,copy,hashlib,json
p=Path(__file__).with_name('G07-OLD192-HISTORICAL-TERMINAL-CONTEXT.py');spec=importlib.util.spec_from_file_location('g07_check_context',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);e,old,proof=m.load_context();e.validate_queue_termination_source(old,m.OLD)
post=copy.deepcopy(old);e._termination_marker(post,m.OLD,m.OLD_SHA,disposition='superseded',reason_code='approved-supersede',authorization_sha256='1'*64,approval_evidence_sha256='2'*64,preserved_successful_result_hashes=e.successful_result_hashes(old));e.validate_queue_termination_source(post,m.OLD)
neg=[]
for label,change in [('task-approval-tamper',lambda q:q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval'].__setitem__('decision','rejected')),('different-run',lambda q:q.__setitem__('run_id','run-other')),('new-claim-state',lambda q:q['tasks']['VERIFY-RELEASE'].__setitem__('status','RUNNING')),('plan-drift',lambda q:q.__setitem__('plan_digest','0'*64)),('historical-argv-tamper',lambda q:q['tasks']['VERIFY-RUNTIME-PARITY']['command_evidence']['argv'].append('--unsafe')),('different-revision',lambda q:q.__setitem__('revision',191)),('post-audit-binding-drift',lambda q:q['post_audit_lineage'].__setitem__('audit_id','audit-other'))]:
 q=copy.deepcopy(old);change(q)
 try:e.validate_queue_termination_source(q,m.OLD)
 except Exception as x:neg.append({'case':label,'rejected':True,'error_type':type(x).__name__})
 else:raise AssertionError(label+' accepted')
for label,call in [('non-old-path',lambda:e.handler_argv(old,'VERIFY-RELEASE',m.B/'not-old.json')),('normal-dispatch',lambda:e.execute_task(m.OLD,'VERIFY-RELEASE',192)),('claim',lambda:e.claim_task(m.OLD,'VERIFY-RELEASE','fake',60,192)),('approval',lambda:e.approve_task(m.OLD,'VERIFY-RELEASE',m.PROOF,192))]:
 try:call()
 except Exception as x:neg.append({'case':label,'rejected':True,'error_type':type(x).__name__})
 else:raise AssertionError(label+' accepted')
assert hashlib.sha256(m.OLD.read_bytes()).hexdigest()==m.OLD_SHA
v={'old192_historical_native_validation':True,'in_memory_stock193_termination_shape_valid':True,'negative_cases':neg,'proof':proof,'old_actual_Root_acceptance_pinned':'07ab5d7df9f15cc8b857a6c2744361fbc2aa48023abcfe4856ff9af88fed7ff8','not_proven':['Current fresh after Snapshot change','actual production supersede','actual new successor yet'],'production_Queue_Source_Live_Current_Host_writes':False,'caller_sha256':hashlib.sha256(p.read_bytes()).hexdigest()};o=m.B/'G07-HISTORICAL-CONTEXT-FOCUSED-TESTS.json';o.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'positive':2,'negative':len(neg),'receipt_sha256':hashlib.sha256(o.read_bytes()).hexdigest(),'caller_sha256':v['caller_sha256']}))
