# <UserName> HTML Editable Delivery Contract

Read When: Before creating, revising, diagnosing, exporting, or validating a standalone `local_editable` HTML content artifact or Web Deck.

Owner: `paihang-content-file-design` under the active Office/file-delivery owner.

Update Trigger: The editor toolbar, browser export implementation, media budget, offline dependency bundle, file signatures, or browser support baseline changes.

Validation: Build a standalone fixture with `scripts/build_editable_html.mjs`, run `scripts/validate_editable_html.mjs`, then exercise the declared browser matrix and inspect PNG/PDF/DOCX/PPTX signatures and native rendering.

## Scope

This contract applies only to standalone content artifacts whose carrier is explicitly `local_editable`:

- article/report/proposal HTML;
- poster or long-page HTML source;
- browser-delivered Web Deck;
- an existing artifact already using `<UserName>_HTML_EDIT_MODE_V1` or its compatible successor runtime.

Do not inject the editor into:

- product websites or Web Apps;
- email HTML;
- `wechat_publish_no_script` output;
- third-party pages or pages controlled by an external CMS;
- CSP/script-blocked surfaces;
- source HTML whose framework, DOM ownership, or existing editor contract has not been inspected.

## Modes

| Mode | Trigger | Required result |
|---|---|---|
| L1 static | The user explicitly asks for no toolbar, static-only output, email HTML, or `wechat_publish_no_script`. | Produce clean content HTML and omit the editor runtime. |
| L2 standard | A new standalone `local_editable` content artifact or Web Deck. | Include one edit switch, seven action buttons, local save, media replacement/recovery, and six real output carriers. |
| L3 iterate | An existing artifact declares the <UserName> editor marker and compatible DOM roots. | Preserve its editor contract and change only the requested content/visual layer unless the user authorizes a runtime upgrade. |
| L4 diagnose | The user reports editing/export failure. | Locate the failing action and patch the smallest responsible layer; do not redesign unrelated content. |

For a non-<UserName> existing HTML file, inspect its CSP, framework, scripts, export root, and asset ownership. Adapt only when the integration is safe. Do not rebuild the whole page merely because the protocol differs.

## Toolbar And DOM Contract

- The top-level toolbar has exactly eight controls: `文字编辑`, `替换素材`, `导出海报`, `导出 Word`, `导出 MD`, `下载 PDF`, `导出 PPTX`, `保存新版 HTML`.
- `文字编辑` is the only text-edit toggle. Do not add a second `编辑模式` switch elsewhere.
- `替换素材` may open an editor-only panel containing target selection, file selection, and `恢复原素材`; these are subordinate controls, not extra top-level actions.
- Editor chrome is outside `[data-paihang-export-root]` and marked with both `[data-paihang-editor-chrome]` and `[data-paihang-export-exclude]`.
- Generated visible text uses stable `[data-paihang-editable]` markers. The editor persists text, not untrusted pasted HTML.
- Content exports clone the formal export root and strip scripts, editor chrome, status, file inputs, and temporary `contenteditable` state.
- `保存新版 HTML` is the explicit exception to editor-chrome removal: it serializes the complete editable document, retains the toolbar and runtime, closes transient panels, and removes temporary edit state.

## Export Type Contract

| Action | Required file | Hard validation | Failure behavior |
|---|---|---|---|
| 导出海报 | `.png` | PNG signature `89 50 4E 47`, non-empty decoded dimensions | Do not download; show reason and retain a retry action. |
| 下载 PDF | `.pdf` | `%PDF-` header, terminal `%%EOF`, parse and render in a PDF tool during release QA | Do not download; never emit an HTML Blob or header-only PDF. |
| 导出 Word | `.docx` | ZIP signature plus `[Content_Types].xml`, `_rels/.rels`, and `word/document.xml`; native Word/LibreOffice open during release QA | Do not download; never rename HTML to `.docx`. |
| 导出 MD | `.md` | UTF-8 text; formal headings, paragraphs, lists, links, images, tables, and video filename/poster semantics | Report unsupported structures; do not include editor UI. |
| 导出 PPTX | `.pptx` | OOXML ZIP signature, required presentation/slide parts, native editable text, separate picture objects, and no editor labels | Do not download; never emit screenshots-only or extension-renamed fake PPTX. |
| 保存新版 HTML | `.html` | UTF-8; editor marker/runtime retained; modified text and accepted media survive reopen | Do not claim offline if any executable dependency or required media remains remote. |

HTML and Markdown are UTF-8 text. DOCX/PPTX internal XML is UTF-8, while DOCX, PPTX, PDF, and PNG are binary containers and must not be described as “UTF-8 files.”

## Size Profile Contract

- Read [content-output-size-table.md](content-output-size-table.md); machine profiles come from [size-profile-registry.json](size-profile-registry.json).
- The builder embeds `[data-paihang-size-registry]`, `[data-paihang-size-request]`, and `[data-paihang-size-plan]`; saved HTML retains all three.
- Resolve dimensions/profile/orientation/platform constraint/intent/content metrics in that priority order. Each result records why it was selected.
- PDF and DOCX consume the resolved print paper, orientation, and safe area. PPTX consumes the resolved deck inches. PNG consumes the exact pixel preset or declared dynamic longform width. UI/HTML use responsive viewport families unless a fixed document/deck/poster profile applies.
- Do not add a ninth toolbar action. Size is a generation/runtime contract; any future manual selector is editor chrome and must be excluded from content exports.

## Offline Dependency Contract

The canonical build path vendors fixed browser library bytes and inlines them into the final standalone HTML:

- `html2canvas 1.4.1` for DOM-to-Canvas reconstruction;
- `jsPDF 3.0.3` for real PDF generation;
- `JSZip 3.10.1` for real OOXML/DOCX packaging.
- `PptxGenJS 4.0.1` for real browser-generated editable PPTX.

Every vendored file is bound by `assets/html-editorial/vendor-manifest.json`, SHA-256, source URL, version, and retained license text. The builder must reject missing or mismatched vendor bytes.

CDN script tags are an optional, explicitly online-assisted carrier only. They cannot satisfy a single-file offline claim. If a CDN mode is requested, pin the version, declare network dependence, and fail the affected export action when the library is unavailable.

## Media Contract

- File inputs do not expose a portable original filesystem path. Never promise to preserve a newly selected local path after reopen.
- Default inline budgets are 5 MiB per image, 15 MiB per video, and 25 MiB cumulative accepted replacement bytes. Also reject media whose decoded pixel area or encoded Base64 expansion would exceed the current artifact budget.
- A rejected file leaves the current media unchanged and reports the exact reason.
- Accepted replacement media is serialized as a Data URL. Preserve the prior `src`/`poster` as the recovery value so `恢复原素材` works after saving and reopening.
- Large media requires a user-selected multi-file `HTML + assets` package or an already valid remote URL. Do not invent a local path, retain a temporary Blob URL as durable state, or claim a single-file offline result.
- Cross-origin media without correct CORS may make a Canvas non-origin-clean. Preflight or fail with a specific error; do not bypass browser security or silently omit protected content.
- For Markdown and DOCX, represent video with its poster/thumbnail when available plus a visible filename or label; do not embed the video binary.

## Visual Export Contract

- html2canvas reconstructs a DOM representation; it is not a browser-native screenshot and cannot guarantee every CSS feature.
- Capture only the formal export root. Wait for fonts and media, stop animations, and use `onclone` to remove transient state.
- Enforce a pixel budget before export. Scale down or paginate long content; never create an unchecked giant Canvas.
- PDF uses bounded page slices from the Canvas and jsPDF pages. PNG may scale to a bounded poster size. PPTX uses PptxGenJS native text/image/table objects plus a baked decorative background. None may silently become HTML.
- The structured Canvas fallback supports declared headings, paragraphs, lists, simple tables, and accepted images. Unknown CSS, complex SVG/filter effects, cross-origin media, video frames, or unsupported layouts may hard-fail with a retry/report instead of pretending full fidelity.
- Fallback text must wrap, shrink only to its declared minimum, clip to a bounded box, and add an ellipsis when content still exceeds the box.

## Naming And Download Contract

- Ordinary `<a download>` can suggest a name but cannot inspect the user's download directory.
- Always append a local timestamp or short unique ID before the extension. Do not claim “only when a same-name file already exists.”
- Treat File System Access save pickers as a progressive Chromium enhancement requiring a user gesture and permission. The baseline remains Blob download.
- Revoke Blob URLs after a conservative delay or after the download action has completed; do not revoke immediately.

## Content And Knowledge Boundary

- Infer layout defaults, safe placeholders, and technical scaffolding when harmless.
- Do not infer brand facts, legal claims, cases, metrics, citations, or formal body content. Apply the project content knowledge gate and request missing sources.
- A user request for a simpler/static carrier has priority and routes to L1. Do not retain the editor merely to defend a default.

## Release Evidence

A release claim needs all of the following:

1. Static validator passes and contains no placeholder export functions.
2. Chromium desktop passes text edit -> replace -> PPTX export -> restore -> save -> offline reopen -> PNG/PDF/DOCX/MD/PPTX export.
3. PNG decodes; PDF passes `pdfinfo` and page rasterization; DOCX passes ZIP structure plus Word/LibreOffice open/render; PPTX passes OOXML/native text/native picture checks plus PPTX -> PDF -> all-slide images; HTML/MD decode as UTF-8.
4. Editor UI is absent from PNG/PDF/DOCX/MD/PPTX and present in saved editable HTML.
5. Long content, long titles, media-budget rejection, CORS rejection, dependency failure, and Canvas size limits have observable error results.
6. Firefox and Safari are manually verified before claiming support. iOS Safari remains `[未验证]` until a real device run exists.

The retry loop does not override a hard format failure. After two repair attempts, deliver only the verified carriers plus an explicit failure report; never label a corrupt or fake file as usable.

<!-- <UserName>_META updated_at=2026-08-30T03:05+08:00 last_verified_at=2026-08-30T03:05+08:00 authority_scope=isolated-candidate source_hash=unknown freshness_status=intake-candidate supersedes=references/html-edit-mode-module.html-runtime-contract-v2 -->
