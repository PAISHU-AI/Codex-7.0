import runpy,json,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'NATIVE-TRUSTED-V8.py'));e=n['engine'];q=n['queue']()
assert q['tasks']['VERIFY-RELEASE']['status']=='SUCCEEDED'
def complete(tid,summary,refs,outcome='SUCCEEDED'):
 global q
 q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision'])
 v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':outcome,'redacted_summary':summary,'evidence_refs':[str(x.relative_to(n['PROJECT'])) for x in refs],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 p=HERE/(tid+'.json');p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');q=e.complete_task(n['QUEUE'],tid,p,q['revision'])
complete('VERIFY-FINAL-STATUS','New internal Current actual build, parity, freshness, checksum, scoped restore and complete native Release succeeded. Global remains partial: public rights, raw Host memory226, bounded fresh-Agent scope/backend unknown, external automation/privacy and UI visibility; initial Live collector incident preserved. No Source/Live/Host memory mutation in verification.',[HERE/'VERIFY-RELEASE-ACTUAL-STREAM-RECEIPT.json',HERE/'VERIFY-RESTORE.json',HERE/'POST-093001-STRICT-FREEZE.json',HERE/'INCIDENT-NATIVE-MEMORY-CALLER-LIVE-ROOT.json'])
fp={'schema_version':'paishu-ceo-agent/task-fingerprint-v1','event_id':'event-20261001-sol-remaining-lifecycle-remediate','run_id':q['run_id'],'observed_at':e.now(),'goal_class':'runtime-remaining-lifecycle-remediate','output_type':'internal-current-and-evidence','workflow_steps':['source-snapshot','live-mirror','source-freeze','post-audit','memory-observe','current-build','scoped-restore','release','closeout'],'owner_capabilities':['ceo-evidence-readiness-audit','ceo-runtime-asset-governance'],'validation_status':'partial','failure_category':'external-facts-manual','source_ref_hash':'sha256:'+hashlib.sha256((HERE/'VERIFY-RELEASE-ACTUAL-STREAM-RECEIPT.json').read_bytes()).hexdigest(),'sensitive_data_included':False}
cli=n['PROJECT']/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py'
spec=importlib.util.spec_from_file_location('final_store_validate',cli);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);m.validate_fingerprint(fp)
f=HERE/'REMEDIATE-FINGERPRINT.json';f.write_text(json.dumps(fp,indent=2)+'\n');complete('REMEDIATE-CLOSEOUT-FINGERPRINT','One actual redacted REMEDIATE fingerprint validated; no raw payload or automatic evolution authority.',[f])
old=json.loads((HERE/'AUDIT-REPETITION-STORE-EXACT-APPROVAL-PACKET-92.json').read_text());store=Path(old['store_path']);tid='REMEDIATE-CLOSEOUT-REPETITION-RECORD'
pkt={**old,'queue_revision':q['revision'],'queue_sha256':hashlib.sha256(n['QUEUE'].read_bytes()).hexdigest(),'task_id':tid,'task_status':q['tasks'][tid]['status'],'store_pre_sha256':hashlib.sha256(store.read_bytes()).hexdigest(),'fingerprint_path':str(f),'fingerprint_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'event_id':fp['event_id']}
pkt['record_argv']=['python3','-B',str(cli),'record','--database',str(store),'--fingerprint',str(f),'--confirm-redacted']
p=HERE/'REMEDIATE-REPETITION-STORE-EXACT-APPROVAL-PACKET.json';p.write_text(json.dumps(pkt,indent=2)+'\n');print(json.dumps({'revision':q['revision'],'store_task_status':q['tasks'][tid]['status'],'packet_path':str(p),'packet_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}))
