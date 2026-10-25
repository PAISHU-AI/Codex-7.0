import pathlib,json,urllib.request,hashlib,concurrent.futures,datetime,difflib,tarfile,io
O=pathlib.Path(__file__).resolve().parent;W=pathlib.Path.cwd();H=lambda b:hashlib.sha256(b).hexdigest();now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat();headers={'User-Agent':'PAISHU-bounded-license-review'};obs=[]
def get(u,limit=20000000):
 e={'url':u,'accessed_at':now()}
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers=headers),timeout=25)as r:b=r.read(limit+1);e['http_status']=r.status;e['resolved_url']=r.url
  if len(b)>limit:raise ValueError('bounded byte ceiling exceeded')
  e.update({'sha256':H(b),'size':len(b)});return e,b
 except Exception as ex:e['error']=str(ex);return e,None
# Exact user-provided upstream wrapper repository; never chosen by name similarity.
root=W/'portable-runtime/.codex/skills/qiaomu-bento-ppt';pin=json.loads((O/'qiaomu-origin-head.json').read_text())['sha']
def qfetch(f):
 rel=f.relative_to(root).as_posix();e,b=get('https://raw.githubusercontent.com/joeseesun/qiaomu-bento-ppt/'+pin+'/'+rel);e.update({'asset':'qiaomu-bento-ppt','component':'original-skill','commit':pin,'local_path':str(f.relative_to(W))})
 if b:
  e['local_sha256']=H(f.read_bytes());e['exact_equal']=b==f.read_bytes()
  if f.suffix in ['.jpeg','.jpg','.png']:e['binary_evidence_retention']='hash-only; no duplicate personal image retained'
  else:
   dest=O/'official-bytes/qiaomu-original'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);e['evidence_path']=str(dest.relative_to(W))
   if not e['exact_equal']:
    try:diff=''.join(difflib.unified_diff(b.decode().splitlines(True),f.read_text().splitlines(True),fromfile=e['url'],tofile=str(f.relative_to(W))));dp=O/'diffs/qiaomu-original'/(rel+'.diff');dp.parent.mkdir(parents=True,exist_ok=True);dp.write_text(diff);e['full_diff_path']=str(dp.relative_to(W))
    except UnicodeError:e['binary_difference']=True
 return e
with concurrent.futures.ThreadPoolExecutor(max_workers=5)as pool:obs.extend(pool.map(qfetch,[f for f in sorted(root.rglob('*'))if f.is_file()]))
print('qiaomu-original','compared',len(obs),'exact',sum(e.get('exact_equal',False)for e in obs),'errors',[(e['local_path'],e['error'])for e in obs if 'error'in e],flush=True)
# Per-version NPM publisher metadata, tarball declared by the publisher, and bounded selected packaged files.
root=W/'portable-runtime/.codex/skills/paishu-editable-html-generator/assets/html-editorial';vendor=json.loads((root/'vendor-manifest.json').read_text())
package_names={'html2canvas':'html2canvas','jsPDF':'jspdf','JSZip':'jszip','PptxGenJS':'pptxgenjs'}
def libfetch(row):
 name=package_names[row['name']];version=row['version'];recs=[];e,b=get('https://registry.npmjs.org/'+name+'/'+version,2000000);e.update({'asset':'paishu-editable-html-generator','component':name,'version':version,'kind':'official-npm-version-metadata'});recs.append(e)
 if not b:return recs
 md=json.loads(b);dest=O/'official-bytes/paishu-editable-html-generator/npm'/name/'version.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);e['evidence_path']=str(dest.relative_to(W));e['declared_repository']=md.get('repository');e['declared_license']=md.get('license');t,bb=get(md['dist']['tarball']);t.update({'asset':'paishu-editable-html-generator','component':name,'version':version,'kind':'publisher-declared-tarball','declared_integrity':md['dist'].get('integrity'),'declared_shasum':md['dist'].get('shasum')});recs.append(t)
 if not bb:return recs
 t['shasum_matches']=hashlib.sha1(bb).hexdigest()==md['dist'].get('shasum');tf=tarfile.open(fileobj=io.BytesIO(bb));recs_local=[];localjs=root/row['file'];locallic=root/row['license_file'];localhash=H(localjs.read_bytes())
 candidates=[m for m in tf.getmembers() if m.isfile() and (m.name.endswith('.js') and ('dist/'in m.name)or m.name.rsplit('/',1)[-1].lower().startswith(('license','notice','copying')))]
 for m in candidates:
  rb=tf.extractfile(m).read();h=H(rb)
  if h==localhash or m.name.rsplit('/',1)[-1].lower().startswith(('license','notice','copying')):
   d=O/'official-bytes/paishu-editable-html-generator/npm'/name/m.name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(rb);rec={'asset':'paishu-editable-html-generator','component':name,'version':version,'kind':'packaged-selected-file','tarball_url':md['dist']['tarball'],'member':m.name,'sha256':h,'size':len(rb),'evidence_path':str(d.relative_to(W)),'matches_local_js':h==localhash,'local_js_sha256':localhash,'matches_local_license':rb==locallic.read_bytes(),'local_license_sha256':H(locallic.read_bytes()),'manifest_js_hash_matches':localhash==row['sha256'],'manifest_license_hash_matches':H(locallic.read_bytes())==row['license_sha256']};recs.append(rec)
 t['selected_member_names']=[r['member']for r in recs if r.get('member')];return recs
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 for rs in pool.map(libfetch,vendor['libraries']):
  obs.extend(rs);print('html vendor',rs[0]['component'],'observations',len(rs),'jsMatch',any(r.get('matches_local_js')for r in rs),'licenseMatch',any(r.get('matches_local_license')for r in rs),flush=True)
(O/'SUBCOMPONENT-OBSERVATIONS.json').write_text(json.dumps({'observed_at':now(),'observations':obs},ensure_ascii=False,indent=2)+'\n')
