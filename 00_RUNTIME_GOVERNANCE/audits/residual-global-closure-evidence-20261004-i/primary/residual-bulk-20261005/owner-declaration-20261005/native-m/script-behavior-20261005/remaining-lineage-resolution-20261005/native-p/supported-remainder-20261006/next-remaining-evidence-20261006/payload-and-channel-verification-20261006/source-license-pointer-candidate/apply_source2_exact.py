import hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');D=Path(__file__).resolve().parent
I=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i';R=I/'root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
planpath=D/'EXACT-SOURCE2-PLAN.json';assert sha(planpath)=='60320deae571f4ff142e3dc8ad5c09f4724b379621621ee842486a1545ca9558'
plan=json.loads(planpath.read_bytes())
helper=I/'primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py';assert sha(helper)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e'
s=importlib.util.spec_from_file_location('source2_fd_cas',helper);h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
def rootreceipt(name,digest):
 p=R/name;h.guard(p);assert h.state(p)['mode']==0o600 and sha(p)==digest;return json.loads(p.read_bytes())
auth=rootreceipt('ROOT-PAYLOAD-CHANNEL-20261006-SOURCE2-EXACT-CONDITIONAL-A1.json','ba260c4f32e59e2e5797236daf40d1a705290deccc3e991902be3f1b0d53a083')
rootreceipt('ROOT-PAYLOAD-CHANNEL-20261006-Q0-INDEPENDENT-ACCEPTANCE.json','1c8917685dd06aadcdc87a2866cf3df2b1df2224769530cc027ef4720c153758')
assert auth['approved'] is True and auth['action_class']=='A1' and auth['plan_sha256']==sha(planpath) and auth['protected']==plan['protected']
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-social-license-pointer-q.json';qs='f24a89fccc3139a0d66bffaf8bf98d8576dcb9a50a7c7217baaa0079ca37170b'
assert sha(Q)==qs;q=json.loads(Q.read_bytes());assert q['revision']==0 and not any(r.get('attempts') or r.get('result') or r.get('approval') or r.get('lease') for r in q['tasks'].values())
old=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-license-successor-repair-p.json';olds='3b93a31408134f4c6eae9b27d8cb8140c9c881248903070555d9d93825b3a401';assert sha(old)==olds
posts=json.loads(old.read_bytes())['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes'];assert len(posts)==6
allowed={P/'portable-runtime/.codex/skills/paishu-social-card-skill/package.json',P/'portable-runtime/.codex/skills/paishu-social-card-skill/package-lock.json'}
assert len(plan['targets'])==2 and {Path(r['path']) for r in plan['targets']}==allowed
payloads=[];before=[]
for row,ar in zip(plan['targets'],auth['targets']):
 assert all(row[k]==ar[k] for k in ['path','pre_sha256','post_sha256','field']) and row['pre_mode']==row['post_mode']==ar['mode']==0o644
 p=Path(row['path']);cp=Path(row['candidate_path']);assert cp.parent==D;h.guard(cp);st=h.state(p);assert st['sha256']==row['pre_sha256'] and st['mode']==0o644
 data=cp.read_bytes();assert h.digest(data)==row['post_sha256'];original=json.loads(p.read_bytes());candidate=json.loads(data)
 a=original if p.name=='package.json' else original['packages'][''];b=candidate if p.name=='package.json' else candidate['packages']['']
 assert a['license']=='ISC' and b['license']=='SEE LICENSE IN LICENSE';b['license']='ISC';assert candidate==original
 before.append(dict(path=str(p),**st));payloads.append((dict(row,expected_mode='0644'),p,data))
for row in plan['protected']:
 st=h.state(Path(row['path']));assert st['sha256']==row['sha256'] and st['mode']==row['mode'];before.append(dict(path=row['path'],**st))
def watches():
 assert sha(Q)==qs and sha(old)==olds
 for p,d in posts.items():assert h.sha(Path(p))==d
 for row in plan['protected']:
  st=h.state(Path(row['path']));assert st['sha256']==row['sha256'] and st['mode']==row['mode']
watches();receipt=D/'SOURCE2-ACTUAL-CAS-RECEIPT.json';assert not receipt.exists();published=[];failure=None
try:
 for row,p,data in payloads:h.publish(row,p,data,published)
 watches()
except BaseException as e:failure={'type':type(e).__name__,'detail':str(e)}
after=[dict(path=r['path'],**h.state(Path(r['path']))) for r in plan['targets']+plan['protected']]
v={'ok':failure is None,'plan_sha256':sha(planpath),'caller_sha256':sha(Path(__file__)),'authorization_sha256':'ba260c4f32e59e2e5797236daf40d1a705290deccc3e991902be3f1b0d53a083','Q0_acceptance_sha256':'1c8917685dd06aadcdc87a2866cf3df2b1df2224769530cc027ef4720c153758','published_exact_prefix':published,'five_inputs_before':before,'five_inputs_after':after,'failure':failure,'rollback':False,'Queue_Live_Current_HostMemory_DB_writes':0,'Current_source_window_stale':bool(published),'new_license_grant':False}
receipt.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps(v));sys.exit(1 if failure else 0)
