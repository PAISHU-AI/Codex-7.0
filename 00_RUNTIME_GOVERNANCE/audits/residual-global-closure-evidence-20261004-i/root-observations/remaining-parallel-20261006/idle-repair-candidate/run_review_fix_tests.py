from pathlib import Path
import subprocess,sys,concurrent.futures,json,hashlib
b=Path(__file__).resolve().parent;t=b/'tests'
keys=['test_idle_final_status','test_idle_self_deployment','test_idle_already_observed','test_expired_completed_inspect']
def run(key):
 argv=[sys.executable,'-B','-m','unittest','discover','-s',str(t),'-p','test_postbuild_resume_expiry_success.py','-k',key,'-v'];p=subprocess.run(argv,capture_output=True,timeout=240);d={'test_filter':key,'argv':argv,'exit_code':p.returncode}
 for n,data in [('stdout',p.stdout),('stderr',p.stderr)]:
  q=b/('REVIEW-FIX-'+key+'.'+n);q.write_bytes(data);d[n+'_path']=str(q);d[n+'_sha256']=hashlib.sha256(data).hexdigest()
 print(json.dumps(d),flush=True);return d
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:results=list(e.map(run,keys))
(b/'REVIEW-FIX-TEST-RECEIPT.json').write_text(json.dumps({'commands':results,'all_passed':all(x['exit_code']==0 for x in results)},indent=2)+'\n')
raise SystemExit(any(x['exit_code'] for x in results))
