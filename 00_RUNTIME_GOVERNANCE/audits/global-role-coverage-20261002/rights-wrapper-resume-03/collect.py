from pathlib import Path
import json,hashlib,urllib.request,urllib.error,base64,difflib,datetime
R=Path(__file__).resolve().parent
P=R.parent/'root-observations/ROOT-RESUME-03-WRAPPER-ORIGIN-A1-PLAN.json'
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(P.read_bytes())=='54bc9e0a563f33604803514690babbf4759615ffc42c5ba519d8cbb573a43a20'
p=json.loads(P.read_bytes());local=Path(p['source_local_path']).read_bytes();assert H(local)==p['source_local_sha256']
calls=[]
def get(url,purpose):
 assert 1+len(calls)<8
 rec={'url':url,'purpose':purpose,'auth':False,'retries':0,'at':datetime.datetime.now(datetime.timezone.utc).isoformat()};b=b''
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-Bounded-Evidence'}),timeout=10) as f:rec['http_status']=f.status;b=f.read(250001)
 except urllib.error.HTTPError as e:rec['http_status']=e.code;rec['error']=str(e);b=e.read(250001)
 except Exception as e:rec['http_status']=None;rec['error']=type(e).__name__+': '+str(e)
 rec.update(size=len(b),sha256=H(b),over_limit=len(b)>250000)
 if len(b)<=250000:
  n=f'public-{len(calls)+1:02d}.bin';(R/n).write_bytes(b);(R/n).chmod(0o600);rec['body_path']=n
 calls.append(rec);(R/'NETWORK-PROGRESS.json').write_text(json.dumps(calls,indent=2)+'\n');(R/'NETWORK-PROGRESS.json').chmod(0o600)
 print(json.dumps(rec),flush=True)
 return b if rec['http_status']==200 and not rec['over_limit'] else None
repo='vercel-labs/agent-skills';path=p['candidate_file'];out={'hypothesis_only_until_comparison':True,'local_sha256':H(local),'local_size':len(local),'history_attempts':[],'public_grant':False}
b=get('https://api.github.com/repos/'+repo+'/git/ref/heads/main','main commit')
if b:
 head=json.loads(b)['object']['sha'];out['main_commit']=head
 current=get('https://raw.githubusercontent.com/'+repo+'/'+head+'/'+path,'candidate wrapper pinned main')
 match=None
 if current:
  out.update(current_sha256=H(current),current_size=len(current),current_byte_equal=current==local)
  out['current_diff']=''.join(difflib.unified_diff(local.decode().splitlines(True),current.decode().splitlines(True),fromfile='local',tofile='upstream'))
  if current==local:match=head
  else:
   b=get('https://api.github.com/repos/'+repo+'/commits?path='+path+'&per_page=3','at most three exact path history commits')
   if b:
    for c in json.loads(b)[:3]:
     cb=get('https://raw.githubusercontent.com/'+repo+'/'+c['sha']+'/'+path,'historical wrapper comparison')
     out['history_attempts'].append({'commit':c['sha'],'sha256':H(cb) if cb else None,'byte_equal':cb==local if cb else False})
     if cb==local:match=c['sha'];break
 out['byte_match_commit']=match
 lic=get('https://api.github.com/repos/'+repo+'/license?ref='+(match or head),'license at byte match commit or current if no match')
 if lic:
  ld=json.loads(lic);lb=base64.b64decode(ld.get('content',''));out['license']={'commit':match or head,'path':ld.get('path'),'SPDX':ld.get('license',{}).get('spdx_id'),'github_blob_sha1':ld.get('sha'),'sha256':H(lb),'text':lb.decode(),'subdirectory_exception_review':'not performed; root license alone does not establish every local component or historical intake'}
out['requests_including_web']=1+len(calls);out['calls']=calls
f=R/'UPSTREAM-EVIDENCE.json';f.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');f.chmod(0o600)
