import sys,json,hashlib,importlib.util,collections,datetime
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/primary/lifecycle-h'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('h_post_domain_actual',E)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
assert sha(review)=='fe8db308841b9e7ccc03a402ea678dd5a717142247b12c8927617505ce454dac'
counts=dict(collections.Counter(r['redistribution_status'] for r in json.loads(review.read_text())['records']))
assert counts=={'manual-review-required':206,'license-recorded-review-before-sharing':73,'reviewed-license-and-attribution':59}
snapshot=P/'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'
assert sha(snapshot)=='e38b9a99b826c78bed0a21d1320e351f44fd0a833d12347ebfc9f8b984d03c6c'
readset={str(p):sha(p) for p in [E,review,snapshot,P/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json']}
readset.update({str(p):sha(p) for p in [O/'H-DERIVED14-ACTUAL-POST119-AND-CURRENT14-PROJECTION-RECEIPT.json',O/'H-SOURCE14-PREPARED-READSET.json',O/'STATUS-AGENT-INTEGRITY-NATIVE-RECEIPT.json']})
f=O/'H-POST-DOMAINS-ACTUAL-SOURCE-READSET.json';assert not f.exists()
f.write_text(json.dumps({'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readset':readset,'rights_counts':counts,'suite_reused_from_actual_H_STATUS':True,'suite_skip_count_not_emitted':True,'no_asset_mutation':True},indent=2)+'\n')
rows={
'G01':('MANUAL_CHECK','Current Source/Live code is physically accepted and selected code parity passes after actual14. Raw disk parity and global HostMemory remain unaccepted; no all-runtime green claim.'),
'G02':('SUCCEEDED','Current V7 runtime identity was actually validated in H STATUS; unchanged entrypoints and fresh derived runtime manifest are hash-bound. This is scoped version metadata acceptance.'),
'G03':('SUCCEEDED','Current Portable authority and sole Source Route remain unchanged; G project-rule collector exit0 is reused with unchanged rule sources. Source promotions were independently approved and verified by Root.'),
'G04':('MANUAL_CHECK','Prior F 18 actual named identities have17 bounded duty samples and1 boundary sample, independently accepted. Native client rendering, unnamed routing and complete workflows/backend attestation are not established.'),
'G05':('MANUAL_CHECK','SourceReview real current338 rows:206 manual,73 recorded-review-before-sharing,59 reviewed-attribution. Root Source9 four subtrees and three component acceptance is component-scoped; vendor/image and compound rights gaps remain. No public or whole-package grant.'),
'G06':('MANUAL_CHECK','Actual new H STATUS953 suite exit0,35/35 routing and8/8 GovernanceMaster are reused without rerunning the suite. Its stdout does not emit a skipcount. Named18 samples do not prove full workflows or unnamed/backend identity.'),
'G07':('SUCCEEDED','Mandatory ordered Live bootstrap was actually read this turn; preference entrypoint code remains current under accepted Source/Live parity. Raw HostMemory historical byte parity is separately manual.'),
'G08':('MANUAL_CHECK','H global-memory collector returned a real finding signal; Host-owned byte parity is unaccepted. G08 remains report-only/manual-only with zero targets and no overwrite/reset/sync/body write.'),
'G09':('SUCCEEDED','H project-memory evidence collector exit0 is reused with unchanged project evidence and relationship source. Current bounded Source corrections are retained in Root transaction receipts; no global memory propagation is inferred.'),
'G11':('MANUAL_CHECK','Public stable/experimental Host schemas and official documentation are accepted, with explicit boundary refusals. OAuth/admin/resource grants, all connectors/provider workflows, privacy and backend identity remain unproven.'),
'G12':('MANUAL_CHECK','Only bounded actual native command calls and supported script paths are evidenced. No timer/background automation/install; automation behavior outside observed calls remains manual.'),
'G13':('MANUAL_CHECK','Independent G privacy collector retains its bounded diagnostics. No secret/raw-session payload is retained in postAudit artifacts; global privacy and Host resource permissions are not declared accepted.'),
'G14':('MANUAL_CHECK','H Source restore dry-run and actualSTATUS0 are retained; current restore script and validator remain unchanged. Actual restore of the forthcoming new Current is still required.'),
'G15':('MANUAL_CHECK','H independent mandatory14 is actually applied. Actual projected ZIP comparison shows exactly2 current Source metadata members differ from unchanged G9b05 package. Initial H audit had noG15 Finding; this later post14 observed stale state requires ordinary fixed6 and required7 under new Root/platform exact approval, without inventing a preFinding or delegated phase.')}
for domain,(outcome,summary) in rows.items():
 q=m.load_queue(Q);name='VERIFY-POST-AUDIT-'+domain;assert q['tasks'][name]['status']=='READY'
 v={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':['H-POST-DOMAINS-ACTUAL-SOURCE-READSET.json','H-DERIVED14-ACTUAL-POST119-AND-CURRENT14-PROJECTION-RECEIPT.json','H-SOURCE14-PREPARED-READSET.json','Root-bounded18:57884cd0bfe98488c254036c1801e0ffbda8ea43b98c010a220b7128d097ef71'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 if domain=='G08':v['evidence_refs'].append('AUDIT-GLOBAL-MEMORY:'+q['tasks']['AUDIT-GLOBAL-MEMORY']['command_evidence']['stdout_sha256'])
 if domain=='G15':v['evidence_refs'].append('finding-signal:stale')
 
 f=O/(name+'-H-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n')
 m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'h-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision'])
 print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}),flush=True)
