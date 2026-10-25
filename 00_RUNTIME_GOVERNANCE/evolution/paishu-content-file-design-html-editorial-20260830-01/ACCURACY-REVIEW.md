# PAISHU Editable HTML Prompt Accuracy Review

Read When: Before reusing the submitted “PAISHU HTML Editorial Department” prompt or accepting the generated editable-HTML Skill candidate.

Owner: paishu-cto-agent + Host + skill-creator.

Update Trigger: Browser APIs, vendor libraries, requested toolbar actions, offline policy, or the generated Skill contract changes.

Validation: Recheck the cited primary documentation and rerun the candidate browser/file tests.

## Conclusion

The submitted prompt was directionally correct but not accurate enough to compile unchanged. The current absorbed deliverable is one self-contained Skill, `paishu-editable-html-generator`, with one `文字编辑` toggle and seven additional actions. It now produces six real file carriers—PNG, DOCX, MD, PDF, editable PPTX, and editable HTML—while text editing and media replacement remain editor capabilities.

## Corrections Applied

| Submitted claim | Accuracy result | Corrected contract |
|---|---|---|
| Every HTML should receive the editor by default. | Overbroad. | Only standalone editable content HTML and Web Deck artifacts qualify. Web Apps, email, WeChat no-script HTML, third-party pages, and CSP-blocked pages are excluded. |
| Toolbar text edit plus a separate edit-mode switch. | Duplicate entry. | One `文字编辑` button is the only edit toggle. |
| Every export must remove editor UI, including saved HTML. | Contradictory. | PNG/PDF/DOCX/MD remove UI; `保存新版 HTML` retains the complete editor runtime. |
| A Blob with a DOCX MIME type is a DOCX. | False. | DOCX is a real OOXML ZIP with `[Content_Types].xml`, `_rels/.rels`, and `word/document.xml`. The candidate uses JSZip and validates the ZIP signature. Microsoft documents `.docx` as the Open XML Word format; docx.js likewise compiles OOXML and a ZIP package. |
| A `%PDF-1.4` header-only Blob is a PDF. | False. | The candidate uses jsPDF, validates `%PDF-` and terminal `%%EOF`, then runs `pdfinfo` and raster inspection. |
| html2canvas is a complete browser screenshot. | False. | html2canvas reconstructs the DOM and only supports known CSS; unknown CSS, CORS-tainted media, or Canvas limits use a bounded structural fallback or hard failure. |
| Canvas export always works for cross-origin media. | False. | A non-origin-clean Canvas can throw `SecurityError`; the candidate fails with a visible retry instead of producing a fake file. |
| A selected large local file can be retained by original path. | False in ordinary browser HTML. | File inputs do not expose a portable original path. Accepted small media is embedded as Data URL; large media is rejected or requires a separately designed multi-file package. |
| CDN dependencies and a fully offline single file can both be default. | Contradictory. | The candidate vendors and inlines fixed library bytes with SHA-256 and licenses. CDN is only an explicitly online-assisted alternative. |
| The browser can detect same-name files in Downloads and add a timestamp only on collision. | Not reliable. | The candidate always appends a timestamp/unique suffix. The download attribute only suggests a name. |
| Every exported file is UTF-8. | Type error. | HTML/MD and DOCX internal XML are UTF-8; PNG/PDF/DOCX are binary containers. |
| A third failed repair may still ship the “best” PNG/PDF/DOCX. | Unsafe. | Corrupt or unverified types hard-fail. Only verified carriers plus an explicit failure report may be delivered. |
| Any HTML can become a pixel-perfect and fully editable PPTX. | False. | The Skill requires a declared PPTX profile and maps native text/images/tables dynamically; decorative backgrounds may be baked, unsupported CSS is reported, and native PPTX rendering remains mandatory. |

## Primary Sources

- [html2canvas documentation](https://html2canvas.github.io/html2canvas/documentation/) — DOM reconstruction, CSS limitations, and same-origin requirements.
- [MDN Canvas `toBlob()`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/toBlob) — PNG default and `SecurityError` for non-origin-clean Canvas.
- [MDN CORS-enabled images in Canvas](https://developer.mozilla.org/en-US/docs/Web/HTML/How_to/CORS_enabled_image) — Canvas becomes unreadable when cross-origin rules are not satisfied.
- [MDN file input](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input/file) — real local paths are not exposed.
- [MDN `download`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLAnchorElement/download) — the name is a suggestion and does not prove a download or collision check.
- [MDN `showSaveFilePicker()`](https://developer.mozilla.org/en-US/docs/Web/API/Window/showSaveFilePicker) — limited availability, secure-context and user-gesture requirements.
- [docx.js Packer](https://docx.js.org/api/classes/Packer.html) — browser Blob generation backed by OOXML compilation and ZIP packaging.
- [Microsoft Open XML formats](https://support.microsoft.com/en-us/office/vba/open-xml-formats-and-file-name-extensions) — `.docx` is the Word Open XML format.
- [jsPDF documentation](https://parallax.github.io/jsPDF/docs/jsPDF.html) — real PDF output, Blob generation, image insertion, and save behavior.

<!-- PAISHU_META updated_at=2026-08-30T02:32+08:00 last_verified_at=2026-08-30T02:32+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=user-submitted-unverified-html-editorial-prompt -->
