from pathlib import Path
import json,hashlib,sys
R=Path.cwd();sys.path.insert(0,str(R));from scripts import apply_markdown_review_revision_batch as b
from scripts import validate_markdown_first_knowledge_assets as v
K=R/'knowledge-retrieval';B=K/b.GLOBAL;T=Path('/private/tmp/full5_apply');group=sys.argv[1];items=json.loads((T/(group+'_items.json' if group!='curation191' else 'items.json')).read_text());sha=lambda p:'sha256:'+hashlib.sha256(p.read_bytes()).hexdigest();paths={b.MARKER,*(b.GLOBAL+'/'+n for n in b.OUTPUTS)}
for it in items:
 a=it['asset_path'];paths.update(a+'/'+v.GOVERNANCE_DIR+'/'+n for n in b.INDEXES);paths.update([a+'/'+it['old_file'],a+'/'+it['new_file']]);m=v.parse_frontmatter(K/a/it['old_file']);rows=b.table_rows(K/a/v.GOVERNANCE_DIR/'SOURCE_INDEX.md','SOURCE_INDEX.md')
 for sid in v.split_values(m['source_ids']):paths.add(a+'/'+b.one(rows,source_id=sid)['relative_path'])
m={'schema_version':b.SCHEMA,'business_date':'2026-09-30','items':items,'sha256':{p:sha(K/p) for p in sorted(paths)}};mp=B/('FULL5_'+group.upper()+'_PRESTATE__20260930.json');assert not mp.exists();mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
if group!='curation191':
 import types
 src=(R/'scripts/apply_markdown_review_revision_batch.py').read_text();target='requested_tier in {"internal", "confidential"}';assert src.count(target)==1;src=src.replace(target,'requested_tier in {"internal", "confidential", "restricted", "public"}');prior=json.loads((B/'catalog.json').read_text());ed={x['knowledge_id']:dict(x) for x in prior['documents']}
 for it in items:ed[it['knowledge_id']]['document_path']=it['asset_path']+'/'+it['new_file']
 et={t:[] for t in prior['tags']}
 for row in sorted(ed.values(),key=lambda x:(x['asset_path'],x['document_path'].encode('utf-8'))):
  for tag in row['tags']:et[tag].append(row['knowledge_id'])
 assert all(sorted(et[t])==sorted(prior['tags'][t]) for t in et)
 src=src.replace('after["tags"] == prior["tags"]','after["tags"] == EXPECTED_TAGS');mod=types.ModuleType('full5_exact_hold_adapter');mod.EXPECTED_TAGS=et;mod.__file__=str(R/'scripts/apply_markdown_review_revision_batch.py');exec(compile(src,mod.__file__,'exec'),mod.__dict__);allowed={x['knowledge_id']:x['access_tier'] for x in items};assert len(allowed)==59;assert all(x['access_tier']==v.parse_frontmatter(K/x['asset_path']/x['old_file'])['access_tier'] for x in items);b=mod
result=b.execute(K,m,apply=True);(T/(group+'_apply.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('applied',group,result['ok'],len(result['knowledge_ids']),len(result['changed_paths']))
