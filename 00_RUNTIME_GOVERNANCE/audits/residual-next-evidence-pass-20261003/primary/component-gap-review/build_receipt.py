from pathlib import Path
import hashlib,json,re,base64,difflib,datetime
out=Path(__file__).parent;root=Path.cwd();sha=lambda b:hashlib.sha256(b).hexdigest();now=datetime.datetime.now(datetime.timezone.utc).isoformat()
old=Path('00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/license-batch2')
source=Path('portable-runtime/.codex/skills');v=source/'paishu-editable-html-generator/assets/html-editorial/vendor';shell=source/'qiaomu-bento-ppt/assets/bento/Bento_Slides.bento.html'
readset=[]
for n in ['paishu-editable-html-generator','qiaomu-bento-ppt']:
 for p in [source/n/'references/third-party-license-review.md',old/(n+'-EVIDENCE.json')]:readset.append(dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size))
for p in list(v.glob('*.js'))+[shell]:readset.append(dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size))
notices=[];candidates=[]
c=out/'candidates';c.mkdir(exist_ok=True)
def candidate(name,b,reason,basis):
 p=c/name;p.write_bytes(b);candidates.append(dict(path=str(p),sha256=sha(b),bytes=len(b),proposed_source_action=reason,basis=basis,source_write_performed=False));return str(p)
for p in v.glob('*.js'):
 s=p.read_text();cs=[m for m in re.finditer(r'/\*[\s\S]*?\*/',s) if re.search(r'copyright|license|pako',m.group(),re.I)]
 for i,m in enumerate(cs):
  raw=m.group().encode();q=out/'notice-extracts'/p.name/f'{i:02}.txt';q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);notices.append(dict(bundle=str(p),bundle_sha256=sha(p.read_bytes()),comment_number=i,utf8_char_start=m.start(),utf8_char_end=m.end(),notice_path=str(q),notice_sha256=sha(raw),preview=' '.join(m.group().split())[:250]))
# New additive supplements only; original notes remain unchanged.
html='''# Vendor component notice supplement candidate

Status: partial; component evidence only; no full-Skill redistribution grant.

The four vendor JS files match the previously collected NPM release bytes.
Primary MIT or JSZip dual licensing does not cover all nested components.

- html2canvas 1.4.1: local minified file preserves Microsoft Corporation's
  permission/disclaimer text. Official release sibling dist/html2canvas.js
  separately names css-line-break 2.1.0, utrie 1.0.2,
  base64-arraybuffer 1.0.2 and text-segmentation 1.0.3 under MIT.
  Exact NPM license bytes for those named releases are retained in the receipt.
  Sibling correspondence is publisher release evidence; independent nested
  minified-module rebuild or byte equivalence was not performed.
- JSZip 3.10.1: local header permits MIT or GPLv3 for JSZip and refers to pako
  as MIT. Its official unminified release sibling contains the full pako/Zlib
  origin/alteration/notice restrictions. Preserve those terms independently;
  embedded pako exact release and other dependency exact releases remain unproved.
- jsPDF 3.0.3: all 28 observed license/copyright comments are retained verbatim
  in the task receipt. These include Adobe Systems Incorporated 2008 BSD-style
  three-condition terms, omggif, WebPRiffParser, and separately named plugins.
  The Joseph Myers comment explicitly states that no particular license is
  specified. FPDF's permissive wording and Stoyan Stefanov's 'Use it if you like
  it' wording remain original declarations, not a new MIT assignment.
  Official source map names fflate, iobuffer, fast-png and pako. Only pako 2.1.0
  has an exact nested source match: source-map sourcesContent matches NPM
  package/dist/pako.esm.mjs byte-for-byte. Its MIT AND Zlib obligations and
  original copyright text are retained in proposed separate notice files.
  Exact versions/full notices of fflate, iobuffer and fast-png remain unresolved.
- PptxGenJS 4.0.1 bundle contains JSZip.version=3.10.1 and pako/zlib module
  references but has no license/copyright block comments. Its primary MIT
  file cannot substitute for those nested notices. Minimum candidate retains
  the existing exact JSZip 3.10.1 LICENSE bytes alongside the PptxGenJS bundle;
  this alone does not close the pako/stream/promise/core-js notice inventory.

No ownership is assigned to PAISHU for original local implementation or
third-party contributions. Joseph Myers permission, unresolved embedded
versions/notices, and local contribution title remain manual review items.
No Source, Live, Current, Queue, or memory writes are authorized by this note.
'''
font='''# Embedded font evidence supplement candidate

Status: font identities and family OFL applicability evidenced;
full-package distribution remains partial.

The fixed Bento v1.0.10 shell SHA256 is
 a84df41ea6275a9e8ed4ee212ffe52b5d4effa4a8dfbdf55dd7df0251db2f358.
Two WOFF2 files were extracted by decoding its base64 DEFLATE runtime.
Each exactly equals its data URI in nyblnet/bento commit
030a81a9be3ba9317d680db5202661e0a65b7ec8 slides/src/fontdata.ts.

Fraunces Black:
- Embedded WOFF2 SHA256
  628051c1bd196ee82e88cb02015e46b8fc30f505215b424d29627ec613395a0d.
- Font name table: Version 1.000;[b76b70a41], Fraunces-Black.
- Font name-table copyright: Copyright 2020 The Fraunces Project Authors
  (github.com/undercasetype/Fraunces).
- Full upstream OFL.txt at undercasetype/Fraunces commit
  7ccdec31c6028118dce3e47fe864e3744460371d says Copyright 2018 The Fraunces
  Project Authors. Preserve this upstream text and the embedded 2020 text
  separately. Do not rewrite either date or attribute the font to Bento/PAISHU.

Instrument Sans:
- Embedded WOFF2 SHA256
  6219bc4bfdfc5d9b2201dcdf046218b122a758f932e25ed5f168f929b7ca2311.
- Font name table: Version 1.000;gftools[0.9.28], InstrumentSans-Regular.
- Font name-table copyright: Copyright 2022 The Instrument Sans Project
  Authors (https://github.com/Instrument/instrument-sans).
- Full upstream OFL.txt at Instrument/instrument-sans commit
  7fa22308a3d0c94ee2b3cd537a1196b65db34a3e retains that 2022 copyright.

Both name tables point to https://scripts.sil.org/OFL. The fixed Bento source
and shell expressly license both typefaces under OFL 1.1. Proposed OFL files
are exact upstream bytes, with source/hash mapping in the receipt. They are
family-license evidence, not a byte-identical historical font release package.
Current Google Fonts served WOFF2 bytes did not match these embedded files;
do not substitute those files or claim exact original Google download URLs.
The shell's MIT text covers code and does not relicense the fonts.
Preserve font copyright/license information in redistributed font/document
assets and respect the complete OFL conditions, including modified-font naming
conditions when applicable. No font modification was made.
Avatar, QR, hero-image permission and local contribution title remain unproved.
No Source, Live, Current, Queue, or memory writes are authorized by this note.
'''
candidate('editable-vendor-supplement.md',html.encode(),'append reviewed bounded supplement to existing partial review note','readset + notice inventory + official archive observations')
candidate('bento-font-supplement.md',font.encode(),'append reviewed bounded supplement to existing partial review note','fixed shell, exact fixed fontdata, parsed font names, fixed OFL bytes')
for name,p,reason in [
 ('Fraunces-OFL.txt',out/'Fraunces-OFL.txt','retain complete family OFL beside existing Bento notices'),
 ('InstrumentSans-OFL.txt',out/'instrument-sans-OFL.txt','retain complete family OFL beside existing Bento notices'),
 ('pako-2.1.0-MIT.txt',out/'archive-members/pako/package/LICENSE','retain exact nested pako MIT text'),
 ('PptxGenJS-embedded-JSZip-3.10.1-LICENSE.markdown',old/'official-bytes/paishu-editable-html-generator/npm/jszip/package/LICENSE.markdown','retain JSZip exact version license adjacent to PptxGenJS; incomplete nested-rights closure')]:
 candidate(name,p.read_bytes(),reason,dict(path=str(p),sha256=sha(p.read_bytes()),exact_copy=True))
p=out/'archive-members/pako/package/lib/zlib/deflate.js';s=p.read_text();block=s[s.index('// (C)'):s.index('\nconst ')].rstrip()+'\n';candidate('pako-2.1.0-Zlib-notice.txt',block.encode(),'retain verbatim source Zlib notice with pako 2.1.0','exact source comment excerpt; source file hash '+sha(p.read_bytes()))
# Preserve official JSZip sibling's original Zlib block without assigning pako version.
p=out/'archive-members/jszip/package/dist/jszip.js';s=p.read_text();start=s.index('// (C) 1995');end=s.index('\n\n',start); # block includes blank // lines, first blank raw line ends notice
block=s[start:end]+'\n';assert 'This notice may not be removed' in block
candidate('JSZip-3.10.1-packaged-pako-Zlib-notice.txt',block.encode(),'retain publisher sibling notice; embedded pako exact version not assigned','exact JSZip 3.10.1 official unminified bundle source comment excerpt '+sha(p.read_bytes()))
rows=[
 dict(component='html2canvas/Microsoft helper',proven='exact local comment including full permission/disclaimer',unproven='helper package version not established'),
 dict(component='html2canvas/css-line-break 2.1.0; utrie 1.0.2; base64-arraybuffer 1.0.2; text-segmentation 1.0.3',proven='named versions in publisher unminified sibling, exact corresponding NPM MIT LICENSE bytes',unproven='independent nested minified-module correspondence not rebuilt'),
 dict(component='JSZip 3.10.1/pako-Zlib',proven='MIT/GPL JSZip header; publisher sibling full Zlib text recovered',unproven='exact pako version and complete lie/readable-stream/setImmediate transitive notices'),
 dict(component='jsPDF/pako 2.1.0',proven='exact source-map content match to pako release plus full MIT and Zlib notices',unproven='none for this specific sourceMap match; overall jsPDF incomplete'),
 dict(component='jsPDF/Adobe, omggif, WebPRiffParser, named plugins',proven='verbatim inline license text retained with offsets and hashes',unproven='separate origin package versions not assigned'),
 dict(component='jsPDF/fflate, iobuffer, fast-png',proven='present in exact official source-map sources',unproven='exact releases and complete license applicability remain unresolved'),
 dict(component='jsPDF/Joseph Myers',proven='inline statement explicitly no particular license',unproven='actual external permission and redistribution rights'),
 dict(component='PptxGenJS/JSZip 3.10.1',proven='explicit embedded version and exact parent release match',unproven='bundle lacks retained notice; proposed JSZip notice alone cannot close all nested rights'),
 dict(component='Bento/Fraunces Black',proven='embedded byte match to fixed fontdata, name-table identity/version/copyright, family full OFL exact bytes',unproven='historical original font distribution exact license snapshot; current Google served bytes differ'),
 dict(component='Bento/Instrument Sans',proven='embedded byte match to fixed fontdata, name-table identity/version/copyright, family full OFL exact bytes',unproven='historical original font distribution exact license snapshot; current Google served bytes differ'),
 dict(component='qiaomu/avatar, QR, hero',proven='no new permission evidence in this bounded pass',unproven='asset-specific title/permission; remains manual'),
 dict(component='local original/modified contributions',proven='no new title evidence in this bounded pass',unproven='local contribution authority/title; remains manual')]
(out/'notice-inventory.json').write_text(json.dumps(notices,indent=2)+'\n')
fontdata=(out/'bento-fontdata.ts').read_text();bento_fonts=[base64.b64decode(x) for x in re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',fontdata)]
assert len(bento_fonts)==2 and all(b==(out/f'embedded-font-{i}.woff2').read_bytes() for i,b in enumerate(bento_fonts))
md=json.loads((out/'archive-members/jspdf/package/dist/jspdf.umd.min.js.map').read_text());mapped=dict(zip(md['sources'],md['sourcesContent']))['../node_modules/pako/dist/pako.esm.mjs'].encode();assert mapped==(out/'archive-members/pako/package/dist/pako.esm.mjs').read_bytes()
checks=dict(bento_fonts_exact_fixed_source=True,pako_2_1_0_exact_source_map_match=True,source_readset_unchanged=all(sha(Path(x['path']).read_bytes())==x['sha256'] for x in readset),source_write_performed=False,live_current_queue_memory_write_performed=False,independent_review='not_performed; Primary and Root acceptance required',professional_skill_execution='none; prompt-trace-guard read only, new supplements do not rewrite source',notice_inventory_count=len(notices),full_redistribution_granted=False)
receipt=dict(schema='cco/component-gap-review-v1',status='partial',review_task_complete=True,mutation_authority=False,created_at=now,scope='two Source8 partial notes; four exact vendor bundles and Bento fonts only',readset=readset,components=rows,candidates=candidates,validation=checks,fetch_observations=str(out/'fetch-observations.json'),vendor_archive_observations=str(out/'vendor-archive-observations.json'),notice_inventory=str(out/'notice-inventory.json'),font_names=str(out/'embedded-font-names.json'),excluded_evidence='IBM Plex documentation font licenses fetched while listing Fraunces tree are unrelated; no applicability or candidates assigned')
(out/'COMPONENT-GAP-RECEIPT.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
summary='# Component gap review — partial\n\nOnly task-owned evidence and candidate files were written. No Source promotion.\n\n| Component | Evidenced | Remaining |\n|---|---|---|\n'+''.join('| '+r['component']+' | '+r['proven']+' | '+r['unproven']+' |\n' for r in rows)+'\nCandidates are additive notice/supplement files for Primary and Root review.\nFull Skill release remains manual. Source readset was rehashed and unchanged.\n'
(out/'REPORT.md').write_text(summary)
files=[dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='FILE-HASHES.json']
(out/'FILE-HASHES.json').write_text(json.dumps(files,indent=2)+'\n')
print(json.dumps(dict(receipt=str(out/'COMPONENT-GAP-RECEIPT.json'),sha256=sha((out/'COMPONENT-GAP-RECEIPT.json').read_bytes()),candidate_count=len(candidates),validation=checks),indent=2))
