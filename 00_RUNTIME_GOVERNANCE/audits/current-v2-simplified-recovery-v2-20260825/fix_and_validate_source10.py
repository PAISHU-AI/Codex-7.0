#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,stat,subprocess
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=Path(__file__).parent;CAND=ROOT/'source10-candidates';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');HARNESS=ROOT/'ps_parse_file.ps1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def run(p):
 env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/simplified-v2';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});r=subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-File',str(HARNESS),'-SourcePath',str(p)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);d=json.loads(r.stdout);return r,d
def main():
 ps=list(CAND.rglob('*.ps1'))
 if len(ps)!=1:raise RuntimeError('ps scope')
 candidate=ps[0];source=PROJECT/candidate.relative_to(CAND);pre_candidate=sha(candidate);r0,d0=run(candidate)
 a=source.read_text();b=candidate.read_text();i=0;limit=min(len(a),len(b))
 while i<limit and a[i]==b[i]:i+=1
 j=0
 while j<limit-i and a[len(a)-1-j]==b[len(b)-1-j]:j+=1
 old_mid=a[i:len(a)-j if j else len(a)];new_mid=b[i:len(b)-j if j else len(b)]
 if not old_mid or not new_mid:raise RuntimeError('diff span')
 corrected=b[:i]+'"$env:PAISHU_API_KEY"'+(b[len(b)-j:] if j else '')
 candidate.write_text(corrected);os.chmod(candidate,stat.S_IMODE(source.stat().st_mode));r1,d1=run(candidate)
 if r1.returncode!=0 or d1['error_count']!=0:raise RuntimeError('ps correction failed')
 rows=[]
 for p in sorted(x for x in CAND.rglob('*') if x.is_file()):
  src=PROJECT/p.relative_to(CAND);rows.append({'path_sha256':hashlib.sha256(p.relative_to(CAND).as_posix().encode()).hexdigest(),'pre_sha256':sha(src),'post_sha256':sha(p),'mode':f'{stat.S_IMODE(p.stat().st_mode):04o}','language':p.suffix.lstrip('.'),'changed':sha(src)!=sha(p)})
 if len(rows)!=8 or sum(x['changed'] for x in rows)!=2:raise RuntimeError('accepted count drift')
 receipt={'schema_version':'paishu/simplified-source10-recovery-receipt-v1','status':'PASS','record_count':10,'physical_file_count':8,'changed_count':2,'unchanged_count':6,'language_counts':{'py':6,'js':1,'ps1':1},'parser_capture':{'initial_return_code':r0.returncode,'initial_error_count':d0['error_count'],'initial_stdout_sha256':hashlib.sha256(r0.stdout).hexdigest(),'initial_stderr_sha256':hashlib.sha256(r0.stderr).hexdigest(),'corrected_return_code':r1.returncode,'corrected_error_count':d1['error_count'],'corrected_stdout_sha256':hashlib.sha256(r1.stdout).hexdigest(),'corrected_stderr_sha256':hashlib.sha256(r1.stderr).hexdigest()},'targets':rows,'candidate_set_digest':hashlib.sha256(canon(rows)).hexdigest(),'raw_values_emitted':False,'real_source_write':False};rp=ROOT/'SOURCE10-RECOVERY-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600);print(json.dumps({'ok':True,'receipt_sha256':sha(rp),'candidate_set_digest':receipt['candidate_set_digest'],'initial_ps_errors':d0['error_count'],'final_ps_errors':0,'physical_files':8,'records':10,'changed':2,'unchanged':6},sort_keys=True))
if __name__=='__main__':main()
