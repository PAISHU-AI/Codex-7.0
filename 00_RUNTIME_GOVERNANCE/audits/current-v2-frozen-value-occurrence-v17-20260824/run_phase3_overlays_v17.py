#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,shutil,subprocess,tempfile
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-frozen-value-occurrence-v17-20260824';PASS=ROOT/'OCCURRENCE-FOCUSED-GATE-PASS.json';CAND=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';RECEIPT=ROOT/'PHASE3-OVERLAY-VALIDATION-RECEIPT.json'
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def run(argv,cwd,env):
 r=subprocess.run(argv,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);ok=False;summary={}
 try:
  d=json.loads(r.stdout);ok=d.get('ok') is True;summary={'reported_ok':ok,'checked':d.get('checked'),'invalid':d.get('invalid'),'diff_counts':{k:len(v) for k,v in d.get('diffs',{}).items()} if isinstance(d.get('diffs'),dict) else None}
 except Exception:summary={'reported_ok':False,'parse_error':True}
 return {'return_code':r.returncode,'summary':summary,'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'raw_output_emitted':False}
def main():
 if sha(PASS)!='504ffc35121aaf25c63a53728ef9f072a8bebf871d7e15e82a350525520ed846':raise RuntimeError('focused gate drift')
 with tempfile.TemporaryDirectory(prefix='v17-runtime-overlay-',dir='/private/tmp') as td:
  td=Path(td);overlay=td/'project';home=td/'home';overlay.mkdir();home.mkdir()
  for rel in ('scripts','portable-runtime','skill_system','00_RUNTIME_GOVERNANCE/state','00_RUNTIME_GOVERNANCE/manifests','00_RUNTIME_GOVERNANCE/evals','输出/资产包工作区/Current'):
   src=PROJECT/rel;dst=overlay/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(src,dst) if src.is_dir() else shutil.copy2(src,dst)
  for p in CAND.rglob('*'):
   if p.is_file():dst=overlay/p.relative_to(CAND);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
  (home/'.codex').mkdir();(home/'.agents').mkdir()
  shutil.copytree(overlay/'portable-runtime/.codex/skills',home/'.codex/skills');shutil.copytree(overlay/'portable-runtime/.codex/memories',home/'.codex/memories');shutil.copytree(overlay/'portable-runtime/.codex/agents',home/'.codex/agents');shutil.copytree(overlay/'portable-runtime/.agents/skills',home/'.agents/skills')
  shutil.copy2('/Users/hinchamtsang/.codex/AGENTS.md',home/'.codex/AGENTS.md')
  env=os.environ.copy();env['HOME']=str(home);env['CODEX_HOME']=str(home/'.codex');env['PYTHONDONTWRITEBYTECODE']='1'
  portable=run(['python3',str(overlay/'scripts/audit_skill_frontmatter_yaml.py')],overlay,env);full=run(['python3',str(overlay/'scripts/audit_portable_runtime.py')],overlay,env)
 receipt={'schema_version':'paishu-rule-governor/current-v2-phase3-overlay-validation-v1','status':'PASS' if portable['return_code']==0 and full['return_code']==0 and portable['summary'].get('reported_ok') and full['summary'].get('reported_ok') else 'FAILED','portable_only':portable,'full_runtime':full,'candidate_count':2,'temporary_overlay_count':2,'temporary_overlay_released':True,'raw_output_emitted':False};RECEIPT.write_bytes(canon(receipt));os.chmod(RECEIPT,0o600)
 ok=receipt['status']=='PASS';name='PHASE3-OVERLAY-GATE-PASS.json' if ok else 'PHASE3-OVERLAY-COMBINED-BLOCKER.json';out={'schema_version':'paishu-rule-governor/current-v2-phase3-overlay-decision-v1','status':'PASS' if ok else 'BLOCKED','receipt_sha256':sha(RECEIPT),'portable_return_code':portable['return_code'],'portable_reported_ok':portable['summary'].get('reported_ok'),'full_return_code':full['return_code'],'full_reported_ok':full['summary'].get('reported_ok'),'raw_output_emitted':False};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600);print(json.dumps({'ok':ok,'receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'portable_return_code':portable['return_code'],'portable_reported_ok':portable['summary'].get('reported_ok'),'full_return_code':full['return_code'],'full_reported_ok':full['summary'].get('reported_ok')},sort_keys=True));return 0 if ok else 2
if __name__=='__main__':raise SystemExit(main())
