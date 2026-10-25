# Editable PPTX Browser Export Contract

Read When: Before generating, revising, diagnosing, or validating the `导出 PPTX` action.

Owner: `paihang-editable-html-generator`.

Update Trigger: The slide semantic markers, PptxGenJS version, CSS mapping, browser export behavior, or PPTX QA changes.

Validation: Run the real Chrome download test, inspect OOXML and native text, render PPTX to PDF/all-slide images, and inspect every page.

## Scope

The browser exporter supports standalone editable HTML artifacts with one of these structures:

- explicit slides marked `[data-paihang-slide]`;
- `section.slide` or `.slide` deck nodes with a common aspect ratio;
- a single formal `[data-paihang-export-root]`, converted as one structured slide.

Authors should mark slide semantics with:

- `data-paihang-slide` — one source slide;
- `data-paihang-pptx-role="ignore"` — exclude from PPTX;
- `data-paihang-pptx-role="background"` — bake into the decorative layer;
- `data-paihang-editable` — native editable text;
- `data-paihang-replaceable-asset` — native replaceable image/video-poster object.

## Mapping

- Resolve a deck profile before mapping. Defaults: `deck_16_9_landscape` = 13.333×7.5in; `deck_9_16_portrait` = 7.5×13.333in; 4:3 profiles require an explicit client/device constraint.
- Presentation width and height come from the resolved profile, not an arbitrary long DOM aspect ratio. A `web-deck-v1` source must match the target profile ratio; a mismatch requires re-layout and fails closed.
- Position/size conversion: `inches_per_px = slide_width_in / source_width_px`.
- Font conversion: `font_pt = computed_font_px * inches_per_px * 72`.
- Computed letter spacing is already pixels; convert it with the same `* inches_per_px * 72` factor. Do not treat pixels as em and do not pass raw CSS values.
- Colors are normalized to six-digit RGB without `#`; opacity maps to PowerPoint transparency.
- Editable text becomes native text boxes. Images become separate image objects. Simple tables become native tables.
- The decorative source layer is captured as one PNG after hiding editable text, tables, and replaceable media. This preserves gradients and complex backgrounds without flattening the content the user is expected to edit.

## Lossy Boundary

The following may be baked, approximated, or reported as unsupported:

- gradient-filled text;
- text stroke;
- animation;
- blend modes;
- backdrop blur;
- complex clip paths;
- browser-only filters and pseudo-elements;
- video playback;
- arbitrary application state or canvas/WebGL scenes.

Do not claim pixel-perfect and fully editable at the same time. Native editability takes priority; the handoff must list any baked or approximated effects.

## File And Release Gates

- Generate the PPTX in-browser through the inlined PptxGenJS `4.0.1` bundle.
- Verify `ppt/presentation.xml` `p:sldSz` matches the selected profile within 0.01in. One PPTX file cannot contain mixed page sizes.
- Validate ZIP signature and required parts: `[Content_Types].xml`, `ppt/presentation.xml`, and all expected `ppt/slides/slideN.xml` files.
- At least one slide XML must contain native `<a:t>` text matching the edited HTML; a screenshot-only deck fails.
- The editor toolbar, status, file input, and transient editor state must not appear in slide XML or rendered pages.
- Before a release claim, open/render through PowerPoint, Keynote, or LibreOffice, then inspect PDF/all-slide images for clipping, overlap, missing glyphs, background mismatch, and contrast.
- PowerPoint, Keynote, Google Slides, Firefox, Safari, and iOS remain `[未验证]` until actually exercised.

<!-- <UserName>_META updated_at=2026-08-30T03:05+08:00 last_verified_at=2026-08-30T03:05+08:00 authority_scope=isolated-candidate source_hash=sha256:6f9fa6df806d072094fc6b8e3745b3ff309b18d9 freshness_status=intake-candidate supersedes=none -->
