import sys,json,hashlib,importlib.util,collections,datetime
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/native-n'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-script-behavior-repair-successor-n.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('n_post_domain_actual',E)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
assert sha(review)=='d85e05cc21b8cf5d8c4b645909b366e08a283a57ab2df442ca467e67577055e7'
counts=dict(collections.Counter(r['redistribution_status'] for r in json.loads(review.read_text())['records']))
assert sum(r.get('ownership_review_status')=='reviewed_user_declaration' for r in json.loads(review.read_text())['records'])==227
assert counts=={'manual-review-required':206,'license-recorded-review-before-sharing':65,'reviewed-license-and-attribution':67}
snapshot=P/'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'
assert sha(snapshot)=='7c606821f614ab22ff76e66cc6d98271470d8ac6f784ffe7e3708ec903dccd01'
readset={str(p):sha(p) for p in [E,review,snapshot,P/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json']}
readset.update({str(p):sha(p) for p in [O/'N126-SOURCE14-PHYSICAL-POSTREAD.json',O/'N-SOURCE14-CURRENT-PRESTATE-READSET.json',O/'STATUS-AGENT-INTEGRITY-NATIVE-RECEIPT.json']})
f=O/'N-POST-DOMAINS-ACTUAL-SOURCE-READSET.json';assert not f.exists()
f.write_text(json.dumps({'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readset':readset,'rights_counts':counts,'suite_reused_from_actual_N_STATUS':True,'suite_skip_count_not_emitted':True,'no_asset_mutation':True},indent=2)+'\n')
rows={
'G01':('MANUAL_CHECK','Current Source/Live code is physically accepted and selected code parity passes after actual14. Raw disk parity and global HostMemory remain unaccepted; no all-runtime green claim.'),
'G02':('SUCCEEDED','Current V7 runtime identity was actually validated in N STATUS; unchanged entrypoints and fresh derived runtime manifest are hash-bound. This is scoped version metadata acceptance.'),
'G03':('SUCCEEDED','Current Portable authority and sole Source Route remain unchanged; N project-rule collector exit0 is reused with unchanged rule sources. Source promotions were independently approved and verified by Root.'),
'G04':('MANUAL_CHECK','Root coverage18 accepts16 limited local workflows,4fresh and12historical, with FDE/SG positive gaps. Native client rendering, unnamed routing and complete workflows/backend attestation are not established.'),
'G05':('MANUAL_CHECK','SourceReview real current338 rows:206 manual,65 recorded-review-before-sharing,67 reviewed-attribution. Root Source237 plus navigation6 acceptance records227 user-declared exact instruction ownership scopes; independent historical authorship is false, known third-party scope retained; vendor/image and compound rights gaps remain. No public or whole-package grant.'),
'G06':('MANUAL_CHECK','Actual new N STATUS953 suite exit0,35/35 routing and8/8 GovernanceMaster are reused without rerunning the suite. Its stdout does not emit a skipcount. Named18 samples do not prove full workflows or unnamed/backend identity.'),
'G07':('SUCCEEDED','Mandatory ordered Live bootstrap was actually read this turn; preference entrypoint code remains current under accepted Source/Live parity. Raw HostMemory historical byte parity is separately manual.'),
'G08':('MANUAL_CHECK','N global-memory collector returned a real finding signal; Host-owned byte parity is unaccepted. G08 remains report-only/manual-only with zero targets and no overwrite/reset/sync/body write.'),
'G09':('SUCCEEDED','N project-memory evidence collector exit0 is reused with unchanged project evidence and relationship source. Current bounded Source corrections are retained in Root transaction receipts; no global memory propagation is inferred.'),
'G11':('MANUAL_CHECK','Actual Source2 shell fixes and finite stage2 recovery/append and fail-closed argument cases plus14 existingcloseout tests are evidenced. These do not prove all script recovery/idempotency/flags; no automation installed.'),
'G12':('MANUAL_CHECK','Public Host schema and metadata boundaries are historical bounded evidence. OAuth/admin/resource grants, all connectors, raw Memory reconciliation and backend identity remain unproven.'),
'G13':('MANUAL_CHECK','Independent N privacy collector retains its bounded diagnostics. No secret/raw-session payload is retained in postAudit artifacts; global privacy and Host resource permissions are not declared accepted.'),
'G14':('MANUAL_CHECK','N Source restore dry-run exit0 is retained. Restore script is unchanged; Source verifier has the actual new argument guard. New Current restore remains a required later gate.'),
'G15':('MANUAL_CHECK','Old Current78185 has the two old scripts and pre-N derived14. Ownership227 is already present. Native N initial G15 binds real current freshness signal; build has not executed, so selected Current phase remains open pending exact6+required7.')}
assert m.load_queue(Q)['tasks']['VERIFY-POST-AUDIT-G10']['status'] in {'SUCCEEDED','MANUAL_CHECK'}
for domain,(outcome,summary) in rows.items():
 q=m.load_queue(Q);name='VERIFY-POST-AUDIT-'+domain;assert q['tasks'][name]['status']=='READY'
 if domain in {'G02','G03','G09'}:
  required={'G02':['STATUS-RUNTIME-VERSION'],'G03':['AUDIT-PROJECT-RULES'],'G09':['AUDIT-PROJECT-MEMORY']}[domain]
  for collector in required:
   actual=q['tasks'][collector];assert actual['status']=='SUCCEEDED' and actual['command_evidence']['exit_code']==0
 v={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':['N-POST-DOMAINS-ACTUAL-SOURCE-READSET.json','N126-SOURCE14-PHYSICAL-POSTREAD.json','N-ACTUAL-AUDIT7-FREEZE.json','N-SOURCE14-CURRENT-PRESTATE-READSET.json','Root-workflow18:f4a95258f171508151fb7d5eb86d31cd0b59224dce1bcb78592a4e8a2ec6872f'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 if domain=='G08':v['evidence_refs'].append('AUDIT-GLOBAL-MEMORY:'+q['tasks']['AUDIT-GLOBAL-MEMORY']['command_evidence']['stdout_sha256'])
 if domain=='G15':
  ce=q['tasks']['AUDIT-PACKAGE-FRESHNESS']['command_evidence'];assert ce['finding_signal'] is True
  v['evidence_refs']+=['AUDIT-PACKAGE-FRESHNESS:'+ce['stdout_sha256'],'stderr:AUDIT-PACKAGE-FRESHNESS:'+ce['stderr_sha256'],'Root-Source2-actual:97ade9b14a5dec1676322e43baad057b421f0dca0ce3f52fbd61f23ba176066c']
 
 f=O/(name+'-N-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n')
 m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'n-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision'])
 print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}),flush=True)
