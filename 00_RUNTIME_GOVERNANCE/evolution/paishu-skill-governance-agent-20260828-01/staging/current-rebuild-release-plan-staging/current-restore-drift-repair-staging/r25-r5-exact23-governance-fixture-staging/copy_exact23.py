#!/usr/bin/env python3
import hashlib,json,pathlib,shutil,stat
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file());shadow=here.parent/'r25-post-r21-current-rebuild-release-staging/shadow-project';r21=here.parent/'r21-project-memory-evidence-exact19-refresh-staging';qroot=r21/'post-r23-r21-successor-staging/queue-context-rebase-successor-staging';selfroot=qroot/'r8-r1-predecessor-exact14-shadow-rebase-staging/shadow-project'
histp=r21/'post-r23-r21-successor-staging/HISTORICAL-EXACT6-FIXTURE-MANIFEST.json';directp=r21/'post-r23-r21-successor-staging/DIRECT-CEO-EXACT7-FIXTURE-MANIFEST.json';auditp=qroot/'r8-r7-canonical-audit-lineage-inventory-staging/EXACT7-MANIFEST.json'
assert hashlib.sha256(histp.read_bytes()).hexdigest()=='fe6ba5b2f4840646e36e5b1b63634ab199ad2046553e428a5f5c7609c5678684';assert hashlib.sha256(directp.read_bytes()).hexdigest()=='5ac173dbe84e6dbc0a2669511524f1102c76d606bcd75804c4f55a398f37170c';assert hashlib.sha256(auditp.read_bytes()).hexdigest()=='7ebff52e548acc5c135d22982c809f6ee557dcd3477773bbacb2d50f2f6081ac'
hist=json.loads(histp.read_text())['entries'];direct=json.loads(directp.read_text())['entries'];audit=json.loads(auditp.read_text());assert audit['artifact_set_sha256']=='ac83835068bdeb6332d57eeda8ccc535b8633c3e7ad62c8c2aa659d9802587ab'
rows=[]
for x in hist+direct:rows.append({**x,'source':str(root/x['relative_path']),'target':x['relative_path'],'set':'historical6' if x in hist else 'direct7'})
pred='00_RUNTIME_GOVERNANCE/queues/queue-20260823-020000-progressive-routing-full-closure-fresh-successor.json';rows.append({'relative_path':pred,'target':pred,'source':str(selfroot/pred),'sha256':'634ba05704e66818d7cbb713b99a414289ca707ed94fd157b03a0ce49f73b057','mode':384,'size':91471,'nlink':1,'type':'file','set':'predecessor1'})
for name in ('G15-EXACT14-A3-BUNDLE.json','G15-EXACT14-A3-BUNDLE-R113.json'):
 rel='00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000/'+name;rows.append({'relative_path':rel,'target':rel,'source':str(selfroot/rel),'sha256':'100e93e01303489eedb332c989a44f1a089a4c77fe422eb87971474f2628a4e8','mode':384,'size':11346,'nlink':1,'type':'file','set':'bundles2'})
for x in audit['entries']:
 rel='00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260823-060000/'+x['relative_path'];rows.append({**x,'relative_path':rel,'target':rel,'source':str(root/rel),'set':'audit7'})
assert len(rows)==23 and len({x['target'] for x in rows})==23;copied=present=0
for x in rows:
 src=pathlib.Path(x['source']);dst=shadow/x['target'];s=src.lstat();assert stat.S_ISREG(s.st_mode) and not src.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==x['mode'] and s.st_size==x['size'] and hashlib.sha256(src.read_bytes()).hexdigest()==x['sha256']
 if dst.exists() or dst.is_symlink():
  t=dst.lstat();assert stat.S_ISREG(t.st_mode) and not dst.is_symlink() and t.st_nlink==1 and stat.S_IMODE(t.st_mode)==x['mode'] and t.st_size==x['size'] and hashlib.sha256(dst.read_bytes()).hexdigest()==x['sha256'];present+=1
 else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);copied+=1
paths=[x['target'] for x in rows];meta=[{k:x[k] for k in ('target','sha256','mode','size','nlink','type','set')} for x in rows];manifest={'schema_version':'paishu/r25-r5-exact23-governance-fixture-v1','entry_count':23,'ordered_path_set_digest':'sha256:'+hashlib.sha256(json.dumps(paths,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'metadata_digest':'sha256:'+hashlib.sha256(json.dumps(meta,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'entries':meta,'copied':copied,'already_present_exact':present,'candidate_authority':False,'source_snapshot_member':False,'real_source_mutated':False}
(here/'EXACT23-FIXTURE-MANIFEST.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n');print(json.dumps({'copied':copied,'present':present,'total':23},sort_keys=True))
