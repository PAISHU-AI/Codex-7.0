import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-license-successor-repair-p.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('p_audit_domains',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
assessments={
'AUDIT-G04':('MANUAL_CHECK','Actual O role/routing collector outcomes are explicitly bound below. Root workflow coverage18 accepts16 limited local workflows (4fresh plus12 historical), with FDE/SG positive gaps; it is not18 full production workflows. Native visual rendering, fresh unnamed workflows and actual backend model identity remain unproved.'),
'AUDIT-AUTOMATION-SCRIPTS':('MANUAL_CHECK','Actual historical Source2 shell fixes and eight new publicCLI dimensions have staged failure/recovery, unsafe-argument and empty-array regression evidence plus14 existingcloseout tests. Existing ownership227/preferences remain accepted. This finite script coverage does not prove all installed scripts, recovery modes, idempotency or provider unsafe-flag behavior.'),
'AUDIT-TOOLS-APPS':('MANUAL_CHECK','Actual public Host stable/experimental schemas and official App-server documentation are accepted in bounded scope; OAuth/admin/resource grants, unsupported exact Host Memory bytes, anonymous routing and backend attestation remain unproved.'),
'AUDIT-G01':('MANUAL_CHECK','Canonical Source and Live code match with338 Skill metadata; runtime/parity collectors retain raw managed Host Memory and package freshness distinctions. Bounded Source acceptance is not global runtime maturity.'),
'AUDIT-G02':('SUCCEEDED','Current runtime-version and role/routing collectors exit0; active V7 prompt pair and identity remain current. No prompt mutation.'),
'AUDIT-G03':('SUCCEEDED','Current project-rule collector exit0; Canonical Portable authority and sole Source Route preserved. Current user declaration was applied as227 exact instruction ownership notes and supported metadata, plus four cold preference rules. Actual Source/Home232 and subsequent navigation7 parity was independently accepted; no Agent/engine guard mutation.'),
'AUDIT-G05':('MANUAL_CHECK','Current lifecycle/frontmatter/tier/route collectors are bound to actual outcomes and338 Source Skills match snapshot90fd. SourceReview ownership227 is reviewed_user_declaration, independent historical authorship false; its license categories remain203manual/68recorded/67attribution-reviewed. Addy54 paragraph maps and185 Framer source modules have bounded component records with full original notices; whole local additions/auxiliary/public rights remain separate.'),
'AUDIT-G06':('MANUAL_CHECK','Actual current Source-integrity outcomes are bound below; canonical43 ownership regression (original29 plus14) has passed with18 registered identities; Root workflow coverage18 accepts16 limited local paths, not18 full workflows. No P full18 workflows, fresh unnamed or backend attestation.'),
'AUDIT-G07':('MANUAL_CHECK','The new ownership cold reference and conditional preference entry match Source/Home and are independently accepted. Actual preference/global-memory collector outcomes are bound below; exact Host-managed bytes remain separately scoped. No Host Memory write.'),
'AUDIT-G08':('MANUAL_CHECK','Current global-memory/parity evidence remains manual; exact supported Host byte reconciliation/write channel is unproved. No Host Memory target or write authority.'),
'AUDIT-G09':('SUCCEEDED','Current project memory and project evidence collectors exit0; no project-private facts propagated to global Memory. Historical Root current-row and relationship repairs are read as project evidence only.'),
'AUDIT-G10':('MANUAL_CHECK','Current knowledge and project evidence outcomes are explicitly bound below; exact original-source/whole-package rights of unresolved assets remain manual. No ingestion, provider or public distribution authority.'),
'AUDIT-G11':('MANUAL_CHECK','Actual Source2 fixes and bounded fixture behavior cover closeout staged failure/recovery, exclusive append semantics, and verifier unknown/extra argument rejection before operational guards. Original zero-array first failure is preserved. This is not exhaustive script recovery/idempotency or external flag acceptance; no automation scheduled.'),
'AUDIT-G12':('MANUAL_CHECK','Public schema shows memory/status v2Ready boolean and v2ConsolidatedThreads uint32 but no raw-byte compare/export contract; no RPC was sent; tools availability does not establish every connector/account/resource grant or privacy boundary.'),
'AUDIT-G13':('MANUAL_CHECK','Independent current privacy/parity boundary remains manual. Public schema and named permission/sharing metadata are not OAuth/account/DLP/global privacy acceptance; no secrets or provider actions.'),
'AUDIT-G14':('MANUAL_CHECK','P actual restore collector evidence is assessed below. Historical O physical Current acceptance and Release FAILED attempt1 remain original facts; P requires a repaired Source3 payload and new release checks.'),
'AUDIT-G15':('MANUAL_CHECK','P current freshness is assessed from actual P collector outcomes below; no G15 stale finding is invented to obtain a rebuild. Mandatory14 and healthy or ordinary fixed6 follow real post14 evidence and exact Root decisions.')}
success_collectors={'AUDIT-G02':['STATUS-RUNTIME-VERSION','STATUS-ROLE-ROUTING'],'AUDIT-G03':['AUDIT-PROJECT-RULES','STATUS-RUNTIME-VERSION'],'AUDIT-G09':['AUDIT-PROJECT-MEMORY','STATUS-MEMORY-EVIDENCE']}
actual_summary_collectors={'AUDIT-G04':['STATUS-ROLE-ROUTING'],'AUDIT-G06':['STATUS-AGENT-INTEGRITY','STATUS-ROLE-ROUTING','AUDIT-SKILL-ROUTES'],'AUDIT-G10':['AUDIT-KNOWLEDGE','STATUS-MEMORY-EVIDENCE']}
for name,(outcome,summary) in assessments.items():
 q=m.load_queue(Q);r=q['tasks'][name]
 for collector in success_collectors.get(name,[]):
  actual=q['tasks'][collector];ce=actual.get('command_evidence')or{}
  assert actual['status']=='SUCCEEDED' and ce.get('exit_code')==0, 'hard success collector not successful: '+collector
 for collector in actual_summary_collectors.get(name,[]):
  actual=q['tasks'][collector];ce=actual.get('command_evidence')or{}
  summary+=' Actual '+collector+' status='+actual['status']+'; exit_code='+str(ce.get('exit_code'))+'.'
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
   refs.append('Root-source9-actual:c8840fcd49bfba1c8c1c3b9015972a6ad3edf8f8cebf8ddfba3265a3a8dc3814')
 if name=='AUDIT-G08':
  observed=q['tasks']['AUDIT-GLOBAL-MEMORY'];signal=(observed.get('command_evidence') or {}).get('finding_signal')
  if signal is True: refs.append('AUDIT-GLOBAL-MEMORY:'+observed['command_evidence']['stdout_sha256'])
 refs+=['Root-Source3-repair:117367e8fc0010dac4273dcfa245e300d5b349e8b51df1aed365539236c5763b','Root-NavSource6:2a4f2f6b100f819610f415aa3531023c1dcb50d83447f724b8bab465594d7f56','Root-Source237:0aec362738baeba3804b9cdfa4533e4622a1a02c67d2a755455ffe2fc5d7f206','Root-workflow-coverage18:f4a95258f171508151fb7d5eb86d31cd0b59224dce1bcb78592a4e8a2ec6872f','Root-repetition-exact-event:c81273b9101de36d3ca47d5bfd1984e05abcc63f07c04bcda4e9682f6d20da91']
 value={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':outcome,'redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};f=O/(name+'-RESULT.json');assert not f.exists();f.write_text(json.dumps(value,indent=2)+'\n');m.validate_result(value,name,r,q);q=m.claim_task(Q,name,'n-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);(O/(name+'-COMPLETION-RECEIPT.json')).write_text(json.dumps({'revision':q['revision'],'record':q['tasks'][name],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest()},indent=2)+'\n');print(json.dumps({'completed':name,'outcome':outcome,'revision':q['revision']}))
