# Formal PDF Rendering Engine Preference

Status: Active
Date: 2026-07-25
Owner: User preference / content asset production
Updates: `20260725-004034-pdf-html-source-render-policy.md`
Evidence: User clarified that when HTML is rendered/exported to PDF, PDF rendering should use the local Chrome headless print path.

## Preference

For formal, user-facing PDF deliverables, Codex should render the final PDF from the HTML design source through the local machine's Google Chrome headless print path.

The default production route is:

```text
content / structure -> HTML design source -> local Chrome headless print -> PDF
```

## Default Renderer

On this macOS workstation, use local Chrome when available:

```text
/Applications/Google Chrome.app/Contents/MacOS/Google Chrome
```

The normal PDF export command shape should use Chrome headless print, for example:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new \
  --disable-gpu \
  --no-pdf-header-footer \
  --user-data-dir="<temporary chrome profile dir>" \
  --virtual-time-budget=12000 \
  --print-to-pdf="<output.pdf>" \
  "file://<source.html>"
```

## Fallback Rule

If local Chrome is unavailable, blocked, or fails, Codex should report the failure and ask before using another renderer or direct-PDF library.

Do not silently fall back to ReportLab, wkhtmltopdf, WeasyPrint, Playwright's bundled browser, or another PDF path for formal PDF deliverables unless the user explicitly approves that deviation.
