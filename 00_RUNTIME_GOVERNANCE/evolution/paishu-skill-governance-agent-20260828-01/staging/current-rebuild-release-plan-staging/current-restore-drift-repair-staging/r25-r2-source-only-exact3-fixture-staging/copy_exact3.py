#!/usr/bin/env python3
import hashlib,json,os,pathlib,shutil,stat
here=pathlib.Path(__file__).resolve().parent;root=next(p for p in here.parents if (p/'scripts/current_package_contract.py').is_file());shadow=here.parent/'r25-post-r21-current-rebuild-release-staging/shadow-project'
rows=[('skill_system/paishu-rebranded-skills/paishu-design/SKILL.md','c671142ea9ab81182fb778609834f1dc6505b802681e49a6a310334bdba2b6c0',61930),('skill_system/paishu-rebranded-skills/paishu-ppt-skill/SKILL.md','1870187fc9258f84ce3265e55bb5b09ab554b0b1cbd385ab6019372c9ea78226',35868),('skill_system/paishu-rebranded-skills/paishu-social-card-skill/SKILL.md','12cdca8d0ec390f07f920ed2c31bf502727f00dfe1f04cd3383821b28d48cfb0',23140)]
out=[]
for rel,h,z in rows:
 src=root/rel;dst=shadow/rel;s=src.lstat();assert stat.S_ISREG(s.st_mode) and not src.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and s.st_size==z and hashlib.sha256(src.read_bytes()).hexdigest()==h;assert not dst.exists() and not dst.is_symlink();dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);t=dst.lstat();assert stat.S_ISREG(t.st_mode) and not dst.is_symlink() and t.st_nlink==1 and stat.S_IMODE(t.st_mode)==0o644 and t.st_size==z and hashlib.sha256(dst.read_bytes()).hexdigest()==h;out.append({'relative_path':rel,'sha256':h,'mode':420,'size':z,'nlink':1})
(here/'FIXTURE-MANIFEST.json').write_text(json.dumps({'schema_version':'paishu/r25-r2-source-only-exact3-v1','entries':out,'candidate_authority':False,'source_snapshot_member':False,'mutation_performed_on_real_source':False},sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'count':3,'all_match':True},sort_keys=True))
