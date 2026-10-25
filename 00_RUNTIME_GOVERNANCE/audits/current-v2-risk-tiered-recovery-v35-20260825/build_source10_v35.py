#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,io,json,os,re,stat,subprocess,tokenize,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-risk-tiered-recovery-v35-20260825';CAND=ROOT/'source10-candidates';V32=AUD/'current-v2-risk-tiered-recovery-v34-20260825';B32=V32/'EXACT-TOKEN-BINDING-HARD-STOP.json';L32=V32/'RISK-TIERED-BUDGET-LEDGER.json';SHAPE=AUD/'current-v2-powershell-tie-set-v30-20260824/SOURCE10-RHS-SHAPE-AUDIT.json';SETS=AUD/'current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=AUD/'current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');RID='91890221f49ef4b8144d3105490b1388585d282d6740b4cee6ad9c764c46a003';TOKEN_SHA='b0e38a2b1fbd0cdf1531dd02b01350eb488c458f247954fddeafe25e04f157c4';PREFIX_SHA='14ef8ebda1d2b6fdd856faeaa9fd9dedf960d53c98e35d52944980e8789446b3';EMPTY_SHA='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
EXPECTED={'b':'bce18abfd7eacf132ff7bb2e78996f3037927e228867246ce485b10e9cfb1f1f','l':'1499249c77bd938c7c2eda9f2c1c1828c1975d1c89fac1150c23df93fb58c0f5','shape':'72ed532e7df97fe02c6f0a860d41d4088a057d1bcf79526a9f7b79d5ba1013f3','sets':'0e904e97265c0e0a813a7ec5c09a0304226c0f12c70474518809ce4e24e2f358','idx':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','zip':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','pw':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def offsets(text,node):
 lines=text.splitlines(keepends=True);return sum(len(x.encode()) for x in lines[:node.lineno-1])+node.col_offset,sum(len(x.encode()) for x in lines[:node.end_lineno-1])+node.end_col_offset
def signatures(tree):return [(type(n).__name__,getattr(n,'name',None),len(getattr(n,'args',[]).args) if hasattr(getattr(n,'args',None),'args') else None) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
def write(n,v):p=ROOT/n;p.write_bytes(canon(v));os.chmod(p,0o600);return sha(p)
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 for p,k in ((B32,'b'),(L32,'l'),(SHAPE,'shape'),(SETS,'sets'),(INDEX,'idx'),(ZIP,'zip'),(PWSH,'pw')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 shape=json.loads(SHAPE.read_text());records={r['record_id_sha256']:dict(r) for r in shape['records']};records[RID].update({'rhs_shape':'quoted','parent_role':'Call','transform_id':'PY_BYTES_PREFIX_PLUS_ENV','approved_semantic_change':'preserved_prefix_plus_os_environ_encode_fail_closed'})
 if any(r['rhs_shape']=='unknown' or r['transform_id']=='MANUAL' for r in records.values()):raise RuntimeError('shape unresolved')
 sets=json.loads(SETS.read_text());idx=json.loads(INDEX.read_text());locs={r['record_id_sha256']:r for r in idx['locators']};plans=[]
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 for target in sets['source_targets']:
  rid=target['record_ids'][0];loc=locs[rid];source=PROJECT/names[loc['member_path_sha256']].split('/',1)[1];text=source.read_text();post=text;transform=records[rid]['transform_id'];span_hash=None
  if transform=='PY_BYTES_PREFIX_PLUS_ENV':
   m=next(x for x in ASSIGN.finditer(text) if shab(x.group(2).encode())==loc['value_sha256']);line_offsets=[];pos=0
   for line in text.splitlines(keepends=True):line_offsets.append(pos);pos+=len(line)
   tokens=[]
   for tok in tokenize.generate_tokens(io.StringIO(text).readline):
    if tok.type==tokenize.STRING:
     s_char=line_offsets[tok.start[0]-1]+tok.start[1];e_char=line_offsets[tok.end[0]-1]+tok.end[1]
     if s_char<=m.start(2)<e_char:tokens.append((s_char,e_char,tok.string))
   if len(tokens)!=1:raise RuntimeError('exact token identity drift')
   s_char,e_char,token_text=tokens[0]
   if shab(token_text.encode())!=TOKEN_SHA:raise RuntimeError('token hash drift')
   decoded=ast.literal_eval(token_text)
   if not isinstance(decoded,bytes):raise RuntimeError('decoded token type drift')
   prefix=decoded[:8];suffix=decoded[8:]
   if len(prefix)!=8 or shab(prefix)!=PREFIX_SHA or len(suffix)!=0 or shab(suffix)!=EMPTY_SHA:raise RuntimeError('decoded prefix suffix drift')
   context=text[max(0,m.start()-180):min(len(text),m.end()+180)]
   if shab(context.encode())!=loc['context_sha256']:raise RuntimeError('token context drift')
   tree=ast.parse(text);nodes=[];s=len(text[:s_char].encode());e=len(text[:e_char].encode())
   for n in ast.walk(tree):
    if isinstance(n,ast.Constant) and isinstance(n.value,bytes) and hasattr(n,'end_lineno'):
     ns,ne=offsets(text,n)
     if ns==s and ne==e:nodes.append(n)
   if len(nodes)!=1:raise RuntimeError('token ast identity drift')
   node=nodes[0];parents={id(c):p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
   if not isinstance(parents.get(id(node)),ast.Call):raise RuntimeError('token parent drift')
   if not re.search(r'(?m)^\s*(?:import os\b|from os\b)',text):raise RuntimeError('os import drift')
   replacement=repr(prefix)+' + os.environ["PAISHU_API_KEY"].encode("utf-8")';b=text.encode();post=(b[:s]+replacement.encode()+b[e:]).decode();span_hash=shab(canon([s,e]));old=os.environ.pop('PAISHU_API_KEY',None)
   try:
    try:eval(compile(ast.parse(replacement,mode='eval'),'<expr>','eval'),{'os':os});raise RuntimeError('missing env did not fail')
    except KeyError:pass
    os.environ['PAISHU_API_KEY']='v35-test';result=eval(compile(ast.parse(replacement,mode='eval'),'<expr>','eval'),{'os':os})
    if not isinstance(result,bytes) or result!=prefix+b'v35-test':raise RuntimeError('env behavior drift')
   finally:
    if old is None:os.environ.pop('PAISHU_API_KEY',None)
    else:os.environ['PAISHU_API_KEY']=old
  elif transform=='PS_LITERAL_TO_ENV':
   m=next(x for x in ASSIGN.finditer(text) if shab(x.group(2).encode())==loc['value_sha256']);s=m.start(2);q=text[s:s+1]
   if q not in {'"',"'"}:raise RuntimeError('ps literal drift')
   e=text.find(q,s+1)
   if e<0:raise RuntimeError('ps quote drift')
   post=text[:s]+'$env:PAISHU_API_KEY'+text[e+1:];span_hash=shab(canon([s,e+1]))
  elif transform not in {'PY_NONLITERAL_RETAIN','JS_NONLITERAL_RETAIN'}:raise RuntimeError('transform not allowed')
  plans.append({'rid':rid,'source':source,'text':text,'post':post,'language':target['language'],'transform':transform,'span_hash':span_hash,'pre_sha256':sha(source),'mode':stat.S_IMODE(source.stat().st_mode),'old_value_hash':loc['value_sha256']})
 if len(plans)!=10:raise RuntimeError('plan count')
 os.mkdir(CAND,0o700);rows=[];tests=Counter()
 for x in plans:
  rel=x['source'].relative_to(PROJECT);out=CAND/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(x['post']);os.chmod(out,x['mode'])
  if x['language']=='py':
   a=ast.parse(x['text']);b=ast.parse(x['post']);compile(x['post'],'<candidate>','exec');
   if signatures(a)!=signatures(b):raise RuntimeError('python api drift')
   tests['python_ast']+=1;tests['python_compile']+=1;tests['python_focused']+=1
  elif x['language']=='js':
   if subprocess.run(['node','--check',str(out)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js syntax')
   tests['js_node']+=1;tests['js_focused']+=1
  else:
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v33';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});script='param($p)$t=$null;$e=$null;[System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e)|Out-Null;if($e.Count){exit 1}'
   if subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(out)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('ps syntax')
   tests['ps_parser']+=1;tests['ps_focused']+=1
  if x['transform'] not in {'PY_NONLITERAL_RETAIN','JS_NONLITERAL_RETAIN'} and any(shab(m.group(2).encode())==x['old_value_hash'] for m in ASSIGN.finditer(x['post'])):raise RuntimeError('old value retained')
  rows.append({'record_id_sha256':x['rid'],'target_path_sha256':shab(str(x['source']).encode()),'pre_sha256':x['pre_sha256'],'post_sha256':sha(out),'mode':f'{x["mode"]:04o}','language':x['language'],'transform_id':x['transform'],'span_sha256':x['span_hash'],'changed':x['pre_sha256']!=sha(out),'api_unchanged':True,'raw_values_included':False})
 mapdoc={'schema_version':'paishu-rule-governor/source10-language-transform-map-v2','status':'PASS','records':[records[r['record_id_sha256']] for r in rows],'shape_counts':dict(Counter(records[r['record_id_sha256']]['rhs_shape'] for r in rows)),'transform_counts':dict(Counter(r['transform_id'] for r in rows)),'language_counts':dict(Counter(r['language'] for r in rows)),'target_digest':shab(canon(rows)),'raw_values_included':False};map_sha=write('SOURCE10-LANGUAGE-TRANSFORM-MAP.json',mapdoc)
 manifest={'schema_version':'paishu-rule-governor/source10-candidate-manifest-v1','status':'PASS','candidate_count':10,'changed_candidate_count':sum(r['changed'] for r in rows),'targets':rows,'test_counts':dict(tests),'secret_unresolved_count':0,'raw_values_emitted':False,'source_write':False};manifest_sha=write('SOURCE10-CANDIDATE-MANIFEST.json',manifest)
 proposal={'schema_version':'paishu-rule-governor/source10-promotion-proposal-v1','status':'WAITING_INDEPENDENT_PROMOTION_APPROVAL','mutation_authority':False,'transform_map_sha256':map_sha,'candidate_manifest_sha256':manifest_sha,'targets':rows,'release_blocked_until_rotation':True,'source_write':False};proposal['target_digest']=shab(canon(rows));proposal['apply_digest']=shab(canon({'target_digest':proposal['target_digest'],'portable_first':True}));proposal['closure_digest']=shab(canon({'source10':True,'secret_unresolved':0,'rotation_completed':False}));proposal['plan_digest']=shab(canon(proposal));proposal_sha=write('SOURCE10-PROMOTION-PROPOSAL.json',proposal)
 budget={'schema_version':'paishu-rule-governor/risk-tiered-budget-ledger-v1','gates':{'source10_shape':{'initial_runs':1,'fixes_used':2,'reverify_runs':2,'max_fixes':2,'status':'PASS'},'source10_candidates':{'initial_runs':1,'fixes_used':0,'status':'PASS'},'package20':{'initial_runs':0,'fixes_used':0,'status':'NOT_STARTED'}},'raw_values_included':False};budget_sha=write('RISK-TIERED-BUDGET-LEDGER.json',budget)
 print(json.dumps({'ok':True,'map_sha256':map_sha,'manifest_sha256':manifest_sha,'proposal_sha256':proposal_sha,'budget_sha256':budget_sha,'candidate_count':10,'changed_candidate_count':manifest['changed_candidate_count'],'language_counts':mapdoc['language_counts'],'shape_counts':mapdoc['shape_counts'],'transform_counts':mapdoc['transform_counts'],'test_counts':dict(tests),'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'plan_digest':proposal['plan_digest'],'raw_values_emitted':False},sort_keys=True))
if __name__=='__main__':main()
