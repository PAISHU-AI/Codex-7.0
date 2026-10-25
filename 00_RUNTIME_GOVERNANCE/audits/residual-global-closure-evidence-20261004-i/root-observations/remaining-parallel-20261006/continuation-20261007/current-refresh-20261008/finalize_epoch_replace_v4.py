from execute_upgraded_current_v6 import *

def main():
    D=OBS/'ROOT-CURRENT-REFRESH-CONTINUE-DRAFTS-V4'
    request=json.loads((HERE/'CONTINUE-LIFECYCLE-REQUEST-V4.json').read_bytes());names=request['final_names']
    load=lambda name:json.loads((D/name).read_bytes())
    h=load('DRAFT-HISTORY-ACCEPTANCE.json');h['decision']='accepted'
    assert h==json.loads((HERE/'R274-FAILED-EPOCH-UPGRADED-HISTORY.json').read_bytes())
    hr=save(OBS/names['history'],h)
    v=load('DRAFT-VERIFICATION-CONTEXT.json');proof=load('DRAFT-LIFECYCLE-PROOF.json');lc=load('DRAFT-LIFECYCLE-CONTEXT.json')
    refresh=json.loads((OBS/'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V8.json').read_bytes())
    v['live_code_hashes']=refresh['live_code_hashes']
    v['new_current_pre_hashes']=refresh['current_pre_hashes']
    v['lifecycle_parent']['predecessor']['history_acceptance']=hr
    proof['predecessor']['history_acceptance']=hr;proof['new_live_code_hashes']=v['live_code_hashes']
    envelope=json.loads((PROJECT/refresh['root_profile_context']['envelope_relative_path']).read_bytes())
    now=dt.datetime.now(dt.timezone.utc).replace(microsecond=0);end=min(now+dt.timedelta(hours=6),dt.datetime.fromisoformat(envelope['expires_at']))
    issued,expires=now.isoformat(),end.isoformat()
    proof.update(decision='approved',issued_at=issued,expires_at=expires)
    pr=save(OBS/names['proof'],proof);v['lifecycle_parent']['proof']=pr
    va={'schema_version':'paishu/root-postbuild-verify-resume-v1','decision':'approved','scope':'postbuild-fixed-verify-only','context_sha256':object_hash({k:z for k,z in v.items() if k!='authorization_sha256'}),'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False,'issued_at':issued,'expires_at':expires}
    vr=save(OBS/names['verification_authority'],va);v['authorization_sha256']=vr['sha256'];vc=save(OBS/names['verification_context'],v)
    lc['proof']=pr;lc['verification_context']=vc
    la={'schema_version':'paishu/root-postbuild-lifecycle-authority-v1','decision':'approved','scope':'completed-epoch-replace','context_sha256':object_hash({k:z for k,z in lc.items() if k!='authorization_sha256'}),'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False,'issued_at':issued,'expires_at':expires}
    lar=save(OBS/names['lifecycle_authority'],la);lc['authorization_sha256']=lar['sha256'];lcr=save(OBS/names['lifecycle_context'],lc)
    os.environ.update(v['caller_environment_bindings']);sys.path.insert(0,str(PROJECT/PREFIX/'scripts'))
    import task_queue as r
    from postbuild_terminal_partial import LifecycleSession
    LifecycleSession(r,PROJECT/lcr['relative_path'],lcr['sha256'],'completed-epoch-replace')
    out=save(HERE/'CONTINUE-V4-ROOT-PREFLIGHT.json',{'accepted':True,'verification_context':vc,'lifecycle_context':lcr,'queue_sha256':digest(QUEUE),'raw_memory_parity':False,'global_accepted':False})
    print(json.dumps(out))

if __name__=='__main__':main()
