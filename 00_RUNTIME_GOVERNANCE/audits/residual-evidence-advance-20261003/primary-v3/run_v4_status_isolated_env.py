import sys,json,hashlib,time,importlib.util,os
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3'
entry=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(entry.parent),str(p/'scripts')]
spec=importlib.util.spec_from_file_location('actual_final_required_gates',entry)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
envrel='00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json'
envsha='373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'
assert hashlib.sha256((p/envrel).read_bytes()).hexdigest()==envsha
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':envrel,'envelope_sha256':envsha}
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(p),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=envrel,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=envsha,PAISHU_RIGHTS_SELECTION=str(d/'fresh-current-source-selection-final/FRESH-SOURCE-SELECTION-POLICY.json'),PAISHU_RIGHTS_SELECTION_SHA256='9c2580fb2190747abc45dca1d8a3955a6ec4c41fabd71ece101604ce64c48647',PAISHU_RIGHTS_SELECTION_SCOPE='current-internal-only')
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v4.json'
realrun=m.subprocess.run
active=''
label=''
observation_index=0
def observation(*a,**kw):
    global observation_index
    observation_index+=1
    log_label=label+"-command"+str(observation_index)
    t=time.monotonic(); out=realrun(*a,**kw)
    (d/(log_label+'.stdout')).write_bytes(out.stdout or b'')
    (d/(log_label+'.stderr')).write_bytes(out.stderr or b'')
    (d/(log_label+'-COMMAND-RECEIPT.json')).write_text(json.dumps({'argv':a[0] if a else kw.get('args'),'exit_code':out.returncode,'elapsed_seconds':time.monotonic()-t,'stdout_sha256':hashlib.sha256(out.stdout or b'').hexdigest(),'stderr_sha256':hashlib.sha256(out.stderr or b'').hexdigest()},indent=2)+'\n')
    return out
m.subprocess.run=observation
d=d/'restore-v4-execution'
d.mkdir(exist_ok=True)
for active in sys.argv[1:]:
    label=active+'-V4-ACTUAL'
    os.environ['PAISHU_CURRENT_PROFILE_QUEUE']=str(qp)
    os.environ['HOME']='/Users/hinchamtsang'
    os.environ['CODEX_HOME']='/Users/hinchamtsang/.codex'
    os.environ['PYTHONPATH']=str(entry.parent)
    os.environ['PAISHU_PACKAGE_SOURCE_SHA256']='50939d6da0115974bff9a765a65448e988db93a4a36f4d3ef420919b28b9143b'
    if active=='STATUS-AGENT-INTEGRITY':
        for key in ('PAISHU_CURRENT_PROFILE_PROJECT','PAISHU_CURRENT_PROFILE_QUEUE_ID','PAISHU_CURRENT_PROFILE_ENVELOPE','PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256','PAISHU_CURRENT_PROFILE_QUEUE','PAISHU_RIGHTS_SELECTION','PAISHU_RIGHTS_SELECTION_SHA256','PAISHU_RIGHTS_SELECTION_SCOPE'):
            os.environ.pop(key,None)
    q=m.load_queue(qp)
    if q['tasks'][active]['status'] in {'FAILED','MANUAL_CHECK'}:
        q=m.retry_restore_task(qp,q['revision']) if active=='VERIFY-RESTORE' else m.retry_task(qp,active,q['revision'])
    pre=hashlib.sha256(qp.read_bytes()).hexdigest()
    print(json.dumps({'starting':active,'revision':q['revision'],'pre_sha256':pre}),flush=True)
    q=m.execute_task(qp,active,q['revision'])
    rec=q['tasks'][active]
    (d/(label+'-NATIVE-RECEIPT.json')).write_text(json.dumps({'revision':q['revision'],'pre_sha256':pre,'post_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'task':rec},indent=2)+'\n')
    print(json.dumps({'finished':active,'revision':q['revision'],'status':rec['status']}),flush=True)
    if rec['status']!='SUCCEEDED':sys.exit(1)
