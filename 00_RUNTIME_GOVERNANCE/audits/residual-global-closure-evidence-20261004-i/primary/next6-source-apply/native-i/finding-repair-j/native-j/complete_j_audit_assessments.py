import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply/native-i/finding-repair-j/native-j';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('j_audit_domains',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
assessments={
'AUDIT-G04':('MANUAL_CHECK','Actual J role/routing collector passes. Prior F17 bounded duties plus1 boundary are historical named samples only. Native visual rendering, fresh unnamed workflows and actual backend model identity remain unproved.'),
'AUDIT-AUTOMATION-SCRIPTS':('MANUAL_CHECK','Exact Source186 plus Source3/licence and native lifecycle and exact mirror callers have bounded actual validation and receipts; all installed scripts, recovery modes, idempotency and external unsafe-flag behavior are not exhaustively executed.'),
'AUDIT-TOOLS-APPS':('MANUAL_CHECK','Actual public Host stable/experimental schemas and official App-server documentation are accepted in bounded scope; OAuth/admin/resource grants, unsupported exact Host Memory bytes, anonymous routing and backend attestation remain unproved.'),
'AUDIT-G01':('MANUAL_CHECK','Canonical Source and Live code match with338 Skill metadata; runtime/parity collectors retain raw managed Host Memory and package freshness distinctions. Bounded Source acceptance is not global runtime maturity.'),
'AUDIT-G02':('SUCCEEDED','Current runtime-version and role/routing collectors exit0; active V7 prompt pair and identity remain current. No prompt mutation.'),
'AUDIT-G03':('SUCCEEDED','Current project-rule collector exit0; Canonical Portable authority and sole Source Route preserved. Current I Source186 plus Source3 licensing evidence was independently promoted by Root; no Agent/engine code mutation.'),
'AUDIT-G05':('MANUAL_CHECK','Current lifecycle/frontmatter/tier/route collectors pass and338 Source Skills match reviewed snapshot0cc. Current SourceReview remains206 manual/65 recorded/67 attribution reviewed; compound fonts/vendor/image permissions retain exact limited scope and unknowns.'),
'AUDIT-G06':('MANUAL_CHECK','Actual953 suite,35/35eval and8/8governance pass with18 registered identities; prior F17 bounded duties plus1 boundary remain historical samples only. No J full18 workflows, fresh unnamed or backend attestation.'),
'AUDIT-G07':('MANUAL_CHECK','Current user-preference/global-memory collector is manual; supported guidance metadata reads are distinct from exact Host-managed bytes. No Memory overwrite or preference authority inferred.'),
'AUDIT-G08':('MANUAL_CHECK','Current global-memory/parity evidence remains manual; exact supported Host byte reconciliation/write channel is unproved. No Host Memory target or write authority.'),
'AUDIT-G09':('SUCCEEDED','Current project memory and project evidence collectors exit0; no project-private facts propagated to global Memory. Historical Root current-row and relationship repairs are read as project evidence only.'),
'AUDIT-G10':('MANUAL_CHECK','Current knowledge collector exit0 and project evidence passes; exact original-source/whole-package rights of unresolved assets remain manual. No ingestion, provider or public distribution authority.'),
'AUDIT-G11':('MANUAL_CHECK','Bounded canonical script/caller actual cases are evidenced; exhaustive automation recovery/idempotency and external flag checks remain unproved. No new automation scheduled.'),
'AUDIT-G12':('MANUAL_CHECK','Public schema shows memory/status v2Ready boolean and v2ConsolidatedThreads uint32 but no raw-byte compare/export contract; no RPC was sent; tools availability does not establish every connector/account/resource grant or privacy boundary.'),
'AUDIT-G13':('MANUAL_CHECK','Independent current privacy/parity boundary remains manual. Public schema and named permission/sharing metadata are not OAuth/account/DLP/global privacy acceptance; no secrets or provider actions.'),
'AUDIT-G14':('MANUAL_CHECK','J actual restore collector evidence is assessed below. Historical H Current physical acceptance remains its bounded original checkpoint; J does not infer new Release success from it.'),
'AUDIT-G15':('MANUAL_CHECK','J current freshness is assessed from actual J collector outcomes below; no G15 stale finding is invented to obtain a rebuild. Mandatory14 and healthy or ordinary fixed6 follow real post14 evidence and exact Root decisions.')}
for name,(outcome,summary) in assessments.items():
 q=m.load_queue(Q);r=q['tasks'][name]
 if name in {'AUDIT-G14','AUDIT-G15'}:
  expected='AUDIT-RESTORE-DRY-RUN' if name=='AUDIT-G14' else 'AUDIT-PACKAGE-FRESHNESS'
  observed=q['tasks'][expected]
  outcome='SUCCEEDED' if observed['status']=='SUCCEEDED' else 'MANUAL_CHECK'
  summary+=' Actual '+expected+' status='+observed['status']+'; command evidence is bound below.'
 if r['status']!='READY':continue
 refs=[]
 for dep in r['definition']['depends_on']:
  rec=q['tasks'][dep];hash_value=(rec.get('command_evidence')or{}).get('stdout_sha256') or hashlib.sha256(m.canonical_json(rec.get('result'))).hexdigest();refs.append('native:'+dep+':'+hash_value)
 if name=='AUDIT-G15':
  observed=q['tasks']['AUDIT-PACKAGE-FRESHNESS'];ce=observed.get('command_evidence')or{}
  if ce.get('finding_signal') is True:
   refs.append('AUDIT-PACKAGE-FRESHNESS:'+ce['stdout_sha256'])
   refs.append('stderr:AUDIT-PACKAGE-FRESHNESS:'+ce['stderr_sha256'])
   refs.append('Root-current-note-absence:e5372e90ac322e9c4ed6c0f275152f50fca48135919777fb791cb245beee7a59')
 if name=='AUDIT-G08':
  observed=q['tasks']['AUDIT-GLOBAL-MEMORY'];signal=(observed.get('command_evidence') or {}).get('finding_signal')
  if signal is True: refs.append('AUDIT-GLOBAL-MEMORY:'+observed['command_evidence']['stdout_sha256'])
 refs+=['Root-I-Live188:e325d6a3d8b27ed34801d4b0ff9cde16c0b3c17690d9b9b125136e4425d4f660','Root-bounded18:57884cd0bfe98488c254036c1801e0ffbda8ea43b98c010a220b7128d097ef71','Root-G-Host-schema:a38e0325f579baebce36d66adc35f0cdf67bc0cd36373cc90a0a9b174c32ade3']
 value={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};f=O/(name+'-RESULT.json');assert not f.exists();f.write_text(json.dumps(value,indent=2)+'\n');m.validate_result(value,name,r,q);q=m.claim_task(Q,name,'j-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);(O/(name+'-COMPLETION-RECEIPT.json')).write_text(json.dumps({'revision':q['revision'],'record':q['tasks'][name],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest()},indent=2)+'\n');print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}))
