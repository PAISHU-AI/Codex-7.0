"""Root freezes the intact H evidence before any new Source promotion."""
from pathlib import Path
import sys, json, hashlib, importlib.util, datetime, os
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
a=p/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i'
d=a/'root-observations'
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(e.read_bytes())=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
opening=json.loads((p/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/root-observations/ROOT-H-OPENING-FREEZE.json').read_text())
for name,expected in opening['Source_parts_sha256'].items():
    assert sha((e.parent/'task_queue_parts'/name).read_bytes())==expected
assert sha(qp.read_bytes())=='6b7314affea551b37fab05b726e693fee795f299bd4915f4fcfd8491317f4f18'
sys.path[:0]=[str(e.parent),str(p/'scripts')]
s=importlib.util.spec_from_file_location('root_i_h193_controls',e)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
q=m.load_queue(qp)
assert q['revision']==193 and q['state']=='PARTIAL' and not any(t['lease'] for t in q['tasks'].values())
keys=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in keys)
original=p/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/root-observations/ROOT-H-FINAL-BOUNDED-NATIVE-ACCEPTANCE.json'
assert sha(original.read_bytes())=='c67757e234a828791e43659cbf386e3496fa4c7ef73c934cbd83110416a1eaea'
accepted=json.loads(original.read_text())
assert all(sha(Path(n).read_bytes())==h for n,h in accepted['current_post_hashes'].items())
settlement=q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
m.validate_v8_profile_live_binding(q,settlement)
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def save(path,value,private=False):
    assert not path.exists()
    raw=(json.dumps(value,indent=2)+'\n').encode()
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600 if private else 0o644)
    with os.fdopen(fd,'wb') as f:f.write(raw)
    return sha(raw)
template=a/'primary/I-H193-HISTORICAL-CONTROL-TEMPLATE.json'
assert sha(template.read_bytes())=='36942a8f547ee14e0f7e54f48e3d0d48cbb562454d5f7c746afb0052ff00bbda'
control=json.loads(template.read_text());c=control['source_control']
assert c['task_records_sha256']==sha(m.canonical_json(q['tasks']))
assert c['event_prefix_sha256']==sha(m.canonical_json(q['events']))
assert c['stage_prefix_sha256']==sha(m.canonical_json(q['stage_history']))
assert c['event_count']==len(q['events']) and c['stage_count']==len(q['stage_history'])
assert control['settlement_sha256']==sha(m.canonical_json(settlement))
compat={'schema':'paishu/I-Root-H193-compatible-terminal-acceptance-v1','observed_at':now,
        'original_Root_H_acceptance_path':str(original),'original_Root_H_acceptance_sha256':sha(original.read_bytes()),
        'actual_native_queue_sha256':sha(qp.read_bytes()),'queue_revision':193,'state':'PARTIAL','stage':'CLOSEOUT',
        'native_required7_accepted':True,'actual_live_profile_binding':'PASS','global_accepted':False,
        'mutation_authority':False,'counts':q['counts'],'all99_task_records_preserved_for_termination':True}
compatpath=d/'ROOT-I-H193-COMPATIBLE-ACCEPTANCE.json'
compatsha=save(compatpath,compat,True)
control['independent_acceptance_path']=str(compatpath)
control['independent_acceptance_sha256']=compatsha
cp=d/'ROOT-I-H193-TERMINAL-HISTORICAL-CONTROL.json'
controlsha=save(cp,control,True)
m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(cp),'receipt_sha256':controlsha}
m.validate_queue_termination_source(q,qp)
bindings=m.supersede_authorization_bindings(q,qp)
summary='Root authorizes only intact H193→194 CANCELLED and same-ID I AUDIT0 at exact frozen paths before new Source changes; preserves all99 records and seven successes. Source/Live/Current/HostMemory writes require later exact plan acceptance and platform gates.'
auth={'schema_version':'paishu-ceo-agent/queue-supersede-authorization-v2','operation':'supersede','decision':'approved',
      'approver':'root-host','rationale':summary,**bindings,'approval_evidence_summary':summary,
      'approval_evidence_sha256':sha(summary.encode()),'issued_at':now,'expires_on_drift':True,
      'external_side_effect':False,'data_leaves_device':False,'sensitive_data_included':False,'raw_session_content_included':False}
authpath=d/'ROOT-I-H193-SUPERSEDE-EXACT-AUTHORIZATION.json'
authsha=save(authpath,auth,True)
m.validate_supersede_authorization(auth,q,qp)
save(d/'ROOT-I-H193-CONTROLS-NATIVE-VALIDATION.json',{'native_terminal_source_validation':'PASS',
     'native_supersede_authorization_validation':'PASS','queue_unchanged':sha(qp.read_bytes())==control['source_queue_sha256'],
     'control_path':str(cp),'control_sha256':controlsha,'compatible_acceptance_sha256':compatsha,
     'authorization_path':str(authpath),'authorization_sha256':authsha,'Source_Live_Current_HostMemory_writes':0})
print(json.dumps({'control_path':str(cp),'control_sha256':controlsha,'authorization_path':str(authpath),'authorization_sha256':authsha,'native_validation':'PASS'}))
