from execute_upgraded_current_v6 import *

def main():
    D=OBS/'ROOT-CURRENT-REFRESH-TERMINAL-DRAFTS-V2';req=json.loads((HERE/'TERMINAL-LIFECYCLE-REQUEST-V2.json').read_bytes());names=req['final_names']
    load=lambda name:json.loads((D/name).read_bytes())
    h=load('DRAFT-HISTORY-ACCEPTANCE.json');h['decision']='accepted';assert h==json.loads((HERE/'FIXED6-V2-COMPLETED-HISTORY.json').read_bytes())
    hr=save(OBS/names['history'],h)
    vcpath=OBS/'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V2.json';v=json.loads(vcpath.read_bytes());assert load('DRAFT-VERIFICATION-CONTEXT.json')==v
    proof=load('DRAFT-LIFECYCLE-PROOF.json');lc=load('DRAFT-LIFECYCLE-CONTEXT.json')
    proof['predecessor']['history_acceptance']=hr
    now=dt.datetime.now(dt.timezone.utc).replace(microsecond=0);issued=now.isoformat();expires=(now+dt.timedelta(hours=2)).isoformat()
    proof.update(decision='approved',issued_at=issued,expires_at=expires)
    pr=save(OBS/names['proof'],proof)
    lc['proof']=pr;lc['verification_context']={'relative_path':str(vcpath.relative_to(PROJECT)),'sha256':digest(vcpath)}
    la={'schema_version':'paishu/root-postbuild-lifecycle-authority-v1','decision':'approved','scope':'terminal-partial','context_sha256':object_hash({k:z for k,z in lc.items() if k!='authorization_sha256'}),'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False,'issued_at':issued,'expires_at':expires}
    lar=save(OBS/names['lifecycle_authority'],la);lc['authorization_sha256']=lar['sha256'];lcr=save(OBS/names['lifecycle_context'],lc)
    os.environ.update(v['caller_environment_bindings']);sys.path.insert(0,str(PROJECT/PREFIX/'scripts'))
    import task_queue as r
    from postbuild_terminal_partial import LifecycleSession
    LifecycleSession(r,PROJECT/lcr['relative_path'],lcr['sha256'],'terminal-partial')
    argv=[PYTHON,'-B',str(PROJECT/PREFIX/'scripts/postbuild_resume_cli.py'),'terminal-partial','--root-context',str(PROJECT/lcr['relative_path']),'--root-context-sha256',lcr['sha256'],'--expected-revision',str(lc['expected_revision']),'--expected-queue-sha256',lc['expected_queue_sha256']]
    cp=subprocess.run(argv,cwd=PROJECT,capture_output=True)
    out=save(HERE/'NATIVE-TERMINAL-V2-ACTUAL.json',{'argv':argv,'exit_code':cp.returncode,'stdout':cp.stdout.decode(),'stderr':cp.stderr.decode(),'queue_pre_sha256':lc['expected_queue_sha256'],'queue_post_sha256':digest(QUEUE)})
    assert cp.returncode==0,cp.stderr.decode()
    print(cp.stdout.decode());print(json.dumps(out))

if __name__=='__main__':main()
