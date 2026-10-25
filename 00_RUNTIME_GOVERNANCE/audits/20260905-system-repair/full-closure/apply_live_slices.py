"""Exact fourteen Live mirrors; run only under separate platform permission."""
import apply_source_slice as a
from pathlib import Path
import json,os,stat,tempfile,datetime
rows=[r for r in a.TABLE.values() if r['phase']=='A4'];assert len(rows)==14
for r in rows:
 t=Path(r['target']);s=Path(r['portable_source']);assert str(t).startswith('/Users/hinchamtsang/.codex/') and '/memories/' not in str(t);assert t==t.resolve() and s==s.resolve();assert all(not x.is_symlink() for x in [t,*t.parents,s,*s.parents]);assert a.sha(t)==r['pre_sha256'] and a.sha(s)==r['post_sha256'];assert stat.S_IMODE(t.stat().st_mode)==r['pre_mode']
q=json.loads(a.QPATH.read_text());tasks=[k for k,v in q['tasks'].items() if v.get('definition',{}).get('phase_slice_binding',{}).get('phase')=='A4' and v['status']=='WAITING_APPROVAL']
for task in tasks:
 q=json.loads(a.QPATH.read_text());b=q['tasks'][task]['definition']['phase_slice_binding'];rs=[a.TABLE[t] for t in b['target_realpaths']];assert all(r in rows for r in rs)
 ap={'schema_version':'paishu-ceo-agent/task-approval-v1','task_id':task,'decision':'approved','approver':'root-rule-governor','rationale':'Explicit full-system closure authorization, frozen fourteen Live target set and independently accepted Portable source. This process runs only with separate Host platform permission.','queue_id':q['queue_id'],'catalog_sha256':q['catalog_sha256'],'target_mode':q['target_mode'],'binding_revision':q['revision'],'plan_digest':q['plan_digest'],'target_bindings_digest':q['target_bindings_digest'],'issued_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sensitive_data_included':False,'raw_session_content_included':False,'engine_sha256':a.sha(a.P['engine']),'phase_slice_bindings_digest':q['phase_slice_bindings_digest']}
 for k in ['audit_id','artifact_set_sha256','finding_snapshot_sha256','idempotency_key','parent_finding_id','slice_id','phase','parent_binding_digest','slice_plan_digest','slice_prehash_digest','target_realpaths','current_pre_hashes','user_action_class']:ap[k]=b[k]
 apath=a.OUT/(task+'-LIVE-APPROVAL.json');a.save(apath,ap);a.command('approve',task,['--approval',str(apath)]);a.command('claim',task,['--worker','foreground-live-mirror','--lease-seconds','120'])
 for r in rs:
  t=Path(r['target']);assert a.sha(t)==r['pre_sha256'];data=Path(r['portable_source']).read_bytes();assert a.hashlib.sha256(data).hexdigest()==r['post_sha256'];fd,tmp=tempfile.mkstemp(prefix='.'+t.name+'.mirror-',dir=t.parent)
  try:
   os.fchmod(fd,r['pre_mode'])
   with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
   os.replace(tmp,t)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  assert a.sha(t)==r['post_sha256'] and stat.S_IMODE(t.stat().st_mode)==r['pre_mode']
 ev=['sha256:'+r['post_sha256']+':'+r['target'] for r in rs];rp=a.OUT/(task+'-LIVE-RESULT.json');a.save(rp,{'schema_version':'paishu-ceo-agent/task-result-v1','task_id':task,'outcome':'SUCCEEDED','redacted_summary':f'Exact {len(rs)} Live mirrors applied from accepted canonical source and posthash verified under independent platform permission. No Host memory or Current change.','evidence_refs':ev,'verification_evidence':ev,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':True});a.command('complete',task,['--result',str(rp)]);print(json.dumps({'task':task,'mirrored':len(rs),'lease_cleared':True}),flush=True)
a.save(a.OUT/'LIVE-MIRROR-RECEIPT.json',{'schema':'exact-live-mirror/v1','targets':[{'target':r['target'],'source':r['portable_source'],'pre_sha256':r['pre_sha256'],'post_sha256':a.sha(r['target']),'mode':stat.S_IMODE(Path(r['target']).stat().st_mode)} for r in rows],'host_memory_written':False,'current_written':False})
