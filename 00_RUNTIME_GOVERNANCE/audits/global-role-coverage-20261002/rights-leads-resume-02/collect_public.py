from pathlib import Path
import urllib.request, urllib.error, urllib.parse, json, hashlib, datetime, base64

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT.parent
PLAN = AUDIT/'root-observations/ROOT-RESUME-02-EXACT3-UPSTREAM-A1-PLAN.json'
EXPECTED = '1578e4833ee72c1e9bfeb197037e371cae65c078457c5ed6d5280c0fd969e529'
def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name, obj):
    p=ROOT/name
    if p.exists(): raise RuntimeError('no overwrite '+name)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');p.chmod(0o600)
assert sha(PLAN.read_bytes()) == EXPECTED
plan=json.loads(PLAN.read_bytes())
roles=['adapted inspiration source','runtime rules dependency','alternative capability reference, not original source']
reads=[]
for item,role in zip(plan['exact_items'],roles):
    p=Path(item['canonical_SKILL_path']);b=p.read_bytes();assert sha(b)==item['canonical_SKILL_sha256']
    reads.append(dict(skill=item['skill_name'],path=str(p),sha256=sha(b),size=len(b),complete_utf8_read=True,url_role=role,
                      body=b.decode(),professional_skill_invoked=False))
save('READ-EVIDENCE.json',dict(observed_at=now(),plan_sha256=EXPECTED,source_table_sha256=sha(Path(plan['Source_table_path']).read_bytes()),items=reads))
records=[]
def get(url,purpose):
    assert len(records)+3 < 18 # three preceding web opens counted conservatively
    assert urllib.parse.urlparse(url).hostname in plan['net_allowlist']
    rec=dict(index=len(records)+1,url=url,purpose=purpose,started_at=now(),timeout_seconds=10,retries=0,auth=False)
    body=b''
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'PAISHU-Bounded-Source-Evidence','Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(request,timeout=10) as response:
            rec['http_status']=response.status;rec['final_url']=response.url
            assert urllib.parse.urlparse(response.url).hostname in plan['net_allowlist']
            body=response.read(250001)
            rec['response_headers']={k:v for k,v in response.headers.items() if k.lower() in ['content-type','etag','last-modified','x-github-request-id']}
    except urllib.error.HTTPError as e:
        rec['http_status']=e.code;body=e.read(250001);rec['error']=str(e)
    except Exception as e:
        rec['http_status']=None;rec['error']=type(e).__name__+': '+str(e)
    rec.update(completed_at=now(),received_bytes=len(body),sha256=sha(body),over_limit=len(body)>250000)
    if len(body)<=250000:
        name=f'public-{rec["index"]:02d}.bin';(ROOT/name).write_bytes(body);(ROOT/name).chmod(0o600);rec['body_path']=name
    records.append(rec)
    (ROOT/'NETWORK-PROGRESS.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n');(ROOT/'NETWORK-PROGRESS.json').chmod(0o600)
    print(json.dumps({k:rec.get(k) for k in ['index','purpose','http_status','received_bytes','error']},ensure_ascii=False),flush=True)
    if rec.get('http_status')!=200 or rec['over_limit']:return None
    return body

results=[]
for item in plan['exact_items']:
    repo=item['repository'];out=dict(skill=item['skill_name'],repository=repo,registered_source_file=item['registered_source_file'],historical_intake_mapping='unknown',public_rights_granted=False)
    b=get('https://api.github.com/repos/'+repo+'/git/ref/heads/main','actual main commit')
    if b:
        data=json.loads(b);commit=data.get('object',{}).get('sha');out['current_main_commit']=commit
        if commit and data['object'].get('type')=='commit':
            raw='https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+item['registered_source_file']
            source=get(raw,'pinned registered source file');out['pinned_source_url']=raw
            if source:out.update(source_sha256=sha(source),source_bytes=len(source))
            lic=get('https://api.github.com/repos/'+repo+'/license?ref='+commit,'repository license at pinned commit')
            if lic:
                ld=json.loads(lic);lb=base64.b64decode(ld.get('content','')) if ld.get('encoding')=='base64' else b''
                out['repository_license']=dict(path=ld.get('path'),spdx=ld.get('license',{}).get('spdx_id'),github_blob_sha1=ld.get('sha'),text_sha256=sha(lb),text=lb.decode('utf8','replace'),coverage='repository license observed; per-directory exceptions require separate check')
            else:out['repository_license']=dict(status='unknown; request failed, no license inferred')
            if repo=='anthropics/claude-plugins-official':
                directory=get('https://api.github.com/repos/'+repo+'/contents/plugins/code-simplifier?ref='+commit,'code-simplifier scoped license locator')
                if directory:
                    entries=json.loads(directory);out['plugin_directory_names']=[x['name'] for x in entries]
                    for e in entries:
                        if e.get('type')=='file' and e['name'].upper().startswith('LICENSE'):
                            l=get('https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+e['path'],'plugin-specific license')
                            if l:out['plugin_license']=dict(path=e['path'],sha256=sha(l),text=l.decode(),coverage='code-simplifier subtree; local adaptation/intake remains unproven')
    else:out['current_main_commit']=None
    results.append(out)
save('UPSTREAM-EVIDENCE.json',dict(observed_at=now(),plan_sha256=EXPECTED,web_first={'opens':3,'actual_tool_refs':['turn20view0','turn20view1','turn20view2'],'http_status_not_exposed_by_web_tool':True},public_gets=records,count_including_web=3+len(records),max_gets=18,retry_count=0,items=results,current_upstream_is_not_historical_intake=True,source_write_count=0))
