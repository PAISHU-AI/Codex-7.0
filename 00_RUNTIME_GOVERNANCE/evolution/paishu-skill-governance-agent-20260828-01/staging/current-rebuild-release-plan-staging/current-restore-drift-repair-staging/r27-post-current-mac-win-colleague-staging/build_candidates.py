#!/usr/bin/env python3
import hashlib,json,os,pathlib,shutil,stat,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file());sys.path.insert(0,str(root/'scripts'))
from current_package_contract import INCLUDED_PATHS,EXCLUDED_NAMES,is_current_source_excluded
shadow=here/'shadow-project'
def excluded(rel,p):return any(x in EXCLUDED_NAMES or x=='__pycache__' for x in rel.parts) or p.name.endswith(('.pyc','.pyo','.swp')) or is_current_source_excluded(rel.parts)
def source_inventory():
 rows=[]
 for top in INCLUDED_PATHS:
  p=root/top;seq=[p] if p.is_file() else p.rglob('*')
  for x in seq:
   rel=x.relative_to(root)
   if excluded(rel,x):continue
   s=x.lstat();assert not x.is_symlink()
   if stat.S_ISDIR(s.st_mode):rows.append({'path':rel.as_posix(),'type':'directory','mode':stat.S_IMODE(s.st_mode),'size':0,'sha256':None})
   elif stat.S_ISREG(s.st_mode):assert s.st_nlink==1;rows.append({'path':rel.as_posix(),'type':'file','mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'sha256':'sha256:'+hashlib.sha256(x.read_bytes()).hexdigest()})
   else:raise RuntimeError('source_special')
 return sorted(rows,key=lambda x:x['path'])
def tree(rel):
 base=root/rel;seq=[base,*sorted(base.rglob('*'))];rows=[]
 for p in seq:
  s=p.lstat();assert not p.is_symlink();q=p.relative_to(root).as_posix()
  if stat.S_ISDIR(s.st_mode):rows.append({'path':q,'type':'directory','mode':stat.S_IMODE(s.st_mode),'size':0,'sha256':None,'nlink':s.st_nlink})
  elif stat.S_ISREG(s.st_mode):assert s.st_nlink==1;rows.append({'path':q,'type':'file','mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'nlink':1})
  else:raise RuntimeError('surface_special')
 return rows
def digest(x):return 'sha256:'+hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
a=source_inventory();b=source_inventory();assert a==b;ss={'count':len(a),'digest':digest(a),'entries':a,'stable':True}
for n in ('SOURCE-SNAPSHOT-1.json','SOURCE-SNAPSHOT-2.json'):(here/n).write_text(json.dumps(ss,sort_keys=True,separators=(',',':'))+'\n')
surfaces={}
for rel in ('输出/资产包工作区/Mac','输出/资产包工作区/Win'):
 x=tree(rel);y=tree(rel);assert x==y;surfaces[rel]={'entry_count':len(x),'tree_digest':digest(x),'entries':x}
(here/'PERMANENT-PRESTATE.json').write_text(json.dumps({'schema_version':'paishu/r27-mac-win-prestate-v1','surfaces':surfaces,'stable':True,'mutation_performed':False},sort_keys=True,separators=(',',':'))+'\n')
shadow.mkdir()
for x in a:
 src=root/x['path'];dst=shadow/x['path']
 if x['type']=='directory':dst.mkdir(parents=True,exist_ok=True);os.chmod(dst,x['mode'])
 else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
personalizer=pathlib.Path('tools/personalize/create_personal_codex_capabilities.py');(shadow/personalizer).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/personalizer,shadow/personalizer)
subprocess.run([sys.executable,'-B',str(shadow/'scripts/build_whitelabel_colleague_packs.py'),'--date','20260831-post-current','--output-root',str(shadow/'staging-output')],cwd=shadow,check=True)
c=source_inventory();assert c==a
print(json.dumps({'source_count':len(a),'source_digest':digest(a),'shadow':str(shadow)},sort_keys=True))
