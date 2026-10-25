"""Sequential required native new-Current gates; halt on first actual nonzero."""
import subprocess,sys,json,time,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
for task in ['VERIFY-RUNTIME-PARITY','VERIFY-PACKAGE-FRESHNESS','VERIFY-PACKAGE-CHECKSUM','VERIFY-RESTORE']:
 argv=[sys.executable,'-B',str(D/'NATIVE-CURRENT-VERIFY.py'),task];start=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=660)
 for k in ['stdout','stderr']:(D/(task+'.native.outer.'+k+'.txt')).write_bytes(getattr(r,k))
 report={'task':task,'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'outer_stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'outer_stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'outer_streams_are_not_business_streams':True}
 (D/(task+'.native.outer.receipt.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
 if r.returncode:raise SystemExit(r.returncode)
