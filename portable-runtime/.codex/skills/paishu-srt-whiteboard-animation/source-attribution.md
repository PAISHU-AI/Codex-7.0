# SRT Whiteboard Animation source attribution

Limited verified source and adaptation record. It supplies no new licence or distribution
permission and does not replace the complete existing LICENSE.

## Fixed upstream and authors

- Repository: https://github.com/geeklee/srt-whiteboard-animation
- Historical imported/reference commit:
  696a7243c0e6ffb6827676e539c2ca5ebae2bf6b.
- Original upstream copyright: Copyright (c) 2026 江哥是老登啊.
- Complete original MIT LICENSE SHA-256:
  e3b216f44f5956d7a3e10d6793b4105efdbb24d7b8e1c4277cbfeb90c2854585.
- Current complete LICENSE SHA-256:
  dde2aab250374981a1e72d22d076ee5edba08aa180a828e7626ff850cae9b993.

The current LICENSE retains every original MIT term and original copyright
line, adding only Copyright (c) 2026 PAISHU adaptations. The original MIT
notice must remain in copies or substantial portions of the upstream work.
The complete upstream tree at that commit contains LICENSE and no NOTICE.

## Bounded adaptation lineage

The 2026-08-26 whiteboard/source-review.json and candidate-manifest.json bind
that upstream commit and the PAISHU adapter candidate. The parser differs from
upstream; it is an adaptation rather than a byte-identical upstream copy.

- Upstream scripts/parse_srt.py SHA-256:
  723999ee7e5e6c045d5bf43baff810bdfb41262bc7dcef6ac03a3b2b3c308a40.
- Current adapted scripts/parse_srt.py SHA-256:
  1b92e7fa974ca7ae2aa16bc56f77be49669e6b8b72830dfe6027edb783f0c62b.

The exact upstream/current parser difference was checked at the hashes above. Twelve of the historical fourteen
candidate file hashes equal current bytes. Later changed and current-only files
remain subject to contribution reconciliation. The renderer/stream code is
referenced through an external-cache runtime and is not relicensed by this
notice; its original licence and any dependency notices remain applicable.

Keep SourceReview at license-recorded-review-before-sharing pending complete
current origin/contribution coverage and distribution-compliance acceptance.
