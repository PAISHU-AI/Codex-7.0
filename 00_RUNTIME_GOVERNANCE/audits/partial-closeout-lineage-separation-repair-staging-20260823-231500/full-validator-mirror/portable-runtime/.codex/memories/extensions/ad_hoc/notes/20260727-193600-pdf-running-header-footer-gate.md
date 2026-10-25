# PDF running header and footer delivery gate

- User preference: formal PDF deliverables must have stable running headers and footers on content pages, including page numbers, unless the user explicitly asks for a clean/no-header style.
- Cover pages may omit running headers and footers by default, but content pages must not rely on a one-time in-flow header block.
- Running header/footer must sit inside the A4 safe region, repeat consistently across content pages, avoid overlap with body content, and never duplicate an in-flow fake header.
- For PDF generation, verify the cover, first content page, one middle content page, and final page after rendering to images. Check header/footer presence, page number correctness, no duplicate header, no footer collision, A4 size, full-page background, and clean page seams before delivery.
- This is an execution gate and user preference update for future PDF/HTML-to-PDF outputs.
