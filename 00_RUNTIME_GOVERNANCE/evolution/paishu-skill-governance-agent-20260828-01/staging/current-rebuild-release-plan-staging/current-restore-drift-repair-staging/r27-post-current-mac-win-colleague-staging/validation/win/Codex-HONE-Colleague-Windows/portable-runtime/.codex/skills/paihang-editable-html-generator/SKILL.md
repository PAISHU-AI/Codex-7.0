---
name: paihang-editable-html-generator
description: Generate, revise, or diagnose standalone editable content HTML and Web Deck artifacts with real browser text editing, media replacement, and verified PNG, DOCX, Markdown, PDF, editable PPTX, and editable-HTML downloads. Use only when the requested final carrier is a local editable HTML artifact; do not use for Web Apps, product-site source, email HTML, WeChat no-script HTML, third-party pages, or CSP-script-blocked carriers.
---

# <UserName> Editable HTML Generator

Generate a browser-runnable editable HTML artifact, not a decorative toolbar mockup. This Skill owns the HTML editor runtime implementation. When the artifact is also a formal <UserName> content file, `paihang-content-file-design` remains the output-standard owner; this Skill does not create a second route or file-output authority.

This Skill absorbs the operational rules it needs but does not claim to replace the Canonical source authority. The current consolidated rule body is [references/all-content-file-output-layout-rules.md](references/all-content-file-output-layout-rules.md); its machine-bound source inventory is [references/content-output-rule-sources.json](references/content-output-rule-sources.json).

When reviewing whether the consolidated rules are still current inside this <UserName> workspace, run `scripts/audit_content_output_rule_sources.py --project-root <workspace-root>`. Hash drift blocks a freshness claim; it does not authorize overwriting the source rules.

## Required Read

For formal or near-final content-file work, read [references/all-content-file-output-layout-rules.md](references/all-content-file-output-layout-rules.md) first. It contains the complete active rule map: knowledge gate, carrier selection, A1–A24, general visual layout, HTML, Web Deck, WeChat, PDF, DOCX, PPTX, XLSX, Markdown/poster, charts/data, cross-format consistency, evidence, B+ receipts, operations-plan queue, and hard failures.

Before choosing width, height, direction, paper, slide ratio, PNG version, or UI viewport, read [references/content-output-size-table.md](references/content-output-size-table.md). Its machine source is [references/size-profile-registry.json](references/size-profile-registry.json). Resolve one deterministic profile per carrier; do not let PDF, DOCX, PPTX, PNG, UI, and HTML guess independently.

Then read [references/runtime-contract.md](references/runtime-contract.md) and [references/generation-layout-contract.md](references/generation-layout-contract.md) for the executable browser/runtime subset. When PPTX applies, also read [references/pptx-export-contract.md](references/pptx-export-contract.md); [references/upstream-attribution.md](references/upstream-attribution.md) records the absorbed source mechanisms and proves there is no runtime dependency on another Skill.

## Route

- L1 static: the user explicitly asks for no toolbar/static-only output, email HTML, or `wechat_publish_no_script`. Do not invoke the editable runtime.
- L2 standard: generate a new standalone editable content HTML or Web Deck. Build the complete runtime.
- L3 iterate: an existing file already declares the compatible <UserName> marker. Preserve the runtime unless a runtime upgrade is requested or needed to fix a verified defect.
- L4 diagnose: locate the failing edit/export action and patch the smallest responsible layer. Do not redesign unrelated content.

For an existing non-<UserName> HTML file, inspect CSP, framework/DOM ownership, scripts, export root, and asset handling first. Adapt only when safe; do not replace the whole page merely because its protocol differs.

## UI Contract

The toolbar has exactly eight top-level controls and no duplicate edit entry:

1. `文字编辑` — the only edit-mode toggle.
2. `替换素材` — opens target selection, local file selection, and `恢复原素材`.
3. `导出海报` — real PNG.
4. `导出 Word` — real OOXML/DOCX ZIP.
5. `导出 MD` — UTF-8 Markdown.
6. `下载 PDF` — real PDF.
7. `导出 PPTX` — real editable OOXML/PPTX with native text and image layers.
8. `保存新版 HTML` — a complete editable HTML that retains the toolbar/runtime.

These provide six output file carriers: PNG, DOCX, MD, PDF, PPTX, and HTML. Text editing and media replacement are editor capabilities, not additional file formats.

## Build

Use the bundled builder so the final HTML contains fixed, hash-verified, licensed offline dependencies:

```bash
node scripts/build_editable_html.mjs /absolute/path/to/output.html
```

Optional generation inputs:

```bash
node scripts/build_editable_html.mjs /absolute/path/to/output.html \
  --intent wide_table \
  --orientation landscape \
  --carrier-profile png=png_landscape_hd
```

For a full machine request, pass `--size-request-file /absolute/path/to/request.json`. Explicit dimensions require a target `carrier`. The builder validates the request, resolves all carrier plans, and embeds the registry, request, and resolved plans for offline repeatability.

The builder compiles [assets/template.html](assets/template.html) with the vendor manifest and refuses missing or changed vendor bytes. It inlines the <UserName> UI/layout system, html2canvas, jsPDF, JSZip, PptxGenJS, and the <UserName> PPTX runtime. Adapt the formal content inside `[data-paihang-export-root]`; choose `data-paihang-layout="prose|report|web-deck|poster"`, preserve editor markers, the `data-paihang-pptx-profile`, and runtime code.

Do not claim single-file offline support when the artifact contains remote executable dependencies or required remote media. A CDN carrier must be explicitly online-assisted and cannot replace the bundled default.

## Implementation Invariants

- Mark generated visible text with stable `[data-paihang-editable]` and `[data-paihang-field-id]` attributes.
- Resolve size by `explicit dimensions -> carrier profile -> orientation -> verified platform/client template -> intent -> content metrics -> default`. Persist the result in `[data-paihang-size-plan]`.
- PDF/DOCX/print HTML share the selected paper and direction; PPTX/Web Deck share the selected deck profile; PNG uses its requested content version; ordinary HTML/UI remain responsive unless a fixed document/deck/poster profile applies.
- Keep editor chrome outside `[data-paihang-export-root]` and mark it `[data-paihang-export-exclude]`.
- Persist text content, not pasted untrusted HTML.
- PNG/PDF/DOCX/MD/PPTX clone or map only the formal content and exclude editor UI.
- `保存新版 HTML` serializes the complete document and is the explicit exception to UI removal.
- Use Data URLs only for media inside the declared byte/pixel budget; rejected media leaves the current source unchanged.
- Never promise a portable local filesystem path from a file input or persist a temporary Blob URL as durable media.
- html2canvas is DOM reconstruction, not a native screenshot. Unsupported CSS, CORS-tainted media, or Canvas limits must produce a bounded fallback or hard failure.
- PPTX maps `data-paihang-editable` text and replaceable media to native PowerPoint objects. Decorative gradients/backgrounds may be baked, but ordinary text and replaceable images must not be flattened into the background.
- A failed PNG/PDF/DOCX/PPTX action displays the reason and retry control. It must not download HTML, an empty Blob, or an extension-renamed fake file.
- Always add a timestamp or short unique ID to filenames because ordinary browser downloads cannot inspect the download directory.

## Validate

Run the static validator on every built HTML:

```bash
node scripts/validate_editable_html.mjs /absolute/path/to/output.html
```

For release acceptance, also run a real desktop Chromium interaction test covering:

`文字编辑 -> 替换素材 -> PPTX 下载 -> 恢复原素材 -> 保存新版 HTML -> 离线重开 -> PNG/DOCX/MD/PDF/PPTX/HTML downloads`

Then validate native outputs:

- PNG: signature and real image decode.
- PDF: `%PDF-`, terminal `%%EOF`, `pdfinfo`, and rasterized page inspection.
- DOCX: ZIP signature, required OOXML parts, native Word/LibreOffice open and render.
- PPTX: ZIP signature, required OOXML parts, native slide text/image objects, then PPTX -> PDF -> all-slide image inspection.
- MD/HTML: UTF-8 decode, content structure, and editor-UI boundary.

Size acceptance additionally requires A4 portrait and landscape PDF/DOCX, 16:9 and 9:16 PPTX/Web Deck, exact PNG IHDR dimensions for selected presets, and 375/768/1440 responsive HTML/UI checks. Reopening saved HTML must reproduce the same resolved profiles.

Run `scripts/validate_pptx_export.py` on every PPTX. A browser ZIP check proves structure only; formal release still requires PowerPoint, Keynote, or LibreOffice rendering. Do not claim arbitrary HTML can be both pixel-perfect and fully editable.

Do not claim Firefox, Safari, or iOS support without an actual run on that browser/device. Report untested surfaces as `[未验证]`.

## Delivery

Report the selected route, assumptions, tested browser, file-type evidence, and any unverified browser boundary. Do not describe a static marker scan as proof that buttons work.

<!-- <UserName>_META updated_at=2026-08-30T03:05+08:00 last_verified_at=2026-08-30T03:05+08:00 authority_scope=isolated-candidate source_hash=unknown freshness_status=intake-candidate supersedes=none -->
