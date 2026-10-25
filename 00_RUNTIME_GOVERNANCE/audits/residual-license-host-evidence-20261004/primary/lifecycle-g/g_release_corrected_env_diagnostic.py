"""Independent readonly diagnosis; never native retry or Queue mutation."""
import os,sys,json,hashlib,subprocess,time
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/lifecycle-g';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-residual-license-host-successor-g.json';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(Q);base=[sys.executable,'-B',str(P/'scripts/generate_skill_source_review.py'),'--check'];policy=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/root-observations/ROOT-G-BOUND-CURRENT-SOURCE-POLICY.json';env=dict(os.environ);records=[]
def run(name,argv,e,timeout):
 start=time.monotonic();r=subprocess.run(argv,cwd=P,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
 for ext,data in [('stdout',r.stdout),('stderr',r.stderr)]:
  f=O/(name+'.'+ext);assert not f.exists();f.write_bytes(data)
 v={'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'queue_sha256_after':sha(Q)};(O/(name+'-RECEIPT.json')).write_text(json.dumps(v,indent=2)+'\n');print(name,json.dumps(v),flush=True);return r
r=run('G-RELEASE-SELECTION-DEFAULT',base,env,60);assert r.returncode==1
r=run('G-RELEASE-SELECTION-INTERNAL',base+['--internal-current-selection',str(policy),'--internal-current-selection-sha256','a802bef38ee7f8726b395872344983fd73a90a4f46dd6c2eb1c9222a28dd7d63'],env,60);assert r.returncode==0
corrected=dict(env);corrected.update(PAISHU_RIGHTS_SELECTION=str(policy),PAISHU_RIGHTS_SELECTION_SHA256='a802bef38ee7f8726b395872344983fd73a90a4f46dd6c2eb1c9222a28dd7d63',PAISHU_RIGHTS_SELECTION_SCOPE='current-internal-only')
r=run('G-RELEASE-CORRECTED-ENV',['bash',str(P/'scripts/final_release_check.sh'),'--package','PAISHU-Codex-Current'],corrected,600)
assert sha(Q)==before
q=json.loads(Q.read_text());assert q['revision']==188 and q['tasks']['VERIFY-RELEASE']['status']=='FAILED' and q['tasks']['VERIFY-RELEASE']['attempts']==1 and q['tasks']['VERIFY-RELEASE']['definition']['max_attempts']==1
f=O/'G-RELEASE-CORRECTED-ENV-FINAL-DIAGNOSTIC-RECEIPT.json';f.write_text(json.dumps({'corrected_three_environment_keys':{k:corrected[k] for k in ['PAISHU_RIGHTS_SELECTION','PAISHU_RIGHTS_SELECTION_SHA256','PAISHU_RIGHTS_SELECTION_SCOPE']},'actual_readonly_release_exit_code':r.returncode,'queue_before_after_sha256':before,'native_retry':False,'native_release_remains_failed_1_of_1':True,'Source_Live_Current_HostMemory_mutation':False},indent=2)+'\n');print('diagnostic_receipt_sha256',sha(f),flush=True)
