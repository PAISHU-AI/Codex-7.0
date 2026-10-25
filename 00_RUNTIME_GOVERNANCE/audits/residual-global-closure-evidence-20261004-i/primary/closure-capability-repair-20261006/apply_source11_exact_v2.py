"""Exact Root-approved Source11. No Live, Current or Queue writer."""
import argparse, hashlib, importlib.util, json, stat, sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
N=Path(__file__).resolve().parent
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
planpath=N/'COMBINED-SOURCE11-LIVE4-CANDIDATE-PLAN-v2.json'
assert sha(planpath)=='4be6d724e1c26605a4a192ea89db6b777443e97d16d22ab722c586ad943f1bd6'
plan=json.loads(planpath.read_bytes());rows=plan['source_targets'];assert len(rows)==11
bound=N/'SOURCE11-PROTECTED-READSET.json';assert sha(bound)=='cf767fab449399f8710b2b302e708dc27358b1a7e313a81eb464013c1a1d217c'
protected=json.loads(bound.read_bytes())
helper=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py'
assert sha(helper)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e'
spec=importlib.util.spec_from_file_location('source11_fd_cas',helper);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
h.guard(a.authorization);assert a.authorization.parent==O and h.state(a.authorization)['mode']==0o600 and sha(a.authorization)==a.authorization_sha256
auth=json.loads(a.authorization.read_bytes())
assert auth['schema']=='paishu/root-closure-capability-source11-exact-a1-v1' and auth['approved'] is True and auth['action_class']=='A1'
assert auth['plan_sha256']==sha(planpath) and auth['caller_sha256']==sha(Path(__file__)) and auth['targets']==rows
assert auth['protected_readset_sha256']==sha(bound) and auth['Live_Current_Queue_HostMemory_DB_authorized'] is False

def watches():
 for row in protected:
  f=Path(row['path']);h.guard(f);s=h.state(f);assert s['sha256']==row['sha256'] and s['mode']==row['mode']
 for row in plan['live_targets']:
  f=Path(row['target']);h.guard(f);s=h.state(f);assert ('absent' if s is None else s['sha256'])==row['pre_sha256']

watches();payloads=[]
for row in rows:
 f,c=Path(row['target']),Path(row['candidate']);assert f.is_relative_to(P) and c.is_relative_to(N)
 h.guard(f);h.guard(c);s=h.state(f);assert ('absent' if s is None else s['sha256'])==row['pre_sha256']
 assert s is None or s['mode']==row['mode'];data=c.read_bytes();assert h.digest(data)==row['post_sha256']
 payloads.append((dict(row,pre_sha256=None if row['pre_sha256']=='absent' else row['pre_sha256'],expected_mode=format(row['mode'],'04o')),f,data))
if not a.apply:
 print(json.dumps({'preflight':'PASS','Source_targets':11,'protected_targets':len(protected),'writes':0}));raise SystemExit(0)
receipt=N/'SOURCE11-ACTUAL-CAS-RECEIPT-v2.json';assert not receipt.exists();published=[];failure=None
try:
 for row,f,data in payloads:h.publish(row,f,data,published)
 watches();posts=[dict(path=str(f),**h.state(f)) for row,f,data in payloads]
 assert all(x['sha256']==row['post_sha256'] and x['mode']==row['mode'] for (row,f,data),x in zip(payloads,posts))
except BaseException as error:
 failure={'type':type(error).__name__,'detail':str(error)[:1024]}
 posts=[dict(path=str(f),state=h.state(f)) for row,f,data in payloads]
result={'ok':failure is None,'plan_sha256':sha(planpath),'authorization_sha256':a.authorization_sha256,'published':published,'targets':posts,'failure':failure,'rollback':False,'new_parent_dirs':[],'Live_Current_Queue_HostMemory_DB_writes':0,'Current_new_Source_window_stale':True}
receipt.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(1 if failure else 0)
