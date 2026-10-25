"""Exact Root-approved documentation CAS; no database or SQL execution."""
from pathlib import Path
import hashlib,json,os,stat,tempfile,argparse
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary'
a=argparse.ArgumentParser();a.add_argument('--apply',action='store_true');args=a.parse_args()
auth=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-EXACT-RLS2-APPROVAL.json'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert not auth.is_symlink() and sha(auth)=='dac36311e05df819d1965474d8b2c426476caced0deb49a80a4ab6af69318f98'
v=json.loads(auth.read_text());assert v['schema']=='paishu/root-exact-rls2-approval-v1' and v['approved'] is True and v['environment']==str(p)
assert sha(Path(v['candidate_plan']['path']))==v['candidate_plan']['sha256']=='7ca7b1e75555526661b0364ace3fbd667f5c3f3ba17e0e634d01c15ab7f57ac6'
assert len(v['targets'])==2 and len({r['target'] for r in v['targets']})==2
license=Path(v['protected_license']['path']);assert sha(license)==v['protected_license']['sha256']
review=p/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';review_before=sha(review)
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json';qbefore=qp.read_bytes()
for r in v['targets']:
    f=Path(r['target']);c=Path(r['candidate'])
    assert p in f.parents and p in c.parents and f.resolve()==f and c.resolve()==c
    assert not f.is_symlink() and not c.is_symlink() and not f.parent.is_symlink()
    assert sha(f)==r['expected_pre_hash'] and sha(c)==r['expected_post_hash']
    assert stat.S_IMODE(f.stat().st_mode)==int(r['mode'],8)
if not args.apply:
    print(json.dumps({'preflight_passed':True,'asset_writes':0}));raise SystemExit(0)
rp=d/'RLS2-ACTUAL-ROOT-AUTHORIZED-CAS-RECEIPT.json';assert not rp.exists()
receipt={'authorization_sha256':sha(auth),'preflight_passed':True,'installed':[],'database_SQL_or_permission_actions':False}
try:
    for r in v['targets']:
        f=Path(r['target']);assert sha(f)==r['expected_pre_hash']
        fd,tmp=tempfile.mkstemp(prefix='.rls2-cas-',dir=f.parent)
        try:
            with os.fdopen(fd,'wb') as s:
                s.write(Path(r['candidate']).read_bytes());s.flush();os.fsync(s.fileno());os.fchmod(s.fileno(),int(r['mode'],8))
            assert sha(Path(tmp))==r['expected_post_hash'];os.replace(tmp,f)
        finally:
            if Path(tmp).exists():Path(tmp).unlink()
        assert sha(f)==r['expected_post_hash'] and stat.S_IMODE(f.stat().st_mode)==int(r['mode'],8)
        receipt['installed'].append({'target':str(f),'sha256':sha(f),'mode':r['mode']})
    assert sha(license)==v['protected_license']['sha256'] and sha(review)==review_before and qp.read_bytes()==qbefore
    receipt.update(postvalidation_passed=True,protected_MIT_sha256=sha(license),SourceReview_sha256=sha(review),old_queue_sha256=sha(qp),Live_Current_HostMemory_writes=0)
except BaseException as e:
    receipt['partial_failure_type']=type(e).__name__;rp.write_text(json.dumps(receipt,indent=2)+'\n');raise
rp.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt_sha256':sha(rp),'installed_count':len(receipt['installed']),'protected_MIT_unchanged':True,'database_validation':'not_run'}))
