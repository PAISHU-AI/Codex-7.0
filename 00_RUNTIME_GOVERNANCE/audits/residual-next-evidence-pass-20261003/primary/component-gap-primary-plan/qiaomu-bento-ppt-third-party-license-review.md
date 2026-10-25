# Third-party component license review

Status: component evidence only; full-package redistribution not granted.

Fixed sources:
- joeseesun/qiaomu-bento-ppt@55c63c836f42bc9175757d077428c395cd93effe
- nyblnet/bento@030a81a9be3ba9317d680db5202661e0a65b7ec8 release v1.0.10

Copyright and license scope:
- Original Skill LICENSE exact: Copyright (c) 向阳乔木
- Bento LICENSE, release shell and three docs exact: Copyright (c) 2026 The Bento authors
- 37 original upstream files byte-identical; six local changed/moved files documented in complete diffs
- Embedded shell declares reveal.js and Daybrush modules MIT and Fraunces/Instrument Sans OFL-1.1; top-level MIT does not relicense those font assets
- Avatar/QR/hero bytes match published source but code-MIT README alone is not a verified asset-specific release grant or legal title

Observed changes:
- SKILL metadata/license declaration
- evals/output/run_fixture.py moved to evals/output_quality/run_fixture.py with a docstring change
- README/publication/skill-ir/validator path mapping and validator no-PyYAML fallback

Notice conditions and remaining review:
- Retain original Skill/LICENSE, Bento MIT LICENSE and embedded shell notices
- Resolve complete OFL text and exact embedded-font applicability; do not treat fonts as MIT
- Resolve avatar/QR/image-specific permission scope before full package release
- Local modifications remain separate contribution/title review; no retrospective PAISHU ownership

Fixed source hashes:
- https://raw.githubusercontent.com/nyblnet/bento/030a81a9be3ba9317d680db5202661e0a65b7ec8/LICENSE ; LICENSE ; SHA256 98f7c83ee9c15064fef0198e2ec3228fa57628e5812583fd8cc6c98a42d5ad02
- https://github.com/nyblnet/bento/releases/download/v1.0.10/Bento_Slides.bento.html ; release/Bento_Slides.bento.html ; SHA256 a84df41ea6275a9e8ed4ee212ffe52b5d4effa4a8dfbdf55dd7df0251db2f358
- https://raw.githubusercontent.com/nyblnet/bento/030a81a9be3ba9317d680db5202661e0a65b7ec8/docs/agents.md ; docs/agents.md ; SHA256 44329896c4e1b0e5219e8f76e5bbbbd63cb11f0f85f39fde7dfaff6f6b0b5a5c
- https://raw.githubusercontent.com/nyblnet/bento/030a81a9be3ba9317d680db5202661e0a65b7ec8/docs/format.md ; docs/format.md ; SHA256 f7dcae276c11eff125b5a15796666f43cd6b002d284a466c826f5630a06dafcb
- https://raw.githubusercontent.com/nyblnet/bento/030a81a9be3ba9317d680db5202661e0a65b7ec8/plugins/bento-slides/skills/bento-slides/SKILL.md ; plugins/bento-slides/skills/bento-slides/SKILL.md ; SHA256 b952ca3b95b44a83cec36c8b72b309a613ab4fe6e836701c638d98ace67960ba

This supplement records evidence. It does not assign historical title to PAISHU,
license unrelated assets, change runtime behavior, authorize Source promotion,
synchronize Live, rebuild Current, or authorize public release.

<!-- PAISHU_META updated_at=2026-10-03T09:49:52.323366+00:00 last_verified_at=2026-10-03T09:49:52.323366+00:00 authority_scope=portable source_hash=sha256:b952ca3b95b44a83cec36c8b72b309a613ab4fe6e836701c638d98ace67960ba freshness_status=current supersedes=none superseded_by=none -->


# Embedded font evidence supplement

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

<!-- PAISHU_META updated_at=2026-10-03T10:18:11.176853+00:00 last_verified_at=2026-10-03T10:18:11.176853+00:00 authority_scope=portable source_hash=sha256:b952ca3b95b44a83cec36c8b72b309a613ab4fe6e836701c638d98ace67960ba freshness_status=current supersedes=sha256:bd5545889a960474ebe747cd3004f510de2c6edd7bf28f8c826ba6482c0db6bd superseded_by=none -->
