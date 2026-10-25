#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,os,re,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-risk-tiered-recovery-v32-20260825';V30=AUD/'current-v2-powershell-tie-set-v30-20260824';SHAPE=V30/'SOURCE10-RHS-SHAPE-AUDIT.json';BLOCK=V30/'SOURCE10-MANUAL-TRANSFORM-COMBINED-BLOCKER.json';SETS=AUD/'current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=AUD/'current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip'
EXPECTED={'shape':'72ed532e7df97fe02c6f0a860d41d4088a057d1bcf79526a9f7b79d5ba1013f3','block':'24455f566da4485f8e5b0d4d52af6686be696f2ae3b763412430d5f823cc47ea','sets':'0e904e97265c0e0a813a7ec5c09a0304226c0f12c70474518809ce4e24e2f358','idx':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','zip':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def offsets(text,node):
 lines=text.splitlines(keepends=True);return sum(len(x.encode()) for x in lines[:node.lineno-1])+node.col_offset,sum(len(x.encode()) for x in lines[:node.end_lineno-1])+node.end_col_offset
def shape(n):return 'quoted' if isinstance(n,ast.Constant) and isinstance(n.value,str) else 'interpolated' if isinstance(n,ast.JoinedStr) else 'concatenation' if isinstance(n,ast.BinOp) else 'call' if isinstance(n,ast.Call) else 'property' if isinstance(n,(ast.Attribute,ast.Name,ast.Subscript)) else 'fallback' if isinstance(n,ast.BoolOp) else 'compound' if isinstance(n,(ast.Dict,ast.List,ast.Tuple)) else 'unknown'
def write(n,v):p=ROOT/n;p.write_bytes(canon(v));os.chmod(p,0o600);return sha(p)
def main():
 for p,k in ((SHAPE,'shape'),(BLOCK,'block'),(SETS,'sets'),(INDEX,'idx'),(ZIP,'zip')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 audit=json.loads(SHAPE.read_text());records=audit['records'];manual=[r for r in records if r['transform_id']=='MANUAL']
 if len(manual)!=1 or manual[0]['language']!='py':raise RuntimeError('manual scope drift')
 rid=manual[0]['record_id_sha256'];loc=next(x for x in json.loads(INDEX.read_text())['locators'] if x['record_id_sha256']==rid)
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 source=PROJECT/names[loc['member_path_sha256']].split('/',1)[1];text=source.read_text();m=next(x for x in ASSIGN.finditer(text) if shab(x.group(2).encode())==loc['value_sha256']);start=len(text[:m.start(2)].encode());end=len(text[:m.end(2)].encode());tree=ast.parse(text);nodes=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.expr) and hasattr(n,'end_lineno'):
   s,e=offsets(text,n)
   if s<=start<e:nodes.append((e-s,n,s,e))
 if not nodes:raise RuntimeError('expr leaf absent')
 _,node,s,e=min(nodes,key=lambda x:x[0]);resolved_shape=shape(node);parents={id(c):p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)};parent=type(parents.get(id(node))).__name__ if parents.get(id(node)) else 'Module';env=bool(re.search(r'(?m)^\s*(?:import os\b|from os\b)',text) and ('getenv' in text or 'os.environ' in text))
 if resolved_shape=='quoted' and env:transform='PY_LITERAL_TO_OS_ENV'
 elif resolved_shape in {'call','property','fallback'} and env:transform='PY_NONLITERAL_RETAIN'
 else:raise RuntimeError('expr leaf unsafe')
 fixed=[]
 for r in records:
  x=dict(r)
  if x['record_id_sha256']==rid:x.update({'rhs_shape':resolved_shape,'parent_role':parent,'transform_id':transform,'ast_leaf_span_sha256':shab(canon([s,e])),'env_config_evidence':env})
  fixed.append(x)
 if any(r['rhs_shape']=='unknown' or r['transform_id']=='MANUAL' for r in fixed):raise RuntimeError('unknown remains')
 mapdoc={'schema_version':'paishu-rule-governor/source10-language-transform-map-v1','status':'FROZEN','record_count':10,'target_count':10,'records':fixed,'shape_counts':dict(Counter(r['rhs_shape'] for r in fixed)),'transform_counts':dict(Counter(r['transform_id'] for r in fixed)),'language_counts':dict(Counter(r['language'] for r in fixed)),'record_set_digest':shab(canon(sorted(r['record_id_sha256'] for r in fixed))),'target_digest':shab(canon(sorted((r['target_path_sha256'],r['source_sha256'],r['transform_id']) for r in fixed))),'raw_values_included':False};map_sha=write('SOURCE10-LANGUAGE-TRANSFORM-MAP.json',mapdoc)
 proposal={'schema_version':'paishu-rule-governor/source10-candidate-proposal-v1','status':'AUTHORIZED_FOR_STAGING_CANDIDATES','mutation_authority':False,'transform_map_sha256':map_sha,'target_digest':mapdoc['target_digest'],'candidate_scope_count':10,'source_write':False};proposal['plan_digest']=shab(canon(proposal));proposal_sha=write('SOURCE10-CANDIDATE-PROPOSAL.json',proposal)
 budget={'schema_version':'paishu-rule-governor/risk-tiered-budget-ledger-v1','gates':{'source10_shape':{'initial':1,'fixes_used':1,'reverify_used':1,'max_fixes':2,'status':'PASS'}},'raw_values_included':False};budget_sha=write('RISK-TIERED-BUDGET-LEDGER.json',budget)
 print(json.dumps({'ok':True,'map_sha256':map_sha,'proposal_sha256':proposal_sha,'budget_sha256':budget_sha,'shape_counts':mapdoc['shape_counts'],'transform_counts':mapdoc['transform_counts'],'language_counts':mapdoc['language_counts'],'target_digest':mapdoc['target_digest'],'plan_digest':proposal['plan_digest']},sort_keys=True))
if __name__=='__main__':main()
