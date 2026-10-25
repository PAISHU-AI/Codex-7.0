# PAISHU Editable HTML Generator Candidate Plan V2

Read When: Before creating, validating, or reviewing the single-purpose editable HTML generator Skill requested in the current turn.

Owner: Host -> paishu-cto-agent -> skill-creator, with browser-testing support for verification.

Update Trigger: The requested Skill identity, UI action list, export carriers, source implementation, dependency versions, or promotion boundary changes.

Validation: Run Skill structure checks, offline vendor hashes, build/static tests, real Chrome interaction/download tests, and native file-structure checks.

## Supersession

This plan supersedes `FROZEN-PLAN.md` for the final deliverable because the user clarified that the requested artifact is one dedicated Skill. The earlier `candidate/paishu-content-file-design/` remains working evidence only and is not the deliverable or a promotion candidate.

## Frozen Deliverable

- Skill name: `paishu-editable-html-generator`
- Candidate root: `candidate/paishu-editable-html-generator/`
- Role: generate standalone editable content HTML with real browser behavior.
- Relationship: implementation capability under the existing PAISHU file-output standard; it does not become a second output authority or active route.
- Invocation: automatic only for an explicitly requested standalone editable HTML artifact or Web Deck; excluded from Web Apps, email, `wechat_publish_no_script`, third-party pages, and CSP-script-blocked carriers.

## UI Contract

Exactly seven top-level controls, with no duplicate edit entry:

1. `文字编辑` — the only edit-mode toggle.
2. `替换素材` — opens target/choose/restore controls.
3. `导出海报` — PNG.
4. `导出 Word` — DOCX.
5. `导出 MD` — Markdown.
6. `下载 PDF` — PDF.
7. `保存新版 HTML` — editable HTML.

The requested list contains five output file carriers: PNG, DOCX, MD, PDF, and HTML. Text editing and media replacement are editor capabilities, not file formats. No sixth unrequested file format will be invented.

## Dependency And Action Boundary

- Candidate generation and isolated tests are A1.
- Vendor bytes already downloaded under the prior candidate are fixed-version, hash-bound intake for this same task and may be mechanically copied into the new candidate.
- No Canonical Portable write, Live sync, Current rebuild, install, cleanup, deletion, provider action, or release is authorized.

## Acceptance Gates

1. Valid Skill frontmatter and discoverable, discriminating description.
2. Exactly seven top-level controls and one edit toggle.
3. Offline standalone output contains embedded `html2canvas 1.4.1`, `jsPDF 3.0.3`, and `JSZip 3.10.1`, with license and SHA-256 evidence.
4. Real Chrome path passes text edit, media replace, media restore, saved editable HTML reopen, and PNG/DOCX/MD/PDF/HTML downloads.
5. PNG, PDF, and DOCX pass real format checks; no fake or extension-only output.
6. PNG/PDF/DOCX/MD exclude editor chrome; saved editable HTML retains it.
7. Any untested browser remains explicitly `manual_check` or `[未验证]`.

<!-- PAISHU_META updated_at=2026-08-30T01:08+08:00 last_verified_at=2026-08-30T01:08+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=FROZEN-PLAN.md -->
