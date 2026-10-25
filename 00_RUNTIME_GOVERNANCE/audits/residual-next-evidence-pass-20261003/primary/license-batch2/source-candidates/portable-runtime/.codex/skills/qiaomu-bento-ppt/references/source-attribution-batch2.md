# Fixed-source license review and attribution supplement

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

<!-- PAISHU_META updated_at=2026-10-03T09:37:32.882811+00:00 last_verified_at=2026-10-03T09:37:32.882811+00:00 authority_scope=project/audit-candidate source_hash=sha256:a8ea306286e21a259276393d281cf9d5fcdff98e0e4300e9e19a594011c053b2 freshness_status=intake-candidate supersedes=none superseded_by=none -->
