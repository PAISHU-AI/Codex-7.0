#!/usr/bin/env python3
import hashlib,json,os,pathlib,shutil,stat,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file());sys.path.insert(0,str(root/'scripts'))
from current_package_contract import INCLUDED_PATHS,EXCLUDED_NAMES,is_current_source_excluded
shadow=here/'shadow-project'
def excluded(rel,p):return any(x in EXCLUDED_NAMES or x=='__pycache__' for x in rel.parts) or p.name.endswith(('.pyc','.pyo','.swp')) or is_current_source_excluded(rel.parts)
def inventory():
 rows=[]
 for top in INCLUDED_PATHS:
  p=root/top;seq=[p] if p.is_file() else p.rglob('*')
  for x in seq:
   rel=x.relative_to(root)
   if excluded(rel,x):continue
   s=x.lstat()
   if x.is_symlink():raise RuntimeError('source_symlink')
   if stat.S_ISDIR(s.st_mode):rows.append({'path':rel.as_posix(),'type':'directory','mode':stat.S_IMODE(s.st_mode),'size':0,'sha256':None})
   elif stat.S_ISREG(s.st_mode):rows.append({'path':rel.as_posix(),'type':'file','mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'sha256':'sha256:'+hashlib.sha256(x.read_bytes()).hexdigest()})
   else:raise RuntimeError('source_special')
 return sorted(rows,key=lambda x:x['path'])
def digest(x):return 'sha256:'+hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
a=inventory();b=inventory();assert a==b;body={'count':len(a),'digest':digest(a),'entries':a,'stable':True}
for n in ('SOURCE-SNAPSHOT-1.json','SOURCE-SNAPSHOT-2.json'):(here/n).write_text(json.dumps(body,sort_keys=True,separators=(',',':'))+'\n')
shadow.mkdir()
for x in a:
 src=root/x['path'];dst=shadow/x['path']
 if x['type']=='directory':dst.mkdir(parents=True,exist_ok=True);os.chmod(dst,x['mode'])
 else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
subprocess.run([sys.executable,'-B',str(shadow/'scripts/build_current_package.py')],cwd=shadow,check=True)
c=inventory();assert c==a
print(json.dumps({'count':len(a),'digest':digest(a),'shadow':str(shadow)},sort_keys=True))
