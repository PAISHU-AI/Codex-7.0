"""Record only the exact native Release command; preserve reviewed caller behavior."""
import subprocess,runpy,sys,hashlib,json
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
REPORT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04'
CALLER=REPORT/'release-caller/caller.py'
EXPECTED_CALLER='bb94fb6455d9355209e72f99addd25e71250ef047e8f7967b4aac63df99d09d1'
if hashlib.sha256(CALLER.read_bytes()).hexdigest()!=EXPECTED_CALLER:raise SystemExit('reviewed caller drift')
actual=subprocess.run
outer=['bash',str(PROJECT/'scripts/final_release_check.sh'),'--package','PAISHU-Codex-Current']
def recording(*args,**kwargs):
 argv=args[0] if args else kwargs.get('args')
 result=actual(*args,**kwargs)
 if argv==outer:
  for name in ['stdout','stderr']:
   body=getattr(result,name)
   if not isinstance(body,bytes):raise TypeError('native captured stream must be bytes')
   (REPORT/('VERIFY-RELEASE.ACTUAL.'+name+'.txt')).write_bytes(body)
  (REPORT/'VERIFY-RELEASE-ACTUAL-STREAM-RECEIPT.json').write_text(json.dumps({'argv':argv,'exit_code':result.returncode,'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),'stdout_bytes':len(result.stdout),'stderr_bytes':len(result.stderr),'provenance':'direct exact native subprocess result; no stream replacement'},indent=2)+'\n')
 return result
subprocess.run=recording
sys.argv=[str(CALLER),*sys.argv[1:]]
runpy.run_path(str(CALLER),run_name='__main__')
