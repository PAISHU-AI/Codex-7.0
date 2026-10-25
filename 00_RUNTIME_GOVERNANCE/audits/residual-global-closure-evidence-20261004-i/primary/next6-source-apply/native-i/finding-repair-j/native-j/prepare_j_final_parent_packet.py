from pathlib import Path
import json,hashlib
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply/native-i/finding-repair-j/native-j'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
q=json.loads(Q.read_text())
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][t]['status']=='SUCCEEDED' for t in required)
assert q['tasks']['REMEDIATE-CLOSEOUT']['status']=='MANUAL_CHECK'
assert not any(t['lease'] for t in q['tasks'].values())
rows={}
for t in required:
 r=q['tasks'][t]
 commands=[]
 for f in sorted(O.glob(t+'-command*-COMMAND-RECEIPT.json')):
  v=json.loads(f.read_text());commands.append({'receipt_path':str(f.relative_to(P)),'receipt_sha256':sha(f),**v})
 native=O/(t+'-NATIVE-RECEIPT.json')
 rows[t]={'status':r['status'],'attempts':r['attempts'],'native_command_evidence':r.get('command_evidence'),'native_receipt':{'path':str(native.relative_to(P)),'sha256':sha(native)} if native.exists() else None,'actual_commands':commands}
small=lambda name:{'path':str((O/name).relative_to(P)),'sha256':sha(O/name)}
out={'schema':'j-final-parent-evidence-packet-v1','queue':{'path':str(Q.relative_to(P)),'sha256':sha(Q),'revision':q['revision'],'state':q['state'],'current_stage':q['current_stage'],'counts':q['counts'],'no_active_leases':True},'required7':rows,'current':{'zip_sha256':'917e6de339ee59497e01d36341eda65bfb57ca0728450550c067414711106bf5','build_count':1,'delegated_settlement':q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt'],'root_independent_physical_acceptance_sha256':'f378e67f2828efac9962daf86e51fccafc26de117a50bad4bd4e7e7d70deb490'},'scope':{'global_accepted':False,'public_grant':False,'raw_memory_difference_count':230,'raw_memory_parity':False,'source_review_counts':{'manual_review_required':206,'license_recorded_review_before_sharing':65,'reviewed_attribution':67},'fresh_agent_evidence':'one named Eyes plus36 TOML metadata; historic F17 duties+1 boundary remains historical; no full18 workflow/backend/unnamed/OAuth/privacy proof','source14_atomic_outputs':14,'source14_content_changes':2,'source3_and_live188':'accepted earlier in this lineage, unchanged during required7','host_memory_writes':0,'primary_project_hook_executions':0},'first_failures':{'audit12_outer_log_filename':'native command logs preserved; combined outer stdout unavailable; no rerun','i_g15_evidence_namespace':'I90 semantic rejection followed exact same-ID native successor J, old records preserved','phase_tuple_return':'native binding committed before wrapper TypeError; no duplicate bind','prehash_dispatch':'before-claim unsupported kind failures; actual inspection used supported claim/complete','absolute_envelope':'before-claim rejection and old snapshot preserved; new project-relative ENV and new before/after paths used'},'closeout':small('J-FINAL-NATIVE-QUEUE-RECEIPT.json'),'memory_scoped_readiness_root_sha256':'9c4265815930ff0e2a7ef4f3b26758870825b5e33fed19db723e8013d8e41e06','source_status_note':'J STATUS953 actually passed; Release standard source-validation chain also runs as required, not an independent repeated prefix; no unreported skip-count claim'}
f=O/'J-FINAL-PARENT-EVIDENCE-PACKET.json';assert not f.exists();f.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'packet_path':str(f),'sha256':sha(f),'revision':q['revision'],'queue_sha256':sha(Q),'counts':q['counts']}))
