from pathlib import Path,PurePosixPath
import urllib.request,urllib.error,json,hashlib,datetime,zipfile,io,stat,re,unicodedata
O=Path(__file__).parent
FREEZE=json.loads((O/'GET-LIMITS-FREEZE.json').read_text());LIMIT=FREEZE['limits']; records=[]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
opener=urllib.request.build_opener(NoRedirect())
def digest(b):return hashlib.sha256(b).hexdigest()
def persist():
 (O/'ACTUAL-PUBLIC-GETS.json').write_text(json.dumps({'schema':'paishu/actual-bounded-public-gets-v1','records':records,'GET_each_exact_URL_once':True,'retries':0,'TLS_verification':True,'web_observations_reference':'WEB-PRIMARY-OBSERVATIONS.json','raw_rights_grants':0,'no_Source_Live_Current_Queue_HostMemory_writes':True},indent=2,ensure_ascii=False)+'\n')
def get(url,label,maxbytes=250*1024):
 assert url not in [x['url'] for x in records],'duplicate URL refused'
 row={'url':url,'label':label,'requested_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'maximum_bytes':maxbytes,'timeout_seconds':15,'complete':False};records.append(row);persist()
 try:
  with opener.open(urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-public-rights-review','Accept':'application/json' if 'api.github.com' in url else '*/*'}),timeout=15) as r:
   row.update(http_status=r.status,final_url=r.url,content_type=r.headers.get('Content-Type'),declared_length=r.headers.get('Content-Length'))
   if row['declared_length'] and int(row['declared_length'])>maxbytes:
    row['error']='declared content length exceeds frozen limit';persist();return None
   b=r.read(maxbytes+1);row.update(bytes_read=len(b),sha256_of_read_bytes=digest(b))
   if len(b)>maxbytes:row['error']='response truncated by frozen limit';persist();return None
   row['complete']=True;persist();return b
 except Exception as e:
  row.update(error=repr(e),http_status=getattr(e,'code',None));persist();return None
# 1: exact recorded public ZIP, no homepage retry.
u='https://pdds.quark.cn/download/stfile/uu66xuuuuuvyuw8wx/quarkclouddrive-1.0.20.zip'
b=get(u,'Quark1.0.20 exact recorded ZIP',LIMIT['compressed_bytes'])
q={'source_url':u,'expected_zip_sha256':FREEZE['expected_zip_sha256'],'zip_safe':False,'body_reads':[],'components':[],'public_grant':False,'historical_intake_proven':False}
if b is not None:
 (O/'QUARK-PUBLIC-1.0.20.zip').write_bytes(b);q.update(actual_zip_sha256=digest(b),zip_hash_match=digest(b)==FREEZE['expected_zip_sha256'])
 try:
  z=zipfile.ZipFile(io.BytesIO(b));members=z.infolist();seen=set();errors=[]
  if len(members)>LIMIT['zip_members']:errors.append('member_count_limit')
  if sum(i.file_size for i in members)>LIMIT['total_uncompressed_bytes']:errors.append('total_uncompressed_limit')
  for i in members:
   n=i.filename;norm=unicodedata.normalize('NFC',n).casefold();parts=PurePosixPath(n).parts;mode=i.external_attr>>16
   if n.startswith(('/', '\\')) or '\\' in n or '..' in parts or re.match(r'^[A-Za-z]:',n):errors.append('unsafe_path:'+n)
   if norm in seen:errors.append('duplicate_name:'+n)
   seen.add(norm)
   if stat.S_ISLNK(mode):errors.append('symlink:'+n)
   if i.file_size>LIMIT['single_uncompressed_bytes']:errors.append('single_size:'+n)
   if i.file_size/max(i.compress_size,1)>LIMIT['maximum_compression_ratio']:errors.append('ratio:'+n)
  q['inventory']=[{'path':i.filename,'size':i.file_size,'compressed_size':i.compress_size,'crc32':hex(i.CRC),'mode':oct(i.external_attr>>16),'type':'directory' if i.is_dir() else 'file'} for i in members];q['safety_errors']=errors
  (O/'QUARK-ZIP-MAP.json').write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
  if errors:raise ValueError('ZIP rejected before body reads')
  q['zip_safe']=True
  # Read only exact local counterparts and license/source/notice/SKILL metadata; never auth/secret body.
  old=Path('00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04/ITEMS213.jsonl');local=next(json.loads(l) for l in old.read_text().splitlines() if json.loads(l)['skill_name']=='quarkclouddrive');local_paths={p['path'] for p in local['inventory'] if p['type']=='file'}
  for i in members:
   if i.is_dir():continue
   parts=PurePosixPath(i.filename).parts;secret=any(re.search(r'(?:^\.env|auth|token|credential|secret|config\.json)',p,re.I) for p in parts)
   rel=i.filename.removeprefix('quarkclouddrive/');base=parts[-1];metadata=bool(re.match(r'^(LICENSE|NOTICE|SOURCE|SKILL)(?:\.|$)',base,re.I));corresponding=rel in local_paths
   c={'zip_path':i.filename,'local_relative_path_candidate':rel,'mapping_method':'exact path after declared root prefix','local_correspondence':corresponding,'body_read':False}
   if secret:c['skip_reason']='auth/credential/secret/config body excluded';q['components'].append(c);continue
   if not (metadata or corresponding):c['skip_reason']='not necessary corresponding component';q['components'].append(c);continue
   data=z.read(i);c.update(body_read=True,public_sha256=digest(data),public_size=len(data));q['body_reads'].append(i.filename)
   if corresponding:
    lp=Path(local['root'])/rel;lb=lp.read_bytes();c.update(local_sha256=digest(lb),byte_equal=lb==data)
   if metadata:
    c['complete_public_text']=data.decode(errors='strict');c['public_notice_scope']='source package text only; not automatic whole adapted local grant'
   q['components'].append(c)
  z.close()
 except Exception as e:q['error']=repr(e)
(O/'QUARK-ZIP-MAP.json').write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
# 2: exact declared official file, using path-specific API pin after web UI error, distinct URLs once each.
url='https://api.github.com/repos/anthropics/claude-plugins-official/commits?path=plugins/code-simplifier/agents/code-simplifier.md&per_page=1'
b=get(url,'Anthropic exact file path latest immutable commit API')
a={'source_file_path':'plugins/code-simplifier/agents/code-simplifier.md','current_snapshot_only':True,'historical_intake_proven':False,'public_grant':False,'license_components':[]}
if b is not None:
 try:
  d=json.loads(b);assert isinstance(d,list) and d;a['commit']=d[0]['sha'];a['commit_time']=d[0]['commit']['committer']['date'];sha=a['commit'];assert re.fullmatch(r'[0-9a-f]{40}',sha)
  raw=f'https://raw.githubusercontent.com/anthropics/claude-plugins-official/{sha}/plugins/code-simplifier/agents/code-simplifier.md';fb=get(raw,'Anthropic pinned official source file')
  if fb is not None:
   a.update(source_file_url=raw,source_file_sha256=digest(fb),source_file_complete_read=True,source_file_text=fb.decode())
   lp=Path('portable-runtime/.codex/skills/code-simplification/SKILL.md');lb=lp.read_bytes();a.update(local_SKILL_sha256=digest(lb),byte_equal=lb==fb,local_added_expression_origin='unknown')
  for folder in ['', 'plugins/code-simplifier']:
   url=f'https://api.github.com/repos/anthropics/claude-plugins-official/contents/{folder}?ref={sha}';listing=get(url,'Anthropic same-snapshot license/NOTICE directory listing '+(folder or 'root'))
   if listing is None:continue
   ds=json.loads(listing);assert isinstance(ds,list)
   a.setdefault('directory_listings',[]).append({'url':url,'sha256':digest(listing),'paths':[x['path'] for x in ds]})
   for x in ds:
    if x['type']=='file' and re.match(r'^(LICENSE|NOTICE|COPYING|SOURCE)(?:\.|$)',x['name'],re.I):
     lu=f'https://raw.githubusercontent.com/anthropics/claude-plugins-official/{sha}/{x["path"]}';lic=get(lu,'Anthropic exact listed permission/notice file')
     c={'path':x['path'],'url':lu,'complete':lic is not None}
     if lic is not None:c.update(sha256=digest(lic),text=lic.decode())
     a['license_components'].append(c)
 except Exception as e:a['error']=repr(e)
(O/'ANTHROPIC-COMPONENT-LICENSE-MAP.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
# 3: Tauri web-read copyright facts only; no duplicate homepage GET and no version/source identity guess.
t={'registered_url':'https://tauri.app/','read_surface':'web.run one registered homepage observation','web_evidence':'WEB-PRIMARY-OBSERVATIONS.json','observed_footer':'© 2026 Tauri Contributors. CC-BY / MIT','footer_location':'web result turn36view1 line106','site_heading':'Tauri 2.0','full_notice_text_recovered':False,'source_snapshot_commit':None,'historical_local_extraction_version':None,'whole_Skill_public_grant':False,'meaning':'homepage copyright/license-label fact only; full licensing terms, attribution requirements and exact docs/local component mapping remain unknown','no_commands_executed':True}
(O/'TAURI-DOCS-COPYRIGHT-FACTS.json').write_text(json.dumps(t,indent=2,ensure_ascii=False)+'\n')
persist();print(json.dumps({'GETs':len(records),'complete':sum(r['complete'] for r in records),'quark_safe':q['zip_safe'],'quark_hash_match':q.get('zip_hash_match'),'quark_member_count':len(q.get('inventory',[])),'anthropic_commit':a.get('commit'),'anthropic_permission_files':[x['path'] for x in a['license_components']],'rights_grants':0}))
