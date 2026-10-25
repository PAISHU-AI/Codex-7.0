# Upstream Mechanism Attribution

Read When: Before changing, redistributing, or reviewing the editable PPTX export capability absorbed into this Skill.

Owner: `paihang-editable-html-generator` implementation owner.

Update Trigger: The reviewed upstream commit, absorbed mechanisms, PptxGenJS version, or license evidence changes.

Validation: Recheck the bound commit and SHA-256 values, then confirm this Skill has no runtime dependency on the upstream repository or any external Skill.

## Source

- Repository: `https://github.com/<UserName>-AI/Claude-design-html-to-pptx`
- Reviewed commit: `6f9fa6df806d072094fc6b8e3745b3ff309b18d9`
- Upstream `SKILL.md` SHA-256: `76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067`
- Upstream `reference.md` SHA-256: `f194279c71bc9edd7e0e82955041ae5dc062db801891c16d0d8e1ab725e6f90d`
- License: MIT; retained verbatim at [Claude-design-html-to-pptx-LICENSE.txt](Claude-design-html-to-pptx-LICENSE.txt).

## Mechanisms Reimplemented Here

- source-canvas aspect ratio to custom PPTX layout;
- spatial px to inches conversion;
- CSS font px and computed letter-spacing to PowerPoint points;
- native editable text, image, and simple-table reconstruction;
- decorative gradient/background baking while keeping text and replaceable images outside the baked layer;
- one-source/one-presentation instance discipline;
- color normalization without CSS `#` or alpha-in-hex corruption;
- explicit lossy mapping for unsupported CSS effects;
- PPTX OOXML, text-editability, PDF, and all-slide render QA.

## Not Copied Or Required

- no upstream Skill invocation;
- no global npm/pip installer;
- no Node `build.template.js` runtime dependency;
- no Pillow/PyMuPDF/PowerShell template runtime dependency;
- no external repository checkout after candidate generation;
- no claim of arbitrary HTML pixel-perfect native reconstruction.

The browser runtime is a clean <UserName> implementation using the independently licensed PptxGenJS browser bundle. The upstream repository remains provenance only.

<!-- <UserName>_META updated_at=2026-08-30T02:08+08:00 last_verified_at=2026-08-30T02:08+08:00 authority_scope=isolated-candidate source_hash=sha256:6f9fa6df806d072094fc6b8e3745b3ff309b18d9 freshness_status=intake-candidate supersedes=none -->
