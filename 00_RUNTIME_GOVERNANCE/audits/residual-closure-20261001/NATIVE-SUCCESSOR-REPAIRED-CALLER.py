"""Stock-only exact199 supersede and unique fresh successor; no general compatibility."""
import argparse,runpy,json,hashlib,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'NATIVE-LINEAGE-FROZEN-PLAN.json'
PLAN_SHA='62dbc83c393c7614dea8e1402200d832c6f2d3b3250810851e05ea49b14026b2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PLAN)==PLAN_SHA
x=json.loads(PLAN.read_text());n=runpy.run_path(str(HERE.parent/'remaining-six-20261001/NATIVE-TRUSTED-V8.py'));e=n['engine'];old=Path(x['old_queue_path']);proof=Path(x['immutable_old_proof']);new=Path(x['successor_path']);audit=Path(x['successor_audit_directory']);original=json.loads(proof.read_text())
assert sha(proof)==x['old_pre_sha256'] and stat.S_IMODE(proof.stat().st_mode)==0o600
assert e.engine_sha256()==x['canonical_engine_sha256'] and sha(Path(x['catalog_path']))==x['catalog_sha256']
assert not new.exists() and not audit.exists() and not Path(x['prospective_post_audit_directory']).exists()
assert sha(old)=='f7f286d5f5c97d09e297dda3fc611ab214ab7f134edffb2c44bd5db592f7f032'
terminal=e.load_queue(old);e.validate_queue_termination_source(terminal,old)
assert terminal['revision']==200 and terminal['state']=='CANCELLED' and terminal['tasks']==original['tasks'] and terminal['events'][:-1]==original['events']
assert terminal['termination']['source_queue_pre_sha256']==x['old_pre_sha256'] and terminal['termination']['authorization_sha256']=='de17268f4e59de132c69731105ccf2ca471ad07157b28ebbd16aa84d89e89182'
g09plan=HERE/'DOC3-G09-EXACT3-CANDIDATE-PLAN.json';assert sha(g09plan)=='0ea1b8180cfa0234fc30c3b9ef5f58db83331c561047120fc1aa0b21f1d5714b'
for row in json.loads(g09plan.read_text())['targets']:assert sha(Path(row['target']))==row['post_sha256'] and stat.S_IMODE(Path(row['target']).stat().st_mode)==0o644
source=json.loads((HERE/'SOURCE-DOC3-EXACT-FROZEN-PLAN.json').read_text())
for row in source['targets']:assert sha(Path(row['path']))==row['post_sha256'] and stat.S_IMODE(Path(row['path']).stat().st_mode)==0o644
pre=json.loads(Path(x['Current6_prestate_path']).read_text());assert sha(Path(x['Current6_prestate_path']))==x['Current6_prestate_sha256']
for row in pre['exact_targets']:assert sha(Path(row['path']))==row['sha256'] and stat.S_IMODE(Path(row['path']).stat().st_mode)==int(row['mode'],8)
p=argparse.ArgumentParser();p.add_argument('--operation',choices=['review','successor'],default='review');p.add_argument('--authorization');p.add_argument('--authorization-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
if a.operation=='review':
 q=e.load_queue(old);assert q['revision']==200 and q['state']=='CANCELLED' and q['tasks']==original['tasks'] and q['events'][:-1]==original['events'];assert q['termination']['source_queue_pre_sha256']==x['old_pre_sha256'] and q['termination']['authorization_sha256']=='de17268f4e59de132c69731105ccf2ca471ad07157b28ebbd16aa84d89e89182';print(json.dumps({'review_pass':True,'revision':q['revision'],'tasks_preserved':True,'SourceDoc3_poststate':True,'Current6_prestate':True,'Queue_Source_Live_Current_Host_writes':0}));raise SystemExit(0)
assert a.expected_caller_sha256 and sha(Path(__file__))==a.expected_caller_sha256
ap=Path(a.authorization);assert ap.is_file() and not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600 and sha(ap)==a.authorization_sha256
v=json.loads(ap.read_text());assert a.authorization_sha256=='de17268f4e59de132c69731105ccf2ca471ad07157b28ebbd16aa84d89e89182' and v['decision']=='approved' and v['binding_revision']==199 and v['queue_pre_sha256']==x['old_pre_sha256']
if a.operation=='successor':
 q=e.load_queue(old);assert q['revision']==200 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==a.authorization_sha256
 out=e.successor_from_terminated(old,Path(x['catalog_path']),n['PROJECT'],new,x['successor_run_id'],audit);assert out['revision']==0 and out['queue_id']==original['queue_id'];e.load_queue(new)
 f=HERE/'NATIVE-UNIQUE-SUCCESSOR-ACTUAL-RECEIPT.json';f.write_text(json.dumps({'new_queue_path':str(new),'post_sha256':sha(new),'revision':0,'state':out['state'],'stage':out['current_stage'],'stock_validation':True,'old_approvals_inherited':False,'Source_Live_Current_Host_writes':0},indent=2)+'\n');print(f)
