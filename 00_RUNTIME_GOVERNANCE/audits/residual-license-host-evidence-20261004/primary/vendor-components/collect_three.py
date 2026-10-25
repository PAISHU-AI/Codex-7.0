from pathlib import Path
import json,urllib.request,hashlib,tarfile,io,base64,datetime
out=Path(__file__).parent;obs=json.loads((out/'FETCH.json').read_text());lock=json.loads((out/'jspdf-fixed-package-lock.json').read_text());f=Path('00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/component-gap-review');sm=json.loads((f/'archive-members/jspdf/package/dist/jspdf.umd.min.js.map').read_text());maps=[]
for n in ['fflate','iobuffer','fast-png']:
 l=lock['packages']['node_modules/'+n];u=l['resolved'];r=urllib.request.urlopen(u);raw=r.read();assert len(raw)<1000000
 alg,digest=l['integrity'].split('-',1);assert base64.b64encode(hashlib.new(alg,raw).digest()).decode()==digest
 p=out/'official'/f'{n}-{l["version"]}.tgz';p.parent.mkdir(exist_ok=True);p.write_bytes(raw);o=dict(url=u,status=r.status,path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),at=datetime.datetime.now(datetime.timezone.utc).isoformat(),lock_integrity_match=True,version=l['version'],members=[])
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
  names=t.getnames();selection=[(i,s,c) for i,(s,c) in enumerate(zip(sm['sources'],sm['sourcesContent'])) if s.startswith('../node_modules/'+n+'/')];matches=[]
  for i,s,c in selection:
   member='package/'+s.split('../node_modules/'+n+'/',1)[1];b=t.extractfile(member).read();dst=out/'official-members'/n/member;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
   matches.append(dict(source_map_index=i,source=s,member=member,source_content_sha256=hashlib.sha256(c.encode()).hexdigest(),official_member_sha256=hashlib.sha256(b).hexdigest(),exact=b==c.encode(),path=str(dst)))
  licenses=[m for m in t.getmembers() if m.isfile() and m.name.split('/')[-1].lower().startswith(('license','notice','copying'))]
  for m in licenses:
   b=t.extractfile(m).read();dst=out/'official-members'/n/m.name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);o['members'].append(dict(member=m.name,path=str(dst),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)));print(n,'LICENSE',b.decode()[:140])
 maps.append(dict(component=n,version=l['version'],official_url=u,lock_path=str(out/'jspdf-fixed-package-lock.json'),lock_commit='574a9410524b68f8f122c84142d20fb9e9d9a6ef',matches=matches,all_selected_source_contents_exact=all(m['exact'] for m in matches),mapped_source_count=len(matches),license_members=o['members']));obs.append(o);print(n,l['version'],'mapped',len(matches),'exact',all(m['exact'] for m in matches))
(out/'FETCH.json').write_text(json.dumps(obs,indent=2)+'\n');(out/'THREE-SOURCE-CORRESPONDENCE.json').write_text(json.dumps(maps,indent=2)+'\n')
