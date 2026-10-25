# Prepress Gates

## Read when

Read before choosing output resolution, color conversion, delivery format, or declaring an artifact print-ready.

## Contract-first decisions

Ask the print provider for its current job specification. Record each item as `confirmed`, `assumed`, `not_applicable`, or `missing`:

| Area | Required decision |
|---|---|
| Geometry | trim, bleed, safe area, scale, orientation, finishing |
| Imaging | effective PPI by content type, viewing distance, resampling policy |
| Process | press/ink/toner process, substrate, screening method or line screen |
| Color | RGB/CMYK/spot policy, exact ICC/output condition, rendering intent if prescribed |
| Ink | maximum total area coverage, black-generation and rich-black rules |
| PDF/output | accepted format, PDF/X flavor if any, transparency, fonts, overprint, marks |
| Proof | soft proof, contract proof, physical sample, approval owner |

Do not treat a North American SWOP profile as a universal fallback. Do not guess a total-ink ceiling. A printer-supplied device-link or output profile may require a different workflow from a generic CMYK conversion.

## Resolution

- Read [industry-size-resolution-table.md](industry-size-resolution-table.md) for ISO A-series, common poster formats, PPI starting ranges, and custom-size calculation.
- Use **PPI** for raster-image sampling and **DPI** for output-device marking resolution.
- `pixels = physical inches × required effective PPI`.
- Metadata-only changes do not create detail. Resampling creates pixels but cannot recover lost source information by itself.
- 300 PPI is a common close-view target, not a universal mandate. Large-format work may use a lower effective PPI based on viewing distance and process; line art and one-bit content may require much more.
- Judge local reconstruction at 100% for pixel defects and at print size/viewing distance for perceived sharpness.

## Color management

- Preserve and correctly interpret embedded profiles. If a file is untagged, do not assign a profile by guess and call the result correct.
- `Assign Profile` changes interpretation; `Convert to Profile` changes color values to preserve appearance within a target space. They are not interchangeable.
- Perform most reversible reconstruction before final output conversion unless the production contract requires an established CMYK-native workflow.
- Soft-proof with the target output condition and review out-of-gamut colors, shadow separation, neutrals, gradients, and critical brand colors.
- Embed the required profile or PDF output intent. Record conversion settings when they affect reproducibility.
- Validate total area coverage, black composition, overprint, spot plates, and separations using appropriate preflight tools.

## Format

TIFF with lossless compression can suit a flattened raster handoff, but it is not automatically the best final carrier. Prefer an agreed PDF/X workflow when the job includes bleed, trim boxes, vectors, live text, spot colors, overprint, or page geometry that a print PDF should preserve. Keep an editable layered master regardless of derivative format.

## Hard stops

Return `print_ready: no` or `conditional` when a required printer specification, geometry value, official exact asset, font/license, color or ink requirement, proof, preflight result, or fidelity issue remains unresolved.

## Source basis

This guidance follows current Adobe documentation on printed-image resolution, profile assignment versus conversion, soft proofing, and embedded profiles, plus ICC color-management principles. The printer job specification remains the controlling production source.
