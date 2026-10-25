#!/usr/bin/env python3
"""Root-owned create-only promotion. Data validation never authenticates identity.
No old EVOLVE history is consumed or amended. No target is ever removed.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

SCHEMA='paishu-rule-governor/agent-asset-create-'
AGENT_ROOT='portable-runtime/.codex/agents/paishu-ceo-agent'
TARGETS={'scripts/post_failure_acceptance.py','contracts/post-failure-acceptance.md','tests/test_post_failure_acceptance.py'}
DENIED=('live_authorized','current_authorized','memory_authorized','cleanup_authorized')
BUNDLE_KEYS={'schema_version','transaction_id','candidate_id','project_root','transaction_root','portable_agent_root','executor','dispatcher','artifacts','targets','targets_sha256','portable_only',*DENIED}
ARTIFACTS={'candidate_manifest','root_frozen_spec','independent_evaluation','root_provenance'}
AUTH_KEYS={'schema_version','transaction_id','candidate_id','project_root','bundle_sha256','targets_sha256','executor_sha256','dispatcher_sha256','root_frozen_spec_sha256','independent_evaluation_sha256','root_provenance_sha256','receipt_path','approved','action_class','actor','issued_at','expires_at','portable_only',*DENIED}
TARGET_KEYS={'relative_target','target_path','source_path','source_sha256','prestate','mode'}

class Rejected(ValueError):
    pass

def need(value,code):
    if not value: raise Rejected(code)

def sha(data): return hashlib.sha256(data).hexdigest()
def packed(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def exact(value,keys): need(isinstance(value,dict) and set(value)==keys,'FIELDS')
def pairs(rows):
    result={}
    for k,v in rows:
        need(k not in result,'DUPLICATE_JSON');result[k]=v
    return result

def decode(data): return json.loads(data,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(Rejected('NONFINITE_JSON')))
def utc(value):
    t=dt.datetime.fromisoformat(value)
    need(t.tzinfo is not None and t.utcoffset()==dt.timedelta(0),'UTC_REQUIRED')
    return t

def identity(st): return (st.st_dev,st.st_ino)

def clean_path(value,root,kind='file'):
    need(isinstance(value,str) and '\x00' not in value,'PATH')
    p=Path(value)
    need(p.is_absolute() and str(p)==value and '..' not in p.parts and (p==root or root in p.parents),'PATH_SCOPE')
    for component in [p,*p.parents]:
        need(not component.is_symlink(),'SYMLINK')
    if kind=='missing':
        need(not os.path.lexists(p),'TARGET_EXISTS');need(p.parent.is_dir(),'PARENT_MISSING')
    elif kind=='dir': need(p.is_dir(),'DIRECTORY_REQUIRED')
    else:
        s=p.stat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'FILE_ALIAS')
    return p

def read(p):
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'FILE_ALIAS')
        with os.fdopen(fd,'rb',closefd=False) as stream:data=stream.read()
        after=os.fstat(fd)
        need((identity(before),before.st_size,before.st_mtime_ns)==(identity(after),after.st_size,after.st_mtime_ns) and identity(p.stat())==identity(after),'READ_RACE')
        return data
    finally:os.close(fd)

def artifact(row,root):
    exact(row,{'path','sha256'});need(isinstance(row['sha256'],str) and re.fullmatch('[a-f0-9]{64}',row['sha256']),'DIGEST')
    p=clean_path(row['path'],root);data=read(p);need(sha(data)==row['sha256'],'HASH_DRIFT');return data

def false_authorities(value):
    need(value['portable_only'] is True and all(value[k] is False for k in DENIED),'AUTHORITY')

def prepare(project,bundle_path,bundle_sha,authorization_path=None,authorization_sha=None,receipt_path=None,verify=False):
    root=Path(project);need(root.is_absolute() and root.is_dir() and str(root.resolve())==str(root) and root==Path(__file__).resolve().parents[1],'PROJECT_ROOT')
    raw=read(clean_path(bundle_path,root));need(sha(raw)==bundle_sha,'BUNDLE_HASH');b=decode(raw);exact(b,BUNDLE_KEYS)
    need(b['schema_version']==SCHEMA+'bundle-v1' and b['project_root']==str(root),'BUNDLE_SCHEMA')
    for k in ['transaction_id','candidate_id']:need(isinstance(b[k],str) and re.fullmatch('[a-zA-Z0-9_-]{8,100}',b[k]),'IDENTIFIER')
    false_authorities(b)
    transaction=clean_path(b['transaction_root'],root,'dir');need(root/'00_RUNTIME_GOVERNANCE/audits' in transaction.parents,'TRANSACTION_ROOT')
    agent=clean_path(b['portable_agent_root'],root,'dir');need(agent==root/AGENT_ROOT,'AGENT_ROOT')
    need(b['executor']['path']==str(root/'scripts/agent_asset_create_promotion.py') and b['dispatcher']['path']==str(root/'scripts/apply_agent_evolution_promotion.py'),'EXECUTOR_PATH')
    artifact(b['executor'],root);artifact(b['dispatcher'],root)
    need(sha(read(Path(__file__).resolve()))==b['executor']['sha256'],'EXECUTOR_SELF_HASH')
    exact(b['artifacts'],ARTIFACTS);values={k:decode(artifact(v,root)) for k,v in b['artifacts'].items()}
    for row in b['artifacts'].values():need(transaction in Path(row['path']).parents,'ARTIFACT_OUTSIDE_TRANSACTION')
    rows=b['targets'];need(isinstance(rows,list) and len(rows)==3 and sha(packed(rows))==b['targets_sha256'],'TARGET_SET')
    need({r['relative_target'] for r in rows}==TARGETS,'TARGET_ALLOWLIST')
    for r in rows:
        exact(r,TARGET_KEYS);need(r['target_path']==str(agent/r['relative_target']) and r['prestate']=='missing','TARGET_SCOPE')
        need(type(r['mode']) is int and r['mode'] in {0o600,0o644,0o700,0o755},'MODE')
        clean_path(r['target_path'],root,'file' if verify else 'missing')
        need(transaction in Path(r['source_path']).parents,'SOURCE_OUTSIDE_TRANSACTION')
        artifact({'path':r['source_path'],'sha256':r['source_sha256']},root)
    inputs=[bundle_path,b['executor']['path'],b['dispatcher']['path'],*[r['path'] for r in b['artifacts'].values()],*[r['source_path'] for r in rows]]
    need(len(inputs)==len(set(inputs)),'INPUT_ALIAS')
    manifest=values['candidate_manifest'];exact(manifest,{'schema_version','candidate_id','targets_sha256','created_at'})
    need(manifest['schema_version']==SCHEMA+'candidate-v1' and manifest['candidate_id']==b['candidate_id'] and manifest['targets_sha256']==b['targets_sha256'],'MANIFEST')
    frozen=values['root_frozen_spec'];need(frozen.get('schema')=='root-create-only-promotion-freeze-v1' and frozen.get('owner')=='root-independent-rule-governor' and frozen.get('candidate_may_promote_itself') is False,'FROZEN_SPEC')
    need(utc(frozen['frozen_at'])<=utc(manifest['created_at']),'EVAL_NOT_FROZEN')
    evaluation=values['independent_evaluation'];exact(evaluation,{'schema_version','candidate_id','frozen_spec_sha256','targets_sha256','evaluator','evaluated_at','cases','critical_failures','passed'})
    need(evaluation['schema_version']==SCHEMA+'evaluation-v1' and evaluation['candidate_id']==b['candidate_id'] and evaluation['frozen_spec_sha256']==b['artifacts']['root_frozen_spec']['sha256'] and evaluation['targets_sha256']==b['targets_sha256'] and evaluation['evaluator']=='root-independent-rule-governor' and evaluation['passed'] is True and type(evaluation['critical_failures']) is int and evaluation['critical_failures']==0,'EVALUATION')
    expected=[c['id'] for c in frozen['cases']];need(len(expected)==len(set(expected)) and set(evaluation['cases'])==set(expected) and all(v is True for v in evaluation['cases'].values()),'EVAL_CASES')
    need(utc(manifest['created_at'])<=utc(evaluation['evaluated_at']),'EVALUATION_TIME')
    provenance=values['root_provenance'];exact(provenance,{'schema_version','candidate_id','targets_sha256','evaluation_sha256','actor','observed_and_reviewed','cryptographic_identity_authenticated','trust_basis'})
    need(packed(provenance)==packed(dict(schema_version=SCHEMA+'provenance-v1',candidate_id=b['candidate_id'],targets_sha256=b['targets_sha256'],evaluation_sha256=b['artifacts']['independent_evaluation']['sha256'],actor='root-rule-governor',observed_and_reviewed=True,cryptographic_identity_authenticated=False,trust_basis='parent-reviewed-local-artifacts')),'PROVENANCE')
    a=None
    if authorization_path:
        need(authorization_sha is not None and receipt_path is not None,'AUTH_REQUIRED')
        ap=clean_path(authorization_path,root);need(stat.S_IMODE(ap.stat().st_mode)==0o600,'AUTH_MODE')
        ar=read(ap);need(sha(ar)==authorization_sha,'AUTH_HASH');a=decode(ar);exact(a,AUTH_KEYS)
        need(a['schema_version']==SCHEMA+'authorization-v1' and a['approved'] is True and a['action_class']=='A1' and a['actor']=='root-rule-governor','AUTH_ACTOR')
        false_authorities(a)
        for k in ['transaction_id','candidate_id','project_root','targets_sha256']:need(a[k]==b[k],'AUTH_SCOPE')
        need(a['bundle_sha256']==bundle_sha and a['executor_sha256']==b['executor']['sha256'] and a['dispatcher_sha256']==b['dispatcher']['sha256'],'AUTH_BINDING')
        for k in ['root_frozen_spec','independent_evaluation','root_provenance']:need(a[k+'_sha256']==b['artifacts'][k]['sha256'],'AUTH_ARTIFACT')
        need(utc(evaluation['evaluated_at'])<=utc(a['issued_at'])<=dt.datetime.now(dt.timezone.utc)<utc(a['expires_at']),'AUTH_EXPIRED')
        need(a['receipt_path']==receipt_path,'RECEIPT_SCOPE')
        rp=clean_path(receipt_path,root,'file' if verify else 'missing');need(transaction in rp.parents and rp.suffix=='.json','RECEIPT_ROOT')
        need(receipt_path not in inputs and receipt_path!=authorization_path,'RECEIPT_OVERLAP')
    elif authorization_sha or receipt_path: raise Rejected('AUTH_REQUIRED')
    return root,b,a

def directory_chain(path):
    """Anchor each ancestor with no-follow directory descriptors."""
    fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
    try:
        for name in path.parts[1:]:
            child=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=child
        return fd
    except BaseException:os.close(fd);raise

def check_parent(path,fd):
    need(not path.is_symlink() and identity(path.stat())==identity(os.fstat(fd)),'PARENT_CHANGED')
    for p in path.parents:need(not p.is_symlink(),'ANCESTOR_CHANGED')

def write_receipt(fd,value):
    data=packed(value)+b'\n';os.lseek(fd,0,os.SEEK_SET)
    while data:
        count=os.write(fd,data);need(count>0,'SHORT_WRITE');data=data[count:]
    os.ftruncate(fd,os.lseek(fd,0,os.SEEK_CUR));os.fsync(fd)

def run(command,project,bundle_path,bundle_sha,authorization_path=None,authorization_sha=None,receipt_path=None):
    root,b,a=prepare(project,bundle_path,bundle_sha,authorization_path,authorization_sha,receipt_path,command=='create-verify')
    if command=='create-inspect':return {'ok':True,'state':'READY_FOR_ROOT_AUTHORIZATION','target_count':3,'target_writes':0}
    need(a is not None,'AUTH_REQUIRED')
    if command=='create-verify':
        need(stat.S_IMODE(Path(receipt_path).stat().st_mode)==0o600,'RECEIPT_MODE')
        r=decode(read(Path(receipt_path)))
        exact(r,{'schema_version','transaction_id','candidate_id','bundle_sha256','authorization_sha256','state','created','started_at','completed_at','live_mutation','current_mutation','host_memory_mutation'})
        need(r['schema_version']==SCHEMA+'receipt-v1' and r['candidate_id']==b['candidate_id'] and all(r[k] is False for k in ['live_mutation','current_mutation','host_memory_mutation']),'RECEIPT_AUTHORITY')
        need(utc(a['issued_at'])<=utc(r['started_at'])<=utc(r['completed_at'])<utc(a['expires_at']) and utc(r['completed_at'])<=dt.datetime.now(dt.timezone.utc),'RECEIPT_TIME')
        need(r['state']=='PORTABLE_CREATED_VERIFIED_AWAITING_A2' and r['bundle_sha256']==bundle_sha and r['authorization_sha256']==authorization_sha and r['transaction_id']==b['transaction_id'],'RECEIPT_BINDING')
        need(len(r['created'])==3,'CREATED_COUNT')
        for row,created in zip(b['targets'],r['created']):
            p=clean_path(row['target_path'],root);s=p.stat()
            need(packed(created)==packed(dict(path=str(p),sha256=row['source_sha256'],mode=row['mode'],device=s.st_dev,inode=s.st_ino)) and sha(read(p))==row['source_sha256'] and stat.S_IMODE(s.st_mode)==row['mode'],'CREATED_DRIFT')
        return {'ok':True,'state':r['state'],'target_count':3,'target_writes':0}
    need(command=='create-apply','COMMAND')
    parents={};receipt_fd=None;created=[];result=None
    try:
        for row in b['targets']:
            parent=Path(row['target_path']).parent;parents[str(parent)]=directory_chain(parent)
        rp=Path(receipt_path);receipt_parent=directory_chain(rp.parent)
        try:
            # No governed target writes until full second preflight succeeds.
            prepare(project,bundle_path,bundle_sha,authorization_path,authorization_sha,receipt_path)
            receipt_fd=os.open(rp.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=receipt_parent)
        finally:os.close(receipt_parent)
        result=dict(schema_version=SCHEMA+'receipt-v1',transaction_id=b['transaction_id'],candidate_id=b['candidate_id'],bundle_sha256=bundle_sha,authorization_sha256=authorization_sha,state='PREPARED',created=created,started_at=dt.datetime.now(dt.timezone.utc).isoformat(),live_mutation=False,current_mutation=False,host_memory_mutation=False)
        write_receipt(receipt_fd,result)
        with tempfile.TemporaryDirectory(prefix='.create-private-',dir=b['transaction_root']) as private:
            for number,row in enumerate(b['targets']):
                source=artifact({'path':row['source_path'],'sha256':row['source_sha256']},root)
                temp=Path(private)/str(number)
                fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row['mode'])
                with os.fdopen(fd,'wb') as stream:stream.write(source);stream.flush();os.fchmod(stream.fileno(),row['mode']);os.fsync(stream.fileno())
                target=Path(row['target_path']);parentfd=parents[str(target.parent)]
                check_parent(target.parent,parentfd)
                need(sha(read(clean_path(bundle_path,root)))==bundle_sha and sha(read(clean_path(authorization_path,root)))==authorization_sha,'AUTH_INPUT_DRIFT')
                for bound in [b['executor'],b['dispatcher'],*b['artifacts'].values()]:artifact(bound,root)
                artifact({'path':row['source_path'],'sha256':row['source_sha256']},root)
                need(dt.datetime.now(dt.timezone.utc)<utc(a['expires_at']),'AUTH_EXPIRED')
                os.link(temp,target.name,dst_dir_fd=parentfd,follow_symlinks=False)
                s=temp.stat();created.append(dict(path=str(target),sha256=row['source_sha256'],mode=row['mode'],device=s.st_dev,inode=s.st_ino))
                temp.unlink() # Private transaction-owned name only; never canonical target.
                os.fsync(parentfd)
                check_parent(target.parent,parentfd)
                need(sha(read(clean_path(str(target),root)))==row['source_sha256'],'PUBLISHED_DRIFT')
                result['state']='APPLYING';write_receipt(receipt_fd,result)
        need(sha(read(clean_path(bundle_path,root)))==bundle_sha and sha(read(clean_path(authorization_path,root)))==authorization_sha,'FINAL_AUTH_DRIFT')
        for bound in [b['executor'],b['dispatcher'],*b['artifacts'].values()]:artifact(bound,root)
        for row in b['targets']:artifact({'path':row['source_path'],'sha256':row['source_sha256']},root)
        need(dt.datetime.now(dt.timezone.utc)<utc(a['expires_at']),'FINAL_AUTH_EXPIRED')
        for row,record in zip(b['targets'],created):
            p=clean_path(row['target_path'],root);s=p.stat()
            need(identity(s)==(record['device'],record['inode']) and sha(read(p))==row['source_sha256'] and stat.S_IMODE(s.st_mode)==row['mode'],'FINAL_TARGET_DRIFT')
        need(identity(Path(receipt_path).stat())==identity(os.fstat(receipt_fd)),'RECEIPT_REPLACED')
        result['state']='PORTABLE_CREATED_VERIFIED_AWAITING_A2';result['completed_at']=dt.datetime.now(dt.timezone.utc).isoformat();write_receipt(receipt_fd,result)
        return {'ok':True,**result}
    except BaseException as exc:
        failure={'ok':False,'state':'FAILED_MANUAL_CHECK' if created else 'FAILED_BEFORE_PUBLICATION','created':created,'error_code':type(exc).__name__,'targets_removed':0}
        if result is not None and receipt_fd is not None:
            result.update({k:v for k,v in failure.items() if k!='ok'});result['completed_at']=dt.datetime.now(dt.timezone.utc).isoformat()
            try:write_receipt(receipt_fd,result)
            except OSError:failure['receipt_write_failed']=True
        return failure
    finally:
        if receipt_fd is not None:os.close(receipt_fd)
        for fd in parents.values():os.close(fd)

def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['create-inspect','create-apply','create-verify'])
    for key in ['project-root','bundle','bundle-sha256']:parser.add_argument('--'+key,required=True)
    for key in ['authorization','authorization-sha256','receipt']:parser.add_argument('--'+key)
    args=parser.parse_args(argv)
    try:result=run(args.command,args.project_root,args.bundle,args.bundle_sha256,args.authorization,args.authorization_sha256,args.receipt)
    except (ValueError,OSError,KeyError,TypeError,UnicodeError):result={'ok':False,'error_code':'CREATE_PROMOTION_REJECTED','target_writes':0}
    print(json.dumps(result,sort_keys=True));return 0 if result['ok'] else 2

if __name__=='__main__':raise SystemExit(main())
