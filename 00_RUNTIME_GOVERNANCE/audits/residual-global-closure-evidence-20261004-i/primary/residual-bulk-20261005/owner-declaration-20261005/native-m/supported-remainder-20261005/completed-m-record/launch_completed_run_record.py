"""Only exact approved completed-run SDK record; retain all first-attempt stdio."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
O=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/supported-remainder-20261005/completed-m-record')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--approval',type=Path,required=True);a.add_argument('--approval-sha256',required=True);v=a.parse_args()
w=O/'record_completed_run_observation.py';plan=O/'EXACT-PLAN.json';fp=O/'FINGERPRINT.json'
assert sha(w)=='5da52cbe9557e1aaea8b3bfcdbe0fec422237c06f474a2ed6010242d5bd9f0b2'
assert sha(plan)=='2c19ac2c07823b0227156059f799b052c6bd806398216e0085b5f090b3e7d62d'
assert sha(fp)=='ca3b034bd97e15560b2612221c0716a956413cc19d2970272398ab5b71d38900'
assert v.approval.is_absolute() and sha(v.approval)==v.approval_sha256
out=O/'ACTUAL.stdout';err=O/'ACTUAL.stderr';receipt=O/'ACTUAL-EXECUTION-RECEIPT.json';assert all(not p.exists() for p in [out,err,receipt])
argv=['/opt/homebrew/bin/python3','-I','-B','-S',str(w),'--plan',str(plan),'--approval',str(v.approval),'--fingerprint',str(fp)]
start=time.monotonic();r=subprocess.run(argv,cwd='/private/tmp',env={'PATH':'/opt/homebrew/bin:/usr/bin:/bin','LANG':'en_US.UTF-8'},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
out.write_bytes(r.stdout);err.write_bytes(r.stderr);receipt.write_text(json.dumps({'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'approval_sha256':v.approval_sha256,'caller_sha256':sha(w),'plan_sha256':sha(plan),'fingerprint_sha256':sha(fp),'stdout_sha256':sha(out),'stderr_sha256':sha(err),'duplicate_test_performed':False,'Queue_Source_Current_HostMemory_write':False},indent=2)+'\n')
print(r.stdout.decode(),end='');print(r.stderr.decode(),end='');raise SystemExit(r.returncode)
