# Skill Package Manifest

| Field | Value |
|---|---|
| Name | `print-image-reconstruction` |
| Version | `1.1.0` |
| Prompt compatibility | `6.0.4` with visible `v6.0` compatibility naming |
| Canonical route | `<UserName> Source Route` |
| Package scope | Professional Skill source and global Codex installation |
| Invocation | Implicit discovery enabled; explicit `$print-image-reconstruction` supported |
| Mutation authority | `false` for external print files, provider actions, Portable, Live, and Current |

## Included files

- `SKILL.md`
- `agents/openai.yaml`
- `references/prepress-gates.md`
- `references/industry-size-resolution-table.md`
- `references/reconstruction-workflow.md`
- `references/layered-poster-workflow.md`
- `SOURCES.md`
- `MANIFEST.md`

The deterministic archive manifest and SHA-256 are generated outside the archive after validation. The package must not contain `.DS_Store`, symlinks, secrets, caches, source artwork, or the user-supplied tutorial.

## Acceptance

- General mode asks for the printer job specification and does not silently default to SWOP, 300 PPI, or TIFF.
- Canvas selection uses an industry/common-size matrix or custom calculation; no single physical size or pixel canvas is the default.
- Layered-poster mode maps source-derived regions/modules through normalized geometry and recomposes when aspect ratio changes.
- Official logos, QR/barcodes, certifications, legal marks, and exact factual assets are placed from authoritative sources rather than generated.
- Missing production or proof evidence yields `print_ready: conditional` or `no`.
- Global installation does not imply Portable, Live, Current, provider, publication, or file-mutation authority.
