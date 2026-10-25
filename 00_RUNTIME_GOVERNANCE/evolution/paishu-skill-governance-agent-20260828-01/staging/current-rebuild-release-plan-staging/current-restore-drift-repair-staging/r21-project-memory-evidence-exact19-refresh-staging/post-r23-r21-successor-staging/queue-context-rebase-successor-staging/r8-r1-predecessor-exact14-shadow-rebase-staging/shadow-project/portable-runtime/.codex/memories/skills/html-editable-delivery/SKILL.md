---
name: html-editable-delivery
description: Build a PAISHU `local_editable` HTML/Web Deck with the full PAISHU_HTML_EDIT_MODE_V1 toolbar, or split it from a strict clean publish HTML.
argument-hint: "[html-path] [standalone|strict-channel]"
allowed-tools: Read, Grep, Glob, Bash
---

# Editable HTML Delivery

## When to use

Use for a PAISHU standalone HTML page, design source, report, demo, preview, Web Deck, or delivery artifact that needs local editing and export. Use `strict-channel` for a script-free/style-restricted target such as a WeChat public-account body; it creates an editable source plus a clean publish variant. Do not use this to change locked article text.

## Inputs and first checks

1. Identify the requested carrier and whether visible source text is locked.
2. Check whether the target channel forbids scripts, styles, classes, or editor chrome.
3. Confirm `local_editable` versus `wechat_publish_no_script`; they are distinct carriers and must not be combined.

## Procedure

1. Build or retain a self-contained HTML design source.
2. In `local_editable`, add the complete top toolbar: `文字编辑`, `替换素材`, `导出海报`, `导出 Word`, `导出 MD`, `下载 PDF`, and `保存新版 HTML`; retain a right-side `编辑模式` switch.
3. Keep edit mode off by default. On enable, make only intended visible textual content editable in place. Exclude toolbar/control/status/file-input elements from editing and every export.
4. Support local-image replacement for the main image or designated asset. Save replacement assets into the new HTML; it must retain/embed image/video assets so it opens offline. Save state in browser-local storage and serialize current text/assets without transient selection/focus styling.
5. Export the requested file types: poster as PNG, Word as editable DOCX, MD as formal body structure without page-interaction residue, PDF as PDF, and saved HTML as HTML. A fallback must never change the target file type. For PDF/poster, prioritize a full HTML visual snapshot; Canvas fallback must wrap/shrink/clip long text inside its container.
6. In `strict-channel` / `wechat_publish_no_script`, remove editor JS/chrome and retain channel constraints in the publish variant. Keep the editable source separately.

## Efficiency plan

1. Implement the editor once as a small, isolated in-page module; avoid external runtime dependencies.
2. Keep a single source of visible text so editor wiring does not create content drift.
3. Reuse one export pipeline per requested type and stop only after the local edit/save/export round trip plus an actual click/open check passes.

## Pitfalls and fixes

- Symptom: a strict WeChat artifact contains script or editor controls.
  - Cause: editable source and publish artifact were conflated.
  - Fix: export a separate clean channel-compatible HTML variant.
- Symptom: exported HTML loses edits after reopening.
  - Cause: export read the original DOM/state rather than current text.
  - Fix: serialize the current document after applying saved edits, then reopen-test the export.
- Symptom: a toolbar is static or an “organized instruction” is reported as a completed test page.
  - Cause: no actual file write, open evidence, or click verification.
  - Fix: require all three before reporting completion.
- Symptom: Canvas fallback makes text overlap or escape its card.
  - Cause: fixed-size text was rasterized without constraints.
  - Fix: wrap text, shrink the font, clamp/ellipsis overflow, and keep it inside the container.

## Verification checklist

1. `local_editable` has the full toolbar plus right-side `编辑模式`; `wechat_publish_no_script` has none of that chrome.
2. Edit mode changes visible text in place without breaking layout.
3. Save -> refresh retains an edit.
4. HTML export -> reopen retains edits and replaced assets and remains self-contained/offline-openable.
5. PNG/PDF/DOCX/MD outputs have their requested types; the MD excludes interaction residue and toolbar UI is absent from all exports.
6. A strict publish variant has no editor chrome or prohibited dependencies.
