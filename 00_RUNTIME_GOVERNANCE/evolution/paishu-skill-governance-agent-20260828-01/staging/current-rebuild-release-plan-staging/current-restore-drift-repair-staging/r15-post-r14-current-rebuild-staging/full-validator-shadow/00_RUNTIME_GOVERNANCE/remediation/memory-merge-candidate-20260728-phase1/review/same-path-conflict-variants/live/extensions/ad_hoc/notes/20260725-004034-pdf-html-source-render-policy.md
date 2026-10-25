# Formal PDF Generation Workflow Preference

Status: Active
Date: 2026-07-25
Owner: User preference / content asset production
Evidence: User explicitly said: "正式 PDF 文件生成，应该先生成 HTML 作为设计源文件，再由 HTML 渲染导出 PDF；禁止直接用 ReportLab 出 PDF".

## Preference

For formal, user-facing PDF deliverables, Codex should use an HTML-first production workflow:

1. Create an HTML file as the design source file.
2. Use the HTML source to define layout, typography, colors, backgrounds, charts, visual hierarchy, and print styles.
3. Render/export the final PDF from the HTML source through a browser or HTML rendering pipeline.
4. Keep the HTML source file together with the PDF deliverable unless the user explicitly asks for PDF only.

## Prohibition

Do not directly generate formal PDF reports with ReportLab as the primary PDF authoring path.

ReportLab may only be considered for non-formal utility PDFs, low-level PDF manipulation, or explicitly requested technical tasks; it must not replace the HTML design-source workflow for formal reports, proposals, manuals, decks exported as PDFs, or polished business documents.

## Runtime Behavior

When the user asks for a formal PDF report or polished PDF file, default to:

```text
content / structure -> HTML design source -> browser-rendered PDF
```

Before starting, if the requested output is formal and PDF-only, still create the HTML source first and export the PDF from it. If another toolchain is proposed, state the reason and ask before deviating.
