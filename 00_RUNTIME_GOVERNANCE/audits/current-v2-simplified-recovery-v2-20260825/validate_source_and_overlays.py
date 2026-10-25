#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,os,re,shutil,stat,subprocess,tempfile
from collections import Counter
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=Path(__file__).parent;CAND=ROOT/'source10-candidates';V9=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');HARNESS=ROOT/'ps_parse_file.ps1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def run(argv,cwd,env):
 r=subprocess.run(argv,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);ok=False
 try:ok=json.loads(r.stdout).get('ok') is True
 except Exception:pass
 return {'return_code':r.returncode,'reported_ok':ok,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stdout_bytes':len(r.stdout),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'stderr_bytes':len(r.stderr),'raw_output_emitted':False}
def main():
 files=sorted(x for x in CAND.rglob('*') if x.is_file());rows=[];tests=Counter()
 for p in files:
  src=PROJECT/p.relative_to(CAND);ext=p.suffix
  if ext=='.py':ast.parse(p.read_text());compile(p.read_text(),'<candidate>','exec');tests['python_ast']+=1;tests['python_compile']+=1
  elif ext=='.js':
   if subprocess.run(['node','--check',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js syntax')
   tests['js_node']+=1
  elif ext=='.ps1':
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/source-final';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});r=subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-File',str(HARNESS),'-SourcePath',str(p)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);d=json.loads(r.stdout)
   if r.returncode or d['error_count']:raise RuntimeError('ps syntax')
   tests['ps_parser']+=1
  rows.append({'path_sha256':hashlib.sha256(p.relative_to(CAND).as_posix().encode()).hexdigest(),'pre_sha256':sha(src),'post_sha256':sha(p),'mode':f'{stat.S_IMODE(p.stat().st_mode):04o}','language':ext.lstrip('.'),'changed':sha(src)!=sha(p)})
 if len(rows)!=8 or sum(r['changed'] for r in rows)!=2:raise RuntimeError('accepted distribution drift')
 manifest={'schema_version':'paishu/simplified-source-candidate-manifest-v1','status':'PASS','record_count':10,'physical_file_count':8,'changed_count':2,'unchanged_count':6,'language_counts':dict(Counter(r['language'] for r in rows)),'test_counts':dict(tests),'secret_unresolved_count':0,'targets':rows,'raw_values_emitted':False};mp=ROOT/'SOURCE-CANDIDATE-MANIFEST.json';mp.write_bytes(canon(manifest));os.chmod(mp,0o600)
 with tempfile.TemporaryDirectory(prefix='simplified-overlays-',dir='/private/tmp') as td:
  td=Path(td);overlay=td/'project';home=td/'home';overlay.mkdir();home.mkdir()
  for rel in ('scripts','portable-runtime','skill_system','00_RUNTIME_GOVERNANCE/state','00_RUNTIME_GOVERNANCE/manifests','00_RUNTIME_GOVERNANCE/evals','输出/资产包工作区/Current'):
   src=PROJECT/rel;dst=overlay/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(src,dst)
  for base in (V9,CAND):
   for p in base.rglob('*'):
    if p.is_file():dst=overlay/p.relative_to(base);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
  (home/'.codex').mkdir();(home/'.agents').mkdir();shutil.copytree(overlay/'portable-runtime/.codex/skills',home/'.codex/skills');shutil.copytree(overlay/'portable-runtime/.codex/memories',home/'.codex/memories');shutil.copytree(overlay/'portable-runtime/.codex/agents',home/'.codex/agents');shutil.copytree(overlay/'portable-runtime/.agents/skills',home/'.agents/skills');shutil.copy2('/Users/hinchamtsang/.codex/AGENTS.md',home/'.codex/AGENTS.md');env=os.environ.copy();env.update({'HOME':str(home),'CODEX_HOME':str(home/'.codex'),'PYTHONDONTWRITEBYTECODE':'1'});portable=run(['python3',str(overlay/'scripts/audit_skill_frontmatter_yaml.py')],overlay,env);full=run(['python3',str(overlay/'scripts/audit_portable_runtime.py')],overlay,env)
 if portable['return_code'] or full['return_code'] or not portable['reported_ok'] or not full['reported_ok']:raise RuntimeError('overlay failed')
 receipt={'schema_version':'paishu/simplified-source-overlay-receipt-v1','status':'PASS','manifest_sha256':sha(mp),'portable_only':portable,'full_runtime':full,'overlay_runs':2,'temporary_overlays_released':True,'raw_output_emitted':False};rp=ROOT/'SOURCE-OVERLAY-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600);print(json.dumps({'ok':True,'manifest_sha256':sha(mp),'overlay_receipt_sha256':sha(rp),'files':8,'records':10,'changed':2,'tests':dict(tests),'portable_rc':0,'full_rc':0,'target_digest':hashlib.sha256(canon(rows)).hexdigest()},sort_keys=True))
if __name__=='__main__':main()
