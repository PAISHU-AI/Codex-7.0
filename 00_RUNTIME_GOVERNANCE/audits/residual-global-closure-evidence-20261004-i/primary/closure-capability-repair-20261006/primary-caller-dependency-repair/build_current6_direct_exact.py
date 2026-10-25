"""Independent exact6 replacement, preserving historical native Build records."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');N=Path(__file__).resolve().parent;O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
pp=N/'CURRENT6-DIRECT-PREPARATION.json';assert sha(pp)=='f6de4c91f8112ab9e789ca152530cf1247095d843a2b5ffc1d5eec4f0b01f237';prep=json.loads(pp.read_bytes())
assert a.authorization.parent==O and a.authorization.resolve()==a.authorization and not a.authorization.is_symlink() and stat.S_IMODE(a.authorization.stat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256
auth=json.loads(a.authorization.read_bytes());assert auth['schema']=='paishu/root-closure-capability-current6-direct-a2-v1' and auth['approved'] is True and auth['action_class']=='A2' and auth['plan_sha256']==sha(pp) and auth['caller_sha256']==sha(Path(__file__)) and auth['queue_id']==prep['queue_id'] and auth['queue_pre_sha256']==prep['queue_pre_sha256'] and auth['current_pre_hashes']==prep['expected_prestate']
assert auth['Source_Live_Queue_HostMemory_DB_authorized'] is False
policy=Path(auth['source_policy_path']);assert policy.parent==O and policy.resolve()==policy and not policy.is_symlink() and stat.S_IMODE(policy.stat().st_mode)==0o600 and sha(policy)==auth['source_policy_sha256']
proof=Path(auth['source14_independent_acceptance_path']);assert proof.parent==O and proof.resolve()==proof and not proof.is_symlink() and sha(proof)==auth['source14_independent_acceptance_sha256']
for path,digest in prep['source_code_pins'].items():assert sha(Path(path))==digest
for row in prep['targets']:
 p=Path(row['path']);assert p.resolve()==p and not p.is_symlink() and sha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
q=Path(prep['queue_path']);assert sha(q)==prep['queue_pre_sha256']
# Root supplies the final post-Source14 source and Live guards independently.
assert isinstance(auth['source_live_guards'],list) and auth['source_live_guards']
def watches():
 assert sha(q)==prep['queue_pre_sha256']
 for row in auth['source_live_guards']:
  f=Path(row['path']);assert f.resolve()==f and not f.is_symlink() and sha(f)==row['sha256'] and stat.S_IMODE(f.stat().st_mode)==row['mode']
watches();map_path=Path(prep['temporary_map_path']);assert map_path.parent==Path('/private/tmp') and not map_path.exists() and not map_path.is_symlink()
argv=[sys.executable,'-B',str(P/'scripts/build_current_package.py'),'--expected-prestate',str(map_path),'--source-selection',str(policy),'--source-selection-sha256',auth['source_policy_sha256'],'--source-selection-v3'];assert argv==auth['builder_argv']
if not a.apply:print(json.dumps({'preflight':'PASS','targets':6,'writes':0,'historical_Build_task_unchanged':True}));raise SystemExit(0)
receipt=N/'CURRENT6-DIRECT-ACTUAL-COMMAND-RECEIPT.json';assert not receipt.exists();created=None;started=time.time();failure=None;result=None
try:
 fd=os.open(map_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb') as out:
  out.write(json.dumps(prep['expected_prestate'],sort_keys=True).encode()+b'\n');out.flush();os.fsync(out.fileno());s=os.fstat(out.fileno());created=(s.st_dev,s.st_ino)
 result=subprocess.run(argv,cwd=P,capture_output=True)
 (N/'current6-direct.stdout').write_bytes(result.stdout);(N/'current6-direct.stderr').write_bytes(result.stderr)
 # Preserve complete raw outputs before evaluating any result.
 failure=None if result.returncode==0 else {'kind':'builder_nonzero','exit_code':result.returncode}
 watches()
except BaseException as error:
 failure={'kind':type(error).__name__,'detail':str(error)[:1024]}
finally:
 if created is not None:
  s=map_path.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_dev,s.st_ino)==created
  map_path.unlink()
posts=[{'path':row['path'],'sha256':sha(Path(row['path'])),'mode':stat.S_IMODE(Path(row['path']).stat().st_mode)}for row in prep['targets']]
r={'argv':argv,'exit_code':None if result is None else result.returncode,'elapsed_seconds':time.time()-started,'failure':failure,'targets':posts,'temporary_map_absent':not map_path.exists(),'historical_queue_unchanged':sha(q)==prep['queue_pre_sha256'],'authorization_sha256':a.authorization_sha256,'Root_physical_acceptance_pending':True}
if result is not None:r.update(stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),stderr_sha256=hashlib.sha256(result.stderr).hexdigest())
receipt.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));raise SystemExit(0 if failure is None else 1)
