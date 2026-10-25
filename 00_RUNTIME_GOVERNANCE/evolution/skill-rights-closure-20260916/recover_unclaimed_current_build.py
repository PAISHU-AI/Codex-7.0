#!/usr/bin/env python3
from __future__ import annotations
import hashlib, importlib.util, json, sys
from pathlib import Path
queue_path=Path(sys.argv[1]).resolve(); engine=Path(sys.argv[2]).resolve(); expected_revision=int(sys.argv[3])
spec=importlib.util.spec_from_file_location('queue_engine',engine); module=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(module)
def operation(queue):
    record=queue['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']; approval=record.get('approval') or {}
    settlement=(queue['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT'].get('result') or {}).get('memory_settlement')
    if queue.get('current_stage')!='VERIFY' or record.get('status')!='READY' or record.get('lease') is not None or not approval:
        raise module.QueueError('unclaimed Current recovery source state invalid')
    if settlement.get('schema_version')!=module.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        raise module.QueueError('unclaimed Current recovery requires v5 settlement')
    policy=module.v5_selected_policy(Path(queue['project_root']),settlement)
    settlement['profile_binding']=module.v5_profile_binding(Path(queue['project_root']),policy)
    settlement_record=queue['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']
    settlement_record['redacted_summary']='Fresh v5 settlement retains stable Host/Portable divergence and refreshes the selected-profile input hashes after exact manifest regeneration.'
    settlement_record['evidence_refs']=list(dict.fromkeys(settlement_record['evidence_refs']+['profile-input-refresh:exact14']))
    module.validate_current_profile_live_binding(queue,settlement)
    targets=module._current_exact_six(queue); current={p:module.sha256_file(Path(p)) for p in targets}
    if current==approval.get('current_pre_hashes'):
        raise module.QueueError('unclaimed Current recovery has no prehash drift')
    record['status']='WAITING_APPROVAL';record['approval']=None
    module.append_event(queue,'UNCLAIMED_CURRENT_BUILD_REBIND_REQUIRED','VERIFY-BUILD-CURRENT-PACKAGE',f'exact_targets={len(targets)}; prior_task_writes=0; settlement_profile_refreshed=true')
    return current
queue,current=module.mutate(queue_path,expected_revision,operation)
print(json.dumps({'ok':True,'revision':queue['revision'],'current_pre_hashes':current},ensure_ascii=False,sort_keys=True))
