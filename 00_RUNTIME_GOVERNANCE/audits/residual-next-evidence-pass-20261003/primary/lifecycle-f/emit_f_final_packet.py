import json,hashlib,datetime,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/lifecycle-f'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-next-evidence-successor-f.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
q=json.loads(Q.read_text())
assert q['current_stage']=='CLOSEOUT' and q['state']=='PARTIAL'
assert not any(r['lease'] for r in q['tasks'].values())
keys=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in keys)
required={}
for k in keys:
 r=q['tasks'][k];ev=r.get('command_evidence')
 if k=='VERIFY-BUILD-CURRENT-PACKAGE':
  f=O/'F-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json';ev=json.loads(f.read_text())
 elif k=='VERIFY-REGISTRY-DISCOVERY':
  f=O/'F-ACTUAL-REGISTRY36-AND-NAMED18-RECEIPT.json'
  ev={'exit_code':None,'command_not_run':True,'scope':'actual36wholefile parity+18named samples17duties1boundary','evidence_sha256':sha(f)}
 else:
  f=O/(k+'-NATIVE-RECEIPT.json')
 required[k]={'status':r['status'],'attempts':r['attempts'],'evidence_receipt_path':str(f),'evidence_receipt_sha256':sha(f),'actual_command':ev}
phase={}
for k,r in q['tasks'].items():
 b=r['definition'].get('phase_slice_binding')
 if b:
  result=r['result'];settlement=result.get('delegated_fixed_task_prerequisite')or result.get('delegated_current_build_prerequisite')
  assert settlement['finding_closed'] is True
  phase[b['phase']]={'task_id':k,'slice_id':b['slice_id'],'status':r['status'],'actual_native_settlement':settlement}
memory=json.loads((O/'F-ACTUAL-READINESS-RECEIPT.json').read_text())
review=json.loads((P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json').read_text())
v={'schema':'paishu/F-final-bounded-native-delivery-v1','generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'route_contract':'CEO_SCOPE_V1','mode':'REMEDIATE','match_reason':'cross_layer_runtime_governance_requires_ceo','scope':'remaining-active-manual-evidence','final_queue':{'path':str(Q),'revision':q['revision'],'sha256':sha(Q),'state':q['state'],'stage':q['current_stage'],'counts':q['counts'],'no_active_leases':True},'actual_required7':required,'G15_native_phases':phase,'Current_zip_sha256':'72b38eed8502ce78b43e9e6417e97ed9995c196f69d48efee1062c059a854064','Root_Current_physical_acceptance_sha256':'6182724774cc63d717ea09d4ae390c07707c73d1330fa7caf04b38bd9f76c0f7','Root_Current_approval_sha256':'e4528e3f115fe367078a0654fe7018d8ef158be08454154d9a07215ceabc862f','Source_engine_sha256':'46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507','source_policy_sha256':'6fd350eeefdbdabd0e4ba5731e42352ea949c6f111f7d2009b9e9a550907378f','Root_F_envelope_sha256':'fe5a5ba578660a24fc87bde42478b7467c83f342a68a5c465332c2d23fa936b9','actual_rights_categories':dict(collections.Counter(r['redistribution_status']for r in review['records'])),'Memory':{'before_after_equal':memory['before_sha256']==memory['after_sha256'],'raw_difference_count':memory['raw_difference_count'],'raw_memory_parity':False,'write_count':0},'Agent_acceptance':{'named_identities':18,'bounded_duties':17,'boundary_samples':1,'full_workflow_acceptance':False,'unnamed_acceptance':False,'backend_attestation':False},'formal_F_STATUS':{'suite_reported':953,'suite_exit_code':0,'routing_cases':35,'governance_master_cases':8,'skipcount_not_emitted':True},'historical_terminal':{'Root_control_sha256':'c528bf0f3669269fab878b27e575fc5776acf2ed691f5224c7da2b685a1ece89','actual_metadata_change_readonly_proof_sha256':'b3a49b84334285beed25a0d19b0ac8a93461c127bdc81ae466abaa6be8e2e344','old_envelope_expiry':'2026-10-10T07:24:50.611735Z','permanent_bypass':False,'active_guards_unchanged':True},'global_estimate70_accepted':False,'global100_claim':False,'residuals':['Host rawMemory precise reconciliation/write channel unproved; no writes','206manual/77recorded entries and compound/vendor/image rights remain bounded; no public/whole grant','named duties do not prove full workflow/unnamed/backend/globalprivacy/OAuth/resource grants','RLS2 is teaching-document correction, not deployed SQL/database acceptance'],'log_integrity':{'F_unique_command_index_logs_no_overwrite':True,'prior_E_checksum_first_stdout_overwrite_limitation_preserved':True,'prior_E_first_raw_stdout_complete_claim':False,'prior_failed_tests_and_queues_preserved':True},'closeout':{'iteration_route':'knowledge-only','Host_repetition_DB_write':False,'Factory_install_or_promotion':False,'Root_top_header_and_single_project_hook_owner':'Root'}}
f=O/'F-FINAL-BOUNDED-NATIVE-DELIVERY-PACKET.json';assert not f.exists();f.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'packet':str(f),'packet_sha256':sha(f),'queue':v['final_queue'],'required7':{k:r['status']for k,r in required.items()}},indent=2))
