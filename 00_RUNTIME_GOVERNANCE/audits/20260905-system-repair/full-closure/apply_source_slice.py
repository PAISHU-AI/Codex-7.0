"""Exact approved A3 source-copy orchestrator for this foreground transaction."""
from pathlib import Path
import json,hashlib,stat,datetime,subprocess,sys,os,tempfile
OUT=Path(__file__).resolve().parent
P=json.loads((OUT/'FROZEN-PLAN.json').read_text());QPATH=Path(P['queue_path']);ROOT=QPATH.parents[2]
TABLE={r['target']:r for r in json.loads((OUT/'EXACT-TARGETS.json').read_text())['targets']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def save(path,value):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def command(op,task,extra=()):
 q=json.loads(QPATH.read_text());r=subprocess.run([sys.executable,'-B',P['engine'],op,'--queue',str(QPATH),'--task-id',task,'--expected-revision',str(q['revision']),*extra],text=True,capture_output=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 return json.loads(QPATH.read_text())
def apply(task,tests):
 q=json.loads(QPATH.read_text());record=q['tasks'][task];binding=record['definition']['phase_slice_binding'];assert binding['phase']=='A3' and record['status']=='WAITING_APPROVAL'
 rows=[TABLE[t] for t in binding['target_realpaths']];assert all(r['candidate'] and r['recipe']=='exact-candidate-bytes' for r in rows)
 for r in rows:
  t=Path(r['target']);c=Path(r['candidate']);assert t.is_relative_to(ROOT) and t==t.resolve() and c==c.resolve();assert all(not x.is_symlink() for x in [t,*t.parents,c,*c.parents]);assert sha(t)==r['pre_sha256'] and sha(c)==r['post_sha256'];assert stat.S_IMODE(t.stat().st_mode)==r['pre_mode']
 scope={k:False for k in ['portable_only','live','memory','current','delete','install','sync','queue_mutation','remediation_apply','post_audit_generator']};scope['portable_only']=True
 plan={'schema_version':'paishu-ceo-agent/a3-plan-authorization-bundle-v1','operation':'apply-exact-reviewed-source-slice','action_class':'A3','plan_digest':'','queue_binding':{'queue_id':q['queue_id'],'queue_path':str(QPATH),'queue_revision':q['revision'],'queue_sha256':sha(QPATH),'catalog_sha256':q['catalog_sha256'],'queue_plan_digest':q['plan_digest'],'queue_target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest']},'scope':scope,'targets':[{'realpath':r['target'],'pre_sha256':r['pre_sha256'],'pre_mode':r['pre_mode'],'target_parent_directory':None} for r in rows],'implementation':['Only these independently accepted exact candidate hashes; preserve source target mode.',*[r['target']+' <- '+r['candidate']+' @ '+r['post_sha256'] for r in rows]],'verification':['Verify every exact posthash and original mode.',*tests]}
 plan['plan_digest']=hashlib.sha256(canonical({k:v for k,v in plan.items() if k!='plan_digest'})).hexdigest();auth={'status':'approved','decision':'approved','reason':'User full-system closure authorization and Root independent acceptance of these exact final source candidates.','plan_digest':plan['plan_digest'],'authorization_digest':''};auth['authorization_digest']=hashlib.sha256(canonical({k:v for k,v in auth.items() if k!='authorization_digest'})).hexdigest();bp=OUT/(task+'-PLAN-BUNDLE.json');save(bp,{'schema_version':plan['schema_version'],'plan':plan,'authorization':auth})
 ap={'schema_version':'paishu-ceo-agent/task-approval-v1','task_id':task,'decision':'approved','approver':'root-rule-governor','rationale':'Apply this exact reviewed local source slice under continuing explicit user authorization; independent platform permission remains required.','queue_id':q['queue_id'],'catalog_sha256':q['catalog_sha256'],'target_mode':q['target_mode'],'binding_revision':q['revision'],'plan_digest':q['plan_digest'],'target_bindings_digest':q['target_bindings_digest'],'issued_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sensitive_data_included':False,'raw_session_content_included':False,'engine_sha256':sha(P['engine']),'phase_slice_bindings_digest':q['phase_slice_bindings_digest'],'plan_authorization_bundle_path':str(bp),'plan_authorization_bundle_sha256':sha(bp)}
 for k in ['audit_id','artifact_set_sha256','finding_snapshot_sha256','idempotency_key','parent_finding_id','slice_id','phase','parent_binding_digest','slice_plan_digest','slice_prehash_digest','target_realpaths','current_pre_hashes','user_action_class']:ap[k]=binding[k]
 apath=OUT/(task+'-APPROVAL.json');save(apath,ap);command('approve',task,['--approval',str(apath)]);command('claim',task,['--worker','foreground-source-executor','--lease-seconds','180'])
 for r in rows:
  t=Path(r['target']);assert sha(t)==r['pre_sha256'];data=Path(r['candidate']).read_bytes();assert hashlib.sha256(data).hexdigest()==r['post_sha256'];fd,tmp=tempfile.mkstemp(prefix='.'+t.name+'.source-',dir=t.parent)
  try:
   os.fchmod(fd,r['pre_mode'])
   with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
   os.replace(tmp,t)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  assert sha(t)==r['post_sha256'] and stat.S_IMODE(t.stat().st_mode)==r['pre_mode']
 evidence=['post-sha256:'+r['target']+':'+r['post_sha256'] for r in rows]
 current=json.loads(QPATH.read_text());claim=current['tasks'][task]['lease']['a3_no_overwrite_claim']
 post_receipt={'schema_version':'paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1','queue_id':current['queue_id'],'task_id':task,'approval_bundle_sha256':claim['approval_bundle_sha256'],'prehash_digest':claim['prehash_digest'],'lease_token_sha256':claim['lease_token_sha256'],'post_hashes':{r['target']:r['post_sha256'] for r in rows}}
 rp=OUT/(task+'-RESULT.json');save(rp,{'schema_version':'paishu-ceo-agent/task-result-v1','task_id':task,'outcome':'SUCCEEDED','redacted_summary':f'Applied and byte-verified {len(rows)} exact independently accepted source files with preserved modes. Subsequent focused and post-audit validation remains a separate gate. No Live, Current or Host memory change.','evidence_refs':evidence,'verification_evidence':evidence,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':True,'a3_no_overwrite_post_hash_receipt':post_receipt});command('complete',task,['--result',str(rp)])
 print(json.dumps({'task':task,'applied':len(rows),'status':'SUCCEEDED','lease_cleared':True}),flush=True)
 for pattern in tests:
  result=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(ROOT/'tests'),'-p',pattern],capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=120)
  log=OUT/(task+'-'+pattern+'.txt');log.write_text(result.stdout+result.stderr)
  if result.returncode:raise RuntimeError('Focused validation failed outside source lease: '+str(log))
if __name__=='__main__':apply(sys.argv[1],sys.argv[2:])
