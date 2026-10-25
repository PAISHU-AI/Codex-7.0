#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,os,re,stat,subprocess,zipfile
from collections import defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact30-language-aware-v3-staging-20260824';CAND=ROOT/'candidates';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';B1=AUD/'CURRENT-V2-EXACT30-CANDIDATE-SYNTAX-BLOCKER.json';B2=AUD/'current-v2-exact30-language-aware-v2-staging-20260824/LANGUAGE-AWARE-V2-POWERSHELL-PARSER-BLOCKER.json';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh')
EXPECTED={'plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','b1':'12e2b393a3037b3d53ea0a86976c156b8a62403db7a3f14d001875205e217b5e','b2':'ba9b054db074eca8ea764234662b22ce41ef706640c18ce1d3afb68927fbfee6','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','pwsh':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def replacement_span(m,value):
 start,end=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  close=value.rfind(value[0])
  if close>0:return start+1,start+close
 return start,end
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 if stat.S_IMODE(ROOT.stat().st_mode)!=0o700 or ROOT.is_symlink():raise RuntimeError('staging drift')
 for p,k in ((PLAN,'plan'),(B1,'b1'),(B2,'b2'),(ZIP,'zip'),(PWSH,'pwsh')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 plan=json.loads(PLAN.read_text());groups=defaultdict(list);evidence=[]
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for row in plan['records']:
   name=names[row['member_path_sha256']];text=z.read(name).decode();relative=name.split('/',1)[1];source=PROJECT/relative
   located=[(kind,value,m) for kind,value,m in matches(text) if shab(value.encode())==row['matched_value_sha256']]
   if not located:raise RuntimeError('frozen record drift')
   value=located[0][1];ext=source.suffix;rc=row['remediation_class'];safe=False;classification=None
   if rc=='env_reference':
    if ext=='.py':safe=('getenv' in value or 'os.environ' in value);classification='python_ast_existing_env_reference'
    elif ext=='.js':safe=('process.env' in value or 'config' in value);classification='javascript_existing_process_env_or_config'
    elif ext=='.sh':safe=(value.startswith(('$','${')) or '${' in value);classification='shell_existing_env_reference'
   elif rc=='explicit_placeholder':safe=any(x in value.lower() for x in ('example','placeholder','dummy','sample','redacted'));classification='existing_explicit_placeholder'
   elif rc=='blocked_manual':safe=False;classification='markdown_exact_redacted_example_candidate'
   if rc!='blocked_manual' and not safe:raise RuntimeError('nonliteral evidence drift')
   groups[str(source)].append({'row':row,'value_hash':row['matched_value_sha256'],'change':rc=='blocked_manual'})
   evidence.append({'record_id_sha256':row['record_id_sha256'],'member_path_sha256':row['member_path_sha256'],'source_path_sha256':row['canonical_source_path_sha256'],'source_sha256':row['canonical_source_sha256'],'classification':classification,'candidate_change_required':rc=='blocked_manual','raw_value_included':False})
 os.mkdir(CAND,0o700);targets=[]
 for source_text,items in sorted(groups.items()):
  source=Path(source_text)
  if source.is_symlink() or not source.is_file() or sha(source)!=items[0]['row']['canonical_source_sha256']:raise RuntimeError('source prehash drift')
  changing=[x for x in items if x['change']]
  if not changing:continue
  if source.suffix!='.md' or sha(source)!='00e9a835b5d85f9240c313a1bc00df327335359a3fa342f4f130fd3ad2f1ea21' or len(changing)!=3:raise RuntimeError('exact3 target drift')
  text=source.read_text();available=[]
  for kind,value,m in matches(text):available.append({'value_hash':shab(value.encode()),'value':value,'match':m,'used':False})
  changes=[]
  for item in changing:
   hits=[x for x in available if not x['used'] and x['value_hash']==item['value_hash']]
   if not hits:raise RuntimeError('exact3 source mapping drift')
   hit=hits[0];hit['used']=True;start,end=replacement_span(hit['match'],hit['value']);changes.append((start,end,item['row']['record_id_sha256']))
  for start,end,rid in sorted(changes,reverse=True):text=text[:start]+'<REDACTED_EXAMPLE>'+text[end:]
  rel=source.relative_to(PROJECT);target=CAND/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text);os.chmod(target,stat.S_IMODE(source.stat().st_mode))
  if sha(target)==sha(source):raise RuntimeError('candidate no-op')
  targets.append({'target_path_sha256':shab(str(source).encode()),'relative_path_sha256':shab(rel.as_posix().encode()),'pre_sha256':sha(source),'post_sha256':sha(target),'mode':f'{stat.S_IMODE(target.stat().st_mode):04o}','record_ids':sorted(x['row']['record_id_sha256'] for x in changing),'non_target_byte_diff_only':True})
 if len(targets)!=1:raise RuntimeError('changed target count drift')
 # Language gates over the exact source set; only the Markdown source uses candidate bytes.
 parsed={'python_ast':0,'python_compile':0,'javascript_node_check':0,'shell_bash_n':0,'powershell_real_parser':0,'html_parser':0,'documentation_structural':0}
 seen=set()
 for source_text,items in sorted(groups.items()):
  source=Path(source_text);data=(CAND/source.relative_to(PROJECT)).read_bytes() if (CAND/source.relative_to(PROJECT)).exists() else source.read_bytes();ext=source.suffix
  if source_text in seen:continue
  seen.add(source_text)
  if ext=='.py':ast.parse(data.decode(),filename='<candidate>');compile(data.decode(),'<candidate>','exec');parsed['python_ast']+=1;parsed['python_compile']+=1
  elif ext=='.js':
   if subprocess.run(['node','--check',str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('javascript parser failed')
   parsed['javascript_node_check']+=1
  elif ext=='.sh':
   if subprocess.run(['bash','-n',str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('shell parser failed')
   parsed['shell_bash_n']+=1
  elif ext=='.ps1':
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v3';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'})
   script='param($p) $tokens=$null; $errors=$null; [System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$tokens,[ref]$errors)|Out-Null; if($errors.Count -ne 0){exit 1}'
   if subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(source)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('powershell parser failed')
   parsed['powershell_real_parser']+=1
  elif ext=='.html':
   from html.parser import HTMLParser;HTMLParser().feed(data.decode());parsed['html_parser']+=1
  else:parsed['documentation_structural']+=1
 manifest={'schema_version':'paishu-rule-governor/current-v2-exact30-language-aware-candidate-v3','status':'CANDIDATE','record_count':30,'source_target_count':16,'actual_changed_target_count':1,'targets':targets,'record_evidence':evidence,'parser_counts':parsed,'pwsh_sha256':EXPECTED['pwsh'],'pwsh_version':'7.6.5','pwsh_arch':'Arm64','pwsh_codesign_strict':'invalid_signature_not_accepted_as_gate','pwsh_integrity_authority':'official_release_archive_plus_official_hash_manifest','pwsh_runtime_dependency':False,'old_candidates_reused':False,'raw_values_included':False,'actual_source_write':False}
 mp=ROOT/'LANGUAGE-AWARE-V3-CANDIDATE-MANIFEST.json';mp.write_bytes(canon(manifest));os.chmod(mp,0o600)
 print(json.dumps({'ok':True,'manifest_sha256':sha(mp),'record_count':30,'source_target_count':16,'actual_changed_target_count':1,'parser_counts':parsed,'target_digest':shab(canon(targets))},sort_keys=True))
if __name__=='__main__':main()
