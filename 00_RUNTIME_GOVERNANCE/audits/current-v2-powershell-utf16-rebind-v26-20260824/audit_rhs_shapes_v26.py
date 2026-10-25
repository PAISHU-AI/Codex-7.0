#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,os,re,stat,subprocess,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-powershell-utf16-rebind-v26-20260824';V24=AUD/'current-v2-source10-rhs-shape-v25-20260824/POWERSHELL-RHS-SHAPE-PARSER-COMBINED-BLOCKER.json';V23=AUD/'current-v2-credential-field-rebase-v23-20260824';SETS=V23/'EXACT31-SECURE-RESOLUTION-SETS.json';PROP=V23/'EXACT31-SECURE-RESOLUTION-PROPOSAL.json';INDEX=AUD/'current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh')
EXPECTED={'b':'ad9f3b9b5bcb823bf8eda2c75859c12c11dcbc965fcc6e45e1e0c1a68bd2fb67','s':'0e904e97265c0e0a813a7ec5c09a0304226c0f12c70474518809ce4e24e2f358','p':'9216fbf25fef438b868079a2c0d7c2befbda777d8e54e3a77b088c7103a86c41','x':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','z':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','pw':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def py_offsets(text,node):
 lines=text.splitlines(keepends=True);start=sum(len(x.encode()) for x in lines[:node.lineno-1])+node.col_offset;end=sum(len(x.encode()) for x in lines[:node.end_lineno-1])+node.end_col_offset;return start,end
def shape_from_ast(node):
 return 'quoted' if isinstance(node,ast.Constant) and isinstance(node.value,str) else 'interpolated' if isinstance(node,ast.JoinedStr) else 'concatenation' if isinstance(node,ast.BinOp) else 'call' if isinstance(node,ast.Call) else 'property' if isinstance(node,(ast.Attribute,ast.Name,ast.Subscript)) else 'fallback' if isinstance(node,ast.BoolOp) else 'compound' if isinstance(node,(ast.Dict,ast.List,ast.Tuple)) else 'unknown'
def main():
 for p,k in ((V24,'b'),(SETS,'s'),(PROP,'p'),(INDEX,'x'),(ZIP,'z'),(PWSH,'pw')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 sets=json.loads(SETS.read_text());idx=json.loads(INDEX.read_text());locs={r['record_id_sha256']:r for r in idx['locators']};records=[];manual=[];ps_receipt=None
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 for target in sets['source_targets']:
  rid=target['record_ids'][0];loc=locs[rid];name=names[loc['member_path_sha256']];source=PROJECT/name.split('/',1)[1];text=source.read_text();hits=[m for m in ASSIGN.finditer(text) if shab(m.group(2).encode())==loc['value_sha256']]
  if len(hits)!=1:raise RuntimeError('rhs identity drift')
  m=hits[0];start_char,end_char=m.span(2);start_byte=len(text[:start_char].encode());end_byte=len(text[:end_char].encode());lang=target['language'];shape='unknown';parent='unknown';env=False;field=loc['pattern_class'].split(':',1)[1] if loc['pattern_class'].startswith('assignment:') else None
  if lang=='py':
   tree=ast.parse(text);candidates=[]
   for node in ast.walk(tree):
    if hasattr(node,'end_lineno'):
     s,e=py_offsets(text,node)
     if s<=start_byte<e:candidates.append((e-s,node))
   if candidates:
    node=min(candidates,key=lambda x:x[0])[1];shape=shape_from_ast(node);parents={id(ch):p for p in ast.walk(tree) for ch in ast.iter_child_nodes(p)};parent=type(parents.get(id(node))).__name__ if parents.get(id(node)) else 'Module'
   env=bool(re.search(r'(?m)^\s*(?:import os\b|from os\b)',text) and ('getenv' in text or 'os.environ' in text))
  elif lang=='js':
   if subprocess.run(['node','--check',str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js parser')
   value=m.group(2);shape='quoted' if value[:1] in {'"',"'",'`'} else 'fallback' if '||' in value or '??' in value else 'call' if '(' in value else 'property' if '.' in value else 'unquoted';parent='lexical_assignment';env=('process.env' in text or 'config.' in text)
  else:
   start_u16=len(text[:start_char].encode('utf-16-le'))//2;end_u16=len(text[:end_char].encode('utf-16-le'))//2;u16=text.encode('utf-16-le');roundtrip=u16[start_u16*2:end_u16*2].decode('utf-16-le')==text[start_char:end_char]
   if not roundtrip:raise RuntimeError('ps utf16 roundtrip')
   envs=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v26';envs.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});script='param($p,$o)$t=$null;$e=$null;$a=[System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e);if($e.Count){exit 2};$n=$a.FindAll({param($x)$x.Extent.StartOffset -le [int]$o -and $x.Extent.EndOffset -gt [int]$o},$true)|Sort-Object { $_.Extent.EndOffset-$_.Extent.StartOffset }|Select-Object -First 1;if($null -eq $n){exit 3};[pscustomobject]@{node=$n.GetType().Name;parent=if($null -eq $n.Parent){"None"}else{$n.Parent.GetType().Name}}|ConvertTo-Json -Compress'
   r=subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(source),str(start_u16)],env=envs,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
   if r.returncode:raise RuntimeError('ps parser')
   parsed=json.loads(r.stdout);typ=parsed['node'];shape='quoted' if 'StringConstant' in typ else 'interpolated' if 'ExpandableString' in typ else 'property' if 'MemberExpression' in typ else 'call' if 'Command' in typ else 'unknown';parent=parsed['parent'];env='$env:' in text;ps_receipt={'record_id_sha256':rid,'parser_sha256':EXPECTED['pw'],'utf16_start':start_u16,'utf16_end':end_u16,'utf16_span_sha256':shab(canon([start_u16,end_u16])),'roundtrip':True,'node_type':typ,'parent_type':parent,'raw_values_included':False}
  if lang=='py' and shape=='quoted' and env:transform='PY_LITERAL_TO_OS_ENV'
  elif lang=='py' and shape in {'call','property','fallback'} and env:transform='PY_NONLITERAL_RETAIN'
  elif lang=='js' and shape=='quoted' and env:transform='JS_LITERAL_TO_PROCESS_ENV'
  elif lang=='js' and shape in {'call','property','fallback','unquoted'} and env:transform='JS_NONLITERAL_RETAIN'
  elif lang=='ps1' and shape=='quoted' and env:transform='PS_LITERAL_TO_ENV'
  elif lang=='ps1' and shape in {'property','call','interpolated'} and env:transform='PS_NONLITERAL_RETAIN'
  else:transform='MANUAL';manual.append(rid)
  records.append({'record_id_sha256':rid,'target_path_sha256':target['target_path_sha256'],'source_sha256':target['pre_sha256'],'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','language':lang,'field_class':field,'rhs_shape':shape,'parent_role':parent,'char_span_sha256':shab(canon([start_char,end_char])),'utf8_span_sha256':shab(canon([start_byte,end_byte])),'utf16_span_sha256':ps_receipt['utf16_span_sha256'] if lang=='ps1' else None,'env_config_evidence':env,'transform_id':transform,'tests':target['focused_tests'],'runtime_gates':target['runtime_postgates'],'raw_values_included':False})
 if ps_receipt:
  pr=ROOT/'POWERSHELL-UTF16-REBIND-RECEIPT.json';pr.write_bytes(canon(ps_receipt));os.chmod(pr,0o600)
 shapes=dict(Counter(r['rhs_shape'] for r in records));transforms=dict(Counter(r['transform_id'] for r in records));langs=dict(Counter(r['language'] for r in records));audit={'schema_version':'paishu-rule-governor/source10-rhs-shape-audit-v1','status':'PASS' if not manual else 'BLOCKED','record_count':10,'target_count':10,'records':records,'shape_counts':shapes,'transform_counts':transforms,'language_counts':langs,'manual_count':len(manual),'raw_values_emitted':False};ap=ROOT/'SOURCE10-RHS-SHAPE-AUDIT.json';ap.write_bytes(canon(audit));os.chmod(ap,0o600)
 if manual:
  out={'schema_version':'paishu-rule-governor/source10-rhs-shape-blocker-v1','status':'BLOCKED_MANUAL_TRANSFORM','audit_sha256':sha(ap),'manual_record_ids':sorted(manual),'manual_count':len(manual),'shape_counts':shapes,'transform_counts':transforms,'raw_values_emitted':False};op=ROOT/'SOURCE10-RHS-SHAPE-COMBINED-BLOCKER.json'
 else:
  mapdoc={'schema_version':'paishu-rule-governor/source10-language-transform-map-v1','status':'FROZEN','audit_sha256':sha(ap),'records':records,'record_set_digest':shab(canon(sorted(r['record_id_sha256'] for r in records))),'target_digest':shab(canon(sorted((r['target_path_sha256'],r['source_sha256'],r['transform_id']) for r in records))),'raw_values_included':False};mp=ROOT/'SOURCE10-LANGUAGE-TRANSFORM-MAP.json';mp.write_bytes(canon(mapdoc));os.chmod(mp,0o600);proposal={'schema_version':'paishu-rule-governor/source10-candidate-proposal-v1','status':'WAITING_CANDIDATE_GENERATION_AUTHORITY','mutation_authority':False,'audit_sha256':sha(ap),'transform_map_sha256':sha(mp),'target_digest':mapdoc['target_digest'],'candidate_created':False};proposal['plan_digest']=shab(canon(proposal));op=ROOT/'SOURCE10-CANDIDATE-PROPOSAL.json';op.write_bytes(canon(proposal));os.chmod(op,0o600);out=proposal
 print(json.dumps({'ok':not manual,'audit_sha256':sha(ap),'decision_sha256':sha(op),'shape_counts':shapes,'transform_counts':transforms,'language_counts':langs,'manual_count':len(manual),'target_digest':out.get('target_digest'),'plan_digest':out.get('plan_digest'),'raw_values_emitted':False},sort_keys=True));return 0 if not manual else 2
if __name__=='__main__':raise SystemExit(main())
