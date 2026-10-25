#!/usr/bin/env python3
import argparse,hashlib,json,os,tempfile
from pathlib import Path

def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--plan',required=True);a.add_argument('--receipt',required=True);x=a.parse_args();pp=Path(x.plan).resolve();p=json.loads(pp.read_text());assert p['mutation_authority'] is True
 preimages={};temps=[]
 for r in p['targets']:
  s=Path(r['source']);t=Path(r['target']);assert s.is_file() and not s.is_symlink() and h(s)==r['source_sha256'];actual='missing' if not os.path.lexists(t) else h(t);assert actual==r['pre_sha256'];preimages[str(t)]=None if actual=='missing' else t.read_bytes()
 try:
  for r in p['targets']:
   s=Path(r['source']);t=Path(r['target']);t.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix='.'+t.name+'.',dir=t.parent);os.close(fd);q=Path(tmp);temps.append(q);q.write_bytes(s.read_bytes());os.chmod(q,r['mode']);os.replace(q,t);temps.remove(q)
  posts={r['target']:h(r['target']) for r in p['targets']};assert all(posts[r['target']]==r['source_sha256'] for r in p['targets'])
 except Exception:
  for q in temps:q.unlink(missing_ok=True)
  for target,data in preimages.items():
   t=Path(target)
   if data is None:t.unlink(missing_ok=True)
   else:t.write_bytes(data)
  raise
 rec={'schema_version':'paishu/skill-workflow-live-receipt-v1','status':'applied','plan_sha256':h(pp),'target_count':len(p['targets']),'posthashes':posts,'rollback_used':False,'excluded':p['excluded']};rp=Path(x.receipt);rp.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');os.chmod(rp,0o600);print(json.dumps(rec,ensure_ascii=False,indent=2))
main()
