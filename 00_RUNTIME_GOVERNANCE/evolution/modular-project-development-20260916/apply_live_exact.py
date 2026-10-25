#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, shutil, stat, tempfile
from pathlib import Path

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> int:
    ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True);ap.add_argument('--receipt',required=True);args=ap.parse_args()
    plan_path=Path(args.plan).resolve();receipt_path=Path(args.receipt).resolve();plan=json.loads(plan_path.read_text())
    project=Path(plan['project_root']);source_root=Path(plan['source_root']);live_root=Path(plan['live_root'])
    if plan.get('mutation_authority') is not True:raise SystemExit('mutation_authority_required')
    created=[];replaced=[];temp_paths=[]
    try:
        for row in plan['targets']:
            src=Path(row['source']);dst=Path(row['target'])
            if project not in src.parents or live_root not in dst.parents:raise RuntimeError('scope')
            if not src.is_file() or src.is_symlink() or sha(src)!=row['source_sha256']:raise RuntimeError('source_drift:'+str(src))
            before='missing' if not os.path.lexists(dst) else sha(dst)
            if before!=row['pre_sha256']:raise RuntimeError('prehash_drift:'+str(dst))
        skill_target=live_root/'modular-project-development'
        if os.path.lexists(skill_target):raise RuntimeError('skill_target_exists')
        temp_dir=Path(tempfile.mkdtemp(prefix='.modular-project-development-',dir=live_root));temp_paths.append(temp_dir)
        for row in [r for r in plan['targets'] if '/modular-project-development/' in r['target']]:
            rel=Path(row['target']).relative_to(skill_target);dst=temp_dir/rel;dst.parent.mkdir(parents=True,exist_ok=True);data=Path(row['source']).read_bytes();fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL,row['mode'])
            try:os.write(fd,data);os.fsync(fd)
            finally:os.close(fd)
            os.chmod(dst,row['mode'])
        os.rename(temp_dir,skill_target);temp_paths.remove(temp_dir);created.append(str(skill_target))
        index_row=next(r for r in plan['targets'] if r['target'].endswith('/yonghu-preferences/user-skills/installed-professional-skills-index.md'))
        index_dst=Path(index_row['target']);index_tmp=Path(tempfile.mkstemp(prefix='.installed-index-',dir=index_dst.parent)[1]);temp_paths.append(index_tmp)
        data=Path(index_row['source']).read_bytes();index_tmp.write_bytes(data);os.chmod(index_tmp,index_row['mode']);os.replace(index_tmp,index_dst);temp_paths.remove(index_tmp);replaced.append(str(index_dst))
        posts={r['target']:sha(Path(r['target'])) for r in plan['targets']}
        for row in plan['targets']:
            if posts[row['target']]!=row['source_sha256']:raise RuntimeError('posthash:'+row['target'])
        receipt={'schema_version':'paishu/live-skill-exact-receipt-v1','status':'applied','skill':'modular-project-development','plan_sha256':sha(plan_path),'target_count':len(plan['targets']),'posthashes':posts,'created':created,'replaced':replaced,'rollback_used':False,'excluded':plan['excluded']}
        receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');os.chmod(receipt_path,0o600);print(json.dumps(receipt,ensure_ascii=False,indent=2));return 0
    except Exception:
        for p in temp_paths:
            if p.is_dir():shutil.rmtree(p,ignore_errors=True)
            elif os.path.lexists(p):p.unlink(missing_ok=True)
        for p in reversed(created):shutil.rmtree(p,ignore_errors=True)
        raise
if __name__=='__main__':raise SystemExit(main())
