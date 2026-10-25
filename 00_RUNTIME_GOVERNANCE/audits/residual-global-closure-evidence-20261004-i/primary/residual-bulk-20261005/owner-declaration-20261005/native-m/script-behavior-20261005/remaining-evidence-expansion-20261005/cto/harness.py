from pathlib import Path
import os,json,hashlib,stat,subprocess,shutil,sys
O=Path(__file__).resolve().parent
D=json.loads((O/'FROZEN-CASES.json').read_text());F=Path(D['fixture'])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def dump(n,d):(O/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def inv():
 a=[]
 for f in sorted(F.rglob('*')):
  assert not f.is_symlink()
  r={'path':str(f.relative_to(F)),'mode':oct(stat.S_IMODE(f.stat().st_mode)),'type':'dir' if f.is_dir() else 'file'}
  if f.is_file():r.update(size=f.stat().st_size,sha256=sha(f))
  a.append(r)
 return a
created=False;rows=[]
try:
 assert not F.exists() and not F.is_symlink();F.mkdir();created=True;(F/'scripts').mkdir()
 for r in D['source4']:
  s=Path(r['path']);assert sha(s)==r['sha256'] and oct(stat.S_IMODE(s.stat().st_mode))==r['mode']
  t=F/'scripts'/s.name;t.write_bytes(s.read_bytes());t.chmod(stat.S_IMODE(s.stat().st_mode));assert sha(t)==r['sha256']
 for rel in ['输出/.DS_Store','portable-runtime/.DS_Store']:
  f=F/rel;f.parent.mkdir(exist_ok=True);f.write_text('synthetic retained junk\n')
 shim=F/'stage1_fault.py';shim.write_text(D['synthetic_helper_bytes']);shim.chmod(0o755);assert sha(shim)==D['synthetic_helper_sha256']
 dump('FIXTURE-SETUP.json',{'absent_before':True,'inventory':inv()})
 for c in D['cases']:
  name,script,args,expected,kind,overrides=c
  env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env.pop('PYTHON_BIN',None);env.pop('PAISHU_R16_GUARD_ACTIVE',None);env.update(overrides)
  argv=([sys.executable,'-B'] if script.endswith('.py') else ['bash'])+[str(F/'scripts'/script)]+args
  pre=inv();binding={f.name:sha(f) for f in (F/'scripts').iterdir()};r=subprocess.run(argv,cwd=F,env=env,capture_output=True,timeout=15)
  (O/(name+'.stdout')).write_bytes(r.stdout);(O/(name+'.stderr')).write_bytes(r.stderr);post=inv();checks={'exit':r.returncode==expected}
  if kind=='no_write':checks['no_fixture_mutation']=pre==post
  if kind=='forwarding':
   notes=list((F/'memory_staging/post-delivery').glob('*.md'));checks['one_proposal']=len(notes)==1
   if len(notes)==1:
    n=notes[0];text=n.read_text();(O/'forwarded-proposal.md').write_bytes(n.read_bytes())
    checks.update(final_scalars=all(x in text for x in ['重复标题 中文','final summary 中文','最终记忆 中文']),old_scalars_absent=all(x not in text for x in ['old-title','old-summary','old-memory']),ordered_deliverables='- a path 中文\n- b;literal' in text,ordered_validations='- check one\n- check two 中文' in text,mode600=stat.S_IMODE(n.stat().st_mode)==0o600,proposal_only='Mutation Authority: `false`' in text)
   checks['both_flags_forwarded']=all(x in r.stdout.decode() for x in ['cleanup_candidate=输出/.DS_Store','cleanup_candidate=portable-runtime/.DS_Store','cleanup_targets=2'])
   a={x['path']:x for x in pre};z={x['path']:x for x in post};checks['preexisting_preserved']=all(z.get(k)==v for k,v in a.items());checks['only_staging_added']=all(k.startswith('memory_staging') for k in z.keys()-a.keys())
  if kind=='synthetic_fault':
   calls=[json.loads(x) for x in (F/'fault_calls.jsonl').read_text().splitlines()];checks['only_stage1_invoked']=len(calls)==1 and calls[0][0]=='scripts/post_delivery_memory_update.py';checks['no_stage2']=all('scripts/clean_after_delivery.py' not in x for x in calls);checks['only_fault_log_added']=set(x['path'] for x in post)-set(x['path'] for x in pre)=={'fault_calls.jsonl'}
  if name.startswith('verify-'):checks['parser_before_stub']=r.stdout==b'' and b'unknown_or_extra_argument=1' in r.stderr
  row={'id':name,'argv':argv,'cwd':str(F),'environment_overrides':dict(PYTHONDONTWRITEBYTECODE='1',**overrides),'execution_source4':binding,'synthetic_helper_sha256':sha(shim),'exit_code':r.returncode,'expected_exit':expected,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'before':pre,'after':post,'checks':checks,'pass':all(checks.values())};dump(name+'.json',row);rows.append(row);dump('ACTUAL-BEHAVIOR-RECEIPT.json',{'status':'running','cases':rows})
  if not row['pass']:dump('STOP.json',{'first_failure':name,'checks':checks,'no_retry':True});raise RuntimeError('FIRST_FAILURE '+name)
 src=[dict(r,actual_sha256=sha(Path(r['path'])),actual_mode=oct(stat.S_IMODE(Path(r['path']).stat().st_mode))) for r in D['source4']];assert all(x['sha256']==x['actual_sha256'] and x['mode']==x['actual_mode'] for x in src)
 dump('ACTUAL-BEHAVIOR-RECEIPT.json',{'status':'complete','incremental_cases':len(rows),'all_pass':True,'cases':rows,'source_post':src,'runtime_mutation_authority':False,'synthetic_fault_is_real_bug':False,'not_covered':['all missing-value options','permission failures','default/full restore','Current/package/global green','real hook/Home']})
finally:
 if created:
  dump('FIXTURE-FINAL-INVENTORY.json',{'inventory':inv()});assert str(F)=='/private/tmp/paishu-cli-expansion-20261005-62ea943b' and not F.is_symlink();shutil.rmtree(F);dump('FIXTURE-CLEANUP.json',{'exact_fixture':str(F),'created_here':True,'absent_after':not F.exists(),'only_own_fixture_removed':True})
