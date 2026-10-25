# Flattened Artwork Reconstruction

## Read when

Read when only a flattened raster is available and the user has approved reconstruction rather than exact pixel preservation.

## Inspect and segment

Inventory dimensions, effective PPI, embedded profile, compression, artifacts, sharpness, noise, gradients, text, logos, codes, faces, products, and repeated motifs. Assign one treatment per region:

- `preserve`: adequate at output conditions;
- `restore`: non-semantic denoise, deblur, resample, repair, or texture work;
- `native_rebuild`: approved text, shapes, lines, and ordinary icons built as editable elements;
- `place_authoritative_asset`: official vector/raster logos, QR/barcodes, certification marks, legal marks, and other exact assets placed without generative alteration; do not redraw or trace them unless separately approved and independently verified;
- `reference_reconstruct`: approved pictorial detail needing controlled generative reconstruction;
- `block`: insufficient authority or fidelity risk.

## Build final geometry

Create the document at final trim plus confirmed bleed. Place the source as a locked reference. Preserve aspect ratio and avoid silent crop or layout drift. Establish guides for trim, bleed, safe area, folds, fixtures, and critical-content zones.

## Restore pictorial regions

- Include overlap and context to maintain identity, pose, perspective, lighting, and adjacency.
- Preserve subject count, placement, style, and recognizable attributes.
- Prohibit text, logos, codes, watermarks, and new decorations.
- Generate or restore near the required region resolution.
- Composite non-destructively with masks, edge-aware tonal matching, and documented transforms.
- Inspect for duplicated anatomy, inconsistent structures, false detail, repetition, seams, halos, and color shifts.

Use joint regions where relational geometry matters. Select feathering, sharpening, and denoising from the actual scale and edge content; never copy fixed values from another poster.

## Rebuild exact elements

Remove old exact elements by reconstructing a continuous background rather than covering them with flat patches. Rebuild approved copy, frames, icons, rules, and exact assets as live text/vector elements at final geometry. Validate copy, facts, font/license, hierarchy, alignment, minimum size, logo rules, and QR/barcode value, quiet zone, contrast, and scan success.

## Proof and derive output

Inspect at whole-layout scale, print-size/viewing-distance scale, and relevant pixel zoom. Compare with an overlay or difference view for unintended movement. Obtain content approval before final color conversion. Create the printer derivative with the confirmed output condition, run preflight, and record readiness.

## Layered poster mapping

The supplied V3 tutorial is evidence for final-geometry construction, pictorial/text separation, local reconstruction with overlap, continuous background repair, non-destructive masks, native text modules, a preserved working master, and explicit QA. Its former single-size pixel contract has been superseded. Read [industry-size-resolution-table.md](industry-size-resolution-table.md) to select the current canvas and [layered-poster-workflow.md](layered-poster-workflow.md) to map regions/modules through normalized geometry.
