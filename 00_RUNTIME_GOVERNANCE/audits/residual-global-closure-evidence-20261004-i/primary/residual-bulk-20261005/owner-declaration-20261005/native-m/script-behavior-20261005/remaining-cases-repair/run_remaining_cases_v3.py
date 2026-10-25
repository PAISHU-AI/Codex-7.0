"""Synthetic-project behavior evidence only; no real project hook or Home restore."""
from pathlib import Path
import os,sys,json,hashlib,subprocess,shutil,stat,time
D=Path(__file__).resolve().parent
PLAN=D/'PLAN-v3.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(root):
 return [{'path':str(p.relative_to(root)),'mode':stat.S_IMODE(p.lstat().st_mode),'type':'dir' if p.is_dir() else 'file','sha256':None if p.is_dir() else sha(p)} for p in sorted(root.rglob('*'))]
def main():
 plan=json.loads(PLAN.read_text());assert sha(PLAN)=='412a78ecd97df36339dc7200170b95ae52d10d7782d49a0f1f2f616b751f7b4b'
 T=Path(plan['fixture_root']);assert T.parent==Path('/private/tmp') and not os.path.lexists(T)
 assert not (D/'ACTUAL-BEHAVIOR-RECEIPT.json').exists()
 for r in plan['source_readset']:assert sha(Path(r['path']))==r['sha256']
 T.mkdir(mode=0o700);identity=(T.stat().st_dev,T.stat().st_ino);results=[];failure=None
 try:
  project=T/'synthetic-project';scripts=project/'scripts';scripts.mkdir(parents=True);binpath=T/'bin';binpath.mkdir()
  for r in plan['source_readset']:
   p=Path(r['path'])
   if p.name in ['post_delivery_closeout.sh','post_delivery_memory_update.py','clean_after_delivery.py','restore_on_new_mac.sh','verify_restored_runtime.sh']:
    dest=scripts/p.name;dest.write_bytes(p.read_bytes());dest.chmod(r['mode']);assert sha(dest)==r['sha256']
  sentinel=project/'.DS_Store';sentinel.write_bytes(b'SYNTHETIC CACHE PRESERVE 938ce42a\n');sentinel_sha=sha(sentinel)
  wrapper=binpath/'fault-python';wrapper.write_text('#!'+sys.executable+'\nimport os,sys,json\nfrom pathlib import Path\na=sys.argv[1:]\nif Path(a[0]).name=="clean_after_delivery.py":\n print("injected_clean_stage_failure=73",file=sys.stderr);raise SystemExit(73)\nos.execv('+repr(sys.executable)+',[ '+repr(sys.executable)+',"-B"]+a)\n');wrapper.chmod(0o700)
  trap=binpath/'mktemp';trap.write_text('#!/bin/bash\nprintf "%s\\n" "bounded_mktemp_trap_reached=1" >&2\nexit 79\n');trap.chmod(0o700)
  env={'PATH':str(binpath)+':/opt/homebrew/bin:/usr/bin:/bin','LANG':'en_US.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
  # Preserve actual system variable semantics without redirecting Home or Codex roots.
  for key in ['HOME','CODEX_HOME','TMPDIR']:
   if key in os.environ:env[key]=os.environ[key]
  def run(label,argv,expected,extra=None):
   assert all(not (D/(label+x)).exists() for x in ['.stdout','.stderr','.json']);e=env.copy();e.update(extra or {});start=time.monotonic();r=subprocess.run(argv,cwd=project,env=e,stdin=subprocess.DEVNULL,capture_output=True,timeout=20)
   (D/(label+'.stdout')).write_bytes(r.stdout);(D/(label+'.stderr')).write_bytes(r.stderr)
   row=dict(label=label,argv=argv,exit_code=r.returncode,expected_exit=expected,elapsed_seconds=time.monotonic()-start,stdout_sha256=sha(D/(label+'.stdout')),stderr_sha256=sha(D/(label+'.stderr')),HOME_CODEX_HOME_redirected=False)
   (D/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');results.append(row);assert r.returncode==expected,(label,r.stderr.decode());return r
  args=['/bin/bash',str(scripts/'post_delivery_closeout.sh'),'--title','synthetic-behavior-938ce42a','--summary','exclusively-test-no-production-delivery','--deliverable','synthetic-fixture']
  r=run('closeout-stage2-failure',args,73,{'PYTHON_BIN':str(wrapper)})
  proposals=project/'memory_staging/post-delivery';first=list(proposals.glob('*.md'));assert len(first)==1 and stat.S_IMODE(first[0].stat().st_mode)==0o600 and 'Mutation Authority: `false`' in first[0].read_text() and sha(sentinel)==sentinel_sha
  first_hash=sha(first[0]);r=run('closeout-recovery',args,0,{'PYTHON_BIN':sys.executable});second=list(proposals.glob('*.md'));assert len(second)==2 and sha(first[0])==first_hash and all(stat.S_IMODE(p.stat().st_mode)==0o600 for p in second) and sha(sentinel)==sentinel_sha and b'cleanup_candidate=.DS_Store' in r.stdout
  for label,argv in [('verify-original-unknown',['--unsafe-test-938ce42a']),('verify-original-guard',['--portable-authority-guard-only'])]:
   snap=inventory(T);r=run(label,['/bin/bash',str(scripts/'verify_restored_runtime.sh')]+argv,79);assert b'bounded_mktemp_trap_reached=1' in r.stderr and inventory(T)==snap
  candidate=project/'candidate/scripts';candidate.mkdir(parents=True);v=D.parent/'verify_restored_runtime.candidate.sh';assert sha(v)=='d31bebc516ce0b86eaa8b90b9c4947852586009a971c2d133afae75402e0b85c';(candidate/'verify_restored_runtime.sh').write_bytes(v.read_bytes());(candidate/'restore_on_new_mac.sh').write_bytes((scripts/'restore_on_new_mac.sh').read_bytes())
  for label,args in [('verify-candidate-unknown',['--unsafe-test-938ce42a']),('verify-candidate-extra',['--portable-authority-guard-only','unexpected'])]:
   snap=inventory(T);r=run(label,['/bin/bash',str(candidate/'verify_restored_runtime.sh')]+args,2);assert b'unknown_or_extra_argument=1' in r.stderr and b'bounded_mktemp_trap' not in r.stderr and inventory(T)==snap
  r=run('verify-candidate-guard',['/bin/bash',str(candidate/'verify_restored_runtime.sh'),'--portable-authority-guard-only'],79);assert b'bounded_mktemp_trap_reached=1' in r.stderr
  for label,args in [('verify-candidate-nested-default',[]),('verify-candidate-nested-guard',['--portable-authority-guard-only'])]:
   r=run(label,['/bin/bash',str(candidate/'verify_restored_runtime.sh')]+args,0,{'PAISHU_R16_GUARD_ACTIVE':'1'});assert b'r16_nested_restore_verification_stub=1' in r.stdout and b'bounded_mktemp_trap' not in r.stderr
  cp=D.parent/'post_delivery_closeout.candidate.sh';assert sha(cp)=='c4e1a5a5b917e1d7a55d63ce973205fcd1cb0b58eb74d76776f03e1e3e5c3220'
  target=scripts/'post_delivery_closeout_candidate.sh';target.write_bytes(cp.read_bytes())
  prior=len(list(proposals.glob('*.md')))
  r=run('closeout-candidate-original-minimal',['/bin/bash',str(target),'--title','synthetic-behavior-minimal','--summary','exclusively-test'],0,{'PYTHON_BIN':sys.executable})
  notes=list(proposals.glob('*.md'));assert len(notes)==prior+1 and all(stat.S_IMODE(p.stat().st_mode)==0o600 for p in notes) and sha(sentinel)==sentinel_sha and b'cleanup_candidate=.DS_Store' in r.stdout
  (D/'FIXTURE-FINAL-INVENTORY.json').write_text(json.dumps(inventory(T),indent=2)+'\n')
  for r in plan['source_readset']:assert sha(Path(r['path']))==r['sha256']
 except Exception as e:failure=dict(type=type(e).__name__,detail=str(e)[:1024])
 finally:
  assert T.parent==Path('/private/tmp') and not T.is_symlink() and (T.stat().st_dev,T.stat().st_ino)==identity
  shutil.rmtree(T)
  receipt=dict(plan_sha256=sha(PLAN),results=results,failure=failure,fixture_removed=not T.exists(),synthetic_only=True,original_verifier_unknown_argument_rejected_before_mktemp=False,candidate_unknown_rejected_before_mktemp=True if failure is None else None,closeout_rerun_semantics='append exclusive proposal, not idempotent noop',Source_Live_Current_Queue_HostMemory_DB_writes=False,real_project_hook_run=False,full_restore_or_global_script_coverage=False)
  (D/'ACTUAL-BEHAVIOR-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(receipt=str(D/'ACTUAL-BEHAVIOR-RECEIPT.json'),sha256=sha(D/'ACTUAL-BEHAVIOR-RECEIPT.json'),failure=failure,commands=len(results))))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
