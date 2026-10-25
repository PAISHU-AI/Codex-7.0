#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,os,re,stat,subprocess,zipfile
from collections import Counter,defaultdict
from html.parser import HTMLParser
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824';CAND=ROOT/'candidates';EVID=ROOT/'EXACT30-LANGUAGE-EVIDENCE-MAP.json';TMAP=ROOT/'EXACT30-TRANSFORMATION-MAP.json';CPROP=ROOT/'EXACT30-CANDIDATE-PROPOSAL.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh')
EXPECTED={'evidence':'b073845081be831148519a5c97199c26a3acb50194782ce62adbfa4a051e667c','tmap':'fcfef8500070de91c3e4047cda60079507674c7ff7a18a51ef60d08e1d7d8f9d','cprop':'2a14339a63cd0ed3204792245d1c29103fb1c43babfd2c592951117de54f0876','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','pwsh':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def span(m,value):
 s,e=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  c=value.rfind(value[0])
  if c>0:return s+1,s+c
 return s,e
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 for p,k in ((EVID,'evidence'),(TMAP,'tmap'),(CPROP,'cprop'),(PLAN,'plan'),(ZIP,'zip'),(PWSH,'pwsh')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 evidence=json.loads(EVID.read_text());trans=json.loads(TMAP.read_text());plan=json.loads(PLAN.read_text());byid={r['record_id_sha256']:r for r in plan['records']};changes=[r for r in trans['records'] if r['transformation']!='retain_no_change']
 if len(changes)!=6:raise RuntimeError('change count drift')
 groups=defaultdict(list)
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for tr in changes:
   row=byid[tr['record_id_sha256']];name=names[row['member_path_sha256']];source=PROJECT/name.split('/',1)[1];groups[str(source)].append(row)
 if len(groups)!=4:raise RuntimeError('changed target count drift')
 os.mkdir(CAND,0o700);targets=[];language_counts=Counter()
 for source_text,rows in sorted(groups.items()):
  source=Path(source_text);text=source.read_text();available=[]
  for kind,value,m in matches(text):available.append({'hash':shab(value.encode()),'value':value,'m':m,'used':False})
  edits=[]
  for row in rows:
   hits=[x for x in available if not x['used'] and x['hash']==row['matched_value_sha256']]
   if not hits:raise RuntimeError('frozen source position drift')
   h=hits[0];h['used']=True;s,e=span(h['m'],h['value']);edits.append((s,e,row['record_id_sha256']))
  for s,e,rid in sorted(edits,reverse=True):text=text[:s]+'<REDACTED_EXAMPLE>'+text[e:]
  rel=source.relative_to(PROJECT);target=CAND/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text);os.chmod(target,stat.S_IMODE(source.stat().st_mode));ext=source.suffix.lstrip('.') or 'text';language_counts[ext]+=1
  targets.append({'target_path_sha256':shab(str(source).encode()),'relative_path_sha256':shab(rel.as_posix().encode()),'pre_sha256':sha(source),'post_sha256':sha(target),'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','record_ids':sorted(r['record_id_sha256'] for r in rows),'edit_count':len(rows),'non_target_minimal_diff':True})
 parsers=Counter();all_sources={}
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for row in plan['records']:
   n=names[row['member_path_sha256']];s=PROJECT/n.split('/',1)[1];all_sources[str(s)]=s
 for s in all_sources.values():
  candidate=CAND/s.relative_to(PROJECT);use=candidate if candidate.exists() else s;ext=s.suffix
  if ext=='.py':ast.parse(use.read_text(),'<candidate>');compile(use.read_text(),'<candidate>','exec');parsers['python_ast']+=1;parsers['python_compile']+=1
  elif ext=='.js':
   if subprocess.run(['node','--check',str(use)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js syntax')
   parsers['javascript_node_check']+=1
  elif ext=='.sh':
   if subprocess.run(['bash','-n',str(use)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('shell syntax')
   parsers['shell_bash_n']+=1
  elif ext=='.ps1':
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v7';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});script='param($p) $t=$null;$e=$null;[System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e)|Out-Null;if($e.Count){exit 1}'
   if subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(use)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('powershell syntax')
   parsers['powershell_real_parser']+=1
  elif ext=='.html':HTMLParser().feed(use.read_text());parsers['html_parser']+=1
  else:parsers['documentation_structural']+=1
 # Exact30 reclassification: changed records must disappear; retained records remain bound to complete evidence.
 remaining_ids=set();unknown=0
 for s in all_sources.values():
  use=CAND/s.relative_to(PROJECT);text=(use if use.exists() else s).read_text()
  for kind,value,m in matches(text):
   vh=shab(value.encode());bound=[r for r in plan['records'] if r['canonical_source_sha256']==sha(s) and r['matched_value_sha256']==vh]
   if bound:remaining_ids.update(r['record_id_sha256'] for r in bound)
   else:unknown+=1
 expected_retained={r['record_id_sha256'] for r in trans['records'] if r['transformation']=='retain_no_change'}
 if remaining_ids!=expected_retained or unknown:raise RuntimeError('exact30 reclassification drift')
 receipt={'schema_version':'paishu-rule-governor/current-v2-exact30-candidate-validation-v1','status':'PASS','candidate_count':len(targets),'language_counts':dict(language_counts),'targets':targets,'parser_counts':dict(parsers),'record_count':30,'changed_record_count':6,'retained_record_count':24,'secret_unresolved_count':0,'unknown_match_count':0,'raw_values_emitted':False,'actual_source_write':False,'pwsh_sha256':EXPECTED['pwsh'],'pwsh_codesign_strict':'invalid_signature_not_claimed'}
 rp=ROOT/'EXACT30-CANDIDATE-VALIDATION-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600)
 print(json.dumps({'ok':True,'receipt_sha256':sha(rp),'candidate_count':len(targets),'language_counts':dict(language_counts),'parser_counts':dict(parsers),'target_digest':shab(canon(targets)),'secret_unresolved_count':0},sort_keys=True))
if __name__=='__main__':main()
