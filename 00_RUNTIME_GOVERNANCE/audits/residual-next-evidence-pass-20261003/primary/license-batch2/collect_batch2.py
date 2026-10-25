import pathlib,json,hashlib,datetime,urllib.request,concurrent.futures,difflib,zipfile,io
O=pathlib.Path(__file__).resolve().parent;W=pathlib.Path.cwd();P=json.loads((O/'PLAN-AND-READSET.json').read_text());jobs=[];H=lambda b:hashlib.sha256(b).hexdigest();now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def add(n,repo,pin,path,local=None,expected=None):jobs.append({'asset':n,'url':'https://raw.githubusercontent.com/'+repo+'/'+pin+'/'+path,'repo':repo,'commit':pin,'upstream_path':path,'local_path':local,'expected_upstream_sha256':expected})
for r in P['selected']:
 n=r['name'];root=pathlib.Path(r['path'])
 if n.startswith('superpowers-'):
  prefix='skills/'+n.removeprefix('superpowers-');pin='8ca22dba9a94f28898bbce59f2537ff4d87c747d'
  for f in sorted(root.rglob('*')):
   if f.is_file() and f.name!='NOTICE.md':add(n,'obra/superpowers',pin,'LICENSE' if f.name=='LICENSE' else prefix+'/'+f.relative_to(root).as_posix(),str(f))
 elif n=='paishu-editable-html-generator':
  pin='6f9fa6df806d072094fc6b8e3745b3ff309b18d9'
  add(n,'PAISHU-AI/Claude-design-html-to-pptx',pin,'LICENSE',str(root/'references/Claude-design-html-to-pptx-LICENSE.txt'))
  add(n,'PAISHU-AI/Claude-design-html-to-pptx',pin,'SKILL.md',expected='76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067')
  add(n,'PAISHU-AI/Claude-design-html-to-pptx',pin,'reference.md',expected='f194279c71bc9edd7e0e82955041ae5dc062db801891c16d0d8e1ab725e6f90d')
 elif n=='professional-skill-factory':
  pin='5f03a4cd8b521673f7a67ca6279330ec943bb369';add(n,'kangarooking/cangjie-skill',pin,'SKILL.md',expected='bd2be12615967a5f3b56e9f6b1c9214f20c6b4328107c51ec4addb0db751527a');add(n,'kangarooking/cangjie-skill',pin,'LICENSE',expected='1126322e2cc8d165adc4c792eeb195717de2bcc7b39be1ce77959d78e87ef685')
 elif n=='qiaomu-bento-ppt':
  lock=json.loads((root/'upstream.lock.json').read_text());pin=lock['release']['commit'];add(n,'nyblnet/bento',pin,'LICENSE',str(root/'THIRD_PARTY_LICENSES/bento-MIT.txt'))
  for local,row in lock['files'].items():
   if row['source'].startswith('repository:'):add(n,'nyblnet/bento',pin,row['source'].removeprefix('repository:'),str(root/local),row['sha256'])
   else:jobs.append({'asset':n,'url':'https://github.com/nyblnet/bento/releases/download/v1.0.10/Bento_Slides.bento.html','release':'v1.0.10','upstream_path':'release/Bento_Slides.bento.html','local_path':str(root/local),'expected_upstream_sha256':row['sha256']})
 elif n=='web-design-guidelines':
  pin='063bee94c3f4df8453406c830b0a7df0f2860278';add(n,'vercel-labs/agent-skills',pin,'skills/web-design-guidelines/SKILL.md',str(root/'SKILL.md'));add(n,'vercel-labs/agent-skills',pin,'README.md');add(n,'vercel-labs/agent-skills',pin,'LICENSE')
jobs.append({'asset':'quarkclouddrive','url':'https://pdds.quark.cn/download/stfile/uu66xuuuuuvyuw8wx/quarkclouddrive-1.0.20.zip','upstream_path':'vendor-1.0.20.zip','expected_upstream_sha256':'4e57e4328c80cf539caf518d6e773b4efee4a096f9822bf46acd0201762cfc24'})
def fetch(j):
 e=dict(j);e['accessed_at']=now()
 try:
  with urllib.request.urlopen(urllib.request.Request(e['url'],headers={'User-Agent':'PAISHU-bounded-license-review'}),timeout=25) as r:
   e['http_status']=r.status;e['resolved_url']=r.url;b=r.read(15000001)
  if len(b)>15000000:raise ValueError('bounded download limit 15MB')
 except Exception as x:e['error']=str(x);return e
 e.update({'sha256':H(b),'size':len(b)})
 dest=O/'official-bytes'/e['asset']/e['upstream_path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);e['retained_evidence_path']=str(dest.relative_to(W))
 if e.get('expected_upstream_sha256'):e['matches_recorded_upstream_hash']=e['sha256']==e['expected_upstream_sha256']
 if e.get('local_path'):
  lb=pathlib.Path(e['local_path']).read_bytes();e['local_sha256']=H(lb);e['exact_equal']=lb==b
  if not e['exact_equal']:
   try:diff=''.join(difflib.unified_diff(b.decode().splitlines(True),lb.decode().splitlines(True),fromfile=e['url'],tofile=e['local_path']));dp=O/'diffs'/e['asset']/(pathlib.Path(e['local_path']).name+'.diff');dp.parent.mkdir(parents=True,exist_ok=True);dp.write_text(diff);e['full_diff_path']=str(dp.relative_to(W));e['diff_sha256']=H(diff.encode())
   except UnicodeError:e['binary_difference']=True
 if e['asset']=='quarkclouddrive':
  z=zipfile.ZipFile(io.BytesIO(b));items=z.infolist();bad=[]
  for i in items:
   p=pathlib.PurePosixPath(i.filename)
   if p.is_absolute() or '..'in p.parts or (i.external_attr>>16)&0o170000==0o120000:bad.append(i.filename)
  e['zip_integrity']={'member_count':len(items),'bad_paths':bad,'crc_error':z.testzip(),'total_uncompressed':sum(i.file_size for i in items)}
  if bad or e['zip_integrity']['crc_error'] or e['zip_integrity']['total_uncompressed']>30000000:return e
  compare=[];root=W/'portable-runtime/.codex/skills/quarkclouddrive'
  for i in items:
   if i.is_dir():continue
   parts=pathlib.PurePosixPath(i.filename).parts;rel='/'.join(parts[1:]) if parts[0]=='quarkclouddrive' else i.filename;bb=z.read(i);f=root/rel;row={'zip_path':i.filename,'local_relative_path':rel,'sha256':H(bb),'size':len(bb),'local_exists':f.is_file()};
   if f.is_file():row['local_sha256']=H(f.read_bytes());row['exact_equal']=bb==f.read_bytes()
   dest=O/'official-bytes/quarkclouddrive/zip-members'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(bb);row['evidence_path']=str(dest.relative_to(W))
   if f.is_file() and bb!=f.read_bytes():
    try:df=''.join(difflib.unified_diff(bb.decode().splitlines(True),f.read_text().splitlines(True),fromfile='officialZIP/'+rel,tofile=str(f.relative_to(W))));dp=O/'diffs/quarkclouddrive'/(rel+'.diff');dp.parent.mkdir(parents=True,exist_ok=True);dp.write_text(df);row['full_diff_path']=str(dp.relative_to(W))
    except UnicodeError:row['binary_difference']=True
   compare.append(row)
  e['zip_members']=compare;e['license_named_members']=[i.filename for i in items if any(k in i.filename.lower() for k in ['license','copying','copyright','notice'])]
 return e
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(fetch,jobs))
(O/'OFFICIAL-BYTE-OBSERVATIONS.json').write_text(json.dumps({'observed_at':now(),'tool':'exec_command Python urllib.request read-only HTTPS','observations':results},ensure_ascii=False,indent=2)+'\n')
for n in [r['name'] for r in P['selected']]:
 a=[e for e in results if e['asset']==n];print(n,'fetched',sum('sha256'in e for e in a),'exact',sum(e.get('exact_equal',False)for e in a),'errors',[(e['upstream_path'],e['error']) for e in a if 'error'in e],flush=True)
 for e in a:
  if 'zip_members'in e:print('zip',e['sha256'],'matches',e['matches_recorded_upstream_hash'],'files',len(e['zip_members']),'exact',sum(r.get('exact_equal',False)for r in e['zip_members']),'licenseNamed',e['license_named_members'],flush=True)
