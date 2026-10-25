import subprocess,json,hashlib,time
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-next-action-20261004'
f=O/'HOST-PROCESS-PID-PPID-COMM-OBSERVATION.json';assert not f.exists()
av=['/bin/ps','-axo','pid,ppid,comm'];t=time.monotonic();r=subprocess.run(av,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
rows=[]
for line in r.stdout.decode(errors='replace').splitlines():
 bits=line.strip().split(None,2)
 if len(bits)==3 and bits[0].isdigit() and bits[1].isdigit() and Path(bits[2]).name in {'Codex','ChatGPT','codex'}:
  rows.append({'pid':int(bits[0]),'ppid':int(bits[1]),'comm':bits[2]})
f.write_text(json.dumps({'argv':av,'fields':'pid ppid comm only; no args/env','exit_code':r.returncode,'elapsed_seconds':time.monotonic()-t,'target_program_names':['Codex','ChatGPT','codex'],'rows':rows,'stderr':r.stderr.decode(errors='replace'),'account_args_env_accessed':False,'unmatched_processes_persisted':False,'interpretation':'Process comm metadata only; exact executable match may support binary-host binding but not inference model attestation'},indent=2)+'\n');print(json.dumps({'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'exit_code':r.returncode,'rows':rows}));raise SystemExit(r.returncode)
