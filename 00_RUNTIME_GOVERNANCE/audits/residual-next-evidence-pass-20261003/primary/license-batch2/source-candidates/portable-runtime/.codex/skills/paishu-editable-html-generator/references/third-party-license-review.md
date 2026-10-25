# Fixed-source license review and attribution supplement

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

<!-- PAISHU_META updated_at=2026-10-03T09:37:32.882811+00:00 last_verified_at=2026-10-03T09:37:32.882811+00:00 authority_scope=project/audit-candidate source_hash=sha256:5b4a33f81bedcda7ece9d5c27ff090daadc1e5c4fa0f88d32bdc1552ada95fbb freshness_status=intake-candidate supersedes=none superseded_by=none -->
