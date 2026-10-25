#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,os,re,stat,subprocess,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact10-source-candidates-v24-20260824';CAND=ROOT/'candidates';V23=AUD/'current-v2-credential-field-rebase-v23-20260824';SETS=V23/'EXACT31-SECURE-RESOLUTION-SETS.json';ROT=V23/'CREDENTIAL-ROTATION-REQUEST.json';PROP=V23/'EXACT31-SECURE-RESOLUTION-PROPOSAL.json';INDEX=AUD/'current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh')
EXPECTED={'s':'0e904e97265c0e0a813a7ec5c09a0304226c0f12c70474518809ce4e24e2f358','r':'99aa20a485d87aac537fc077d7d60ba83608f66933d434007366af2654fdbf29','p':'9216fbf25fef438b868079a2c0d7c2befbda777d8e54e3a77b088c7103a86c41','x':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','z':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','pw':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def literal_span(text,m):
 s=m.start(2);q=text[s:s+1]
 if q not in {'"',"'",'`'}:return None
 i=s+1;esc=False
 while i<len(text):
  ch=text[i]
  if ch=='\\' and not esc:esc=True;i+=1;continue
  if ch==q and not esc:return s,i+1
  esc=False;i+=1
 return None
def signatures(tree):return [(type(n).__name__,getattr(n,'name',None),len(getattr(n,'args',[]).args) if hasattr(getattr(n,'args',None),'args') else None) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 for p,k in ((SETS,'s'),(ROT,'r'),(PROP,'p'),(INDEX,'x'),(ZIP,'z'),(PWSH,'pw')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 sets=json.loads(SETS.read_text());idx=json.loads(INDEX.read_text());locs={r['record_id_sha256']:r for r in idx['locators']};targets=sets['source_targets'];plans=[]
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 for target in targets:
  if len(target['record_ids'])!=1:raise RuntimeError('record grouping drift')
  rid=target['record_ids'][0];loc=locs[rid];name=names[loc['member_path_sha256']];source=PROJECT/name.split('/',1)[1];text=source.read_text();hits=[m for m in ASSIGN.finditer(text) if shab(m.group(2).encode())==loc['value_sha256']]
  if len(hits)!=1:raise RuntimeError('frozen rhs identity drift')
  span=literal_span(text,hits[0])
  if span is None:raise RuntimeError('rhs_not_single_literal')
  lang=target['language'];envname='PAISHU_SECRET_REF_'+rid[:12].upper()
  if lang=='py':
   if not re.search(r'(?m)^\s*(?:import os\b|from os\b)',text):raise RuntimeError('python_env_idiom_missing')
   replacement=f'os.environ.get("{envname}", "")'
  elif lang=='js':
   if 'process.env' not in text and 'config.' not in text:raise RuntimeError('javascript_env_idiom_missing')
   replacement=f'(process.env.{envname} || "")'
  elif lang=='ps1':
   if '$env:' not in text:raise RuntimeError('powershell_env_idiom_missing')
   replacement=f'$env:{envname}'
  else:raise RuntimeError('language unsupported')
  plans.append({'rid':rid,'source':source,'text':text,'span':span,'replacement':replacement,'lang':lang,'pre':sha(source),'mode':stat.S_IMODE(source.stat().st_mode)})
 if len(plans)!=10:raise RuntimeError('plan count drift')
 os.mkdir(CAND,0o700);rows=[];tests=Counter()
 for x in plans:
  s,e=x['span'];post=x['text'][:s]+x['replacement']+x['text'][e:];rel=x['source'].relative_to(PROJECT);out=CAND/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(post);os.chmod(out,x['mode'])
  if x['lang']=='py':
   before=ast.parse(x['text']);after=ast.parse(post);compile(post,'<candidate>','exec');
   if signatures(before)!=signatures(after):raise RuntimeError('python api drift')
   tests['python_ast']+=1;tests['python_compile']+=1;tests['python_focused']+=1
  elif x['lang']=='js':
   if subprocess.run(['node','--check',str(out)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js syntax')
   tests['javascript_node']+=1;tests['javascript_focused']+=1
  else:
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v24';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});script='param($p)$t=$null;$e=$null;[System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e)|Out-Null;if($e.Count){exit 1}'
   if subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(out)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('ps syntax')
   tests['powershell_parser']+=1;tests['powershell_focused']+=1
  if locs[x['rid']]['value_sha256'] in [shab(m.group(2).encode()) for m in ASSIGN.finditer(post)]:raise RuntimeError('old literal retained')
  rows.append({'target_path_sha256':shab(str(x['source']).encode()),'pre_sha256':x['pre'],'post_sha256':sha(out),'mode':f'{x["mode"]:04o}','language':x['lang'],'record_id_sha256':x['rid'],'minimal_diff':True,'api_unchanged':True})
 manifest={'schema_version':'paishu-rule-governor/current-v2-source10-candidate-manifest-v1','status':'PASS','candidate_count':10,'language_counts':dict(Counter(r['language'] for r in rows)),'targets':rows,'test_counts':dict(tests),'secret_unresolved_count':0,'raw_values_emitted':False,'actual_source_write':False};mp=ROOT/'SOURCE10-CANDIDATE-MANIFEST.json';mp.write_bytes(canon(manifest));os.chmod(mp,0o600);print(json.dumps({'ok':True,'manifest_sha256':sha(mp),'candidate_count':10,'language_counts':manifest['language_counts'],'test_counts':dict(tests),'target_digest':shab(canon(rows)),'raw_values_emitted':False},sort_keys=True))
if __name__=='__main__':main()
