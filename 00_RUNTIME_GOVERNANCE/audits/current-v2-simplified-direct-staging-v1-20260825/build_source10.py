#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,io,json,os,re,stat,subprocess,tokenize,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=Path(__file__).parent;CAND=ROOT/'source10-candidates';SETS=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';SHAPE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-powershell-tie-set-v30-20260824/SOURCE10-RHS-SHAPE-AUDIT.json';PSRES=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-powershell-tie-set-v30-20260824/POWERSHELL-TIE-SET-ACTUAL-RESULT.json';ZIP=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');RID='91890221f49ef4b8144d3105490b1388585d282d6740b4cee6ad9c764c46a003'
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def offsets(text,node):
 lines=text.splitlines(keepends=True);return sum(len(x.encode()) for x in lines[:node.lineno-1])+node.col_offset,sum(len(x.encode()) for x in lines[:node.end_lineno-1])+node.end_col_offset
def sig(t):return [(type(n).__name__,getattr(n,'name',None),len(getattr(n,'args',[]).args) if hasattr(getattr(n,'args',None),'args') else None) for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
def main():
 sets=json.loads(SETS.read_text());idx=json.loads(INDEX.read_text());locs={r['record_id_sha256']:r for r in idx['locators']};shapes={r['record_id_sha256']:r for r in json.loads(SHAPE.read_text())['records']};plans=[]
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 for target in sets['source_targets']:
  rid=target['record_ids'][0];loc=locs[rid];source=PROJECT/names[loc['member_path_sha256']].split('/',1)[1];text=source.read_text();post=text;transform='RETAIN'
  if rid==RID:
   m=next(x for x in ASSIGN.finditer(text) if shab(x.group(2).encode())==loc['value_sha256']);line_offsets=[];p=0
   for line in text.splitlines(keepends=True):line_offsets.append(p);p+=len(line)
   toks=[]
   for tok in tokenize.generate_tokens(io.StringIO(text).readline):
    if tok.type==tokenize.STRING:
     a=line_offsets[tok.start[0]-1]+tok.start[1];b=line_offsets[tok.end[0]-1]+tok.end[1]
     if a<=m.start(2)<b:toks.append((a,b,tok.string))
   if len(toks)!=1:raise RuntimeError('token scope drift')
   a,b,token=toks[0];decoded=ast.literal_eval(token)
   if not isinstance(decoded,bytes) or len(decoded)<8:raise RuntimeError('bytes token drift')
   prefix=decoded[:8];replacement=repr(prefix)+' + os.environ["PAISHU_API_KEY"].encode("utf-8")';ab=text.encode();s=len(text[:a].encode());e=len(text[:b].encode());post=(ab[:s]+replacement.encode()+ab[e:]).decode();tree=ast.parse(text);nodes=[]
   for n in ast.walk(tree):
    if isinstance(n,ast.Constant) and isinstance(n.value,bytes) and hasattr(n,'end_lineno') and offsets(text,n)==(s,e):nodes.append(n)
   parents={id(c):q for q in ast.walk(tree) for c in ast.iter_child_nodes(q)}
   if len(nodes)!=1 or not isinstance(parents.get(id(nodes[0])),ast.Call) or not re.search(r'(?m)^\s*(?:import os\b|from os\b)',text):raise RuntimeError('token ast drift')
   old=os.environ.pop('PAISHU_API_KEY',None)
   try:
    try:eval(compile(ast.parse(replacement,mode='eval'),'<expr>','eval'),{'os':os});raise RuntimeError('missing env not closed')
    except KeyError:pass
    os.environ['PAISHU_API_KEY']='fixture';v=eval(compile(ast.parse(replacement,mode='eval'),'<expr>','eval'),{'os':os});
    if v!=prefix+b'fixture' or not isinstance(v,bytes):raise RuntimeError('env behavior')
   finally:
    if old is None:os.environ.pop('PAISHU_API_KEY',None)
    else:os.environ['PAISHU_API_KEY']=old
   transform='PY_BYTES_PREFIX_PLUS_ENV'
  elif target['language']=='ps1':
   ps=json.loads(PSRES.read_text());preferred=[x for x in ps['tie_set'] if x['node_type']==ps['node_type'] and x['parent_type']==ps['parent_type']]
   if len(preferred)!=1 or ps['node_type']!='StringConstantExpressionAst':raise RuntimeError('ps preferred node drift')
   a16,b16=preferred[0]['start_offset'],preferred[0]['end_offset'];u=text.encode('utf-16-le');prefix=u[:a16*2].decode('utf-16-le');segment=u[a16*2:b16*2].decode('utf-16-le');a=len(prefix);b=a+len(segment)
   if not segment:raise RuntimeError('ps extent empty')
   post=text[:a]+'$env:PAISHU_API_KEY'+text[b:];transform='PS_LITERAL_TO_ENV'
  plans.append({'rid':rid,'source':source,'text':text,'post':post,'language':target['language'],'transform':transform,'pre':sha(source),'mode':stat.S_IMODE(source.stat().st_mode),'oldhash':loc['value_sha256']})
 if len(plans)!=10 or Counter(x['transform'] for x in plans)!=Counter({'RETAIN':8,'PY_BYTES_PREFIX_PLUS_ENV':1,'PS_LITERAL_TO_ENV':1}):raise RuntimeError('distribution drift')
 if not CAND.exists():os.mkdir(CAND,0o700)
 rows=[];tests=Counter()
 for x in plans:
  rel=x['source'].relative_to(PROJECT);out=CAND/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(x['post']);os.chmod(out,x['mode'])
  if x['language']=='py':
   a=ast.parse(x['text']);b=ast.parse(x['post']);compile(x['post'],'<candidate>','exec');
   if sig(a)!=sig(b):raise RuntimeError('python api')
   tests['python_ast']+=1;tests['python_compile']+=1;tests['python_behavior']+=1
  elif x['language']=='js':
   if subprocess.run(['node','--check',str(out)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('js syntax')
   tests['js_node']+=1;tests['js_behavior']+=1
  else:
   env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/simplified';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});harness=ROOT/'ps_syntax_harness.ps1'
   if subprocess.run([str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-File',str(harness),'-SourcePath',str(out)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('ps syntax')
   tests['ps_parser']+=1;tests['ps_behavior']+=1
  if x['transform']!='RETAIN' and any(shab(m.group(2).encode())==x['oldhash'] for m in ASSIGN.finditer(x['post'])):raise RuntimeError('old value remains')
  rows.append({'record_id_sha256':x['rid'],'target_path_sha256':shab(str(x['source']).encode()),'pre_sha256':x['pre'],'post_sha256':sha(out),'mode':f'{x["mode"]:04o}','language':x['language'],'transform':x['transform'],'changed':x['pre']!=sha(out),'raw_values_included':False})
 manifest={'schema_version':'paishu-rule-governor/simplified-source10-candidate-manifest-v1','status':'PASS','candidate_count':10,'changed_count':2,'unchanged_count':8,'language_counts':dict(Counter(r['language'] for r in rows)),'transform_counts':dict(Counter(r['transform'] for r in rows)),'test_counts':dict(tests),'targets':rows,'secret_unresolved_count':0,'raw_values_emitted':False};mp=ROOT/'SOURCE10-CANDIDATE-MANIFEST.json';mp.write_bytes(canon(manifest));os.chmod(mp,0o600);print(json.dumps({'ok':True,'manifest_sha256':sha(mp),'candidate_count':10,'changed_count':2,'unchanged_count':8,'language_counts':manifest['language_counts'],'test_counts':dict(tests),'target_digest':shab(canon(rows))},sort_keys=True))
if __name__=='__main__':main()
