"""Exact Root A2 FD/CAS mirror four SDK files, no other Home targets."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');N=Path(__file__).resolve().parent;O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
plan_path=N/'LIVE4-EXACT-PLAN-v2.json';assert sha(plan_path)=='b9dff6c62b2c3453ac3dd22ee7a5600fbc2622b7742d19ac2136d4bb1c1350f3';plan=json.loads(plan_path.read_bytes())
helper=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py';assert sha(helper)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e';spec=importlib.util.spec_from_file_location('live4_fd_cas',helper);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
h.guard(a.authorization);assert a.authorization.parent==O and h.state(a.authorization)['mode']==0o600 and sha(a.authorization)==a.authorization_sha256;auth=json.loads(a.authorization.read_bytes());assert auth['schema']=='paishu/root-closure-capability-live4-exact-a2-v1' and auth['approved'] is True and auth['action_class']=='A2' and auth['plan_sha256']==sha(plan_path) and auth['caller_sha256']==sha(Path(__file__)) and auth['targets']==plan['targets'] and auth['target_paths']==plan['target_paths'] and auth['directories']==[] and auth['Source_Current_Queue_HostMemory_DB_authorized'] is False
assert len(plan['targets'])==4 and {Path(r['target']).name for r in plan['targets']}=={'task_queue.py','postbuild_resume.py','postbuild_resume_bridge.py','postbuild_resume_cli.py'}

def watches():
 for row in plan['source11_post']+plan['protected']:
  f=Path(row['path']);s=h.state(f);assert s['sha256']==row['sha256'] and s['mode']==row['mode']

watches();payloads=[]
for row in plan['targets']:
 t,s=Path(row['target']),Path(row['source_target']);assert t.parent==Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts') and s.is_relative_to(P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts');h.guard(t);h.guard(s)
 before=h.state(t);assert before==row['pre_state'];assert ('absent' if before is None else before['sha256'])==row['pre_sha256']
 for parent in row['parents']:
  f=Path(parent['path']);v=f.lstat();assert (v.st_dev,v.st_ino,stat.S_IMODE(v.st_mode))==(parent['dev'],parent['ino'],parent['mode']) and stat.S_ISDIR(v.st_mode)
 data=s.read_bytes();assert h.digest(data)==row['post_sha256'];payloads.append((dict(row,pre_sha256=None if row['pre_sha256']=='absent' else row['pre_sha256'],expected_mode=format(row['mode'],'04o')),t,data))
if not a.apply:print(json.dumps({'preflight':'PASS','Live_targets':4,'directories':0,'writes':0}));raise SystemExit(0)
receipt=N/'LIVE4-ACTUAL-CAS-RECEIPT-v2.json';assert not receipt.exists();published=[];failure=None
try:
 for row,t,data in payloads:h.publish(row,t,data,published)
 watches();posts=[dict(path=str(t),**h.state(t))for row,t,data in payloads];assert all(x['sha256']==r['post_sha256'] and x['mode']==r['mode']for(r,t,data),x in zip(payloads,posts))
except BaseException as error:
 failure={'type':type(error).__name__,'detail':str(error)[:1024]};posts=[dict(path=str(t),state=h.state(t))for r,t,data in payloads]
result={'ok':failure is None,'plan_sha256':sha(plan_path),'authorization_sha256':a.authorization_sha256,'published':published,'targets':posts,'failure':failure,'rollback':False,'directories_created':[],'Source_Current_Queue_HostMemory_DB_writes':0};receipt.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(1 if failure else 0)
