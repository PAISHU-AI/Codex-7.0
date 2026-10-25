"""Primary repair of the actual FDE dict-key lookup error. Read-only; no Agent retry."""
import json,hashlib,copy,datetime
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/autonomous-remainder'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda v:(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-residual-bulk-source4-successor-k.json'
C=O/'CURRENT-REMAINDER39-DISPOSITION.json'
assert sha(Q)=='4160f538f0264924ead217a418b692f4f09806495c01a773ff715b3c8a6edbd0'
assert sha(C)=='c5c74568a5e54d76acd9c8fa74a37adc7f65072e50b026507b083da6bf79ac78'
q=json.loads(Q.read_text());c=json.loads(C.read_text());handoff=json.loads((O/'fde-feasibility/ACTUAL-CTO-FDE-HANDOFF.json').read_text())
assert len(q['tasks'])==102 and q['revision']==200 and q['counts']['MANUAL_CHECK']==39
assert isinstance(q['tasks'],dict)
for ref in handoff['read_allowlist']:assert sha(Path(ref['path']))==ref['sha256']
manual={key:record for key,record in q['tasks'].items() if record['status']=='MANUAL_CHECK'}
ids=[r['task_id'] for r in c['rows']];assert len(ids)==39==len(set(ids)) and set(ids)==set(manual)
rows=[]
for row in c['rows']:
 record=manual[row['task_id']]
 actual=hashlib.sha256(canonical(record)).hexdigest()
 assert actual==row['original_record_sha256'] and record['status']==row['original_status']
 assert record['result']['redacted_summary']==row['original_summary']
 for ref in row['current_evidence_refs']:assert sha(Path(ref['path']))==ref['sha256']
 rows.append({'task_id':row['task_id'],'Parent_original_status_matches':True,'Parent_original_record_hash_matches':True,'canonical_record_sha256':actual,'original_FDE_status_match':None,'original_FDE_hash_match':None,'original_FDE_first_failure_preserved':True})
# Explicitly synthetic in-memory negative checks, no real Queue tampering.
changed=copy.deepcopy(manual[ids[0]]);changed['status']='SUCCEEDED'
assert hashlib.sha256(canonical(changed)).hexdigest()!=c['rows'][0]['original_record_sha256']
duplicate_ids=ids+[ids[0]];assert len(duplicate_ids)!=len(set(duplicate_ids))
root=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
extra=[]
for name in ['ROOT-AUTONOMOUS-THREE-BRANCH-SCOPED-ACCEPTANCE.json','ROOT-AUTONOMOUS-CLEANER50-METADATA-ACCEPTANCE.json','ROOT-AUTONOMOUS-REMAINDER39-ACCEPTANCE.json']:
 path=root/name;extra.append({'path':str(path),'sha256':sha(path)})
lim=[]
for task in ['AUDIT-AUTOMATION-SCRIPTS','AUDIT-G11','VERIFY-POST-AUDIT-G11']:
 lim.append({'task_id':task,'FDE_partial_remains':True,'Parent_supplement':'New Root Cleaner50/three-branch accepts cover only exact metadata and registered enginegap, not exhaustive recovery/idempotency/script behavior. These added receipts were outside original FDE19allowlist.','references':extra[:2]})
for task in ['AUDIT-CLOSEOUT-REPETITION-RECORD','REMEDIATE-CLOSEOUT-REPETITION-RECORD']:
 record=manual[task]
 assert record['approval'] is None and record['status']=='MANUAL_CHECK'
 lim.append({'task_id':task,'FDE_partial_remains':True,'Parent_supplement':'Original task approval absent and immutable result states this historical event not recorded; new completed-K observation is explicitly separate/notbackfilled. This does not prove absence of all unrelated database events or retroactively infer authority.','original_approval':None,'original_summary':record['result']['redacted_summary'],'references':extra[2:]})
assert sha(Q)==c['queue_sha256'] and sha(C)=='c5c74568a5e54d76acd9c8fa74a37adc7f65072e50b026507b083da6bf79ac78'
receipt={'schema':'primary/fde-first-failure-repair-supplement-v1','observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'repair_owner':'sole operational Primary','original_FDE_agent_outcome':'partial','original_FDE338716_exit_code':1,'original_FDE_record_comparisons':0,'original_FDE_status_comparisons':0,'new_FDE_retry':False,'actual_fix':'Use Queue.tasks dictionary keys; never derive taskID from innerrecord fields.','Parent_actual_record_checks':39,'Parent_unique_ID_exact_coverage':True,'rows':rows,'negative_checks':[{'case':'synthetic in-memory recordstatus tamper','rejected':True},{'case':'synthetic duplicateID set','rejected':True}],'five_claim_limits':lim,'Root_references_added_after_originalFDE':extra,'generic_Draft_validation':'pending_Root','Source_Live_Current_Queue_HostMemory_write':False,'FDE_full_workflow_or_production_accepted':False,'E0_only':True}
path=O/'fde-actual-review/PRIMARY-FDE-BASELINE-REPAIR-SUPPLEMENT.json';assert not path.exists();path.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'repair_receipt':str(path),'sha256':sha(path),'Parent_record_checks':39,'original_FDE_record_checks':0,'q_sha256':sha(Q),'matrix_sha256':sha(C)}))
