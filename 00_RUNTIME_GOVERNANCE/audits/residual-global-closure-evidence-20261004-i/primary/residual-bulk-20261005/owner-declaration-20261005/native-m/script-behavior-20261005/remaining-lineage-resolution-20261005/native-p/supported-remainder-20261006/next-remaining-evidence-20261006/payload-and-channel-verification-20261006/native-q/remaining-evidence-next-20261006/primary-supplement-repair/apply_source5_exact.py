"""Root exact Source5; pinned FD/CAS with authorized native-transition binding."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');D=Path(__file__).resolve().parent;N=D.parent;R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
parser=argparse.ArgumentParser();parser.add_argument('--authorization',type=Path,required=True);parser.add_argument('--authorization-sha256',required=True);parser.add_argument('--native-acceptance',type=Path,required=True);parser.add_argument('--native-acceptance-sha256',required=True);parser.add_argument('--apply',action='store_true');a=parser.parse_args()
for f,h in [(a.authorization,a.authorization_sha256),(a.native_acceptance,a.native_acceptance_sha256)]:assert f.parent==R and not f.is_symlink() and stat.S_IMODE(f.stat().st_mode)==0o600 and sha(f)==h
planpath=D/'FINAL-SOURCE5-CANDIDATE-PLAN.json';assert sha(planpath)=='25b04a273fa48e2c08afb8df5f0dfc644bc00c3f37c35424e58f3cf304773eba';plan=json.loads(planpath.read_text());auth=json.loads(a.authorization.read_text());assert auth['schema']=='paishu/root-supplement-source5-exact-a1-v1' and auth['approved'] is True and auth['action_class']=='A1' and auth['Source_only'] is True and auth['plan_sha256']==sha(planpath) and auth['caller_sha256']==sha(Path(__file__)) and auth['targets']==plan['targets'];assert auth['Live_Current_HostMemory_Queue_DB_authorized'] is False
np=N/'native-r/Q200-TO-R0-EXACT-BOUNDARY-PLAN.json';assert sha(np)=='3016e6a1ded2a6855080cbd0a5b873e15fdc0e3046e71f198631dd9486d916a4';nativeplan=json.loads(np.read_text());nr=N/'native-r/R-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';native=json.loads(nr.read_text());assert native['ok'] is True and native['old_revision']==201 and native['new_revision']==0 and native['native_authorization_sha256']=='81564760c577953c1d5c85a4b6d9f61d393ef4d6a4a68dd4ef49dda8ab5c523b';Q,F=Path(nativeplan['old_queue_path']),Path(nativeplan['new_queue_path']);assert sha(Q)==native['old_queue_sha256'] and sha(F)==native['new_queue_sha256'];old=json.loads(Q.read_text());fresh=json.loads(F.read_text());assert old['revision']==201 and old['state']=='CANCELLED' and fresh['revision']==0 and fresh['queue_id']==nativeplan['same_queue_id'];assert not any(x.get('lease') or x.get('approval') or x.get('result') or x.get('attempts',0) for x in fresh['tasks'].values())
hp=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py';assert sha(hp)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e';s=importlib.util.spec_from_file_location('supplement5_pinned_fd_cas',hp);h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
def watches():
 assert sha(Q)==native['old_queue_sha256'] and sha(F)==native['new_queue_sha256']
 for row in plan['protected']:
  f=Path(row['path']);h.guard(f)
  if f==Q:
   assert row['sha256']==nativeplan['old_queue_pre_sha256'];assert sha(f)==native['old_queue_sha256']
  else:assert sha(f)==row['sha256']
 for f,digest in nativeplan['current6_protected'].items():assert sha(Path(f))==digest
watches();payloads=[];assert len(plan['targets'])==5
allowed={P/'scripts/generate_skill_source_review.py',P/'scripts/skill_material_ownership_supplement.py',P/'tests/test_skill_material_ownership_supplement.py',P/'00_RUNTIME_GOVERNANCE/manifests/skill-material-ownership-supplement.json',P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'};assert {Path(x['target'])for x in plan['targets']}==allowed
for row in plan['targets']:
 f,c=Path(row['target']),Path(row['candidate']);assert c.is_relative_to(D/'candidate');h.guard(f);h.guard(c);before=h.state(f);assert (None if before is None else before['sha256'])==row['pre_sha256'];assert before is None or before['mode']==row['pre_mode']==row['post_mode']==0o644;data=c.read_bytes();assert h.digest(data)==row['post_sha256'];payloads.append((dict(row,target_path=str(f),expected_mode='0644'),f,data))
if not a.apply:print(json.dumps({'preflight':'PASS','Source_targets':5,'Q201_R0_actual_binding':True,'writes':0}));raise SystemExit(0)
f=D/'SOURCE5-ACTUAL-CAS-RECEIPT.json';assert not f.exists();published=[];failure=None
try:
 for row,target,data in payloads:h.publish(row,target,data,published)
 watches();posts=[dict(path=str(t),**h.state(t))for _,t,_ in payloads];assert all(x['sha256']==row['post_sha256'] and x['mode']==0o644 for (row,_,_),x in zip(payloads,posts))
except BaseException as error:
 failure={'type':type(error).__name__,'detail':str(error)[:1024]};posts=[dict(path=str(t),state=h.state(t))for _,t,_ in payloads]
result={'ok':failure is None,'plan_sha256':sha(planpath),'Root_authorization_sha256':a.authorization_sha256,'Root_native_acceptance_sha256':a.native_acceptance_sha256,'authorized_Q200_to_Q201_prestate_supersession':True,'published_exact_prefix':published,'targets':posts,'failure':failure,'rollback':False,'new_parent_dirs':[],'Live_Current_Queue_HostMemory_DB_writes':0,'Current_new_Source_window_stale':True};f.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(1 if failure else 0)
