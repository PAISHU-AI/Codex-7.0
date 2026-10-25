"""Actual observe-only before/after; no memory union, restore or byte writes."""
import runpy,json,os
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'NATIVE-TRUSTED-V8.py'));e=d['engine'];q=d['queue']();tid='VERIFY-POST-FRESH-MEMORY-SETTLEMENT';assert q['tasks'][tid]['status']=='READY';revision=q['revision'];profile=e._v8_profile(q)
def save(name,data):
 p=R/name;p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');os.chmod(p,0o600);return p
before=e.current_profile_memory_snapshot(q);bp=save(f'ACTUAL-MEMORY-BEFORE-{revision}.json',{'observed_at':e.now(),'snapshot':before,'Host_memory_writes':0,'plaintext_interpretation':False})
profile.policy().recheck()
after=e.current_profile_memory_snapshot(q);ap=save(f'ACTUAL-MEMORY-AFTER-{revision}.json',{'observed_at':e.now(),'snapshot':after,'Host_memory_writes':0,'plaintext_interpretation':False});assert before==after,'actual memory drift, stop'
refs=[str(x.relative_to(d['PROJECT'])) for x in (bp,ap)]
settlement={'schema_version':'paishu-ceo-agent/fresh-memory-settlement-v8','before':before,'after':after,'observed_changes':False,'agent_runtime_mutation':False,'actor_attribution':'unknown','audit_evidence_refs':refs,'durable_memory_union_authorized':False,'settlement_status':'current_profile_ready','successor_required':False,'profile_binding':e.current_memory_profile_binding(d['PROJECT']),'source_selection':profile.source_binding(),'current_pre_hashes':{x:e.sha256_path(Path(x)) for x in e._current_exact_six(q)}}
profile.validate_settlement(settlement,'SUCCEEDED');profile.live_binding(q,settlement)
v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':'SUCCEEDED','redacted_summary':'Actual current before/after memory snapshots equal, actorunknown/raw observation unchanged (actual count retained in result). New Roote726301b Sourceprofile/nativeV8 binding verified; Host/Portable memory writes zero, Current build not yet performed.','evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,'memory_settlement':settlement};e.validate_result(v,tid,q['tasks'][tid],q)
p=save(f'ACTUAL-V8-MEMORY-ZEROCHANGE-SETTLEMENT-{revision}.json',v);q=e.claim_task(d['QUEUE'],tid,'sol-primary',180,revision);q=e.complete_task(d['QUEUE'],tid,p,q['revision']);print(json.dumps({'revision':q['revision'],'status':q['tasks'][tid]['status'],'result_path':str(p),'result_sha256':e.sha256_path(p),'raw_difference_count':after['raw_difference_count'],'raw_memory_parity':after['raw_memory_parity']}))
