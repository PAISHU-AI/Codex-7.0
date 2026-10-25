# Cross-format native carrier output rule - 2026-07-28

User explicitly confirmed that formal HTML/PDF/DOCX/PPTX output must follow one shared content source and one shared document visual design contract, while each file carrier is generated natively under its own rules.

Default behavior:

- Do not treat HTML as a universal layout master for DOCX or PPTX.
- HTML is for semantic mobile/web reading and may serve as a validated PDF print source.
- PDF uses a validated HTML print source and local Chrome headless print unless the user explicitly approves another route.
- DOCX uses native Word structures: styles, headings, paragraphs, tables, headers/footers, page numbers, pagination controls, and extractable text.
- PPTX uses an independent editable deck structure, not screenshots of HTML/PDF pages.
- Smooth conversion means content, facts, visual DNA, theme decision, and QA contract remain consistent while carrier layouts are rebuilt natively.
- Theme skin is dynamic by topic, brand, industry, audience, and scenario; no visual style, including guochao, is globally locked.
- Apply this through the PAISHU content file design system and document visual design contract.
