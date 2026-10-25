#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,stat,subprocess
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=Path(__file__).parent;CAND=ROOT/'source10-candidates';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');HARNESS=ROOT/'ps_parse_file.ps1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 candidate=next(CAND.rglob('INSTALL-Windows.ps1'));source=PROJECT/candidate.relative_to(CAND);sl=source.read_text().splitlines(keepends=True);cl=candidate.read_text().splitlines(keepends=True)
 if len(sl)!=len(cl) or len(sl)<113:raise RuntimeError('line scope drift')
 tokens=sl[110].split()
 if len(tokens)!=4 or tokens[1]!='=' or not tokens[3].isdigit():raise RuntimeError('source command shape drift')
 newline='\n' if sl[110].endswith('\n') else ''
 cl=sl.copy();cl[110]=f'{tokens[0]} = if ($env:PAISHU_API_KEY) {{ $env:PAISHU_API_KEY }} else {{ {tokens[2]} {tokens[3]} }}{newline}';candidate.write_text(''.join(cl));os.chmod(candidate,stat.S_IMODE(source.stat().st_mode))
 env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/simplified-v2b';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});r=subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-File',str(HARNESS),'-SourcePath',str(candidate)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);d=json.loads(r.stdout)
 if r.returncode or d['error_count']:raise RuntimeError('second correction parser failed')
 post=candidate.read_text().splitlines(keepends=True)
 if post[:110]!=sl[:110] or post[111:]!=sl[111:] or tokens[2] not in post[110] or tokens[3] not in post[110] or post[110].count('$env:PAISHU_API_KEY')!=2:raise RuntimeError('structure drift')
 receipt={'schema_version':'paishu/simplified-powershell-line111-receipt-v1','status':'PASS','source_sha256':sha(source),'candidate_sha256':sha(candidate),'line':111,'correction_attempt':2,'parser_return_code':r.returncode,'parser_error_count':d['error_count'],'parser_token_count':d['token_count'],'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stdout_bytes':len(r.stdout),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'stderr_bytes':len(r.stderr),'command_target_preserved':True,'argument_preserved':True,'non_target_lines_unchanged':True,'env_reference_count':2,'raw_output_emitted':False,'credential_value_read':False};p=ROOT/'POWERSHELL-LINE111-RECOVERY-RECEIPT.json';p.write_bytes(canon(receipt));os.chmod(p,0o600);print(json.dumps({'ok':True,'receipt_sha256':sha(p),'candidate_sha256':sha(candidate),'attempt':2,'parser_errors':0},sort_keys=True))
if __name__=='__main__':main()
