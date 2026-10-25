"""Freeze one current phase delegation draft; no Queue or asset writes."""
import runpy,json,copy,stat,sys
from pathlib import Path
R=Path(__file__).resolve().parent;n=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=n['engine'];q=n['queue']();phase=sys.argv[1]
tid,record=next((k,v) for k,v in q['tasks'].items() if v['status']=='WAITING_APPROVAL' and v['definition'].get('phase_slice_binding',{}).get('phase')==phase)
b=record['definition']['phase_slice_binding'];rev=q['revision'];O=n['PROJECT']/'00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002'
source=phase=='A3';name='SOURCE14' if source else 'CURRENT6';old=O/'root-observations'/('SOURCE14-DELEGATION-A1-APPROVAL-112.json' if source else 'CURRENT6-DELEGATION-A2-APPROVAL-115.json')
a=json.loads(old.read_text());a.update(task_id=tid,decision='waiting_approval',binding_revision=rev,plan_digest=q['plan_digest'],target_bindings_digest=q['target_bindings_digest'],engine_sha256=e.engine_sha256(),phase_slice_bindings_digest=q['phase_slice_bindings_digest'],issued_at=e.now(),rationale='Only readonly delegation to required fixed exact14 refresh or Current build prerequisite; no asset writer authorization. Root actual READY execution gates remain separate.')
for key in (set(a)&set(b))-{'schema_version'}:a[key]=b[key]
def save(name,v):
 p=R/name;p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');p.chmod(0o600);return p
if source:
 bundle=json.loads((R/'GATE20-PLAN-BUNDLE-109.json').read_text());plan=bundle['plan'];plan.update(operation='source14-readonly-fixed-prerequisite-delegation',queue_binding={'queue_id':q['queue_id'],'queue_path':str(n['QUEUE']),'queue_revision':rev,'queue_sha256':e.sha256_path(n['QUEUE']),'catalog_sha256':q['catalog_sha256'],'queue_plan_digest':q['plan_digest'],'queue_target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest']},targets=[{'realpath':p,'pre_sha256':b['current_pre_hashes'][p],'pre_mode':stat.S_IMODE(Path(p).stat().st_mode),'target_parent_directory':None} for p in b['target_realpaths']],implementation=['Readonly typed defer to fixed REMEDIATE-REFRESH-MANIFESTS; zero Source14 asset writes. Actual READY writer needs separate Root exact authority.'])
 plan.pop('plan_digest',None);plan['plan_digest']=e.sha256_bytes(e.canonical_json(plan));auth={'status':'waiting_approval','decision':None,'reason':'Root source14 readonly prerequisite delegation only','plan_digest':plan['plan_digest']};auth['authorization_digest']=e.sha256_bytes(e.canonical_json(auth));bundle['authorization']=auth
 bp=save(f'{name}-DELEGATION-PLAN-BUNDLE-V2-{rev}.json',bundle);e.validate_persisted_plan_bundle(bp,e.sha256_path(bp),q,n['QUEUE']);a.update(plan_authorization_bundle_path=str(bp),plan_authorization_bundle_sha256=e.sha256_path(bp))
else:
 a.pop('plan_authorization_bundle_path',None);a.pop('plan_authorization_bundle_sha256',None)
ap=save(f'{name}-DELEGATION-APPROVAL-DRAFT-V2-{rev}.json',a);test=copy.deepcopy(a);test['decision']='approved';e.validate_approval(test,q,tid,queue_path=n['QUEUE']);print(json.dumps({'task_id':tid,'revision':rev,'draft':str(ap),'draft_sha256':e.sha256_path(ap),'stock_validator':True}))
