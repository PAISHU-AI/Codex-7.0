"""Exact Source3 CAS; no SourceReview/Skill/Live/Current/Queue writer."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');D=Path(__file__).resolve().parent
R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
assert a.authorization.parent==R and not a.authorization.is_symlink() and stat.S_IMODE(a.authorization.stat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256
plan_path=D/'SOURCE3-EXACT-CANDIDATE-PLAN.json';assert sha(plan_path)=='6fc2d546cdf18bb5db16b2aa2dbbc1a63a1c866ff090357f77be964e5c4322f3'
plan=json.loads(plan_path.read_text());auth=json.loads(a.authorization.read_text());assert auth['schema']=='paishu/root-release-baseline-source3-exact-authorization-v1' and auth['approved'] is True and auth['action_class']=='A1' and auth['plan_sha256']==sha(plan_path) and auth['targets']==plan['targets']
helper=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py';assert sha(helper)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e'
s=importlib.util.spec_from_file_location('baseline_source3_pinned_fd_cas',helper);h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
Q=Path(plan['native_predecessor']['path']);q=json.loads(Q.read_text());assert sha(Q)==plan['native_predecessor']['sha256'] and q['revision']==186 and q['tasks']['VERIFY-RELEASE']['status']=='FAILED' and q['tasks']['VERIFY-RELEASE']['attempts']==1 and not any(r.get('lease') for r in q['tasks'].values())
posts=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes'];assert len(posts)==6
allowed={P/'scripts/skill_ownership_declarations.py',P/'00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json',P/'tests/test_skill_ownership_declarations.py'}
assert len(plan['targets'])==3 and {Path(x['path']) for x in plan['targets']}==allowed
original_packet=json.loads((P/'00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json').read_text());candidate_packet=json.loads((D/'skill-ownership-declarations.json').read_text());assert all(candidate_packet[k]==original_packet[k] for k in original_packet if k!='schema_version')
def watches():
 assert sha(Q)==plan['native_predecessor']['sha256']
 for row in plan['protected_inputs']:
  state=h.state(Path(row['path']));assert state['sha256']==row['sha256'] and state['mode']==row['mode']
 for path,digest in posts.items():assert h.sha(Path(path))==digest
watches();payloads=[]
for row in plan['targets']:
 p,cp=Path(row['path']),Path(row['candidate_path']);assert p.is_relative_to(P) and cp.parent==D and row['operation']=='replace_exact' and row['pre_mode']==row['post_mode']==0o644
 h.guard(p);h.guard(cp);state=h.state(p);assert state['sha256']==row['pre_sha256'] and state['mode']==row['pre_mode'];data=cp.read_bytes();assert h.digest(data)==row['post_sha256'];payloads.append((dict(row,expected_mode='0644'),p,data))
if not a.apply:
 print(json.dumps({'preflight':'PASS','Source_targets':3,'O186_unchanged':True,'Current6_unchanged':True,'writes':0}));raise SystemExit(0)
receipt=D/'SOURCE3-ACTUAL-CAS-RECEIPT.json';assert not receipt.exists();published=[];failure=None
try:
 for row,p,data in payloads:h.publish(row,p,data,published)
 watches();actual=[dict(path=str(p),**h.state(p)) for _,p,_ in payloads]
except BaseException as error:
 failure={'type':type(error).__name__,'detail':str(error)[:1024]};actual=[{'path':str(p),'state':h.state(p)}for _,p,_ in payloads]
value={'ok':failure is None,'plan_sha256':sha(plan_path),'Root_authorization_sha256':a.authorization_sha256,'published_exact_prefix':published,'targets':actual,'failure':failure,'rollback':False,'Live_Current_Queue_HostMemory_DB_writes':False,'historical_baselines_declaration227_unchanged':True}
receipt.write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value));raise SystemExit(1 if failure else 0)
