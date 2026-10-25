"""Candidate only: execute after exact Root A2 and independent platform permission.
No Source change; records current task once, queries only its exact redacted row,
without replay. New completed-run observation; historical Queue tasks are not updated.
"""
import argparse,sys,json,pathlib,hashlib,stat,importlib.util
sys.dont_write_bytecode=True
DB=pathlib.Path('/Users/hinchamtsang/.codex/agent-state/paishu-ceo-agent/repetition.sqlite3')
SOURCE=pathlib.Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py')
SOURCE_SHA='07ccc02c51eeb6f303a799f224109077df120920c4cd55030d434739e9a61e25'
DB_SHA='2b1011b4d164c1f78cc5f5038b59d49a419a49c2031220b9d3a2616b2abc2426'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for chunk in iter(lambda:stream.read(65536),b''):h.update(chunk)
 return h.hexdigest()
def require(condition,message):
 if not condition:raise RuntimeError(message)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--plan',required=True);ap.add_argument('--approval',required=True);ap.add_argument('--fingerprint',required=True)
 args=ap.parse_args();planpath=pathlib.Path(args.plan);approvalpath=pathlib.Path(args.approval);fingerpath=pathlib.Path(args.fingerprint)
 for p in [planpath,approvalpath,fingerpath]:require(p.is_absolute() and p.is_file() and not p.is_symlink(),'exact absolute regular input required')
 require(stat.S_IMODE(approvalpath.stat().st_mode)==0o600,'approval mode drift')
 plan=json.loads(planpath.read_text());approval=json.loads(approvalpath.read_text())
 require(plan['execution_ready'] is True,'Root final plan not ready')
 require(approval.get('action_class')=='A2' and approval.get('operation')=='record-bounded-current-task-repetition' and approval.get('approved') is True,'exact Root A2 approval missing')
 require(approval.get('plan_sha256')==digest(planpath),'approval plan drift')
 require(approval.get('candidate_script_sha256')==digest(pathlib.Path(__file__).resolve()),'candidate script drift')
 targets=[str(DB)]+[str(DB)+ext for ext in ['-journal','-wal','-shm']]
 require(plan['exact_write_targets']==targets and approval.get('exact_write_targets')==targets,'target drift')
 require(plan['source_script_sha256']==SOURCE_SHA and digest(SOURCE)==SOURCE_SHA,'Source script drift')
 before=DB.lstat();require(stat.S_ISREG(before.st_mode) and stat.S_IMODE(before.st_mode)==0o600,'DB type/mode drift')
 expected=plan['database_prestate']
 actual={'device':before.st_dev,'inode':before.st_ino,'mtime_ns':before.st_mtime_ns,'ctime_ns':before.st_ctime_ns,'size':before.st_size}
 require(all(actual[k]==expected[k] for k in actual),'DB stat drift')
 require(expected['sha256']==DB_SHA and digest(DB)==DB_SHA,'DB hash drift')
 for ext in ['-journal','-wal','-shm']:
  side=pathlib.Path(str(DB)+ext);require(not side.exists() and not side.is_symlink(),'sidecar prestate drift')
 receipt=plan['root_finished_acceptance_receipt'];rootpath=pathlib.Path(receipt['path'])
 require(rootpath.is_absolute() and rootpath.is_file() and not rootpath.is_symlink(),'Root accepted receipt missing')
 require(receipt['status']=='accepted' and digest(rootpath)==receipt['sha256'],'Root acceptance receipt drift')
 require(plan['final_fingerprint_sha256']==digest(fingerpath),'fingerprint drift')
 for watch in plan['protected_readset']:
  require(digest(pathlib.Path(watch['path']))==watch['sha256'],'protected file drift')
 spec=importlib.util.spec_from_file_location('pinned_repetition_record',SOURCE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 fp=m.validate_fingerprint(json.loads(fingerpath.read_text()))
 require(fp['event_id']==plan['new_event_id'] and fp['run_id']==plan['new_run_id'],'new event/run drift')
 require(fp['source_ref_hash']=='sha256:'+receipt['sha256'],'source reference must bind real Root acceptance')
 for k,v in plan['fingerprint_fields'].items():
  if k!='source_ref_hash':require(fp[k]==v,'fingerprint field drift: '+k)
 columns='event_id,run_id,observed_at,signature,goal_class,output_type,workflow_steps_json,owner_capabilities_json,validation_status,failure_category,source_ref_hash,sensitive_data_included'
 def exact_rows():
  c=m.connect_existing(DB,query_only=True)
  try:return c.execute('SELECT '+columns+' FROM observations WHERE event_id = ?',(fp['event_id'],)).fetchall()
  finally:c.close()
 # Query only the exact new event. No enumeration or unrelated private rows.
 require(exact_rows()==[],'new event already exists; current DB binding invalid')
 sig=m.record_fingerprint(DB,fp)
 expectedrow=(fp['event_id'],fp['run_id'],fp['observed_at'],sig,fp['goal_class'],fp['output_type'],json.dumps(fp['workflow_steps'],separators=(',',':')),json.dumps(fp['owner_capabilities'],separators=(',',':')),fp['validation_status'],fp['failure_category'],fp['source_ref_hash'],0)
 require(exact_rows()==[expectedrow],'first record exact verification failed; stop without cleanup')
 for watch in plan['protected_readset']:
  require(digest(pathlib.Path(watch['path']))==watch['sha256'],'protected file post drift')
 require(stat.S_IMODE(DB.lstat().st_mode)==0o600,'DB post mode drift')
 print(json.dumps({'ok':True,'recorded':1,'record_calls':1,'duplicate_test_performed':False,'exact_row_count':1,'source_idempotent_noop':False,'database_post_sha256':digest(DB),'Source_Live_Current_Queue_Memory_write':False,'raw_rows_retained':False}))
if __name__=='__main__':
 try:main()
 except Exception as exc:
  print(json.dumps({'ok':False,'error':str(exc),'record_outcome_may_be_uncertain':'inspect exact redacted event under Root authority before retry; no rollback/delete'}),file=sys.stderr);raise SystemExit(1)
