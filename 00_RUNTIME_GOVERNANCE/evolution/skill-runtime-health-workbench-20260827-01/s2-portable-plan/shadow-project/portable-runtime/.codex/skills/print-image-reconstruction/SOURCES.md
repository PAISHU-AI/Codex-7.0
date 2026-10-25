# Sources and Derivation

## Primary supplied source

- Title: `V3印刷图片高清重建最佳技术路径_零基础教程(1).md`
- Type: user-supplied tutorial used as review and compilation evidence
- Source length: 720 lines
- SHA-256: `0a7a7c62de9836c1547e83dcc088af1ef94dd589c53786023447c6a0355389ba`
- Runtime dependency: none; the installed Skill is self-contained and does not reference or require the temporary source path
- Rights boundary: source content was supplied for this Skill-compilation task; the original document is not included in the package, and no broader redistribution license is asserted

## Derivation policy

- User override on 2026-08-22: replace the tutorial's single physical/pixel canvas with an industry/common-size matrix, viewing-condition PPI guidance, custom calculation, and scalable normalized geometry.
- The original single-size V3 canvas is superseded by the industry/common-size matrix and custom-size calculator in `references/industry-size-resolution-table.md`.
- Source-derived region/module placement is preserved as normalized geometry in `references/layered-poster-workflow.md`; fixed pixel coordinates and scale-dependent effect values are no longer production defaults.
- General print-production rules are separated into `references/prepress-gates.md` and override case fallbacks only when current printer specifications require it.
- Terminology corrections such as image PPI versus printer DPI are documented rather than silently changing the source case.
- Added professional gates cover bleed, safe area, total area coverage, black generation, spot color, overprint, transparency, fonts, PDF/X, soft proofing, and physical/contract proofing without inventing job-specific values.

## External professional calibration

- Adobe, printed image resolution: <https://helpx.adobe.com/photoshop/desktop/crop-resize-transform/resize-adjust-resolution/printed-image-resolution.html>
- Adobe, print resolution specifications: <https://helpx.adobe.com/ca/photoshop/desktop/crop-resize-transform/resize-adjust-resolution/resolution-specs-for-printing-images.html>
- Adobe, assign versus convert profiles: <https://helpx.adobe.com/photoshop/desktop/adjust-color/color-profiles/change-color-profile-for-documents.html>
- Adobe, color mode conversion and proofing: <https://helpx.adobe.com/uk/photoshop/desktop/adjust-color/color-modes/convert-an-image-to-another-color-mode.html>
- Adobe, embedded profiles: <https://helpx.adobe.com/photoshop/desktop/adjust-color/color-profiles/embed-color-profiles.html>
- International Color Consortium: <https://www.color.org/>
- ISO 216:2007: <https://www.iso.org/standard/36631.html>
