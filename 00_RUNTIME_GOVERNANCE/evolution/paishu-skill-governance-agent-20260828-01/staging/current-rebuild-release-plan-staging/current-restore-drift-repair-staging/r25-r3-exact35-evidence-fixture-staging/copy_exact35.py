#!/usr/bin/env python3
import hashlib,json,pathlib,shutil,stat
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file());r25=here.parent/'r25-post-r21-current-rebuild-release-staging';shadow=r25/'shadow-project';r21=here.parent/'r21-project-memory-evidence-exact19-refresh-staging'
block=json.loads((here.parent/'r25-r2-source-only-exact3-fixture-staging/EVIDENCE-FIXTURE-BLOCKER.json').read_text());e8=json.loads((r21/'EXACT8-FIXTURE-MANIFEST.json').read_text());plus=json.loads((r21/'post-r23-r21-successor-staging/EXACT27-PLUS-SOURCE-FIXTURE-MANIFEST.json').read_text());by={x['relative_path']:x for x in plus['entries']};paths35=sorted({x['source'] for x in block['entries'] if x.get('source')});paths8=[x['relative_path'] for x in e8['entries']];paths27=sorted(set(paths35)-set(paths8));assert len(paths35)==35 and len(paths27)==27 and len(paths8)==8
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
assert hashlib.sha256(canon(paths27)).hexdigest()=='f86e40a94c83ad888011b3a77eaff2de11f735709d67890e5715040b8e5a0af9';assert hashlib.sha256(canon(paths8)).hexdigest()=='ec61585606fd00fd2d6a31c38902b861f658bfead8015b948c0294b9646259ab';assert hashlib.sha256(canon(e8['entries'])).hexdigest()=='ff9800e97240840c8e82de8833a2cfb597397f908532090618a8f24d09142810'
rows=[]
for rel in paths27:
 x=by[rel];rows.append({'relative_path':rel,'type':'file','mode':x['mode'],'size':x['size'],'sha256':x['sha256'].removeprefix('sha256:'),'nlink':x['nlink']})
# The frozen R21 metadata digest is authority; every bound semantic field is reopened below.
frozen27='cf5666a34aa1c999ffa4b637a8c22900a106418a7099c19e7da8682983a1b005'
allrows=rows+e8['entries'];copied=0;present=0
for x in allrows:
 rel=x['relative_path'];src=root/rel;dst=shadow/rel;s=src.lstat();h=x['sha256'].removeprefix('sha256:');assert stat.S_ISREG(s.st_mode) and not src.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==x['mode'] and s.st_size==x['size'] and hashlib.sha256(src.read_bytes()).hexdigest()==h
 if dst.exists() or dst.is_symlink():
  t=dst.lstat();assert stat.S_ISREG(t.st_mode) and not dst.is_symlink() and t.st_nlink==1 and stat.S_IMODE(t.st_mode)==x['mode'] and t.st_size==x['size'] and hashlib.sha256(dst.read_bytes()).hexdigest()==h;present+=1
 else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);copied+=1
manifest={'schema_version':'paishu/r25-r3-exact35-fixture-v1','entry_count':35,'exact27_path_set_digest':'sha256:f86e40a94c83ad888011b3a77eaff2de11f735709d67890e5715040b8e5a0af9','exact27_metadata_digest':'sha256:'+frozen27,'exact8_path_set_digest':e8['path_set_digest'],'exact8_metadata_digest':e8['metadata_digest'],'entries':allrows,'copied':copied,'already_present_exact':present,'candidate_authority':False,'source_snapshot_member':False,'real_source_mutated':False}
(here/'EXACT35-FIXTURE-MANIFEST.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n');print(json.dumps({'copied':copied,'present':present,'total':35},sort_keys=True))
