from pathlib import Path
import sys,json,hashlib,math,datetime
from contextlib import contextmanager
from unittest.mock import patch
from datetime import date
R=Path.cwd();B=R/'knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog';P=B/'SEMANTIC4_QUERY_ONLY_APPROVAL_PLAN__20260930.json';T=Path('/private/tmp/semantic4-approved-20260930');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();expected='6a8c0062086cad8b039e6863be0aa85ebd0ef6377f80c5baf47e333c0b922efb';assert sha(P)==expected;plan=json.load(open(P));sys.path.insert(0,str(R/'services/paishu-vector-knowledge-service/app'));from paishu_kb import db,embeddings
from paishu_kb.config import get_settings
from paishu_kb.knowledge_os import route_query,governance_rerank,build_context_pack
import psycopg
from psycopg.rows import dict_row
for p,h in plan['prestate_sha256'].items():assert sha(R/p)==h,p
s=get_settings();assert (s.embedding_provider,s.embedding_api_url,s.embedding_model,s.embedding_dimensions,s.embedding_query_prefix)==(plan['provider'],plan['endpoint'],plan['model'],plan['dimensions'],plan['query_prefix']);assert s.embedding_api_key
conn=psycopg.connect('dbname=paishu_knowledge',row_factory=dict_row,options='-c default_transaction_read_only=on -c statement_timeout=30000');assert conn.execute('SHOW transaction_read_only').fetchone()['transaction_read_only']=='on';coll=db._collection(conn,plan['local_evaluation']['collection']);assert coll['embedding_model']==plan['model'] and coll['embedding_dimensions']==plan['dimensions'];audit=lambda:conn.execute("SELECT count(*) AS n FROM kb_audit_events WHERE event_type LIKE 'knowledge.read.%'").fetchone()['n'];before=audit();conn.commit();receipt={'plan_sha256':expected,'authorization':'User continued immediately in reply to the exact one-request/four-query approval question; no other action inferred.','provider_requests':0,'sql_searches':0,'audit_before':before,'results':[],'created_at':datetime.datetime.now().astimezone().isoformat(),'status':'preflight_passed'};lock=B/'SEMANTIC4_QUERY_ONLY_ATTEMPT__20260930.json';lock.open('x').write(json.dumps({'plan_sha256':expected,'no_retry':True,'started_at':receipt['created_at']},indent=2)+'\n')
def save(): (T/'result.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2,default=str)+'\n')
real_urlopen=embeddings.urlopen
class ObservedResponse:
 def __init__(self,response):self.response=response
 def __enter__(self):self.response.__enter__();return self
 def __exit__(self,*args):return self.response.__exit__(*args)
 def read(self):
  body=self.response.read();v=json.loads(body);receipt['provider_usage']=v.get('usage');receipt['provider_response_model']=v.get('model');return body
def one_request(req,**kwargs):
 assert receipt['provider_requests']==0;assert req.full_url==plan['endpoint'];assert json.loads(req.data)==plan['external_payload'];receipt['provider_requests']=1;receipt['status']='provider_attempt_started';save();return ObservedResponse(real_urlopen(req,**kwargs))
@contextmanager
def connection():yield conn
try:
 with patch.object(embeddings,'urlopen',one_request):vectors=embeddings.EmbeddingEngine(s)._encode([q['query'] for q in plan['queries']],prefix=plan['query_prefix'])
 assert len(vectors)==4 and all(len(v)==768 and all(math.isfinite(x) for x in v) for v in vectors);receipt['embedding_count']=4;receipt['status']='provider_succeeded';save()
 with patch.object(db,'connection',connection):
  for c,vector in zip(plan['queries'],vectors):
   for mode in plan['local_evaluation']['modes']:
    route=route_query(c['query'],mode);rows=db.search_chunks(collection_slug=plan['local_evaluation']['collection'],query=c['query'],query_embedding=vector,retrieval_channels=list(route.channels),top_k=5,access_tiers=['internal'],metadata_filter=None,knowledge_types=None,as_of=date(2026,9,30),actor='approved-query-only-semantic4');receipt['sql_searches']+=1;rows=governance_rerank(rows,as_of=date(2026,9,30));assert all(r['access_tier']=='internal' for r in rows);pack=build_context_pack(query=c['query'],task='仅依据实际返回证据回答，证据不足须说明',route=route,results=rows,as_of=date(2026,9,30));ids=[r['external_id'].removesuffix('.md') for r in rows];rank=next((i for i,k in enumerate(ids,1) if k in c['expected_knowledge_ids']),None);receipt['results'].append({'case_id':c['id'],'mode':mode,'channels':list(route.channels),'rank':rank,'returned_ids':ids,'pack':pack});save()
 receipt['audit_after']=audit();assert receipt['audit_after']==before;receipt['status']='completed';receipt['vectors_persisted']=False;receipt['database_mutations']=0;receipt['summary']={mode:{'hit_at5':sum(x['rank'] is not None for x in receipt['results'] if x['mode']==mode),'cases':4} for mode in ['semantic','hybrid']};save();print(json.dumps({'status':receipt['status'],'provider_requests':1,'summary':receipt['summary'],'audit_before':before,'audit_after':receipt['audit_after']},ensure_ascii=False))
except Exception as e:
 receipt['status']='failed_no_retry';receipt['failure_type']=type(e).__name__;receipt['error_code']=getattr(e,'code',None);receipt['stage']= 'before_embedding_success' if not receipt.get('embedding_count') else 'local_readonly_evaluation';save();print(json.dumps({'status':receipt['status'],'failure_type':type(e).__name__,'provider_requests':receipt['provider_requests'],'sql_searches':receipt['sql_searches']}));raise SystemExit(1)
finally:conn.close()
