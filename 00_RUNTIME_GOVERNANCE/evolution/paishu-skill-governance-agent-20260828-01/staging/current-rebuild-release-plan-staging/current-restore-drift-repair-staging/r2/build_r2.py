#!/usr/bin/env python3
import filecmp,hashlib,importlib.util,json,os,stat
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parent;PROJECT=R.parents[6];LIVE=Path("/Users/hinchamtsang/.codex");SOURCE=R.parents[1]/"restored-candidate/PAISHU-Codex-Current"
def sha(p):
 h=hashlib.sha256();
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def inventory(root,excluded):
 out={}
 def walk(d,prefix):
  with os.scandir(d) as entries:
   for e in entries:
    rel=prefix/e.name
    if any(x in excluded for x in rel.parts):continue
    p=Path(e.path);k=rel.as_posix()
    if e.is_symlink():out[k]={"type":"symlink","path":p}
    elif e.is_dir(follow_symlinks=False):out[k]={"type":"directory","path":p};walk(p,rel)
    elif e.is_file(follow_symlinks=False):out[k]={"type":"file","path":p}
    else:out[k]={"type":"other","path":p}
 walk(root,PurePosixPath());return out
old=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s8-hatch-pet-intake-blocker/exact_remove_hatch_pet.py";s=importlib.util.spec_from_file_location("old",old);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);hd,hf,hdirs=m.tree_state(LIVE/"skills/hatch-pet")
assert (hd,hf,hdirs)==("sha256:63365aa2c61847edd32d7c23faeb1d6478ba35f9341892ace0a3f8a504473067",29,4)
ps=inventory(SOURCE/"portable-runtime/.codex/skills",{ ".system","__pycache__"});ls=inventory(LIVE/"skills",{ ".system","__pycache__"});only=sorted(set(ls)-set(ps));conf=[]
for k in sorted(set(ps)&set(ls)):
 a,b=ps[k],ls[k]
 if a["type"]!=b["type"] or a["type"]=="file" and not filecmp.cmp(a["path"],b["path"],shallow=False):conf.append(k)
assert len(only)==37 and conf==["prototype-distiller/LICENSE","user-insight-commander/CHANGELOG.md"],(len(only),conf)
hatch=[x for x in only if x=="hatch-pet" or x.startswith("hatch-pet/")];abnormal=[x for x in only if x not in hatch];assert len(hatch)==34 and len(abnormal)==3,(len(hatch),abnormal)
def freeze(item):
 s=os.lstat(item["path"]);return {"type":item["type"],"mode":stat.S_IMODE(s.st_mode),"sha256":sha(item["path"]) if item["type"]=="file" else None}
confrows=[]
for k in conf:confrows.append({"path":k,"portable":freeze(ps[k]),"live":freeze(ls[k]),"authority":"Canonical Portable"})
(R/"SKILL-DRIFT.json").write_text(json.dumps({"target_only_count":37,"hatch_entries":hatch,"abnormal_live_only":abnormal,"conflicts":confrows},sort_keys=True,indent=2)+"\n")
pm=inventory(SOURCE/"portable-runtime/.codex/memories",{".git","__pycache__"});lm=inventory(LIVE/"memories",{".git","__pycache__"});monly=sorted(set(lm)-set(pm));assert len(monly)==273,len(monly)
rows=[]
for k in monly:
 x=lm[k];s=os.lstat(x["path"]);rows.append({"path":k,"type":x["type"],"mode":stat.S_IMODE(s.st_mode),"sha256":sha(x["path"]) if x["type"]=="file" else None})
(R/"MEMORY-PRESERVATION.json").write_text(json.dumps({"schema_version":"paishu/restore-memory-preservation-r2","count":273,"entries":rows,"content_copied":False,"mutation_authority":False},sort_keys=True,indent=2)+"\n")
(R/"HATCH-AUDIT.json").write_text(json.dumps({"tree_digest":hd,"files":hf,"directories":hdirs,"symlinks":0,"birthtime_ns":getattr(os.lstat(LIVE/"skills/hatch-pet"),"st_birthtime_ns",0),"mtime_ns":os.lstat(LIVE/"skills/hatch-pet").st_mtime_ns,"classification":"host_side_effect_observed"},sort_keys=True,indent=2)+"\n")
print(json.dumps({"hatch":hd,"hatch_entries":len(hatch),"abnormal":abnormal,"conflicts":conf,"memory":len(rows)},sort_keys=True))
