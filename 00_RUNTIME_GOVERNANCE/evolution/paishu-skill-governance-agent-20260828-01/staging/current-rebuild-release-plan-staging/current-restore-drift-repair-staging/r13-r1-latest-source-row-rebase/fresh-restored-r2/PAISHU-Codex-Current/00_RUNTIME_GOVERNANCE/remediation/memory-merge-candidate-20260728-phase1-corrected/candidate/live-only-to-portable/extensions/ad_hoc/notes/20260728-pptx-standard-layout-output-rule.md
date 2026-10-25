# PPTX Standard Layout Output Rule - 2026-07-28

For PAISHU formal or near-final PPT/PPTX output, the unique final output rule must require a native editable presentation deck with a fixed 16:9 default canvas. Default size is 13.333 x 7.5 in, or equivalent 1920 x 1080 design pixels, unless the user explicitly requests another size or the delivery scene requires it.

PPTX/PPT generation must freeze `pptx_layout_specification` before production:

- Five standard page types: cover, table of contents, section divider, body, closing.
- Slide header/footer layer adapted from PDF running-layer discipline, but kept slide-native and outside the body live area.
- Body live area and 5%-7% safe zone.
- Title rules, CJK-complete font rules, font-size ranges, color system, theme skin, editable layers, and all-slide QA.
- PPTX may preserve the theme DNA of HTML/PDF/DOCX packages, but HTML is not a universal slide layout master and PDF long-paragraph density must not be copied into slides.

Carrier selection still follows user need: generate HTML, PDF, Word/DOCX, PPTX/PPT, XLSX, or combinations only when requested or justified by the accepted carrier plan. Formal packages still keep a design source file and each carrier must be generated under its own native layout rules.
