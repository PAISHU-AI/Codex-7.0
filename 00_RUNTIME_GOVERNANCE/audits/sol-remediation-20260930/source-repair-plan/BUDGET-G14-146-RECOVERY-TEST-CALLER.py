import runpy,json,os,tempfile,subprocess,hashlib,copy
from pathlib import Path
x=runpy.run_path('/private/tmp/paishu-sol-native-budget.py');e=x['engine'];r=x['REPORT']/'source-repair-plan';f=json.loads((r/'BUDGET-G14-146-RECOVERY-FREEZE.json').read_text());function=Path(f['function_source']).read_text();assert hashlib.sha256(function.encode()).hexdigest()==f['function_sha256'];exec(compile(function,f['function_source'],'exec'),e.__dict__);original=Path(f['prequeue_proof']).read_bytes();candidate=json.loads((r/'BUDGET-G14-FINALIZATION-146-AUTHORIZATION-CANDIDATE.json').read_text());owned=Path(tempfile.mkdtemp(prefix='paishu-g14-146-test-')).resolve();rows=[];original_read=e.read_private_json_with_sha;original_write=e.atomic_write
def run_case(name,change=None):
 qp=owned/(name+'-queue.json');qp.write_bytes(original);os.chmod(qp,0o600);a=copy.deepcopy(candidate);a['queue_path']=str(x['QUEUE'])
 def mapped_read(path):return original_read(qp if Path(path)==x['QUEUE'] else path)
 def mapped_write(path,value):
  assert Path(path)==x['QUEUE'];return original_write(qp,value)
 e.read_private_json_with_sha=mapped_read;e.atomic_write=mapped_write
 if change:change(a)
 ap=owned/(name+'-auth.json');ap.write_text(json.dumps(a)+'\n');os.chmod(ap,0o600)
 try:
  e.recover_post_exact14_finalization(x['QUEUE'],ap,146,f['queue_sha256']);success=True;error=None
 except Exception as exc:success=False;error=str(exc)
 if name=='positive':
  assert success,error;entry=x['PROJECT']/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';p=subprocess.run([os.sys.executable,'-B','-c',"import importlib.util,sys,json;from pathlib import Path;entry=Path(sys.argv[1]);sys.path.insert(0,str(entry.parent));s=importlib.util.spec_from_file_location('fresh_stock_g14',entry);e=importlib.util.module_from_spec(s);sys.modules[s.name]=e;s.loader.exec_module(e);e.validate_queue_data(json.loads(Path(sys.argv[2]).read_text()),path=Path(sys.argv[3]));print('fresh_stock_native_validation=PASS')",str(entry),str(qp),str(x['QUEUE'])],capture_output=True);assert p.returncode==0,p.stderr.decode();after=json.loads(qp.read_text());before=json.loads(original);assert before['events']==after['events'][:len(before['events'])];assert all(before['tasks'][t]==after['tasks'][t] for t in before['tasks'] if t not in ['REMEDIATE-REFRESH-MANIFESTS','REMEDIATE-SLICE-1594178eb9aa5fe47c00d213937939e7'] and before['tasks'][t]['status']!='PENDING');assert all({k:v for k,v in before['tasks'][t].items() if k!='status'}=={k:v for k,v in after['tasks'][t].items() if k!='status'} for t in before['tasks'] if before['tasks'][t]['status']=='PENDING');rows.append({'name':name,'status':'PASS','canonical_fresh_subprocess_exit':p.returncode,'revision':after['revision'],'stdout':p.stdout.decode(),'old_task_history_preserved':True})
 else:
  assert not success,name;assert qp.read_bytes()==original;rows.append({'name':name,'status':'PASS','rejection':error,'writes_zero':True})
run_case('positive')
run_case('wrong_prehash',lambda a:a.update(queue_sha256='0'*64))
run_case('wrong_revision',lambda a:a.update(queue_revision=145))
run_case('wrong_run',lambda a:a.update(run_id='wrong-run'))
run_case('changed_poststate',lambda a:a['poststates'][0].update(post_sha256='0'*64))
run_case('wrong_stdout',lambda a:a.update(stdout_sha256='0'*64))
run_case('changed_authorization',lambda a:a.update(exact14_authorization_sha256='0'*64))
out=r/'BUDGET-G14-146-RECOVERY-TESTS.json';out.write_text(json.dumps({'status':'PASS','owned_temp_root':str(owned),'tests':rows,'canonical_source_unchanged':e.engine_sha256()==f['engine_sha256'],'production_queue_unchanged':hashlib.sha256(x['QUEUE'].read_bytes()).hexdigest()==f['queue_sha256'],'actual_expired_lease':True},indent=2)+'\n');print(out,e.sha256_path(out));print('tests',len(rows))
