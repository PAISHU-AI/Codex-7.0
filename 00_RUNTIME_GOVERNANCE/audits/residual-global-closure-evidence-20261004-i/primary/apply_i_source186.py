"""Exact Root-authorized Source186 file CAS; no Live/Current/Memory or Queue writes."""
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary'
R=O.parent/'root-observations'; PLAN=O/'source186/EXACT-SOURCE186-PLAN.json'; PS='3e1fb48d6ef5cbc25813701a742a57ed20c6583ebb7f2a1ceff19f03d2d93000'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-evidence-successor-i.json';QS='63ee3cec1f6c222c9c009d2744441c983807632fd1b30ec6498ff1f74096e5dc'
OLDQ=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json';OLDS='a4e681352d05cdbe311a496aab6073cf676e659c17eb5f500bd2e40c5c7a01c1'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def regular(p):
 assert not p.is_symlink() and p.is_file(),str(p)
 for parent in p.parents:
  assert not parent.is_symlink(),str(parent)
  if parent==P:break

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 regular(PLAN);regular(Q);regular(OLDQ);assert sha(PLAN)==PS and sha(Q)==QS and sha(OLDQ)==OLDS
 assert a.authorization.is_absolute() and a.authorization.parent==R;regular(a.authorization);assert stat.S_IMODE(a.authorization.stat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256
 plan=json.loads(PLAN.read_text());auth=json.loads(a.authorization.read_text());assert auth['schema']=='paishu-root-source186-cas-authorization-v1' and auth['plan_sha256']==PS and auth['caller_sha256']==sha(Path(__file__)) and auth['queue_sha256']==QS and auth['source_promotion_authorized'] is True
 rows=plan['targets'];assert len(rows)==186 and len({r['target'] for r in rows})==186
 assert auth['target_paths']==sorted(str(P/r['target']) for r in rows)
 assert not (O/'I-SOURCE186-ACTUAL-CAS-RECEIPT.json').exists()
 payloads=[];missingparents=set()
 for r in rows:
  t=P/r['target'];assert t.is_relative_to(P/'portable-runtime/.codex/skills') or t==P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
  if r['pre_sha256'] is None:assert not t.exists() and not t.is_symlink()
  else:regular(t);assert sha(t)==r['pre_sha256'] and format(stat.S_IMODE(t.stat().st_mode),'04o')==r['expected_mode']
  c=P/r['candidate_path'];regular(c);assert c.is_relative_to(O) and sha(c)==r['post_sha256'];payloads.append((r,t,c.read_bytes()))
  par=t.parent
  while not par.exists():missingparents.add(str(par));par=par.parent
  regular_parent=par
  while regular_parent!=P:
   assert regular_parent.is_dir() and not regular_parent.is_symlink();regular_parent=regular_parent.parent
 assert auth['create_parent_paths']==sorted(missingparents)
 # Source review changes exactly six records, no top-level or other-row changes.
 reviewtarget=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';before=json.loads(reviewtarget.read_text());after=json.loads(next(bs for r,t,bs in payloads if t==reviewtarget));names=plan['source_review_rows_changed']
 assert {k:v for k,v in before.items() if k!='records'}=={k:v for k,v in after.items() if k!='records'}
 assert [r for r in before['records'] if r['name'] not in names]==[r for r in after['records'] if r['name'] not in names]
 # Guard entire installed Current6 using already accepted ordinary physical evidence.
 physical=P/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/primary/lifecycle-h/H-CURRENT6-ORDINARY-PHYSICAL-POSTSTATE-EVIDENCE.json';assert sha(physical)=='48e1aa2a3520a243e5b07f027cf61b0e7eace921a2302eba1aa49dc6d5c25dbf';current=json.loads(physical.read_text())['current_post_hashes'];assert all(sha(Path(p))==s for p,s in current.items())
 if not a.apply:print(json.dumps({'preflight':'PASS','target_count':186,'new_parents':sorted(missingparents),'writes':0}));return
 for r,t,bs in payloads:
  if not t.parent.exists():t.parent.mkdir(mode=0o755,parents=True,exist_ok=False)
  assert (sha(t) if t.exists() else None)==r['pre_sha256']
  fd,tmp=tempfile.mkstemp(prefix='.paishu-source-cas-',dir=t.parent)
  try:
   with os.fdopen(fd,'wb') as f:f.write(bs);f.flush();os.fsync(f.fileno())
   os.chmod(tmp,int(r['expected_mode'],8));os.replace(tmp,t)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  assert sha(t)==r['post_sha256']
 assert sha(Q)==QS and sha(OLDQ)==OLDS and all(sha(Path(p))==s for p,s in current.items())
 result={'status':'physical_source186_applied','plan_sha256':PS,'authorization_sha256':sha(a.authorization),'caller_sha256':sha(Path(__file__)),'targets':[{'path':r['target'],'sha256':sha(t),'mode':format(stat.S_IMODE(t.stat().st_mode),'04o')} for r,t,_ in payloads],'new_parents':sorted(missingparents),'unchanged_other_source_review_records':332,'Queue_Live_Current_HostMemory_writes':0,'no_whole_package_public_grant':True}
 receipt=O/'I-SOURCE186-ACTUAL-CAS-RECEIPT.json';receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':result['status'],'receipt_sha256':sha(receipt),'targets':186}))
if __name__=='__main__':main()
