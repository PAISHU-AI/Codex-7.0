import sys,json,hashlib,importlib.util,collections,datetime
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/lifecycle-f'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-next-evidence-successor-f.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('f_post_domain_actual',E)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
assert sha(review)=='503e5fa9cc7dda32ee0b99c6205e2237322b6eb09c87c211e894efed5289f1b5'
counts=dict(collections.Counter(r['redistribution_status'] for r in json.loads(review.read_text())['records']))
assert counts=={'manual-review-required':206,'license-recorded-review-before-sharing':77,'reviewed-license-and-attribution':55}
snapshot=P/'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'
assert sha(snapshot)=='72eee4bf080a5d03d0129d251d3f00309a88136dd8f877cc82bd89eaf0707a21'
readset={str(p):sha(p) for p in [E,review,snapshot,P/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json']}
readset.update({str(p):sha(p) for p in [O/'F-DERIVED14-ACTUAL-POST125-RECEIPT.json',O/'F-POST14-ACTUAL-SOURCE-POLICY-RECHECK.json',O/'STATUS-AGENT-INTEGRITY-NATIVE-RECEIPT.json']})
f=O/'F-POST-DOMAINS-ACTUAL-SOURCE-READSET.json';assert not f.exists()
f.write_text(json.dumps({'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readset':readset,'rights_counts':counts,'suite_reused_from_actual_F_STATUS':True,'suite_skip_count_not_emitted':True,'no_asset_mutation':True},indent=2)+'\n')
rows={
'G01':('MANUAL_CHECK','Current Source/Live code is physically accepted and selected code parity passes after actual14. Raw disk parity and global HostMemory remain unaccepted; no all-runtime green claim.'),
'G02':('SUCCEEDED','Current V7 runtime identity was actually validated in F STATUS; unchanged entrypoints and fresh derived runtime manifest are hash-bound. This is scoped version metadata acceptance.'),
'G03':('SUCCEEDED','Current Portable authority and sole Source Route remain unchanged; F project-rule collector exit0 is reused with unchanged rule sources. Source promotions were independently approved and verified by Root.'),
'G04':('MANUAL_CHECK','18 actual named identities have17 bounded duty samples and1 boundary sample, independently accepted. Native client rendering, unnamed routing and complete workflows/backend attestation are not established.'),
'G05':('MANUAL_CHECK','SourceReview real current338 rows:206 manual,77 recorded-review-before-sharing,55 reviewed-attribution. Source7/RLS2/Source8/component8 acceptance is component-scoped; vendor/image and compound rights gaps remain. No public or whole-package grant.'),
'G06':('MANUAL_CHECK','Actual F STATUS953 suite exit0,35/35 routing and8/8 GovernanceMaster are reused because validator/fixtures remain unchanged. Its stdout does not emit a skipcount. Named18 samples do not prove full workflows or unnamed/backend identity.'),
'G07':('SUCCEEDED','Mandatory ordered Live bootstrap was actually read this turn; preference entrypoint code remains current under accepted Source/Live parity. Raw HostMemory historical byte parity is separately manual.'),
'G08':('MANUAL_CHECK','F global-memory collector returned a real finding signal; Host-owned byte parity is unaccepted. G08 remains report-only/manual-only with zero targets and no overwrite/reset/sync/body write.'),
'G09':('SUCCEEDED','F project-memory evidence collector exit0 is reused with unchanged project evidence and relationship source. Current bounded Source corrections are retained in Root transaction receipts; no global memory propagation is inferred.'),
'G11':('MANUAL_CHECK','Two supported Host policy/permission metadata samples are accepted, with explicit boundary refusals. OAuth/admin/resource grants, all connectors/provider workflows, privacy and backend identity remain unproven.'),
'G12':('MANUAL_CHECK','Only bounded actual native command calls and supported script paths are evidenced. No timer/background automation/install; automation behavior outside observed calls remains manual.'),
'G13':('MANUAL_CHECK','Independent F privacy collector retains its bounded diagnostics. No secret/raw-session payload is retained in postAudit artifacts; global privacy and Host resource permissions are not declared accepted.'),
'G14':('MANUAL_CHECK','F Source restore dry-run and actualSTATUS0 are retained; current restore script and validator remain unchanged. Actual restore of the forthcoming new Current is still required.'),
'G15':('MANUAL_CHECK','Source7/RLS2/Source8/component8/terminalSource5/Snapshot1/Live26 and derived14 are physically accepted. Existing Current6cdc precedes these changes. ZIP-first exact6 replacement and required7 still require independent Root/platform approval; Current phase remains deferred.')}
for domain,(outcome,summary) in rows.items():
 q=m.load_queue(Q);name='VERIFY-POST-AUDIT-'+domain;assert q['tasks'][name]['status']=='READY'
 v={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':['F-POST-DOMAINS-ACTUAL-SOURCE-READSET.json','F-DERIVED14-ACTUAL-POST125-RECEIPT.json','F-POST14-ACTUAL-SOURCE-POLICY-RECHECK.json','Root-bounded18:57884cd0bfe98488c254036c1801e0ffbda8ea43b98c010a220b7128d097ef71'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 f=O/(name+'-F-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n')
 m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'f-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision'])
 print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}),flush=True)
