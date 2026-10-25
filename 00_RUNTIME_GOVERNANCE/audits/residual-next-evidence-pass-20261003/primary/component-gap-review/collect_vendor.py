import json,urllib.request,hashlib,tarfile,io,re
from pathlib import Path
out=Path(__file__).parent
old=Path('00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/license-batch2')
previous=json.loads((old/'paishu-editable-html-generator-EVIDENCE.json').read_text())['official_observations'];obs=[]
for name,version in [('html2canvas','1.4.1'),('jszip','3.10.1'),('jspdf','3.0.3'),('pptxgenjs','4.0.1'),('pako','2.1.0')]:
 url=f'https://registry.npmjs.org/{name}/-/{name}-{version}.tgz';r=urllib.request.urlopen(url);raw=r.read();assert len(raw)<5000000
 p=out/'official-archives'/f'{name}-{version}.tgz';p.parent.mkdir(exist_ok=True);p.write_bytes(raw);sha=hashlib.sha256(raw).hexdigest()
 prior=next((x for x in previous if x.get('url')==url and x.get('kind')=='publisher-declared-tarball'),None)
 if prior:assert prior['sha256']==sha
 row=dict(url=url,http_status=r.status,path=str(p),sha256=sha,bytes=len(raw),matches_previous_archive=bool(prior),members=[])
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
  for m in t.getmembers():
   if not m.isfile():continue
   if m.name=='package/package.json' or re.search(r'(^|/)(LICENSE[^/]*|NOTICE[^/]*)$',m.name,re.I) or m.name.endswith(('jspdf.umd.min.js.map','pptxgen.bundle.js.map','html2canvas.min.js.map')):
    b=t.extractfile(m).read();dst=out/'archive-members'/name/m.name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);row['members'].append(dict(member=m.name,path=str(dst),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
    if m.name.endswith('.map'):
     d=json.loads(b);paths=d.get('sources',[]);print(name,'map-sources',len(paths),'nested',[x for x in paths if 'node_modules' in x][:35]);row['source_map_sources']=paths
 obs.append(row);print(name,r.status,len(raw),sha,'prior_match',bool(prior),'selected_members',len(row['members']))
(out/'vendor-archive-observations.json').write_text(json.dumps(obs,indent=2)+'\n')
