"""Root-authorized exact Source CAS; each file atomic, no rollback or extra assets."""
from pathlib import Path
import argparse,hashlib,json,os,stat,tempfile
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary'
a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--sha256',required=True);a.add_argument('--apply',action='store_true');args=a.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert args.authorization.is_absolute() and not args.authorization.is_symlink() and sha(args.authorization)==args.sha256
v=json.loads(args.authorization.read_text())
assert v['schema']=='paishu/root-exact-batch2-source8-approval-v1' and v['approved'] is True and v['environment']==str(p)
assert v['candidate_packet']['sha256']=='1fc6be36ebd21a1e6f87e1115bdb0edec80184e246eda31f851cbf9c18f1ea7d'
assert sha(Path(v['candidate_packet']['path']))==v['candidate_packet']['sha256']
assert len(v['targets'])==8 and len({r['target'] for r in v['targets']})==8
q=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json';qbefore=q.read_bytes()
assert sha(q)=='12635bc6b158413e9fafac55fdb79c8cd29320f3595b4a4118509655b5cc59fa' and json.loads(qbefore)['revision']==199
missing_parents=[]
for r in v['targets']:
    f=Path(r['target']);c=Path(r['candidate'])
    assert p in f.parents and p in c.parents and f.resolve()==f and c.resolve()==c and not f.is_symlink() and c.is_file() and not c.is_symlink()
    assert sha(c)==r['expected_post_hash']
    assert not f.exists() if r['expected_absent'] else f.is_file() and sha(f)==r['expected_pre_hash'] and stat.S_IMODE(f.stat().st_mode)==int(r['mode'],8)
    parent=f.parent
    while parent!=p:
        assert not parent.is_symlink()
        if not parent.exists():
            assert parent.name=='references' and parent.parent.is_dir()
            missing_parents.append(str(parent))
        parent=parent.parent
receipt={'authorization_sha256':args.sha256,'preflight_passed':True,'necessary_missing_parent_directories':sorted(set(missing_parents)),'apply_performed':False,'installed':[],'old_queue_before_sha256':sha(q),'Live_Current_HostMemory_writes':0}
if not args.apply:
    print(json.dumps(receipt));raise SystemExit(0)
rp=d/'BATCH2-SOURCE8-ACTUAL-ROOT-AUTHORIZED-CAS-RECEIPT.json'
assert not rp.exists()
try:
    for r in v['targets']:
        f=Path(r['target']);c=Path(r['candidate'])
        assert not f.exists() if r['expected_absent'] else sha(f)==r['expected_pre_hash']
        f.parent.mkdir(mode=0o755,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix='.source8-cas-',dir=f.parent)
        try:
            with os.fdopen(fd,'wb') as stream:
                stream.write(c.read_bytes());stream.flush();os.fsync(stream.fileno());os.fchmod(stream.fileno(),int(r['mode'],8))
            assert sha(Path(tmp))==r['expected_post_hash']
            os.replace(tmp,f)
        finally:
            if Path(tmp).exists():Path(tmp).unlink()
        assert sha(f)==r['expected_post_hash'] and stat.S_IMODE(f.stat().st_mode)==int(r['mode'],8)
        receipt['installed'].append({'target':str(f),'sha256':sha(f),'mode':r['mode']})
    receipt['apply_performed']=True
    assert q.read_bytes()==qbefore
    receipt['old_queue_after_sha256']=sha(q)
    receipt['postvalidation_passed']=True
except BaseException as exc:
    receipt['partial_failure_type']=type(exc).__name__
    rp.write_text(json.dumps(receipt,indent=2)+'\n')
    raise
rp.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt':str(rp),'receipt_sha256':sha(rp),'installed_count':len(receipt['installed']),'queue_bytes_unchanged':q.read_bytes()==qbefore}))
