"""Exact Root-bound source exclusion. Never grants redistribution rights."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import unicodedata

ROOTS=tuple('portable-runtime/.codex/skills/'+n for n in ('graphic-design-rules','logo-designer','vi-system-designer'))
NAMES=tuple(Path(p).name for p in ROOTS)
INDEX='portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md'
RUNTIME='00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json'
SOURCE='00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
REVIEW='00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
FREEZE_PATH='00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/post-failure-interface-evolution/promoter-create-only-evolution/RIGHTS-SOURCE-SELECTION-DYNAMIC-FROZEN-PLAN.json'
FREEZE='a470047a704cf8ca2204fca64904e7f4691dea906aaa9a2d586bbc9d9861272c'
FIELDS={'schema_version','project_root','canonical_skill_root','scope','decision','excluded','raw_portable_count','selected_skill_count','selected_source_inventory_sha256','source_review_manifest_sha256','root_decision_sha256','issued_at','expires_at','mutation_authority'}
IGNORED={'.system','.git','__pycache__','.pytest_cache','.DS_Store'}

def need(ok,code):
    if not ok:raise ValueError('rights_'+code)

def sha(data):return hashlib.sha256(data).hexdigest()
def packed(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def pairs(rows):
    d={}
    for k,v in rows:need(k not in d,'duplicate_json');d[k]=v
    return d

def decode(data):return json.loads(data,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('rights_json_nonfinite')))
def exact(value,fields):need(isinstance(value,dict) and set(value)==fields,'fields')
def utc(s):
    t=dt.datetime.fromisoformat(s);need(t.tzinfo is not None and t.utcoffset()==dt.timedelta(0),'utc');return t

def pathcheck(path,root,dir=False):
    p=Path(path);need(p.is_absolute() and (p==root or root in p.parents) and '..' not in p.parts and str(p)==str(path),'path')
    for parent in [p,*p.parents]:need(not parent.is_symlink(),'symlink')
    s=p.stat();need(stat.S_ISDIR(s.st_mode) if dir else stat.S_ISREG(s.st_mode) and s.st_nlink==1,'type_alias')
    return p

def read(path,root):
    p=pathcheck(path,root);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd)
        with os.fdopen(fd,'rb',closefd=False) as f:data=f.read()
        b=os.fstat(fd);c=p.stat()
        need(a.st_nlink==1 and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns) and (b.st_dev,b.st_ino)==(c.st_dev,c.st_ino),'read_race')
        return data
    finally:os.close(fd)

def inventory(root,ignore=False):
    root=pathcheck(root,root,True);rows=[];seen=set();dirs=set()
    def onerror(e):raise e
    for folder,children,files in os.walk(root,followlinks=False,onerror=onerror):
        base=Path(folder)
        for name in children+files:
            p=base/name;rel=p.relative_to(root).as_posix();key=unicodedata.normalize('NFC',rel).casefold()
            need(rel==unicodedata.normalize('NFC',rel) and key not in seen,'name_alias');seen.add(key)
            need(not p.is_symlink(),'symlink')
        if ignore:children[:]=[n for n in children if n not in IGNORED]
        for name in children:
            directory=base/name;relative=directory.relative_to(root).as_posix();dirs.add(relative)
            if ignore:rows.append(dict(path=relative,type='directory',mode=stat.S_IMODE(directory.stat().st_mode),size=0,sha256=sha(b'')))
        for name in sorted(files):
            if ignore and (name in IGNORED or name.endswith(('.pyc','.pyo'))):continue
            p=base/name;s=p.stat();data=read(p,root);rows.append(dict(path=p.relative_to(root).as_posix(),type='file',mode=stat.S_IMODE(s.st_mode),size=len(data),sha256=sha(data)))
    if not ignore:
        implied={str(p) for row in rows for p in Path(row['path']).parents if str(p)!='.'}
        need(dirs==implied,'extra_empty_directory')
    return sorted(rows,key=lambda r:r['path'])

def parity_view(rows):
    # Match diff-r content/structure semantics; policy inventory still binds modes.
    return [{key:value for key,value in row.items() if key!='mode'} for row in rows]

def excluded(relative):return any(relative==r or relative.startswith(r+'/') for r in ROOTS)

def project_index(raw):
    text=raw.decode();lines=text.splitlines(True)
    for name in NAMES:
        row=f'| `{name}` | `{name}` |\n';need(lines.count(row)==1,'index_row');lines.remove(row)
    text=''.join(lines)
    log='- 2.33 (2026-09-08): Added explicit-only `logo-designer`, `vi-system-designer`, and `graphic-design-rules` to the passive Content / Creative compatibility lookup; the active route remains unchanged.\n'
    need(text.count(log)==1,'index_projection_drift');text=text.replace(log,'',1)
    return text.encode()

def selected_inventory(project):
    root=project/'portable-runtime/.codex/skills';rows=inventory(root,True)
    return [r for r in rows if r['path'].split('/')[0] not in NAMES and r['path'].split('/')[0]!='.system']

class Selection:
    def __init__(self,project,policy_path,expected_sha):
        self.project=Path(project);need(self.project.is_absolute() and self.project.resolve()==self.project,'project')
        pathcheck(self.project,self.project,True);self.path=pathcheck(policy_path,self.project);self.digest=expected_sha
        raw=read(self.path,self.project);need(sha(raw)==expected_sha,'untrusted_policy');p=decode(raw);exact(p,FIELDS);self.policy=p
        need(p['schema_version']=='paishu/rights-source-selection-v1' and p['project_root']==str(self.project) and p['canonical_skill_root']==str(self.project/'portable-runtime/.codex/skills'),'policy_scope')
        need(p['scope']=='current-and-public-delivery' and p['decision']=='exclude_pending_rights' and p['mutation_authority'] is False and p['root_decision_sha256']==FREEZE,'decision')
        frozen_raw=read(self.project/FREEZE_PATH,self.project);need(sha(frozen_raw)==p['root_decision_sha256'],'root_decision_drift')
        frozen=decode(frozen_raw);need(packed(p['excluded'])==packed(frozen['excluded_trees']),'root_exclusion_binding')
        need(utc(p['issued_at'])<=dt.datetime.now(dt.timezone.utc)<utc(p['expires_at']),'expiry')
        need(isinstance(p['excluded'],list) and len(p['excluded'])==3 and {r['relative_root'] for r in p['excluded']}==set(ROOTS),'exact_three')
        self.forbidden=set()
        for row in p['excluded']:
            exact(row,{'relative_root','inventory','tree_sha256'});actual=inventory(self.project/row['relative_root']);need(actual and packed(actual)==packed(row['inventory']) and sha(packed(actual))==row['tree_sha256'],'excluded_tree_drift')
            for f in actual:self.forbidden.add(f['sha256'])
        self.selected=selected_inventory(self.project)
        names={r['path'].split('/')[0] for r in self.selected if r['path'].endswith('/SKILL.md') and r['path'].count('/')==1}
        portable=inventory(self.project/'portable-runtime/.codex/skills',True)
        raw_names={r['path'].split('/')[0] for r in portable if r['path'].endswith('/SKILL.md') and r['path'].count('/')==1}
        need(type(p['selected_skill_count']) is int and p['selected_skill_count']==len(names) and type(p['raw_portable_count']) is int and p['raw_portable_count']==len(raw_names) and p['raw_portable_count']-p['selected_skill_count']==len(NAMES),'counts')
        self.raw_portable_count=p['raw_portable_count'];self.selected_skill_count=p['selected_skill_count']
        need(sha(packed(self.selected))==p['selected_source_inventory_sha256'],'selected_source_drift')
        need(sha(read(self.project/REVIEW,self.project))==p['source_review_manifest_sha256'],'review_drift')
        self.projected_index=project_index(read(self.project/INDEX,self.project))
    def recheck(self):return Selection(self.project,self.path,self.digest)
    def raw_inventories(self,live_root=None):
        live=Path(live_root) if live_root else Path(os.environ.get('CODEX_HOME',str(Path.home()/'.codex')))/'skills'
        portable=inventory(self.project/'portable-runtime/.codex/skills',True)
        live_rows=inventory(live,True)
        return live,portable,live_rows
    def raw_parity(self,live_root=None):
        _,portable,live_rows=self.raw_inventories(live_root)
        return packed(parity_view(portable))==packed(parity_view(live_rows))
    def parity(self,live_root=None):
        live,portable,actual_full=self.raw_inventories(live_root)
        raw_equal=packed(parity_view(portable))==packed(parity_view(actual_full))
        for row in self.policy['excluded']:
            observed=inventory(live/Path(row['relative_root']).name)
            need(packed(observed)==packed(row['inventory']) and sha(packed(observed))==row['tree_sha256'],'live_excluded_tree_drift')
        actual=[dict(row) for row in actual_full if row['path'].split('/')[0] not in NAMES]
        expected=[dict(row) for row in self.selected]
        key='yonghu-preferences/user-skills/installed-professional-skills-index.md'
        live_index=project_index(read(live/key,live))
        for rows,index in [(expected,self.projected_index),(actual,live_index)]:
            for row in rows:
                if row['path']==key:row.update(size=len(index),sha256=sha(index))
        selected_equal=packed(parity_view(expected))==packed(parity_view(actual))
        need(raw_equal and selected_equal,'unexpected_selected_live_diff')
        count=lambda rows:sum(row['path'].endswith('/SKILL.md') and row['path'].count('/')==1 for row in rows)
        return dict(raw_portable_count=count(portable),live_count=count(actual_full),raw_skill_parity=raw_equal,selected_skill_count=count(expected),selected_live_count=count(actual),selected_skill_parity=selected_equal,exclusion_rights='unknown')
    def project_bytes(self,relative,data):
        if relative==INDEX:return self.projected_index
        if relative==RUNTIME:
            value=decode(data);value['raw_source_counts']=dict(value['counts'])
            keys=['live_codex_skills','portable_codex_skills','portable_canonical_skill_files','portable_canonical_top_level_skill_dirs']
            need(all(value['counts'].get(key)==self.raw_portable_count for key in keys),'runtime_count_drift')
            for key in keys:value['counts'][key]=self.selected_skill_count
            value['rights_source_selection_sha256']=self.digest
            return json.dumps(value,ensure_ascii=False,indent=2).encode()
        if relative==SOURCE:
            from current_package_contract import render_condensed_runtime_memory
            value=decode(data)
            need(set(value)=={'schema_version','profile','authority_scope','inventory_digest','rows','supersedes','mutation_authority'} and value.get('schema_version')=='paishu/current-package-source-v1' and value.get('profile')=='current' and value.get('authority_scope')=='package-derived condensed runtime memory source' and value.get('mutation_authority') is False,'source_manifest_schema')
            runtime_raw=read(self.project/RUNTIME,self.project)
            raw_note=render_condensed_runtime_memory(decode(runtime_raw)).encode()
            raw_row={'path':'CURRENT_PACKAGE_RUNTIME.md','type':'file','mode':420,'size':len(raw_note),'sha256':sha(raw_note)}
            need(value.get('rows')==[raw_row] and value.get('inventory_digest')==sha(packed([raw_row])),'source_manifest_raw_drift')
            selected_runtime=decode(self.project_bytes(RUNTIME,runtime_raw))
            selected_note=render_condensed_runtime_memory(selected_runtime).encode()
            selected_row={'path':'CURRENT_PACKAGE_RUNTIME.md','type':'file','mode':420,'size':len(selected_note),'sha256':sha(selected_note)}
            value['rows']=[selected_row];value['inventory_digest']=sha(packed([selected_row]))
            return json.dumps(value,ensure_ascii=False,indent=2).encode()
        if relative==REVIEW:
            value=decode(data);value['records']=[r for r in value['records'] if r.get('name') not in NAMES];value['record_count']=len(value['records'])
            return json.dumps(value,ensure_ascii=False,indent=2).encode()
        if relative.endswith(('installed-skills-live.json','installed-skills-portable.json','skill-sources.json')):
            value=decode(data)
            if isinstance(value,list):value=[r for r in value if r.get('name') not in NAMES and r.get('folder') not in NAMES]
            elif 'portable_canonical_skills' in value:value['portable_canonical_skills']=[r for r in value['portable_canonical_skills'] if r.get('name') not in NAMES]
            return json.dumps(value,ensure_ascii=False,indent=2).encode()
        return data
    def projected_files(self):
        paths=[INDEX,RUNTIME,SOURCE,REVIEW,'00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json','00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json','00_RUNTIME_GOVERNANCE/manifests/skill-sources.json']
        return {r:self.project_bytes(r,read(self.project/r,self.project)) for r in paths}
    def expected(self,raw):
        result={k:v for k,v in raw.items() if not excluded(k)}
        from current_package_contract import scrub_package_brand_bytes,render_condensed_runtime_memory,CONDENSED_MEMORY_RELATIVE_PATH
        for relative,data in self.projected_files().items():
            if relative in result:result[relative]=sha(scrub_package_brand_bytes(data))
        runtime=decode(self.projected_files()[RUNTIME]);result[CONDENSED_MEMORY_RELATIVE_PATH]=sha(scrub_package_brand_bytes(render_condensed_runtime_memory(runtime).encode()))
        return result
    def validate_zip(self,archive,expected):
        import zipfile
        from current_package_contract import PACKAGE_NAME,scrub_package_brand_bytes
        forbidden=set(self.forbidden)
        for row in self.policy['excluded']:
            for f in row['inventory']:forbidden.add(sha(scrub_package_brand_bytes(read(self.project/row['relative_root']/f['path'],self.project))))
        actual={};seen=set()
        with zipfile.ZipFile(archive) as z:
            for entry in z.infolist():
                name=entry.filename;parts=name.split('/');identity=unicodedata.normalize('NFC',name).casefold()
                need(not entry.is_dir() and parts[0]==PACKAGE_NAME and all(p not in {'','.','..'} for p in parts) and '\\' not in name and ':' not in name and identity not in seen and name==unicodedata.normalize('NFC',name) and stat.S_IFMT(entry.external_attr>>16) in {0,stat.S_IFREG},'zip_path');seen.add(identity)
                rel='/'.join(parts[1:]);data=z.read(entry);need(not excluded(rel) and sha(data) not in forbidden,'excluded_payload');actual[rel]=sha(data)
        need(actual==expected,'zip_inventory');return {'source_selection_sha256':self.digest,'selected_skill_count':self.selected_skill_count,'excluded_roots':list(ROOTS),'zip_sha256':sha(Path(archive).read_bytes())}

def public_preflight(project):
    root=Path(project)
    need(not any(os.path.lexists(root/r) for r in ROOTS),'public_build_blocked_pending_rights')

def from_environment(project):
    path=os.environ.get('PAISHU_RIGHTS_SELECTION');digest=os.environ.get('PAISHU_RIGHTS_SELECTION_SHA256')
    if not path and not digest:return None
    need(path is not None and digest is not None,'paired_arguments');return Selection(Path(project),Path(path),digest)
