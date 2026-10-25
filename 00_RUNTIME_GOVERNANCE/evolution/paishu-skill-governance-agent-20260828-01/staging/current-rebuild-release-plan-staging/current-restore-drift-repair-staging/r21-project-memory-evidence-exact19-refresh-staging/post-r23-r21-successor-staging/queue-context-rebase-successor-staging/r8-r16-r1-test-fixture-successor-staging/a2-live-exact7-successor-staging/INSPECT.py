#!/usr/bin/env python3
import hashlib,json,pathlib,stat
here=pathlib.Path(__file__).resolve().parent
live=pathlib.Path.home()/'.codex/agents/paishu-ceo-agent'
portable=pathlib.Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent')
b=json.loads((here/'TARGET-BINDINGS.json').read_text())['ordered_bindings']
rows=[]
for x in b:
    source=portable/x['target']; target=live/x['target']
    ss=source.lstat()
    assert stat.S_ISREG(ss.st_mode) and not source.is_symlink() and ss.st_nlink==1 and stat.S_IMODE(ss.st_mode)==x['mode']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==x['post']
    if target.exists() or target.is_symlink():
        ts=target.lstat(); assert stat.S_ISREG(ts.st_mode) and not target.is_symlink() and ts.st_nlink==1 and stat.S_IMODE(ts.st_mode)==x['mode']
        observed=hashlib.sha256(target.read_bytes()).hexdigest()
    else: observed='absent'
    assert observed==x['pre']
    rows.append({'order':x['order'],'target':x['target'],'observed':observed})
print(json.dumps({'state':'INSPECTED','target_count':7,'all_prestates_match':True,'source_authority_verified':True,'mutation_performed':False,'rows':rows},sort_keys=True))
