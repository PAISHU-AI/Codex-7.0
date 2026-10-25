#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,re,stat,subprocess
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(__file__).resolve().parent;S=P/'00_RUNTIME_GOVERNANCE/audits/current-v2-tier-fixed-rebuild-r2-20260825/validate_and_apply_current6.py'
q=importlib.util.spec_from_file_location('diag_helpers',S);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);m.ROOT=R;m.STAGE=R/'temp-current-exact6'
OLD='211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575';NEW='b5dec9fd664995d67becab33f988fd61bb5c756239a01ad947ded34abd1ad40d'
def safe_trace(data):
    rows=[]
    for line in data.decode('utf-8','replace').splitlines():
        if not line.startswith('__PAISHU_TRACE__|'):continue
        parts=line.split('|',4)
        if len(parts)!=5:continue
        source=Path(parts[1]).name; lineno=int(parts[2]) if parts[2].isdigit() else 0; func=re.sub(r'[^A-Za-z0-9_.-]','_',parts[3])[:80]; command=parts[4].strip(); token=(command.split() or ['unknown'])[0]; rows.append({'source':source,'line':lineno,'function':func,'command_identity':re.sub(r'[^A-Za-z0-9_./-]','_',Path(token).name)[:80],'command_sha256':hashlib.sha256(command.encode()).hexdigest()})
    meaningful=[
        x for x in rows
        if x['command_identity'] not in {'rm','exit','echo','printf'}
        and x['function'] != 'fail'
    ]
    return meaningful[-1] if meaningful else {'source':'final_release_check.sh','line':0,'function':'unknown','command_identity':'unknown','command_sha256':hashlib.sha256(b'unknown').hexdigest()}
def main():
    if m.sha(m.CURRENT/m.NAMES[0])!=OLD or m.sha(m.STAGE/m.NAMES[0])!=NEW or m.sha(m.QUEUE)!='9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf' or m.memory_snapshot()['difference_count']!=0:raise RuntimeError('preflight drift')
    backups=[]
    try:
        for n in m.NAMES:
            t=m.CURRENT/n;c=m.STAGE/n;backups.append((t,t.read_bytes(),stat.S_IMODE(t.stat().st_mode)));m.atomic_replace(t,c.read_bytes(),stat.S_IMODE(t.stat().st_mode))
        env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['TMPDIR']='/private/tmp';env['PAISHU_PACKAGE_PROFILE_RECEIPT']=str(R/'UNIFIED-ACCEPTANCE-RECEIPT.json');env['PS4']='__PAISHU_TRACE__|${BASH_SOURCE}|${LINENO}|${FUNCNAME[0]-main}|'
        run=subprocess.run(['bash','-x','scripts/final_release_check.sh','--package','PAISHU-Codex-Current'],cwd=P,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        last=safe_trace(run.stderr);receipt={'schema_version':'paishu/final-release-safe-trace-v1','return_code':run.returncode,'stdout_sha256':hashlib.sha256(run.stdout).hexdigest(),'stdout_bytes':len(run.stdout),'stderr_sha256':hashlib.sha256(run.stderr).hexdigest(),'stderr_bytes':len(run.stderr),'last_trace':last,'raw_output_persisted':False,'always_restore6':True}
        receipt_sha=m.write_json('ACTUAL-FINAL-RELEASE-SAFE-TRACE.json',receipt)
    finally:
        for t,d,mode in reversed(backups):m.atomic_replace(t,d,mode)
    print(json.dumps({'ok':True,'receipt_sha256':receipt_sha,'return_code':run.returncode,'last_trace':last,'rollback':True},sort_keys=True))
if __name__=='__main__':main()
