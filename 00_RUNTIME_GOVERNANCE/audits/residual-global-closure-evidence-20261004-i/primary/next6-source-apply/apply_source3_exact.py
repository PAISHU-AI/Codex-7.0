"""Exact workspace Source3 CAS; Home Live is a read-only watch, never a destination."""
import argparse,hashlib,json,os,stat,tempfile,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply';R=O.parent.parent/'root-observations';PLAN=O/'SOURCE3-EXACT-CAS-PLAN.json';PS='9a13785bb4f1e69b0bca2e44182cd0a20a35f1242da065f2a2e5a2e744abb327';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def regular(p):
 assert p.is_file() and not p.is_symlink()
 assert not any(x.is_symlink() for x in p.parents)
def livewatch(plan):
 for row in plan['watch_HomeLive186_only']:
  p=Path(row['path']);pre=row['prestate'];assert not p.is_symlink()
  if pre['sha256']=='absent':assert not p.exists()
  else:
   regular(p);s=p.stat();assert {'sha256':sha(p),'mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'dev':s.st_dev,'ino':s.st_ino,'mtime_ns':s.st_mtime_ns}==pre

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();regular(PLAN);assert sha(PLAN)==PS;plan=json.loads(PLAN.read_text());assert a.authorization.parent==R and a.authorization.is_absolute();regular(a.authorization);assert stat.S_IMODE(a.authorization.stat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256;auth=json.loads(a.authorization.read_text());assert auth['schema']=='paishu/root-source3-exact-cas-authorization-v1' and auth['approved'] is True and auth['plan_sha256']==PS and auth['caller_sha256']==sha(Path(__file__));rows=plan['targets'];assert len(rows)==3 and auth['target_paths']==sorted(str(P/r['target']) for r in rows);assert auth['create_parent_paths']==sorted(r['path'] for r in plan['new_parent_directories']);assert auth['Home_Live_Current_Memory_Queue_mutation_authority'] is False
 q=Path(plan['queue_path']);regular(q);assert sha(q)==plan['queue_pre_sha256']
 for r in plan['preserve_source112']:regular(Path(r['path']));assert sha(Path(r['path']))==r['sha256'] and stat.S_IMODE(Path(r['path']).stat().st_mode)==r['mode']
 assert all(sha(Path(p))==s for p,s in plan['Current6_readonly_posthashes'].items());livewatch(plan)
 for r in plan['new_parent_directories']:
  p=Path(r['path']);assert p.is_relative_to(P/'portable-runtime/.codex/skills') and not p.exists() and not p.is_symlink();s=p.parent.stat();assert not p.parent.is_symlink() and stat.S_IMODE(s.st_mode)==r['parent_mode'] and (s.st_dev,s.st_ino)==(r['parent_dev'],r['parent_ino'])
 payloads=[]
 for r in rows:
  t=P/r['target'];assert t.is_relative_to(P/'portable-runtime/.codex/skills') or t==P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
  if r['pre_sha256'] is None:assert not t.exists() and not t.is_symlink()
  else:regular(t);assert sha(t)==r['pre_sha256'] and stat.S_IMODE(t.stat().st_mode)==int(r['expected_mode'],8)
  c=P/r['payload'];regular(c);assert c.is_relative_to(O.parent/'license-next6-evidence/primary-repair-v2') and sha(c)==r['post_sha256'];payloads.append((r,t,c.read_bytes()))
 review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';old=json.loads(review.read_text());new=json.loads(next(b for r,t,b in payloads if t==review));names={'structured-text-pipeline','vercel-deploy'};assert {k:v for k,v in old.items() if k!='records'}=={k:v for k,v in new.items() if k!='records'};assert [r for r in old['records'] if r['name']not in names]==[r for r in new['records'] if r['name']not in names]
 if not a.apply:print(json.dumps({'preflight':'PASS','exact_Source_targets':3,'new_parent_directories':len(plan['new_parent_directories']),'Home_Live_Current_Memory_Queue_writes':0}));return
 receipt=O/'SOURCE3-ACTUAL-CAS-RECEIPT.json';assert not receipt.exists()
 for r in plan['new_parent_directories']:
  Path(r['path']).mkdir(mode=0o755);os.chmod(r['path'],0o755);assert stat.S_IMODE(Path(r['path']).stat().st_mode)==0o755
 for r,t,bs in payloads:
  assert (sha(t) if t.exists() else None)==r['pre_sha256'];fd,tmp=tempfile.mkstemp(prefix='.source3-cas-',dir=t.parent)
  try:
   with os.fdopen(fd,'wb') as f:f.write(bs);f.flush();os.fsync(f.fileno())
   os.chmod(tmp,int(r['expected_mode'],8));os.replace(tmp,t)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  assert sha(t)==r['post_sha256']
 assert sha(q)==plan['queue_pre_sha256'];livewatch(plan);assert all(sha(Path(p))==s for p,s in plan['Current6_readonly_posthashes'].items());assert all(sha(Path(r['path']))==r['sha256'] for r in plan['preserve_source112'])
 count=collections.Counter(r['redistribution_status'] for r in json.loads(review.read_text())['records']);actualcounts=[count['manual-review-required'],count['license-recorded-review-before-sharing'],count['reviewed-license-and-attribution']];assert actualcounts==[206,65,67]
 v={'status':'Source3_actual_applied','plan_sha256':PS,'caller_sha256':sha(Path(__file__)),'authorization_sha256':sha(a.authorization),'actual_source_review_sha256':sha(review),'actual_counts':actualcounts,'original112_bytes_preserved':True,'other336_rows_topfields_preserved':True,'QI0_sha256':sha(q),'HomeLive186_prestate_unchanged':True,'Home_Live_Current_Memory_Queue_writes':0,'targets':[{'path':str(t),'sha256':sha(t),'mode':stat.S_IMODE(t.stat().st_mode)} for _,t,_ in payloads],'new_parent_directories':plan['new_parent_directories'],'previous573_a9fa_c6_and_Live8534_now_historical_stale_for_new_Source':True};receipt.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'status':v['status'],'receipt_sha256':sha(receipt),'source_review_sha256':sha(review)}))
if __name__=='__main__':main()
