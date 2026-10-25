#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,shutil,stat,zipfile
from collections import defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits';STAGE=ROOT/'current-v2-source-remediation-staging-20260824';CAND=STAGE/'candidates';ZIP=ROOT/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip';PLAN=ROOT/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';DEP=ROOT/'CURRENT-V2-EXACT76-DEPENDENCY-REVIEW.json'
EXPECTED={'plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','dep':'0747a71cd2b286a5de360c0e3324de49a1d280460e6a00194490bcf5782d2ce8'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def span(match,value):
 start,end=match.span(2)
 if value and value[0] in {'"',"'",'`'}:
  close=value.rfind(value[0])
  if close>0:return start+1,start+close
 return start,end
def main():
 if STAGE.exists() or STAGE.is_symlink():raise RuntimeError('staging exists')
 if sha(PLAN)!=EXPECTED['plan'] or sha(ZIP)!=EXPECTED['zip'] or sha(DEP)!=EXPECTED['dep']:raise RuntimeError('binding drift')
 os.mkdir(STAGE,0o700);os.mkdir(CAND,0o700)
 plan=json.loads(PLAN.read_text());dep=json.loads(DEP.read_text());depmap={r['record_id_sha256']:r for r in dep['records']};selected=plan['records']
 if len(selected)!=30 or len(plan['targets'])!=16:raise RuntimeError('scope drift')
 source_by_hash={t['target_path_sha256']:t for t in plan['targets']};groups=defaultdict(list)
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for row in selected:
   name=names[row['member_path_sha256']];data=z.read(name);text=data.decode();relative=name.split('/',1)[1];source=PROJECT/relative
   found=[]
   for kind,value,m in matches(text):
    if shab(value.encode())==row['matched_value_sha256']:found.append((kind,value))
   if not found:raise RuntimeError('package value mapping drift')
   groups[str(source)].append({'record':row,'kind':found[0][0],'value_hash':row['matched_value_sha256']})
 outputs=[]
 for source_text,rows in sorted(groups.items()):
  source=Path(source_text)
  if source.is_symlink() or not source.is_file() or sha(source)!=rows[0]['record']['canonical_source_sha256']:raise RuntimeError('source drift')
  text=source.read_text(encoding='utf-8');available=[]
  for kind,value,m in matches(text):available.append({'kind':kind,'value':value,'value_hash':shab(value.encode()),'match':m,'used':False})
  changes=[]
  for item in rows:
   candidates=[x for x in available if not x['used'] and x['value_hash']==item['value_hash']]
   if not candidates:raise RuntimeError('source record mapping drift')
   hit=candidates[0];hit['used']=True;start,end=span(hit['match'],hit['value']);rc=item['record']['remediation_class']
   replacement=('${PAISHU_SECRET_REF_'+item['record']['record_id_sha256'][:12].upper()+'}') if rc=='env_reference' else '<REDACTED_EXAMPLE>'
   changes.append((start,end,replacement,item['record']['record_id_sha256']))
  for start,end,replacement,rid in sorted(changes,reverse=True):text=text[:start]+replacement+text[end:]
  rel=source.relative_to(PROJECT);target=CAND/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8');os.chmod(target,stat.S_IMODE(source.stat().st_mode))
  outputs.append({'target_path_sha256':shab(str(source).encode()),'relative_path_sha256':shab(rel.as_posix().encode()),'pre_sha256':sha(source),'post_sha256':sha(target),'mode':f'{stat.S_IMODE(target.stat().st_mode):04o}','record_ids':sorted(x['record']['record_id_sha256'] for x in rows),'changed':sha(source)!=sha(target)})
 if len(outputs)!=16 or not all(x['changed'] for x in outputs):raise RuntimeError('candidate target drift')
 manifest={'schema_version':'paishu-rule-governor/current-v2-exact30-candidate-manifest-v1','record_count':30,'target_count':16,'targets':outputs,'candidate_root':str(CAND),'raw_values_included':False,'source_modified':False}
 mp=STAGE/'EXACT30-CANDIDATE-MANIFEST.json';mp.write_bytes(canon(manifest));os.chmod(mp,0o600)
 print(json.dumps({'ok':True,'manifest_sha256':sha(mp),'target_count':16,'record_count':30,'target_set_digest':shab(canon(outputs))},sort_keys=True))
if __name__=='__main__':main()
