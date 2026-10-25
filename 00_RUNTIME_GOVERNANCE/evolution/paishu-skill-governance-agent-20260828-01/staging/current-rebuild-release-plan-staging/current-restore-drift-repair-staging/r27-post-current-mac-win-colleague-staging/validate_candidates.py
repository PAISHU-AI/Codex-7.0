#!/usr/bin/env python3
import hashlib,json,pathlib,stat,zipfile
here=pathlib.Path(__file__).resolve().parent;surfaces=here/'shadow-project/输出/资产包工作区';retired=('SHENLAN','shenlan','深澜');rows=[]
configs=[('mac',surfaces/'Mac','Codex-HONE-Colleague-Mac','install_mac.sh','Codex-HONE-Colleague-Mac.install.sh'),('windows',surfaces/'Win','Codex-HONE-Colleague-Windows','install_windows.ps1','Codex-HONE-Colleague-Windows.install.ps1')]
for platform,surface,label,embedded,outer in configs:
 expected={label+'.zip',label+'.zip.SHA256.txt',outer,outer+'.SHA256.txt',label+'.system-prompt-runtime.txt',label+'.system-prompt-runtime.txt.SHA256.txt'};assert {p.name for p in surface.iterdir()}==expected
 for p in sorted(surface.iterdir()):
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1;rows.append({'platform':platform,'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mode':stat.S_IMODE(s.st_mode),'size':s.st_size})
 for side in surface.glob('*.SHA256.txt'):
  h,name=side.read_text().split()[:2];assert hashlib.sha256((surface/name).read_bytes()).hexdigest()==h
 z=surface/(label+'.zip')
 with zipfile.ZipFile(z) as f:
  names=f.namelist();assert names and all(n.startswith(label+'/') for n in names) and not any(any(t in n for t in retired) for n in names)
  assert label+'/'+embedded in names and label+'/PACKAGE_PROFILE.json' in names and label+'/tools/personalize/create_personal_codex_capabilities.py' in names
  assert not any('/portable-runtime/.codex/memories/' in n or '/portable-runtime/.codex/agents/' in n for n in names)
  for n in names:
   if n.endswith('/'):continue
   b=f.read(n)
   if b'\0' in b:continue
   try:t=b.decode('utf-8')
   except UnicodeDecodeError:continue
   assert not any(x in t for x in retired)
  profile=json.loads(f.read(label+'/PACKAGE_PROFILE.json'));assert profile['platform']==platform and profile['package_kind']=='white-label-colleague-install-pack'
manifest={'schema_version':'paishu/r27-mac-win-candidate-manifest-v1','files':rows,'mac_count':6,'win_count':6,'retired_brand_hits':0,'memory_files':0,'personal_custom_agents':0,'candidate_authority':False,'real_surfaces_mutated':False};(here/'CANDIDATE-MANIFEST.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n');print(json.dumps({'files':12,'brand_hits':0,'ok':True},sort_keys=True))
