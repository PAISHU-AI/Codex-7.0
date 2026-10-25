from pathlib import Path
import json,hashlib,tarfile,datetime
out=Path(__file__).parent;sha=lambda b:hashlib.sha256(b).hexdigest();f=Path('00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/component-gap-review');v=Path('portable-runtime/.codex/skills/paishu-editable-html-generator/assets/html-editorial/vendor')
checks=[]
for n,version,member,local in [('jspdf','3.0.3','package/dist/jspdf.umd.min.js',v/'jspdf-3.0.3.umd.min.js'),('pptxgenjs','4.0.1','package/dist/pptxgen.bundle.js',v/'pptxgenjs-4.0.1.bundle.js')]:
 with tarfile.open(f/'official-archives'/f'{n}-{version}.tgz') as t:
  raw=t.extractfile(member).read();assert raw==local.read_bytes();checks.append(dict(local=str(local),local_sha256=sha(raw),official_archive=str(f/'official-archives'/f'{n}-{version}.tgz'),official_archive_sha256=sha((f/'official-archives'/f'{n}-{version}.tgz').read_bytes()),member=member,exact=True))
  if n=='jspdf':
   m='package/dist/jspdf.umd.min.js.map';b=t.extractfile(m).read();p=f/'archive-members/jspdf'/m;assert b==p.read_bytes();checks.append(dict(local=str(p),local_sha256=sha(b),member=m,exact=True));sm=json.loads(b);assert sm['file']=='jspdf.umd.min.js'
rs=json.loads((out/'SELECTED4-READSET.json').read_text());after=[]
for r in rs['before']:
 p=Path(r['path']);h=sha(p.read_bytes());after.append(dict(path=r['path'],before_sha256=r['sha256'],after_sha256=h,unchanged=h==r['sha256']))
(out/'BEFORE-AFTER-HASHES.json').write_text(json.dumps(after,indent=2)+'\n');assert all(x['unchanged'] for x in after)
three=json.loads((out/'THREE-SOURCE-CORRESPONDENCE.json').read_text());four=json.loads((out/'PPTX-JSZIP-INPUT-CORRESPONDENCE.json').read_text());fetch=json.loads((out/'FETCH.json').read_text());candidates=[];matrix=[]
for r in three:
 assert r['all_selected_source_contents_exact'] and r['mapped_source_count']>0
 assert len(r['license_members'])==1
 l=r['license_members'][0];b=Path(l['path']).read_bytes();assert sha(b)==l['sha256'];p=out/'candidates'/f'{r["component"]}-{r["version"]}-LICENSE.txt';p.parent.mkdir(exist_ok=True);p.write_bytes(b)
 candidates.append(dict(component=r['component'],version=r['version'],path=str(p),sha256=sha(b),bytes=len(b),official_url=r['official_url'],official_member=l['member'],exact_complete_license_copy=True,applicability='only the exactly mapped sources of this component in jsPDF 3.0.3',source_promotion=False,redistribution_classification_change=False))
 matrix.append(dict(component=r['component'],version=r['version'],status='specific-component-evidenced',license='MIT as exact official LICENSE text',source_count=r['mapped_source_count'],source_correspondence='all selected sourceMap sourcesContent bytes match complete official package members',proven=['fixed upstream lock version and matching archive SRI','current local jsPDF JS and reused sourceMap equal same official published archive','complete necessary component LICENSE candidate byte-identical'],unproven=['any separate local wrapper contribution title','whole-Skill redistribution authority'],mapping_evidence=str(out/'THREE-SOURCE-CORRESPONDENCE.json')))
existing=Path('portable-runtime/.codex/skills/paishu-editable-html-generator/references/PptxGenJS-embedded-JSZip-3.10.1-LICENSE.markdown')
with tarfile.open(f/'official-archives/jszip-3.10.1.tgz') as t:lic=t.extractfile('package/LICENSE.markdown').read()
assert existing.read_bytes()==lic
matrix.append(dict(component='PptxGenJS/JSZip',version='JSZip 3.10.1 fixed build input; actual inline version 3.10.1',status='partial',proven=['local PptxGenJS bundle byte-identical to NPM 4.0.1 published archive','fixed PptxGenJS libs/jszip.min.js byte-identical to JSZip 3.10.1 official NPM member','fixed gulpfile.js shows libs/* concat followed by uglify','existing promoted Source JSZip LICENSE byte-identical to NPM 3.10.1 complete license'],unproven=['byte-exact inner transformed JSZip correspondence or independent generated sourceMap; current parent map covers only Pptx wrapper','exact full pako version: lock names 1.0.11 but only 6 of 15 complete source files match unminified JSZip sibling','complete actual readable-stream/lie/immediate/setImmediate/core-js and other nested notice inventory'],mapping_evidence=str(out/'PPTX-JSZIP-INPUT-CORRESPONDENCE.json'),new_license_candidate='none; exact JSZip LICENSE already in current Source; no speculative nested notices proposed'))
notice={
 'schema':'cco/selected-four-vendor-evidence-v1','scope':'remaining-license-and-host-evidence-20261004','mode':'REVIEW','status':'partial','bounded_evidence_task_complete':True,'authority_scope':'task-owned-audit','mutation_authority':False,'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'selected4':rs['selected4'],'before_readset':str(out/'SELECTED4-READSET.json'),'before_after_hashes':str(out/'BEFORE-AFTER-HASHES.json'),'official_fetches':str(out/'FETCH.json'),'local_published_byte_checks':checks,'matrix':matrix,'candidates':candidates,
 'residuals':['Pptx inner exact correspondence and complete nested notice inventory unresolved','PAISHU wrapper/original local contributions title remains unestablished','Joseph Myers/FPDF/Stoyan declaration questions excluded from selected4 and remain previous partial; no new rights conclusion','avatar/QR/hero and accepted pako2.1/OFL were not re-reviewed'],
 'validation':{'readset_unchanged':all(x['unchanged'] for x in after),'selected_source_count':sum(r['mapped_source_count'] for r in three),'all_three_source_members_exact':True,'both_current_local_bundles_equal_official_archive':True,'official_source_map_equal_same_archive':True,'three_complete_license_candidates_exact':True,'independent_review':'not_performed; Primary and Root acceptance required','source_live_current_queue_memory_root_writes':False,'installed_dependencies':False,'subagents_spawned':False,'redistribution_classification_change':False,'source_promotion':False,'professional_skill_invocation':'none; bounded byte/source/notice inspection only'},
 'next_safe_action':'Primary accepts byte mappings and exact candidate hashes, then Root separately determines any source promotion scope; no classification or promotion granted here'}
(out/'VENDOR-COMPONENT-RECEIPT.json').write_text(json.dumps(notice,indent=2,ensure_ascii=False)+'\n')
text='''# Selected four vendor component review

Status: partial. Three specific components have exact source and complete
license correspondence. PptxGenJS/JSZip retains the following bounded gaps.
Only task-owned audit/candidate files were written.

| Component | Version and current-byte evidence | Complete license candidate | Remaining |
|---|---|---|---|
| fflate | 0.8.1; 1/1 sourceMap source exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| iobuffer | 5.4.0; 2/2 sourceMap sources exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| fast-png | 6.4.0; 11/11 sourceMap sources exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| PptxGenJS/JSZip | Published Pptx bundle exact; fixed JSZip 3.10.1 build input exact | Already promoted complete JSZip license exact; no new candidate | Transformed inner byte mapping and nested full notice inventory |

The three versions are from jsPDF fixed commit
574a9410524b68f8f122c84142d20fb9e9d9a6ef package-lock.json.
Each official tarball matches that lock's SHA512 integrity. Each selected
sourceMap sourcesContent equals the corresponding complete official member.
The current jsPDF JS and the reused map equal members of the SAME official
jspdf-3.0.3.tgz. Versions are not inferred from dependency ranges or names.

PptxGenJS fixed commit 3c9ec1b687c174952166f6a34b5e87ebf69fa469
libs/jszip.min.js equals JSZip 3.10.1 package/dist/jszip.min.js.
Its gulpfile concatenates libs/* and then uglifies. This is build-input
provenance; it does not establish an independently exact mapping of the
transformed inner code in the current Pptx bundle. The existing source license
was read and byte-checked; former task candidates were not treated as Source.

The Pptx lock's pako 1.0.11 resolves to an integrity-matching official tarball.
Only 6/15 full source files match the unminified JSZip sibling, so the exact
full embedded pako version remains unproved. No pako 1.0.11 promotion candidate
is proposed. Do not confuse lock-root readable-stream 1.1.14 with JSZip's
nested readable-stream version, or assume every lock package is embedded.
No transitive inventory is declared complete.

The three new candidates retain original complete copyright and permission
bytes. fflate: Copyright (c) 2023 Arjun Barrett. iobuffer and fast-png:
Copyright (c) 2015 Michaël Zasso. These are original upstream declarations;
no author attribution or copyright date was invented or changed.
Source wrappers and local modifications remain separate partial rights review.
No whole-Skill license, redistribution classification, approval or promotion
is supplied by this receipt. Source/Live/Current/Queue/Memory/Root are untouched.
'''
(out/'REPORT.md').write_text(text)
files=[dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='FILE-HASHES.json'];(out/'FILE-HASHES.json').write_text(json.dumps(files,indent=2)+'\n')
print('receipt',sha((out/'VENDOR-COMPONENT-RECEIPT.json').read_bytes()));print('hash-list',sha((out/'FILE-HASHES.json').read_bytes()));print('checks: all readset unchanged; published bytes exact; sourceMap14/14 exact; license3 exact')
for c in candidates:print(c['path'],c['sha256'])
