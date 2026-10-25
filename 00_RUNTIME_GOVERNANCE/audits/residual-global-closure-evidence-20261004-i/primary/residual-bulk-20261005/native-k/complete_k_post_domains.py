import sys,json,hashlib,importlib.util,collections,datetime
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/native-k'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-residual-bulk-source4-successor-k.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('k_post_domain_actual',E)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
assert sha(review)=='64f6b9abda5a33394331e977291a27a8cebc55de4e972a8ae3dcc0f27041b352'
counts=dict(collections.Counter(r['redistribution_status'] for r in json.loads(review.read_text())['records']))
assert counts=={'manual-review-required':206,'license-recorded-review-before-sharing':65,'reviewed-license-and-attribution':67}
snapshot=P/'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'
assert sha(snapshot)=='53d24b4214f8f7096e2fcaf4829938699ed6161357291c474ea80b3de86b4420'
readset={str(p):sha(p) for p in [E,review,snapshot,P/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json']}
readset.update({str(p):sha(p) for p in [O/'K-DERIVED14-ACTUAL-POSTSTATE.json',O/'K-SOURCE14-UNCHANGED-PRESTATE-READSET.json',O/'STATUS-AGENT-INTEGRITY-NATIVE-RECEIPT.json']})
f=O/'K-POST-DOMAINS-ACTUAL-SOURCE-READSET.json';assert not f.exists()
f.write_text(json.dumps({'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readset':readset,'rights_counts':counts,'suite_reused_from_actual_K_STATUS':True,'suite_skip_count_not_emitted':True,'no_asset_mutation':True},indent=2)+'\n')
rows={
'G01':('MANUAL_CHECK','Current Source/Live code is physically accepted and selected code parity passes after actual14. Raw disk parity and global HostMemory remain unaccepted; no all-runtime green claim.'),
'G02':('SUCCEEDED','Current V7 runtime identity was actually validated in K STATUS; unchanged entrypoints and fresh derived runtime manifest are hash-bound. This is scoped version metadata acceptance.'),
'G03':('SUCCEEDED','Current Portable authority and sole Source Route remain unchanged; K project-rule collector exit0 is reused with unchanged rule sources. Source promotions were independently approved and verified by Root.'),
'G04':('MANUAL_CHECK','Root coverage18 accepts16 limited local workflows,4fresh and12historical, with FDE/SG positive gaps. Native client rendering, unnamed routing and complete workflows/backend attestation are not established.'),
'G05':('MANUAL_CHECK','SourceReview real current338 rows:206 manual,65 recorded-review-before-sharing,67 reviewed-attribution. Root Source4 acceptance is exact local contribution/subtree scoped; vendor/image and compound rights gaps remain. No public or whole-package grant.'),
'G06':('MANUAL_CHECK','Actual new K STATUS953 suite exit0,35/35 routing and8/8 GovernanceMaster are reused without rerunning the suite. Its stdout does not emit a skipcount. Named18 samples do not prove full workflows or unnamed/backend identity.'),
'G07':('SUCCEEDED','Mandatory ordered Live bootstrap was actually read this turn; preference entrypoint code remains current under accepted Source/Live parity. Raw HostMemory historical byte parity is separately manual.'),
'G08':('MANUAL_CHECK','K global-memory collector returned a real finding signal; Host-owned byte parity is unaccepted. G08 remains report-only/manual-only with zero targets and no overwrite/reset/sync/body write.'),
'G09':('SUCCEEDED','K project-memory evidence collector exit0 is reused with unchanged project evidence and relationship source. Current bounded Source corrections are retained in Root transaction receipts; no global memory propagation is inferred.'),
'G11':('MANUAL_CHECK','Only bounded actual native command calls and script paths are evidenced. No timer/background automation/install; behavior outside observed calls remains manual.'),
'G12':('MANUAL_CHECK','Public Host schema and metadata boundaries are historical bounded evidence. OAuth/admin/resource grants, all connectors, raw Memory reconciliation and backend identity remain unproven.'),
'G13':('MANUAL_CHECK','Independent K privacy collector retains its bounded diagnostics. No secret/raw-session payload is retained in postAudit artifacts; global privacy and Host resource permissions are not declared accepted.'),
'G14':('MANUAL_CHECK','K Source restore dry-run and actualSTATUS0 are retained; current restore script and validator remain unchanged. Actual restore of the forthcoming new Current is still required.'),
'G15':('MANUAL_CHECK','K exact14 actually applied. Finite14 projection proves two metadata changes versus unchanged historical J917 package; three new Source4 notes absent independently proved. Initial current K audit native-generated genuine G15. Current deferred phase remains pending actual exact6 and required7; no fabricated closure.')}
for domain,(outcome,summary) in rows.items():
 q=m.load_queue(Q);name='VERIFY-POST-AUDIT-'+domain;assert q['tasks'][name]['status']=='READY'
 v={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':['K-POST-DOMAINS-ACTUAL-SOURCE-READSET.json','K-DERIVED14-ACTUAL-POSTSTATE.json','K-POST14-CURRENT2-BOUNDED-PROJECTION.json','K-SOURCE14-UNCHANGED-PRESTATE-READSET.json','Root-workflow18:f4a95258f171508151fb7d5eb86d31cd0b59224dce1bcb78592a4e8a2ec6872f'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 if domain=='G08':v['evidence_refs'].append('AUDIT-GLOBAL-MEMORY:'+q['tasks']['AUDIT-GLOBAL-MEMORY']['command_evidence']['stdout_sha256'])
 if domain=='G15':
  ce=q['tasks']['AUDIT-PACKAGE-FRESHNESS']['command_evidence'];assert ce['finding_signal'] is True
  v['evidence_refs']+=['AUDIT-PACKAGE-FRESHNESS:'+ce['stdout_sha256'],'stderr:AUDIT-PACKAGE-FRESHNESS:'+ce['stderr_sha256'],'Root-note-absence:9bacb1965e9f2dc1f5ae8bc39472d5e4695ccc68d9fcbf8072467ba84528113f']
 
 f=O/(name+'-K-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n')
 m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'k-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision'])
 print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}),flush=True)
