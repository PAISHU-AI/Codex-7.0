---
name: print-image-reconstruction
description: Audit, plan, and quality-check reconstruction of low-resolution raster artwork for professional print while preserving layout, text accuracy, brand assets, color-management intent, and printer-specific delivery requirements. Use for posters, display boards, signage, packaging-style graphics, and flattened artwork; do not use when an editable vector or layered source can be obtained instead.
---

# Print Image Reconstruction

Turn flattened or undersized artwork into a traceable, editable reconstruction plan and a print-provider-ready delivery package. Treat the supplied artwork as evidence, not as permission to redesign it.

## Start with the production contract

Before changing pixels, collect or explicitly mark as missing:

- final trim size, orientation, viewing distance, and intended print process;
- bleed, safe area, finishing, substrate, and cutting or mounting constraints;
- printer-required file format, effective image PPI, color mode, ICC/output intent, maximum total area coverage, black-generation rules, spot colors, overprint, transparency, and PDF standard;
- highest-quality source plus any editable/vector originals, official logo, fonts, QR code, legal copy, and approved text;
- fidelity policy: exact reproduction, conservative enhancement, or controlled reconstruction;
- required proofs, approvers, and acceptance criteria.

Printer specifications override defaults. Never silently substitute SWOP, 300 PPI, CMYK TIFF, LZW, a rendering intent, or a total-ink limit. If the contract is incomplete, produce a conditional plan and a missing-input list; do not label a file print-ready.

Read [references/prepress-gates.md](references/prepress-gates.md) before defining output specifications or approving delivery. Read [references/industry-size-resolution-table.md](references/industry-size-resolution-table.md) before selecting canvas dimensions or effective PPI. Read [references/reconstruction-workflow.md](references/reconstruction-workflow.md) when the input is a flattened raster that requires local rebuilding.

## Select the operating mode

- First set `size_mode: standard_matrix` or `size_mode: custom_size`.
- **Standard matrix:** select an ISO A-series or common-market trim size, orientation, and confirmed effective PPI from the industry matrix.
- **Custom size:** calculate the canvas from exact physical dimensions, orientation, bleed, and confirmed effective PPI; never guess pixels from the nearest preset.
- **General reconstruction:** use the resulting production contract and job-specific geometry.
- **Layered poster reconstruction:** when the artwork matches the supplied V3-style layered workflow, read [references/layered-poster-workflow.md](references/layered-poster-workflow.md). Apply its normalized region/module geometry to the selected canvas; do not inherit a fixed physical size or fixed pixel canvas.

Do not mix the modes silently. State `mode: general` or `mode: layered_poster` in the reconstruction contract.

The matrix is a calculation and planning aid, not printer approval. Selecting a listed size never makes the job `print_ready: yes` by itself.

## Choose the least destructive route

Use this priority:

1. Re-export from authoritative vector or layered source.
2. Rebuild text, logos, QR codes, rules, frames, and icons as native vector/editable elements while preserving usable raster imagery.
3. Apply conservative resampling and restoration when content must remain visually exact.
4. Use reference-bound local generative reconstruction only for approved pictorial regions whose missing detail cannot be recovered otherwise.
5. Reject or escalate when identity, legal, safety, certification, product, brand, or factual content cannot be reconstructed faithfully.

Do not use generative output for text, logos, QR codes, certification marks, barcodes, legal notices, signatures, or other exact symbols. Do not claim that invented texture is recovered source detail.

## Build a reconstruction contract

Record the source/profile state, selected size family, trim dimensions, target effective PPI, calculated pixel canvas, locked content, permitted changes, region treatments, layer plan, proof/output-profile plan, checks, approvals, assumptions, risks, and stop conditions. Coordinates and effect values belong to the job manifest. Layered-poster mode may seed normalized geometry from its reference, but must calculate final pixels from the current production contract.

Distinguish image PPI from printer DPI. Calculate target pixels from physical size and required effective PPI; changing only resolution metadata does not add image information. Select PPI based on print process, screen ruling, content type, and viewing distance, with the printer requirement taking precedence.

## Preserve editability and evidence

- Keep the original read-only.
- Preserve an editable RGB or source-space master with layers, masks, native text, vectors, placed assets, and non-destructive adjustments.
- Track region boundaries, prompts or restoration settings, source references, transformations, and approvals.
- Keep official assets linked or embedded without generative alteration.
- Create delivery derivatives from the approved master; do not repeatedly round-trip RGB and CMYK.
- Use version names that identify material, size, revision, color/output profile, and status. Do not use ambiguous names such as `final2`.

## Quality gates

Do not approve delivery until all applicable gates pass:

1. **Content fidelity:** copy, dates, numbers, people, products, object counts, hierarchy, and composition match the approved source or change order.
2. **Local reconstruction:** no duplicated anatomy or objects, hallucinated symbols, seams, halos, texture discontinuities, color patches, or oversharpening at the relevant inspection scale.
3. **Typography and exact assets:** text is editable or vector where practical; spelling and factual copy are approved; logos, QR/barcodes, and legal marks come from authoritative sources and remain functional.
4. **Geometry:** trim, bleed, safe area, scaling, effective PPI, and orientation match the production contract.
5. **Color:** source profiles are interpreted correctly; output condition is documented; soft proof and gamut review are completed; profile conversion is distinguished from assignment; total area coverage and black behavior meet printer limits.
6. **Output:** required format or PDF/X flavor, embedded profile/output intent, fonts, transparency, spot colors, overprint, compression, and separations pass preflight.
7. **Proof:** whole-layout review, 100% pixel review where meaningful, print-size review, and a physical/contract proof are completed at the level required by risk.

Automated checks support but do not replace visual review, copy approval, color proofing, barcode/QR verification, or printer preflight.

## Deliver

Return an editable master, exact printer derivative(s), a non-production preview, a reconstruction manifest, a QA/preflight report, and a concise `print_ready` decision: `yes`, `conditional`, or `no`.

Use `conditional` whenever printer specifications, authoritative copy/assets, output profile, total-ink limit, proof, or required preflight evidence is missing.
