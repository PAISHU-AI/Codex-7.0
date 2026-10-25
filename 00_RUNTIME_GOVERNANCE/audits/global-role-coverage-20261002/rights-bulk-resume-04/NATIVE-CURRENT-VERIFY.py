import runpy,subprocess,json,os,sys
n=runpy.run_path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04/NATIVE-TRUSTED-V8.py');e=n['engine'];task=sys.argv[1];r=n['REPORT'];orig=subprocess.run
outer_evidence=n['queue']()['tasks'][task].get('command_evidence') or {}
expected_outer=outer_evidence.get('argv') or e.handler_argv(n['queue'](),task,n['QUEUE'])
ROOT_FIELDS=('PAISHU_CURRENT_PROFILE_PROJECT','PAISHU_CURRENT_PROFILE_QUEUE_ID','PAISHU_CURRENT_PROFILE_ENVELOPE','PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256')
def capture(*args,**kwargs):
 argv=args[0] if args else kwargs.get('args')
 if task=='VERIFY-RESTORE':
  expected=['bash',str(n['PROJECT']/'scripts/verify_restored_runtime.sh')]
  retry_argv=['bash',str(n['PROJECT']/'scripts/restore_on_new_mac.sh'),'--dry-run']
  if argv not in [expected,retry_argv]:return orig(*args,**kwargs)
  env=dict(os.environ);removed=[*ROOT_FIELDS,'CODEX_HOME','PAISHU_CURRENT_PROFILE_QUEUE','PAISHU_R16_GUARD_ACTIVE']
  for key in removed:env.pop(key,None)
  settlement=n['queue']()['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement'];e.validate_fresh_memory_settlement(settlement,'SUCCEEDED');env['PAISHU_PACKAGE_SOURCE_SHA256']=settlement['profile_binding']['source_manifest_sha256'];env['PAISHU_RIGHTS_SELECTION']=str(n['REPORT']/'final-source-selection/FINAL-SOURCE-SELECTION-POLICY.json');env['PAISHU_RIGHTS_SELECTION_SHA256']='d3d417ab3eec87dac2358c9e2dfead0b978b291532a31dd59a5132742aad09c1';env['PAISHU_RIGHTS_SELECTION_SCOPE']='current-internal-only';kwargs['env']=env;(r/'RESTORE-ACTUAL-CHILD-ENVIRONMENT-POLICY.json').write_text(json.dumps({'argv':argv,'removed_keys':removed,'source_manifest_sha256':env['PAISHU_PACKAGE_SOURCE_SHA256'],'source_manifest_authority':'Actual workspace raw Source SHA taken from validated new138f646a/d3d417 settlement, not ZIP projected hash; Root independently accepts actual Source selection and package projection' ,'native_budget_seconds':600,'R16_outer_stub':False,'native_Root_context_retained_in_parent':True},indent=2)+'\n')
 done=orig(*args,**kwargs)
 if expected_outer is not None and argv!=expected_outer:return done
 if task=='VERIFY-RESTORE' and argv!=['bash',str(n['PROJECT']/'scripts/verify_restored_runtime.sh')]:return done
 if isinstance(done.stdout,bytes):(r/(task+'.stdout.txt')).write_bytes(done.stdout)
 if isinstance(done.stderr,bytes):(r/(task+'.stderr.txt')).write_bytes(done.stderr)
 return done
subprocess.run=capture;q=n['queue']();
if task=='VERIFY-RESTORE' and q['tasks'][task]['status']=='FAILED':
 q=e.retry_restore_task(n['QUEUE'],q['revision'])
 (r/'RESTORE-NATIVE-RETRY-PREFLIGHT-RECEIPT.json').write_text(json.dumps({'revision':q['revision'],'record':q['tasks'][task]},indent=2)+'\n')
out=e.execute_task(n['QUEUE'],task,q['revision']);record=out['tasks'][task];(r/(task+'.json')).write_text(json.dumps({'revision':out['revision'],'task_id':task,'status':record['status'],'result':record['result'],'command_evidence':record.get('command_evidence')},indent=2)+'\n');print(json.dumps({'revision':out['revision'],'task_id':task,'status':record['status'],'command_evidence':record.get('command_evidence')}))
