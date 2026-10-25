# Vendor component notice supplement candidate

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
