# Third-party component license review

Status: component evidence only; full-package redistribution not granted.

Fixed sources:
- PAISHU-AI/Claude-design-html-to-pptx@6f9fa6df806d072094fc6b8e3745b3ff309b18d9

Copyright and license scope:
- Mechanism-source LICENSE exact: Copyright (c) 2026 PAISHU_AGI; preserve this identity verbatim
- Four NPM primary library JS and adjacent LICENSE files exact; vendor manifest hashes checked
- Main Skill and original local implementation copyright/license authority not established by upstream mechanism or vendor licenses
- Transitive embedded dependencies are not fully reviewed; JSZip header explicitly names pako under its own MIT notice

Observed changes:
- Existing attribution declares reimplemented spatial/PPTX mechanisms; exact upstream source fingerprints reverified
- Four vendor JS files and license files are exact selected NPM release bytes; local implementation title remains unverified

Notice conditions and remaining review:
- Keep each vendor original license/header
- JSZip permits MIT OR GPL-3.0-or-later choice for JSZip; do not infer whole package GPL status
- Main-library MIT cannot replace embedded dependency notices
- Do not assign PAISHU_AGI contributions to PAISHU or infer PAISHU local title
- Retain manual status until own contributions and bundled dependency notice scope resolved

Fixed source hashes:
- https://raw.githubusercontent.com/PAISHU-AI/Claude-design-html-to-pptx/6f9fa6df806d072094fc6b8e3745b3ff309b18d9/LICENSE ; LICENSE ; SHA256 6122086b061da5d92d17cfeef69df6b301dafa4c8ade5064298eeb4d2219105c
- https://raw.githubusercontent.com/PAISHU-AI/Claude-design-html-to-pptx/6f9fa6df806d072094fc6b8e3745b3ff309b18d9/SKILL.md ; SKILL.md ; SHA256 76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067
- https://raw.githubusercontent.com/PAISHU-AI/Claude-design-html-to-pptx/6f9fa6df806d072094fc6b8e3745b3ff309b18d9/reference.md ; reference.md ; SHA256 f194279c71bc9edd7e0e82955041ae5dc062db801891c16d0d8e1ab725e6f90d
- https://registry.npmjs.org/html2canvas/-/html2canvas-1.4.1.tgz ; package/LICENSE ; SHA256 86200ce4e92d9a22c41c8647a55f7a5fddff304ff89b4d36ecc699ed8c123d2c
- https://registry.npmjs.org/html2canvas/-/html2canvas-1.4.1.tgz ; package/dist/html2canvas.min.js ; SHA256 e87e550794322e574a1fda0c1549a3c70dae5a93d9113417a429016838eab8cb
- https://registry.npmjs.org/jspdf/-/jspdf-3.0.3.tgz ; package/LICENSE ; SHA256 dc388ec35ff463288cdde3588a36fd4ed12a45deff053243b37309acc9ef583b
- https://registry.npmjs.org/jspdf/-/jspdf-3.0.3.tgz ; package/dist/jspdf.umd.min.js ; SHA256 509a1b5b1f3402b81e28510e46145618373a9cba61c94c119d5e9242a86261e1
- https://registry.npmjs.org/jszip/-/jszip-3.10.1.tgz ; package/dist/jszip.min.js ; SHA256 acc7e41455a80765b5fd9c7ee1b8078a6d160bbbca455aeae854de65c947d59e
- https://registry.npmjs.org/jszip/-/jszip-3.10.1.tgz ; package/lib/license_header.js ; SHA256 27873abeec2df3693480a8d1b8fe17dd61bee843d1b39c1c9cfab57ffe93099e
- https://registry.npmjs.org/jszip/-/jszip-3.10.1.tgz ; package/LICENSE.markdown ; SHA256 566c953c6090b1218ca6217dd7359d45dde46581968586dc607d59a78af6a9c4
- https://registry.npmjs.org/pptxgenjs/-/pptxgenjs-4.0.1.tgz ; package/LICENSE ; SHA256 7a2bfe96150786ed1908b8e63f98ebab88875c1e79e28faff6649e0f11f77e52
- https://registry.npmjs.org/pptxgenjs/-/pptxgenjs-4.0.1.tgz ; package/dist/pptxgen.bundle.js ; SHA256 4fb9eac5cfefb213e2d8743c2b7151025f31bfb3f834c73c12062916daa0f3f8

This supplement records evidence. It does not assign historical title to PAISHU,
license unrelated assets, change runtime behavior, authorize Source promotion,
synchronize Live, rebuild Current, or authorize public release.

<!-- PAISHU_META updated_at=2026-10-03T09:49:52.323366+00:00 last_verified_at=2026-10-03T09:49:52.323366+00:00 authority_scope=portable source_hash=sha256:76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067 freshness_status=current supersedes=none superseded_by=none -->


# Vendor component notice supplement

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

<!-- PAISHU_META updated_at=2026-10-03T10:18:11.176853+00:00 last_verified_at=2026-10-03T10:18:11.176853+00:00 authority_scope=portable source_hash=sha256:76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067 freshness_status=current supersedes=sha256:1000518f385924de3096c11a71ea4b3ef92d20884c0a8d17b29c711bf6c43c2e superseded_by=none -->


# 2026-10-04 三项 jsPDF 嵌套许可补齐

当前追加记录 supersedes 上文对 fflate、iobuffer、fast-png 的初检查未知项；
原完整 prefix 为历史证据保留，不改写其日期或原有声明。
当前 jsPDF3.0.3 JS 与同发布 sourceMap 均匹配官方 archive；
固定 jsPDF commit `574a9410524b68f8f122c84142d20fb9e9d9a6ef` 的 lock
与官方 tar SHA512 integrity 对应，14/14 selected sourcesContent exact。

| 对应组件 | 映射源码 | 完整原文 notice | SHA-256 |
|---|---|---|---|
| fflate 0.8.1 | 1/1 exact | `fflate-0.8.1-LICENSE.txt` | `805f6cb28bb8b6d3a0badd83c93bccd9671fa01a3b4b92b7042b0743325ac243` |
| iobuffer 5.4.0 | 2/2 exact | `iobuffer-5.4.0-LICENSE.txt` | `1c22118fd112e8c394a5ec0598d2e2dfcdc19b3e1055ac3eaccdb2522b777335` |
| fast-png 6.4.0 | 11/11 exact | `fast-png-6.4.0-LICENSE.txt` | `47ec9747cf2c470a505fcb20f3ec2ff2e60ea4febaf2e1e7041a24fc369fac3c` |

三份 MIT 的原版权人、年份与全文保持：fflate 为2023 Arjun Barrett，
iobuffer 与 fast-png 为2015 Michaël Zasso。此项只覆盖对应组件。
PptxGenJS/JSZip 的内层精确映射与完整嵌套 notice 仍未闭合；
lock 指向 pako1.0.11 而完整源码仅6/15相符，不认定全部嵌入版本。
不重复或扩大已接受 pako2.1/OFL 范围；Joseph Myers、local wrapper、
avatar/QR/hero 权利仍未验收；整个 Skill 分类不提升。

<!-- PAISHU_META updated_at=2026-10-03T18:24:04.357929+00:00 last_verified_at=2026-10-03T18:24:04.357929+00:00 authority_scope=portable source_hash=sha256:f10d8a8ed32027530deea19a170f1c77d8cece3729bce2d73095000d6e226ac7 freshness_status=current supersedes=sha256:329bb8c9d3a47b1847e6e2c0def81b028896ad9fe3a05f1d784daf50354bbe85 superseded_by=none -->
