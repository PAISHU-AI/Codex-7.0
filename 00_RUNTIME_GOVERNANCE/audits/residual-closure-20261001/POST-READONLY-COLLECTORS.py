"""Fresh post observations, no native claims; registered readonly scripts only."""
import runpy,subprocess,json,hashlib,concurrent.futures,os
from pathlib import Path
HERE=Path(__file__).resolve().parent;n=runpy.run_path(str(HERE/'NATIVE-DRIVER.py'));P=n['PROJECT'];scope=runpy.run_path(str(HERE/'MEMORY-CANONICAL-CHILD-ENV.py'))
rows=[('POST-CANONICAL-MEMORY',['node',str(scope['SCRIPT'])]),('POST-PROJECT-EVIDENCE',['python3','-B','scripts/audit_project_memory_evidence.py']),('POST-SOURCE-REVIEW',['python3','scripts/generate_skill_source_review.py','--check']),('POST-PACKAGE-FRESHNESS',['python3','-B','scripts/audit_asset_pack_freshness.py','--package','PAISHU-Codex-Current'])]
def run(row):
 label,argv=row;env=scope['child_environment'](argv,os.environ);done=subprocess.run(argv,cwd=P,env=env,capture_output=True,timeout=180)
 for s in ('stdout','stderr'):(HERE/(label+'.'+s+'.txt')).write_bytes(getattr(done,s))
 receipt={'label':label,'argv':argv,'exit_code':done.returncode,'stdout_sha256':hashlib.sha256(done.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(done.stderr).hexdigest(),'stdout_bytes':len(done.stdout),'stderr_bytes':len(done.stderr),'effective_CODEX_HOME':env.get('CODEX_HOME'),'registered_read_only':True,'native_claims':0,'Source_Current_Host_writes':0};p=HERE/(label+'.json');p.write_text(json.dumps(receipt,indent=2)+'\n');return receipt
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for v in pool.map(run,rows):print(v['label'],v['exit_code'],flush=True)
