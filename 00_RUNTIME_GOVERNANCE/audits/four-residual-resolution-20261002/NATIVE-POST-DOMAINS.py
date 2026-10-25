"""Fresh bounded post domain evidence; sole native queue writer, no asset writes."""
import runpy,json
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'NATIVE-TRUSTED-V8.py'));e=d['engine'];P=d['PROJECT'];Q=d['QUEUE'];q=d['queue']()
tid='VERIFY-POST-AUDIT-G10';assert q['tasks'][tid]['status']=='READY';outer=e.handler_argv(q,tid,Q);e.preflight_handler_argv(q,tid,outer,Q);native=e.subprocess.run;captures=[]
def record(*args,**kwargs):
 v=native(*args,**kwargs);argv=args[0] if args else kwargs.get('args')
 if argv==outer:
  for stream in ('stdout','stderr'):(R/(tid+'.'+stream+'.txt')).write_bytes(getattr(v,stream))
  captures.append({'argv':argv,'exit_code':v.returncode,'stdout_sha256':e.sha256_bytes(v.stdout),'stderr_sha256':e.sha256_bytes(v.stderr)})
 return v
e.subprocess.run=record;out=e.execute_task(Q,tid,q['revision']);e.subprocess.run=native;assert len(captures)==1
p=R/(tid+'.ACTUAL.json');p.write_text(json.dumps({'task_id':tid,'actual_revision':out['revision'],'status':out['tasks'][tid]['status'],'result':out['tasks'][tid]['result'],'command_evidence':out['tasks'][tid]['command_evidence'],'capture':captures[0]},indent=2)+'\n');p.chmod(0o600);print(tid,out['revision'],out['tasks'][tid]['status'],flush=True)
source='root-observations/FINAL-SOURCE-PROFILE-INDEPENDENT-ACCEPTANCE.json';exact='EXACT14-POST-PRIMARY-ACCEPTANCE.json'
rows={
'G01':('SUCCEEDED','Fresh independently accepted Source338 code parity, policy recheck and exact14 posts; rawQuark536 metadata and mode3 limits preserved.',[source,exact]),
'G02':('SUCCEEDED','Bounded Current-only Source authority and public failclosed guard current; no public rights, external grants or Host Memory write authority.',[source,'root-observations/PUBLIC-GUARD-PROMOTED-SOURCE-ACCEPTANCE.json']),
'G03':('SUCCEEDED','Registered runtime and unchanged source contracts retained; newSource4 public rejection guard independently accepted, no Agent definitions changed.',[source,'root-observations/PUBLIC-GUARD-PROMOTED-SOURCE-ACCEPTANCE.json']),
'G04':('MANUAL_CHECK','Current-chat cards directly accepted by user; native global rendering, automatic Host role routing and backend attestation remain unknown.', ['STATUS-RAW-BOUNDARIES.json']),
'G05':('MANUAL_CHECK','Full legacy public/colleague payload generation now fails closed; actual267proof and213 classifications retain no distribution grants. Rawweb attribution-without-license remains nonzero.', ['rights-evidence/CLASSIFICATION213.json','POST-SOURCE-REVIEW.json']),
'G06':('SUCCEEDED','Canonical route/Agent/Skill source definitions unchanged and finalSource338 mapping approved; no role identity or model backend inferred.',[source]),
'G07':('SUCCEEDED','Current Source selected-code lifecycle observations retained; no Live preference/snapshot changes in this guard repair; rawprivate runtime excluded.',[source]),
'G08':('MANUAL_CHECK','Fresh325Portable/174Host file hash snapshot independently retains226raw differences and actorunknown; supported exact-byte reconciliation absent in bounded review, no import/reset/overwrite.', ['memory-channel/FRESH-RAW-MEMORY-PATH-HASH-SNAPSHOT.json','memory-channel/MEMORY-CHANNEL-REVIEW.json','POST-CANONICAL-MEMORY.json']),
'G09':('SUCCEEDED','Fresh actual project evidence auditor exit0; Source guard receipts indexed in audit; no new ledger/graph changes required.', ['POST-PROJECT-EVIDENCE.json']),
'G11':('MANUAL_CHECK','Six named component calls retain qualifications/CFOpartial, firstcap stops further roles;18TOML metadata and five own authenticated profiles do not prove full18/anonymous routing/backend.', ['PRIMARY-BOUNDED-EVIDENCE-ACCEPTANCE.json','agent-wave/ACTUAL-CAPACITY-STOP.json']),
'G12':('MANUAL_CHECK','Five own profile responses prove only limited authenticated account metadata; remote automation scope/admin/E2E not tested, no external writes.', ['PRIMARY-BOUNDED-EVIDENCE-ACCEPTANCE.json']),
'G13':('MANUAL_CHECK','Metadata-only privacy boundary and restricted account identifiers; no token/browser/session bodies read, no global privileged/remote privacy acceptance.', ['STATUS-RAW-BOUNDARIES.json','PRIMARY-BOUNDED-EVIDENCE-ACCEPTANCE.json']),
'G14':('MANUAL_CHECK','Actual exactstage6 disposal closed independently; this newSource requires newCurrent restore/full gates, rawMemory restore remains excluded.', ['root-observations/STAGE6-INDEPENDENT-ACCEPTANCE.json',exact]),
'G15':('MANUAL_CHECK','Actual newSource4 and derived14 staleCurrent5b89; freshpolicy oldZIP check rights_zip_inventory nonzero preserved. Build and newpackage gates pending.', ['POST-PACKAGE-FRESHNESS.json',source])}
for dom,(outcome,summary,refs) in rows.items():
 tid='VERIFY-POST-AUDIT-'+dom;q=d['queue']();assert q['tasks'][tid]['status']=='READY';paths=[R/x for x in refs];assert all(x.is_file() for x in paths),refs
 v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':outcome,'redacted_summary':summary,'evidence_refs':[str(x.relative_to(P)) for x in paths],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};e.validate_result(v,tid,q['tasks'][tid],q);p=R/(tid+'.json');assert not p.exists();p.write_text(json.dumps(v,indent=2)+'\n');p.chmod(0o600);c=e.claim_task(Q,tid,'sol-primary',180,q['revision']);out=e.complete_task(Q,tid,p,c['revision']);print(tid,out['revision'],out['tasks'][tid]['status'],flush=True)
