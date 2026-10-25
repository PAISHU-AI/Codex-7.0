#!/usr/bin/env python3
from __future__ import annotations
import importlib.util, json, os, stat
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE '); ROOT=Path(__file__).resolve().parent
SOURCE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-tier-fixed-rebuild-r2-20260825/validate_and_apply_current6.py'
spec=importlib.util.spec_from_file_location('current6_actual_helpers',SOURCE); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); m.ROOT=ROOT; m.STAGE=ROOT/'temp-current-exact6'

def main():
    if sorted(p.name for p in m.STAGE.iterdir() if p.is_file())!=sorted(m.NAMES): raise RuntimeError('stage exact6 drift')
    if m.sha(m.QUEUE)!='9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf' or m.memory_snapshot()['difference_count']!=0: raise RuntimeError('protected drift')
    pre={str(m.CURRENT/n):m.sha(m.CURRENT/n) for n in m.NAMES}; post={str(m.CURRENT/n):m.sha(m.STAGE/n) for n in m.NAMES}
    plan={'schema_version':'paishu/current6-actual-plan-v1','status':'AUTHORIZED','target_count':6,'pre_sha256':pre,'post_sha256':post,'zip_sha256':post[str(m.CURRENT/m.NAMES[0])],'rollback':'restore6_preimages','queue_sha256':m.sha(m.QUEUE),'memory':m.memory_snapshot(),'raw_values_included':False}
    plan['target_digest']=m.shab(m.canon({'pre':pre,'post':post})); plan_sha=m.write_json('ACTUAL-CURRENT6-PLAN.json',plan)
    backups=[]; results=[]
    try:
        for name in m.NAMES:
            target=m.CURRENT/name; candidate=m.STAGE/name
            if target.is_symlink() or candidate.is_symlink() or m.sha(target)!=pre[str(target)]: raise RuntimeError('preimage drift')
            backups.append((target,target.read_bytes(),stat.S_IMODE(target.stat().st_mode))); m.atomic_replace(target,candidate.read_bytes(),stat.S_IMODE(target.stat().st_mode))
        if any(m.sha(m.CURRENT/n)!=post[str(m.CURRENT/n)] for n in m.NAMES): raise RuntimeError('poststate')
        results.append(m.gate('actual-restore-dry-run',['bash','scripts/restore_on_new_mac.sh','--dry-run'],PROJECT,'restore_ready'))
        results.append(m.gate('actual-runtime',['python3','scripts/audit_portable_runtime.py'],PROJECT,'json_ok'))
        os.environ['PAISHU_PACKAGE_PROFILE_RECEIPT']=str(ROOT/'UNIFIED-ACCEPTANCE-RECEIPT.json')
        results.append(m.gate('actual-final-release',['bash','scripts/final_release_check.sh','--package','PAISHU-Codex-Current'],PROJECT,'rc0'))
        failed=[x['gate'] for x in results if not x['safe_marker_value']]
        aggregate={'schema_version':'paishu/current6-actual-gates-v1','plan_sha256':plan_sha,'gate_receipts':{x['gate']:x['receipt_sha256'] for x in results},'failed_gates':failed,'all_green':not failed,'raw_output_emitted':False}; aggregate_sha=m.write_json('ACTUAL-CURRENT6-GATE-AGGREGATE.json',aggregate)
        if failed: raise RuntimeError('gate failure')
        if m.memory_snapshot()['difference_count']!=0 or m.sha(m.QUEUE)!=plan['queue_sha256']: raise RuntimeError('protected post drift')
    except BaseException as exc:
        rollback_error=False
        for target,data,mode in reversed(backups):
            try:m.atomic_replace(target,data,mode)
            except BaseException:rollback_error=True
        blocker={'schema_version':'paishu/current6-actual-blocker-v1','status':'ROLLBACK_INCOMPLETE' if rollback_error else 'ROLLED_BACK','error_class':str(exc),'failed_gates':[x['gate'] for x in results if not x['safe_marker_value']],'restored_preimages':None if rollback_error else 6,'source_kept':True,'raw_output_emitted':False}
        print(json.dumps({'ok':False,'blocker_sha256':m.write_json('ACTUAL-CURRENT6-BLOCKER.json',blocker),'failed_gates':blocker['failed_gates'],'rollback':not rollback_error},sort_keys=True)); return
    receipt={'schema_version':'paishu/current6-final-release-receipt-v1','status':'RELEASE_GREEN','plan_sha256':plan_sha,'aggregate_sha256':aggregate_sha,'target_count':6,'pre_sha256':pre,'post_sha256':post,'zip_sha256':post[str(m.CURRENT/m.NAMES[0])],'memory':m.memory_snapshot(),'queue_sha256':m.sha(m.QUEUE),'rollback':False,'raw_output_emitted':False}
    print(json.dumps({'ok':True,'status':'RELEASE_GREEN','receipt_sha256':m.write_json('FINAL-CURRENT6-RELEASE-RECEIPT.json',receipt),'zip_sha256':receipt['zip_sha256'],'rollback':False},sort_keys=True))

if __name__=='__main__':main()
