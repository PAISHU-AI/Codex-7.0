# PAISHU Content File Design HTML Editorial Successor Plan

Read When: Before generating, validating, or reviewing the isolated HTML Editorial successor candidate in this task root.

Owner: Host -> paishu-cto-agent -> skill-creator.

Update Trigger: The candidate scope, target files, dependency policy, acceptance checks, or source pre-hashes change.

Validation: Recompute the source tree hash, run the candidate unit tests and Skill quick validator, then run browser and file-signature checks before any promotion proposal.

## Status

- Plan ID: `paishu-content-file-design-html-editorial-20260830-01`
- Frozen at: `2026-08-30T00:49:08+08:00`
- Action class: A1 isolated candidate generation only
- Mutation authority: candidate task root only
- Canonical Portable mutation: false
- Live mutation: false
- Current rebuild: false
- Cleanup or deletion: false
- Provider action: false

## Source Binding

- Canonical source: `portable-runtime/.codex/skills/paishu-content-file-design/`
- Source file count: `10`
- Normalized tree SHA-256: `bb6c0ae35fc921b16e10c62ef4fc5569fc637d69cfbc4c233b67dd7f0c71aff8`

Exact editable-source pre-hashes:

| Relative path | SHA-256 |
|---|---|
| `SKILL.md` | `89bc849e90c807da0d5036df596a692a9ecb7a268929aefd6b92e2291ee512d6` |
| `references/final-output-rule.md` | `a38258d57199c1231cdf6ef03c99e0a80b6d273da13d720a6928863195346bb3` |
| `references/document-visual-design-contract.md` | `7b21ace84af66e084fa3ca4fc2c3acca143891dfffa590273e8b4e2133f726a0` |
| `references/html-edit-mode-module.html` | `b363f4ac73882a0ee5a24f1684d2a78767dd756ccff358ab1d4fa7228ed47b6a` |
| `scripts/validate_document_visual_design_contract.py` | `2230126bccbac6c5ae0c312c0f7350dd0a079e0cc8948a7b5c27cddd7c3d9286` |
| `tests/test_document_visual_design_contract.py` | `70cdde0a2041eaa313d08722a97c381041c6347f5b1fa5181b584e65f1535f0c` |

## Candidate Scope

Create a complete isolated successor copy under:

`candidate/paishu-content-file-design/`

The candidate may:

1. Narrow automatic toolbar behavior to standalone `local_editable` content HTML and Web Deck artifacts.
2. Preserve the current `wechat_publish_no_script` exception and exclude ordinary Web Apps, email HTML, third-party pages, and CSP-script-blocked surfaces.
3. Replace the duplicate edit entry with one top-right edit switch and exactly six action buttons.
4. Separate clean content exports from editable-HTML save semantics.
5. Replace fake DOCX/PDF code with real format generation or fail closed when a required verified dependency is unavailable.
6. Add media budget, restore-original-media, CORS/Canvas error handling, timestamped names, and no-type-downgrade validation.
7. Add focused validator and test coverage for the new invariants.

## Dependency Boundary

- No remote dependency download, package installation, or provider action is authorized by this plan.
- The candidate must distinguish:
  - a true offline bundle with locally vendored, fixed-version, licensed dependencies; and
  - an online-assisted CDN mode that cannot claim offline export availability.
- If vendor bytes are unavailable, the candidate must fail closed for the affected export action and remain `partial`; it must never emit a fake DOCX or PDF.

## Acceptance Gates

1. Existing source bytes remain unchanged.
2. Candidate is a complete valid Skill folder with no unfinished scaffold placeholders.
3. Exactly one edit switch and six action buttons are present.
4. Saved editable HTML retains its editor runtime; PNG/PDF/DOCX/MD exports exclude editor chrome.
5. DOCX validation requires a ZIP package with `[Content_Types].xml` and `word/document.xml`.
6. PDF validation requires a parseable PDF with a terminal `%%EOF`; a header-only Blob fails.
7. PNG validation requires a non-null Blob with the PNG signature.
8. Media over budget leaves the current source untouched and reports the reason.
9. Browser behavior not actually exercised is reported as `manual_check` or `[未验证]`.
10. No promotion, Live sync, Current rebuild, cleanup, deletion, or release claim occurs in this task.

<!-- PAISHU_META updated_at=2026-08-30T00:49+08:00 last_verified_at=2026-08-30T00:49+08:00 authority_scope=project source_hash=sha256:bb6c0ae35fc921b16e10c62ef4fc5569fc637d69cfbc4c233b67dd7f0c71aff8 freshness_status=current supersedes=none -->
