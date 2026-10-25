#!/usr/bin/env python3
import hashlib,json,os,pathlib,shutil,stat
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file())
r25=here.parent/'r25-post-r21-current-rebuild-release-staging';shadow=r25/'shadow-project'
rels=[pathlib.Path('00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md'),pathlib.Path('输出/资产包工作区/Mac'),pathlib.Path('输出/资产包工作区/Win')]
def inventory(rel):
 base=root/rel;seq=[base] if base.is_file() else [base,*sorted(base.rglob('*'))];rows=[]
 for p in seq:
  s=p.lstat();assert not p.is_symlink();q=p.relative_to(root).as_posix()
  if stat.S_ISDIR(s.st_mode):typ='directory';size=0;sha=None
  elif stat.S_ISREG(s.st_mode):assert s.st_nlink==1;typ='file';size=s.st_size;sha=hashlib.sha256(p.read_bytes()).hexdigest()
  else:raise RuntimeError('special_fixture')
  rows.append({'path':q,'type':typ,'mode':stat.S_IMODE(s.st_mode),'size':size,'sha256':sha,'nlink':s.st_nlink})
 return rows
def digest(x):return 'sha256:'+hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
a=[{'relative_path':x.as_posix(),'entries':inventory(x)} for x in rels];b=[{'relative_path':x.as_posix(),'entries':inventory(x)} for x in rels];assert a==b
snap={'schema_version':'paishu/r25-r1-exact3-fixture-inventory-v1','fixtures':[{'relative_path':x['relative_path'],'entry_count':len(x['entries']),'tree_digest':digest(x['entries']),'entries':x['entries']} for x in a],'stable':True,'candidate_authority':False,'source_snapshot_member':False,'raw_content_recorded':False}
for n in ('FIXTURE-SNAPSHOT-1.json','FIXTURE-SNAPSHOT-2.json'):(here/n).write_text(json.dumps(snap,sort_keys=True,separators=(',',':'))+'\n')
for rel in rels:
 src=root/rel;dst=shadow/rel
 assert not dst.exists() and not dst.is_symlink();dst.parent.mkdir(parents=True,exist_ok=True)
 if src.is_dir():shutil.copytree(src,dst,symlinks=False)
 else:shutil.copy2(src,dst)
post=[{'relative_path':x.as_posix(),'entries':inventory_shadow(shadow,x) if False else None} for x in []]
for row in snap['fixtures']:
 rel=pathlib.Path(row['relative_path']);base=shadow/rel;seq=[base] if base.is_file() else [base,*sorted(base.rglob('*'))];obs=[]
 for p in seq:
  s=p.lstat();assert not p.is_symlink();q=p.relative_to(shadow).as_posix();isdir=stat.S_ISDIR(s.st_mode);assert isdir or (stat.S_ISREG(s.st_mode) and s.st_nlink==1);obs.append({'path':q,'type':'directory' if isdir else 'file','mode':stat.S_IMODE(s.st_mode),'size':0 if isdir else s.st_size,'sha256':None if isdir else hashlib.sha256(p.read_bytes()).hexdigest(),'nlink':s.st_nlink})
 assert digest(obs)==row['tree_digest']
(here/'COPY-VERIFICATION.json').write_text(json.dumps({'schema_version':'paishu/r25-r1-exact3-copy-v1','fixture_count':3,'all_match':True,'candidate_bytes_changed':False,'real_surfaces_mutated':False},sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'fixtures':[(x['relative_path'],x['entry_count'],x['tree_digest']) for x in snap['fixtures']]},sort_keys=True))
