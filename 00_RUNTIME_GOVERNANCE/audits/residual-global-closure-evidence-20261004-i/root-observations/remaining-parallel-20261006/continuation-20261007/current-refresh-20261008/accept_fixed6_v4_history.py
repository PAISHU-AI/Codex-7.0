from execute_upgraded_current_v6 import *

def main():
    prefix=PROJECT/PREFIX/'scripts'
    sys.path.insert(0,str(prefix))
    import task_queue as r
    import postbuild_terminal_partial as t
    raw=QUEUE.read_bytes();q=json.loads(raw);qsha=hashlib.sha256(raw).hexdigest()
    assert len(q[t.FIELD]['attempts'])==6 and all(x['status']=='SUCCEEDED' for x in q[t.FIELD]['attempts']) and t.REFRESH not in q
    name='FIXED6-V4-COMPLETED'
    p=HERE/(name+'-RAW.json')
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as w:w.write(raw)
    ref=lambda p:{'relative_path':str(p.relative_to(PROJECT)),'sha256':digest(p)}
    previous=OBS/'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V4.json';prev=json.loads(previous.read_bytes())
    argv=[PYTHON,'-B',str(prefix/'postbuild_resume_cli.py'),'inspect','--root-context',str(previous),'--root-context-sha256',digest(previous),'--expected-revision',str(q['revision']),'--expected-queue-sha256',qsha,'--historical-archive']
    cp=subprocess.run(argv,cwd=PROJECT,capture_output=True)
    rr=save(HERE/(name+'-READONLY.json'),{'argv':argv,'exit_code':cp.returncode,'stdout':cp.stdout.decode(),'stderr':cp.stderr.decode(),'queue_pre_sha256':qsha,'queue_post_sha256':digest(QUEUE)})
    assert cp.returncode==0 and digest(QUEUE)==qsha,cp.stderr.decode()
    history=t.archived_bridge(r,prev)
    h={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted','queue_id':q['queue_id'],'queue_revision':q['revision'],'queue_raw_sha256':qsha,'context_raw_sha256':digest(previous),'epoch_sha256':t.sha(q[t.FIELD]),'native_base_sha256':r.sha256_bytes(r.canonical_json(history.base(q))),'readonly_receipt':rr,'source_code_hashes':prev['source_code_hashes'],'live_code_hashes':prev['live_code_hashes'],'current_post_hashes':prev['current_post_hashes'],'mutation_authority':False}
    hr=save(HERE/(name+'-HISTORY.json'),h)
    refs={'queue_archive':ref(p),'previous_context':ref(previous),'readonly_receipt':rr,'history_acceptance':hr}
    t.validate_archive(r,PROJECT,refs)
    out=save(HERE/(name+'-PREDECESSOR.json'),refs)
    print(json.dumps({'readonly_and_archive_validated':True,'revision':q['revision'],'queue_sha256':qsha,'predecessor':out}))

if __name__=='__main__':main()
