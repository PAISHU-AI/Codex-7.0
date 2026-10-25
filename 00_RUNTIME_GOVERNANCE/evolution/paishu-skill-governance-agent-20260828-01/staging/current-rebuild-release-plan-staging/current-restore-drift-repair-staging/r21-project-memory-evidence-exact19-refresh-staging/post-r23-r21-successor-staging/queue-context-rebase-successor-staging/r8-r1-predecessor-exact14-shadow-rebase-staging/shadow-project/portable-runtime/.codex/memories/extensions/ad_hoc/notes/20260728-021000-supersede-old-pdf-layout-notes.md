# Supersede old PDF layout fix notes with locked PDF/Word standard

- User approved cleaning historical old layout styles and confirmed that future external content outputs should use the locked `PAISHU PDF / Word 默认排版样式标准 v1.0` as the long-term default.
- Superseded as standalone execution standards: `20260726-235100-pdf-full-bleed-background-gate.md`, `20260726-235900-a4-pdf-pagination-gate.md`, `20260727-193600-pdf-running-header-footer-gate.md`, and any one-off PDF repair notes from the ecommerce-content-combo run.
- Those notes remain historical evidence of why the rule exists, but future execution must not compose PDF/Word layout from those scattered fix notes. Use `paishu-content-file-design/references/pdf-word-default-layout-standard.md` as the single default execution source.
- The cleaned default applies to external PDF, HTML-to-PDF, Word, and DOCX unless the user gives a newer explicit per-task override. Fixed gates remain A4, full-page background, 20-22mm safe area, stable running header/footer, footer-left copyright, footer-right body page number, CJK fonts, pagination protection, trace cleanup, and layout QA.
- Skill wording was cleaned so general A11/visual-skin flexibility does not override the locked PDF/Word default. For PDF/Word, only variable fields in the locked standard may change under explicit current-task instruction.
