"""Root-reviewed exact planning rebind. Default review only; no asset writer."""
import argparse,copy,hashlib,json,runpy
from pathlib import Path
REPORT=Path(__file__).resolve().parent
PLAN=REPORT/'TARGET-ORDER-REBIND-PLAN-108.json'
PLAN_SHA='167ba8d5f5c79cd075afd7606200b02ce1f84a37eaa90872c83431169b97cbec'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--execute',action='store_true');parser.add_argument('--root-approval');parser.add_argument('--root-approval-sha256');args=parser.parse_args()
    assert sha(PLAN)==PLAN_SHA,'plan drift'
    plan=json.loads(PLAN.read_text());d=runpy.run_path(str(REPORT/'NATIVE-DRIVER.py'));e=d['engine'];q=d['queue']();path=d['QUEUE']
    assert str(path)==plan['queue_path'] and sha(path)==plan['queue_sha256'] and q['revision']==108,'Queue drift'
    assert e.engine_sha256()==plan['engine_sha256'],'engine drift'
    assert not q['phase_slice_bindings'] and q['tasks']['REMEDIATE-APPROVAL-GATE']['approval'] is None and q['tasks']['REMEDIATE-APPROVAL-GATE']['status']=='WAITING_APPROVAL','approved/phase gate'
    assert not any(x['status']=='RUNNING' for x in q['tasks'].values()),'active task'
    candidate=Path(plan['candidate_path']);assert sha(candidate)==plan['candidate_sha256'],'candidate drift';rows=json.loads(candidate.read_text())
    old=q['tasks']['REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS']['definition']['finding_binding']
    assert set(rows[0]['target_realpaths'])==set(old['target_realpaths']) and rows[0]['current_pre_hashes']==old['current_pre_hashes'],'scope drift'
    assert rows[0]['target_realpaths']==e.exact14_absolute_targets(q)+e._current_exact_six(q),'native order'
    preview=copy.deepcopy(q);e.apply_target_bindings(preview,rows);e.refresh(preview);e.validate_queue_data(preview,path=path)
    assert preview['events']==q['events'] and all(preview['tasks'][k]==q['tasks'][k] for k in q['tasks'] if k!='REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS'),'history drift'
    assert preview['target_bindings_digest']==plan['new_target_bindings_digest'],'new digest'
    if not args.execute:
        print(json.dumps({'ok':True,'operation':'review','revision':108,'asset_writes':0,'queue_writes':0,'plan_sha256':PLAN_SHA}));return
    assert args.root_approval and args.root_approval_sha256,'Root approval required'
    ap=Path(args.root_approval);assert sha(ap)==args.root_approval_sha256,'Root approval drift'
    approval=json.loads(ap.read_text());assert approval.get('decision')=='approved' and approval.get('plan_sha256')==PLAN_SHA and approval.get('queue_pre_sha256')==plan['queue_sha256'],'exact Root authority'
    def operation(value):
        e.apply_target_bindings(value,rows)
        e.append_event(value,'TARGET_ORDER_REFROZEN',None,'Root exact A1 planning-only canonical order correction; approval SHA '+args.root_approval_sha256+'; historical target task result preserved')
    out,_=e.mutate(path,108,operation,expected_queue_sha256=plan['queue_sha256'])
    assert out['events'][:len(q['events'])]==q['events'] and all(out['tasks'][k]==q['tasks'][k] for k in q['tasks'] if k!='REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS'),'post history drift'
    print(json.dumps({'ok':True,'operation':'canonical-order-rebind','revision':out['revision'],'queue_post_sha256':sha(path),'asset_writes':0,'root_approval_sha256':args.root_approval_sha256}))
if __name__=='__main__':main()
