"""Only exact approved completed-run SDK record; retain all first-attempt stdio."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
O=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/native-k/completed-run-record')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--approval',type=Path,required=True);a.add_argument('--approval-sha256',required=True);v=a.parse_args()
w=O/'record_completed_run_observation.py';plan=O/'EXACT-PLAN.json';fp=O/'FINGERPRINT.json'
assert sha(w)=='d595c2fe876a60dc51e75b2ea60640c0402ef8bd1a27c14f2eded9946422814d'
assert sha(plan)=='ac689110bae6a82807dc4b5bb82702b8046e5be023d7464c25076efab2771f61'
assert sha(fp)=='91c028d1f5ab88a2f3418e39eaee7da7cd20cec1db06ee2e90a145c44eb5e147'
assert v.approval.is_absolute() and sha(v.approval)==v.approval_sha256
out=O/'ACTUAL.stdout';err=O/'ACTUAL.stderr';receipt=O/'ACTUAL-EXECUTION-RECEIPT.json';assert all(not p.exists() for p in [out,err,receipt])
argv=['/opt/homebrew/bin/python3','-I','-B','-S',str(w),'--plan',str(plan),'--approval',str(v.approval),'--fingerprint',str(fp)]
start=time.monotonic();r=subprocess.run(argv,cwd='/private/tmp',env={'PATH':'/opt/homebrew/bin:/usr/bin:/bin','LANG':'en_US.UTF-8'},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
out.write_bytes(r.stdout);err.write_bytes(r.stderr);receipt.write_text(json.dumps({'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'approval_sha256':v.approval_sha256,'caller_sha256':sha(w),'plan_sha256':sha(plan),'fingerprint_sha256':sha(fp),'stdout_sha256':sha(out),'stderr_sha256':sha(err),'duplicate_test_performed':False,'Queue_Source_Current_HostMemory_write':False},indent=2)+'\n')
print(r.stdout.decode(),end='');print(r.stderr.decode(),end='');raise SystemExit(r.returncode)
