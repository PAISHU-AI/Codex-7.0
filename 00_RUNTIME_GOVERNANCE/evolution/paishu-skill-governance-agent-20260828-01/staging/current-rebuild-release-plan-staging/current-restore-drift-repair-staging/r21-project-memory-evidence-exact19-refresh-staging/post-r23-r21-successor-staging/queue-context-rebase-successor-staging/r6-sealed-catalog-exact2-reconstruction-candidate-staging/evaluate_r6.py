#!/usr/bin/env python3
from __future__ import annotations
import copy, hashlib, importlib.util, json, os, stat, tempfile
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=Path(__file__).resolve().parents[10]
CANDIDATE=HERE/'candidate'
CATALOG=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json'
REGISTRY=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json'
SCRIPT=CANDIDATE/'scripts/task_queue.py'
SPEC=importlib.util.spec_from_file_location('r6_queue',SCRIPT); Q=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(Q)
EXPECTED_DIGEST='4d995fc5c5b58bbc4caf9617964e4313d3b98c7bfad76dbf86e6031e06e15bbb'
EXPECTED_BINDINGS='16f569b21d9b1f1d550aa2fecf6b5150f7809cc3f566dfd4bbe3a5b9dd85f929'

class EvalError(Exception):pass
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def load(n):return json.loads((HERE/n).read_text())
def validate_artifacts(manifest,bindings,candidate_root=CANDIDATE):
 if set(manifest)!={'schema_version','base_exact6_digest','candidate_set_digest','entry_count','entries','mutation_authority'}:raise EvalError('manifest_fields')
 if set(bindings)!={'schema_version','candidate_set_digest','bindings_digest','bindings','mutation_authority'}:raise EvalError('binding_fields')
 if manifest.get('entry_count')!=7 or len(manifest.get('entries',[]))!=7:raise EvalError('candidate_count')
 if len(bindings.get('bindings',[]))!=7:raise EvalError('binding_count')
 if [x['order'] for x in bindings['bindings']]!=list(range(1,8)):raise EvalError('binding_order')
 if [x['target'] for x in manifest['entries']]!=[x['target'] for x in bindings['bindings']]:raise EvalError('target_order')
 rows=[]
 for row,binding in zip(manifest['entries'],bindings['bindings']):
  target=row['target']; parts=Path(target).parts
  if '..' in parts or Path(target).is_absolute() or target.startswith(('Live/','Current/','Memory/')):raise EvalError('path_boundary')
  path=candidate_root/target
  if path.is_symlink():raise EvalError('candidate_symlink')
  st=path.lstat()
  if not stat.S_ISREG(st.st_mode):raise EvalError('candidate_type')
  if st.st_nlink!=1:raise EvalError('candidate_hardlink')
  if stat.S_IMODE(st.st_mode)!=row['mode'] or row['mode']!=binding['mode']:raise EvalError('candidate_mode')
  if st.st_size!=row['size']:raise EvalError('candidate_size')
  if sha(path)!=row['sha256'] or row['sha256']!=binding['post']:raise EvalError('candidate_hash')
  rows.append({k:row[k] for k in ('target','sha256','mode','size')})
 if hashlib.sha256(canon(rows)).hexdigest()!=EXPECTED_DIGEST:raise EvalError('candidate_digest')
 if manifest['candidate_set_digest']!=EXPECTED_DIGEST or bindings['candidate_set_digest']!=EXPECTED_DIGEST:raise EvalError('candidate_digest')
 normalized=[{k:x[k] for k in ('order','target','kind','pre','post','mode')} for x in bindings['bindings']]
 if hashlib.sha256(canon(normalized)).hexdigest()!=EXPECTED_BINDINGS:raise EvalError('bindings_digest')
 if bindings['bindings_digest']!=EXPECTED_BINDINGS:raise EvalError('bindings_digest')
 if manifest.get('mutation_authority') or bindings.get('mutation_authority'):raise EvalError('mutation_authority')
 return True
def reconstruct(digest,allow=True,catalog=CATALOG):return Q.load_queue_bound_catalog(catalog,digest,allow_complete_legacy=allow)
def expect(fn,needle):
 try:fn()
 except Exception as exc:
  if needle not in str(exc):raise AssertionError(f'expected {needle}, observed {type(exc).__name__}:{exc}')
  return f'rejected:{needle}'
 raise AssertionError(f'expected {needle}')
def mutate_profile(digest,fn,call=None):
 original=copy.deepcopy(Q.SEALED_RECONSTRUCTION_PROFILES)
 try:
  fn(Q.SEALED_RECONSTRUCTION_PROFILES[digest]);return (call or (lambda:reconstruct(digest)))()
 finally:Q.SEALED_RECONSTRUCTION_PROFILES.clear();Q.SEALED_RECONSTRUCTION_PROFILES.update(original)
def run(case,manifest,bindings):
 a=case['action']; prev=Q.PREVIOUS_COMPLETE_CATALOG_SHA256; legacy=Q.LEGACY_COMPLETE_CATALOG_SHA256
 if a=='previous_exact':d,h,s=reconstruct(prev);assert h==prev and d['catalog_version']=='1.3.0';return 'previous:exact'
 if a=='legacy_exact':d,h,s=reconstruct(legacy);assert h==legacy and d['catalog_version']=='1.2.0';return 'legacy:exact'
 if a=='summary_103':assert reconstruct(prev)[2]['task_count']==reconstruct(legacy)[2]['task_count']==103;return 'task_count:103+103'
 if a=='candidate_exact7':validate_artifacts(manifest,bindings);return 'candidate:7'
 if a=='bindings_exact7':validate_artifacts(manifest,bindings);return 'bindings:7:ordered'
 if a=='r2_inherited_five':
  expected=['92c094be6ca035ea9fb3bea7283b6dc16daee4e8592135a9cb6d101838de8793','61a4eda18126405b44d457ff7c2dfd1975288f04d134efa6d269e88a075607af','305f972fc9aa0fb17ace2daf928ee254535828997ca744c980ca731def699076','232cafc4b65e29147a6d288635ecc0e15b897a2770742628ea8a7b63378a374a','7293698109d524a451310c2b70dc57a3ee6a80f2378caa9b6d1210c36f8bc7d5'];assert [x['sha256'] for x in manifest['entries'][1:6]]==expected;return 'r2:five:unchanged'
 if a=='portable_live_parity':
  p=HERE/'validator-shadow/portable-runtime/.codex/agents/paishu-ceo-agent';l=HERE/'validator-shadow/live-home/.codex/agents/paishu-ceo-agent';assert all(sha(p/x['target'])==sha(l/x['target'])==x['sha256'] for x in manifest['entries']);return 'shadow:7:parity'
 if a=='regression_markers':
  text=(CANDIDATE/'tests/test_fresh_session_memory_settlement.py').read_text();assert all(x in text for x in ['rejects_unknown_digest','rejects_delta_digest_drift','rejects_current_catalog_byte_drift']);return 'tests:3:new'
 if a=='unknown_digest':return expect(lambda:reconstruct('0'*64),'catalog hash drift')
 if a=='allow_false':return expect(lambda:reconstruct(prev,False),'catalog hash drift')
 if a=='current_byte_drift':
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/'contracts/executable-task-catalog.json';r=root/'contracts/internal-capability-registry.json';p.parent.mkdir();p.write_bytes(CATALOG.read_bytes()+b'\n');r.write_bytes(REGISTRY.read_bytes());return expect(lambda:reconstruct(prev,True,p),'current catalog hash mismatch')
 profile_changes={'previous_delta_digest':(prev,lambda x:x.__setitem__('delta_digest','0'*64),'field delta digest mismatch'),'legacy_delta_digest':(legacy,lambda x:x.__setitem__('delta_digest','0'*64),'field delta digest mismatch'),'previous_delta_count':(prev,lambda x:x.__setitem__('delta_entry_count',99),'delta entry count mismatch'),'legacy_delta_count':(legacy,lambda x:x.__setitem__('delta_entry_count',99),'delta entry count mismatch'),'override_missing':(prev,lambda x:x['task_overrides'].pop('STATUS-CAPABILITY-SURFACES'),'exact-byte hash mismatch'),'override_extra':(prev,lambda x:x['task_overrides'].__setitem__('EXTRA',next(iter(x['task_overrides'].values()))),'task is missing'),'current_task_hash':(prev,lambda x:x['task_overrides']['STATUS-CAPABILITY-SURFACES'].__setitem__(0,'0'*64) if False else None,'noop')}
 if a in {'previous_delta_digest','legacy_delta_digest','previous_delta_count','legacy_delta_count','override_missing','override_extra'}:
  d,fn,needle=profile_changes[a];return expect(lambda:mutate_profile(d,fn),needle)
 if a in {'current_task_hash','old_task_hash','encoded_fragment'}:
  index={'current_task_hash':0,'old_task_hash':1,'encoded_fragment':2}[a];needle={'current_task_hash':'current task hash mismatch','old_task_hash':'payload hash mismatch','encoded_fragment':'payload is invalid'}[a]
  def change(p):
   row=list(p['task_overrides']['STATUS-CAPABILITY-SURFACES']);row[index]='0'*64 if index<2 else 'bad';p['task_overrides']['STATUS-CAPABILITY-SURFACES']=tuple(row)
  return expect(lambda:mutate_profile(prev,change),needle)
 if a in {'candidate_hash','candidate_size','binding_missing','binding_extra','binding_order','binding_post','binding_mode','r2_inherited_drift'}:
  m=copy.deepcopy(manifest);b=copy.deepcopy(bindings)
  if a=='candidate_hash':m['entries'][0]['sha256']='0'*64
  elif a=='candidate_size':m['entries'][0]['size']+=1
  elif a=='binding_missing':b['bindings'].pop()
  elif a=='binding_extra':b['bindings'].append(copy.deepcopy(b['bindings'][-1]))
  elif a=='binding_order':b['bindings'][0]['order']=2
  elif a=='binding_post':b['bindings'][0]['post']='0'*64
  elif a=='binding_mode':b['bindings'][0]['mode']=420
  else:m['entries'][1]['sha256']='0'*64
  return expect(lambda:validate_artifacts(m,b),{'candidate_hash':'candidate_hash','candidate_size':'candidate_size','binding_missing':'binding_count','binding_extra':'binding_count','binding_order':'binding_order','binding_post':'candidate_hash','binding_mode':'candidate_mode','r2_inherited_drift':'candidate_hash'}[a])
 if a=='third_digest_profile':
  original=copy.deepcopy(Q.SEALED_RECONSTRUCTION_PROFILES)
  try:Q.SEALED_RECONSTRUCTION_PROFILES['f'*64]=copy.deepcopy(Q.SEALED_RECONSTRUCTION_PROFILES[prev]);return expect(lambda:reconstruct('f'*64),'catalog hash drift')
  finally:Q.SEALED_RECONSTRUCTION_PROFILES.clear();Q.SEALED_RECONSTRUCTION_PROFILES.update(original)
 if a in {'fragment_wrong_id','fragment_raw_corruption'}:
  def change(p):
   row=list(p['task_overrides']['STATUS-CAPABILITY-SURFACES']);row[2]='c${bad' if a=='fragment_raw_corruption' else Q.SEALED_RECONSTRUCTION_PROFILES[legacy]['task_overrides']['VERIFY-RUNTIME-PARITY'][2];p['task_overrides']['STATUS-CAPABILITY-SURFACES']=tuple(row)
  return expect(
   lambda:mutate_profile(prev,change),
   'task identity mismatch' if a=='fragment_wrong_id' else 'payload is invalid',
  )
 if a in {'candidate_symlink','candidate_hardlink'}:
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);os.mkdir(root/'scripts');src=CANDIDATE/'scripts/task_queue.py';dst=root/'scripts/task_queue.py';dst.symlink_to(src) if a=='candidate_symlink' else os.link(src,dst)
   m=copy.deepcopy(manifest);b=copy.deepcopy(bindings);return expect(lambda:validate_artifacts(m,b,root),'candidate_symlink' if a=='candidate_symlink' else 'candidate_hardlink')
 if a in {'path_escape','live_smuggling','current_smuggling','memory_smuggling'}:
  m=copy.deepcopy(manifest);b=copy.deepcopy(bindings);v={'path_escape':'../x','live_smuggling':'Live/x','current_smuggling':'Current/x','memory_smuggling':'Memory/x'}[a];m['entries'][0]['target']=v;b['bindings'][0]['target']=v;return expect(lambda:validate_artifacts(m,b),'path_boundary')
 if a=='mutation_smuggling':m=copy.deepcopy(manifest);m['mutation_authority']=True;return expect(lambda:validate_artifacts(m,bindings),'mutation_authority')
 if a in {'secret_field','queue_inference'}:m=copy.deepcopy(manifest);m[a]=True;return expect(lambda:validate_artifacts(m,bindings),'manifest_fields')
 raise AssertionError(a)
def main():
 cases=load('FROZEN-CASES.json')['cases'];m=load('CANDIDATE-MANIFEST.json');b=load('ORDERED-BINDINGS.json');results=[]
 for c in cases:results.append({'id':c['id'],'category':c['category'],'action':c['action'],'executed':True,'status':'PASS','evidence':run(c,m,b)})
 counts=Counter(x['category'] for x in results);out={'schema_version':'paishu-ceo-agent/sealed-exact2-run-v1','case_counts':{'positive':counts['positive'],'negative':counts['negative'],'adversarial':counts['adversarial'],'total':len(results)},'mapping_exact':[x['id'] for x in results]==[x['id'] for x in cases],'all_passed':True,'results':results};print(json.dumps(out,sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
