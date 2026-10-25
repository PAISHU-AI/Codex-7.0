---
name: knowledge-gated-ecommerce-article-delivery
description: Create or continue a PAISHU e-commerce WeChat article series when the user requests knowledge-grounded Chinese HTML and DOCX delivery, especially “先读 AGENTS.md”, sequential article numbers, or no invented data/cases.
---

# Knowledge-Gated E-commerce Article Delivery

## When to use

Use for the recurring PAISHU e-commerce WeChat series in `/Users/hinchamtsang/GPT Codex PAISHU HONE` that needs sequential, source-grounded HTML and DOCX. Do not use for prompt-only requests unless the user also authorizes creating or changing files.

## Inputs and first checks

1. Read the project-root `AGENTS.md` and the relevant automation memory before drafting.
2. Determine the latest article number, prior issue’s ending, requested carrier(s), whether visible text is locked, and the newest applicable length rule. For the current series, treat “3,000字起、高密度判断优先” as superseding an older 2,000–3,000 range unless the user changes it.
3. Run `paishu-kb health`; use the current default text collection `paishu-global-v4-siliconflow-qwen3-text06b` only as a locator, then read the cited `knowledge-retrieval/` source files.
4. Resolve Codex paths before use. If `$CODEX_HOME` is unavailable or unexpanded, use the known absolute `/Users/hinchamtsang/.codex/...` path.

## Procedure

1. Continue the series rather than restarting it. State the new topic’s relationship to the prior issue and avoid duplicate coverage.
2. Build one source-of-truth article body. Keep title, visible text, and any `【待补充本地材料/数据】` marker identical across HTML and DOCX.
3. Separate sourced facts from general method. Do not invent data, cases, platform rules, user quotes, or results; retain the marker when evidence is insufficient.
4. Produce one final HTML and one final DOCX unless the user explicitly requests a theme comparison or variants.
5. Validate HTML semantics and visible text. Validate DOCX ZIP/XML/text structure with the workspace runtime Python when system Python lacks `python-docx`; when comparing HTML/DOCX, traverse DOCX OOXML body children in order so tables and paragraphs remain interleaved.
6. Render DOCX and inspect every page for CJK glyph loss, clipping, overlap, and pagination. Report visual QA as incomplete if the renderer cannot load a Chinese font; structure validation does not substitute for it.
7. Update automation memory only when the user/task authorizes state changes; do not deploy automation or change its prompt for a text-only request.

## Efficiency plan

1. Read the series memory and project rules once, then cache the current issue/topic handoff.
2. Use the vector store only to narrow source-file reads; do not treat retrieval snippets as evidence.
3. Stop variant generation at one HTML/DOCX pair unless comparison is explicitly in scope.
4. If CJK rendering fails, finish structure validation, record the exact visual-QA gap, and do not spend unbounded retries on substitute fonts.

## Pitfalls and fixes

- Symptom: content is based on a vector snippet alone.
  - Likely cause: discovery and fact verification were conflated.
  - Fix: read the referenced `knowledge-retrieval/` source file before relying on it.
- Symptom: `ModuleNotFoundError: No module named 'docx'`.
  - Likely cause: system Python was used.
  - Fix: switch to the workspace runtime Python.
- Symptom: HTML/DOCX text comparison reports a false mismatch.
  - Likely cause: DOCX paragraphs and tables were collected in separate passes, losing their body order.
  - Fix: iterate OOXML `w:body` child elements in order, then compare visible text blocks.
- Symptom: `Error: source file could not be loaded` or missing Chinese glyphs in DOCX rendering.
  - Likely cause: renderer has no loadable CJK font.
  - Fix: resolve a loadable CJK font and rerender; otherwise explicitly state “结构通过、DOCX视觉QA未完成”.
- Symptom: a remembered `render_docx.py` path is missing.
  - Likely cause: the bundled document-skill version changed.
  - Fix: locate it with `rg --files /Users/hinchamtsang/.codex/plugins/cache/openai-primary-runtime/documents | rg '/render_docx.py$'`.
- Symptom: many themed artifacts are produced for a basic automation run.
  - Likely cause: variants were treated as implicit scope.
  - Fix: deliver one final pair or ask before expanding.

## Verification checklist

1. Project-root `AGENTS.md`, automation memory, and source files were read.
2. Article number and topic progress from the previous issue without duplication.
3. Facts are source-backed; missing evidence remains marked rather than fabricated.
4. HTML and DOCX visible text match the same source body and their visible-text order comparison passes. If it fails, print the concrete differences, repair the carrier, and rerun it; do not report parity as passed.
5. HTML semantic checks and DOCX ZIP/XML/text checks passed.
6. DOCX visual QA either passed page by page or is clearly reported as incomplete with the reason.
7. No automation deployment or persistent-state change occurred without authorization.
