from pathlib import Path
import concurrent.futures,hashlib,json,re,subprocess,sys
root=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');stage=Path('/private/tmp/paishu-cto-expiry-success-20261006')
out=root/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/remaining-parallel-20261006/cto'
modules=['test_postbuild_resume_expiry_success.py','test_postbuild_resume.py','test_postbuild_resume_native.py','test_postbuild_caller_dependency_repair.py','test_postbuild_release_source_applicability_repair.py']
def run(name):
 argv=[sys.executable,'-B',str(stage/'tests'/name)]
 p=subprocess.run(argv,capture_output=True,timeout=90)
 for suffix,data in [('stdout',p.stdout),('stderr',p.stderr)]: (out/(name+'.'+suffix)).write_bytes(data)
 text=p.stderr.decode();m=re.search(r'Ran (\d+) tests?',text)
 return {'argv':argv,'exit_code':p.returncode,'tests':int(m[1]) if m else None,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest(),'stdout_path':str(out/(name+'.stdout')),'stderr_path':str(out/(name+'.stderr')),'cli_subprocesses':[json.loads(line.split('=',1)[1]) for line in p.stdout.decode().splitlines() if line.startswith('CLI_SUBPROCESS_RECEIPT=')]}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:rows=list(ex.map(run,modules))
receipt={'agent':'paishu-cto-agent','scope':'6 Source candidate modules plus one candidate regression test','source_mutation':False,'live_mutation':False,'production_queue_mutation':False,'memory_mutation':False,'host_db_read':False,'commands':rows,'tests_total':sum(r['tests'] or 0 for r in rows),'all_commands_exit_zero':all(r['exit_code']==0 for r in rows),'fixture_boundary':'Source/metadata transports synthetic; SDK engine, allowlist, preflight, CAS, CLI and subprocesses actual candidate','red_baseline':{'tool_chunk':'d47f08','tests':6,'exit_code':1,'errors':6,'reason':'new readonly/renewal APIs absent before implementation'},'corrected_harness_failures':['legacy release stage dependency final_release_check.sh absent; exact dependency copied without source edit','manual migration-only unittest filter included inherited None test; final runner filters callable methods','isolated Python executable symlink spelling differed from producing argv; fixture binds same resolved executable; production byte-exact argv guard unchanged'],'draft_prepare_smoke':{'exit_code':0,'tests':1,'tool_chunk':'245f7a','status':'unapproved drafts only; Queue unchanged'},'trace_guard':{'B0':'PLAN target prehashes','B1':'candidate posthashes to be supplied in APPLY-MAP','B2':'no-op','preserved':['fixed six task IDs and handler argv','old native tasks/events/failure','two failed history limit','raw Memory false and actor unknown','fresh Root, source, live, Current and engine pins','no Source Live Current Queue HostDB write by Owner'],'independent_acceptance':'pending Primary'}}
(out/'TEST-RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
for row in rows:print(row['argv'][-1],row['exit_code'],row['tests'])
print('total',receipt['tests_total'],'all_zero',receipt['all_commands_exit_zero'])
raise SystemExit(not receipt['all_commands_exit_zero'])
