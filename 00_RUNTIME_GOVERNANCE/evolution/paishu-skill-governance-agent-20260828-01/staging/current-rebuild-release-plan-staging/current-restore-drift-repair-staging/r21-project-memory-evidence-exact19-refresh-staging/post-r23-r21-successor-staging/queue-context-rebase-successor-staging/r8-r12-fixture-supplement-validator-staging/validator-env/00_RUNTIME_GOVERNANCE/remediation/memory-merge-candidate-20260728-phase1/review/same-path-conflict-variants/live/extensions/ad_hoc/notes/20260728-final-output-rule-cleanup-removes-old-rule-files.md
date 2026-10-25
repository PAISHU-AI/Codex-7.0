# Final output rule cleanup removes old rule files

Date: 2026-07-28

User preference / governed memory update:

- Formal file output now has one unique rule entry: `paishu-content-file-design/references/final-output-rule.md`.
- The qualified legacy details from the old HTML design-source rule, PDF / Word layout rule, PPTX hook, cross-format visual methodology, PPT trio overlay, ADR, and earlier output-format memory notes have been absorbed into the final rule, the document visual contract, and native carrier QA.
- Old rule files must be removed from active readable paths. They must not be read, indexed, recreated, or treated as carrier annexes, implementation details, trigger checklists, or parallel standards for future content generation.
- “Output format by user need” means the requested delivery-file set among HTML, PDF, Word / DOCX, PPTX, XLSX, or combinations such as HTML + PDF, HTML + PDF + DOCX, or HTML + PDF + PPTX. It does not mean a forced single-file output, and it does not mean always generating a full bundle.
- Every formal or near-final file package must keep a design source file. Default design source is HTML. If HTML is requested, it can be both design source and delivery artifact. PDF uses the validated HTML print source. DOCX and PPTX use the design source as visual/semantic source evidence but must be rebuilt natively under their own carrier rules.
- Formal carriers must follow their own rules: HTML for semantic mobile/web reading, PDF from validated print source through local Chrome headless print unless otherwise approved, DOCX with native Word structure and extractable text, and PPTX as an independent editable deck rather than full-page screenshots or HTML layout conversion.
- Theme direction remains dynamic. Guochao, beige consulting, dark technical, publication, classroom, or any other visual skin is selected per brief and must not become a fixed default.
