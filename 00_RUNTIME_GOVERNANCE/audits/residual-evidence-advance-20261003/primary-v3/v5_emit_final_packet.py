"""Small final evidence index, preserving native outcomes and raw observations."""
from pathlib import Path
import hashlib,json
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3/restore-v5-execution'
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
q=json.loads(qp.read_text())
assert q['current_stage']=='CLOSEOUT' and not any(r['lease'] for r in q['tasks'].values())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
gates={}
for task in required:
    record=q['tasks'][task]
    gate={'native_status':record['status'],'result_compact_sorted_json_sha256':hashlib.sha256(json.dumps(record['result'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'command_evidence':record.get('command_evidence'),'command_observations':[]}
    for path in sorted(d.glob(task+'-V5-ACTUAL-command*-COMMAND-RECEIPT.json')):
        value=json.loads(path.read_text())
        stem=path.name.removesuffix('-COMMAND-RECEIPT.json')
        stdout=d/(stem+'.stdout');stderr=d/(stem+'.stderr')
        assert sha(stdout)==value['stdout_sha256'] and sha(stderr)==value['stderr_sha256']
        gate['command_observations'].append({'receipt_path':str(path),'receipt_sha256':sha(path),'stdout_path':str(stdout),'stderr_path':str(stderr),**value})
    native=d/(task+'-V5-ACTUAL-NATIVE-RECEIPT.json')
    if native.exists(): gate['native_receipt']={'path':str(native),'sha256':sha(native)}
    if task=='VERIFY-BUILD-CURRENT-PACKAGE':
        path=d/'V5-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json'
        value=json.loads(path.read_text())
        assert sha(d/'V5-CURRENT6-ACTUAL-BUILD.stdout')==value['stdout_sha256']
        assert sha(d/'V5-CURRENT6-ACTUAL-BUILD.stderr')==value['stderr_sha256']
        gate['actual_external_command']=value
        path=d/'V5-CURRENT6-NATIVE-ACTUAL-COMPLETION-RECEIPT.json'
        gate['native_receipt']={'path':str(path),'sha256':sha(path)}
        gate['current_build_settlement_receipt']=record['result']['current_build_settlement_receipt']
    if task=='VERIFY-REGISTRY-DISCOVERY':
        path=d/'VERIFY-REGISTRY-DISCOVERY-COMPLETION-RECEIPT.json'
        gate['native_receipt']={'path':str(path),'sha256':sha(path)}
        gate['exit_code']=None
        gate['execution_kind']='native finite inspection; no synthetic subprocess exit code'
    gates[task]=gate
phases={task:record['result'].get('delegated_current_build_prerequisite',record['result'].get('delegated_fixed_task_prerequisite')) for task,record in q['tasks'].items() if isinstance(record.get('result'),dict) and ('delegated_current_build_prerequisite' in record['result'] or 'delegated_fixed_task_prerequisite' in record['result'])}
final={'schema_version':'paishu-residual/final-v5-bounded-delivery-v1','queue_path':str(qp),'queue_sha256':sha(qp),'queue_id':q['queue_id'],'run_id':q['run_id'],'revision':q['revision'],'state':q['state'],'current_stage':q['current_stage'],'counts':q['counts'],'no_active_leases':True,'event_count':len(q['events']),'required7':gates,'native_delegated_phases':phases,'Current_independent_Root_acceptance_sha256':'56036a2acaaab69b25c20d99b21633b1599e915bbed0459b78c4120f4af71ce0','final_source':{'validator_sha256':sha(p/'scripts/validate_paishu_ceo_agent.py'),'restore_sha256':sha(p/'scripts/verify_restored_runtime.sh'),'current_evidence_index_sha256':sha(p/'docs/memory/evidence/index.jsonl'),'source_review_sha256':sha(p/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json')},'current_rights_categories':{'manual_review_required':206,'license_recorded_review_before_sharing':85,'reviewed_license_and_attribution':47},'current_scope':'internal selected Current only; no public or whole-package licence grant','memory':{'raw_difference_count':230,'raw_parity':False,'Host_body_writes':0,'actor_attribution':'unknown'},'historical_preservation':{'older_failed_attempts_and_terminal_successor_queues_preserved':True,'old_v3_G15_order_manual_retained':True,'old_checksum_and_freshness_first_stdout_overwritten_by_old_logger':True,'limitation':'First V3 raw stdout is incomplete because that older single-file observer overwrote it with later validation observations. Native original command hashes and preserved failure evidence remain. V5 uses separate indexed files with all observed Memory diff exit1 preserved.'},'limitations':['Registry supports18 current identities/36 whole-file mirror pairs and previously accepted freshEyes, not all workflows/unnamed/backend or a new V5 spawn.','953-suite exit0 retains3 existing skips; not953 tests without skips.','Structured15 synthetic test methods and finite KU scalar source-ref compatibility are not actual ingestion/multisource/global rights acceptance.','No Provider/account action or Host Memory body overwrite/reconciliation.','Root alone owns final top-level headers, independent acceptance and one proposal-only project closeout hook.']}
path=d/'V5-FINAL-BOUNDED-DELIVERY-PACKET.json'
assert not path.exists();path.write_text(json.dumps(final,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'path':str(path),'sha256':sha(path),'revision':q['revision'],'counts':q['counts'],'state':q['state'],'no_active_leases':True}))
