#!/usr/bin/env python3
import hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[6];E=ROOT/'docs/memory/evidence/index.jsonl';I=ROOT/'docs/memory/invalidations.jsonl';TS='2026-08-30T12:00:00+08:00'
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def line(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
old=load(E);by={x['id']:x for x in old};audit=json.loads(subprocess.run(['python3','-B',str(ROOT/'scripts/audit_project_memory_evidence.py')],cwd=ROOT,capture_output=True,text=True).stdout);find=sorted(audit['findings'],key=lambda x:x['id']);succ=[];invs=[];mapping=[];si=0
for ix,f in enumerate(find,1):
 rec=by[f['id']];missing=f['error']=='active source missing';newid=None
 if not missing:
  si+=1;newid=f'ev.2026-08-30.r21-evidence-refresh.{si:03d}';src=ROOT/f['source'];n=dict(rec);n.update({'id':newid,'captured_at':TS,'source_hash':'sha256:'+hashlib.sha256(src.read_bytes()).hexdigest()});n['linked_ids']=list(dict.fromkeys(list(n.get('linked_ids',[]))+[f['id']]));succ.append(n)
 inv={'id':f'inv.2026-08-30.r21-evidence-refresh.{ix:03d}','invalidated_at':TS,'target_id':f['id'],'reason':'Retired source is intentionally absent under current governance.' if missing else 'Prior active evidence source_hash predates the current verified source bytes.','evidence':['00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md'] if missing else [f['source']]}
 if newid:inv['replacement_id']=newid
 invs.append(inv);mapping.append({'finding_id':f['id'],'error':f['error'],'source':f['source'],'replacement_id':newid,'invalidation_id':inv['id']})
eb=b''.join(map(line,succ));ib=b''.join(map(line,invs));ec=R/'candidate-evidence.jsonl';ic=R/'candidate-invalidations.jsonl';ec.write_bytes(E.read_bytes()+eb);ic.write_bytes(I.read_bytes()+ib)
(R/'FINDINGS-MAPPING.json').write_bytes(line({'schema_version':'paishu/r21-mapping-v1','entries':mapping}))
print(json.dumps({'findings':len(find),'successors':len(succ),'invalidations':len(invs),'evidence_append_sha256':hashlib.sha256(eb).hexdigest(),'invalidation_append_sha256':hashlib.sha256(ib).hexdigest(),'evidence_post_sha256':hashlib.sha256(ec.read_bytes()).hexdigest(),'invalidation_post_sha256':hashlib.sha256(ic.read_bytes()).hexdigest()},sort_keys=True))
