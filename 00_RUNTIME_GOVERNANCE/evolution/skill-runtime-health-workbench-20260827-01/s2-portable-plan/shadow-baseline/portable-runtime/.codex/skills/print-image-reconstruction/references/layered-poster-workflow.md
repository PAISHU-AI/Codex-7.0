# Scalable Layered Poster Workflow

## Read when

Read when reconstructing a flattened poster through local pictorial regions, continuous background repair, and native text/design modules. The layout is normalized so it can adapt to any approved canvas.

## Canvas contract

Select a size and effective PPI from the production contract and [industry-size-resolution-table.md](industry-size-resolution-table.md), or calculate a custom canvas. Never select a fixed physical size or pixel canvas merely because the original tutorial used one.

Use normalized coordinates as percentages of trim width and trim height:

```text
x_px = round(x_percent ÷ 100 × canvas_width_px)
y_px = round(y_percent ÷ 100 × canvas_height_px)
w_px = round(width_percent ÷ 100 × canvas_width_px)
h_px = round(height_percent ÷ 100 × canvas_height_px)
```

Recompose rather than proportionally stretch when the new aspect ratio materially differs from the source layout. Choose one explicit path: preserve source aspect ratio with proportional placement/crop, produce an approved re-layout change order, or stop for user confirmation. Keep trim, bleed, and safe-area coordinates distinct.

## Seven-stage process

1. Interpret the source TIFF/profile and create the selected RGB/source-space working master.
2. Split and reference-reconstruct pictorial regions without generating text.
3. Return regions with proportional cover/crop, edge matching, masks, and scale-aware sharpening.
4. Reconstruct continuous text-free background without flat color patches.
5. Build native text/design modules at final geometry and avoid later enlargement.
6. Assemble and inspect at whole-layout, print-size/viewing-distance, and relevant pixel views.
7. Convert a derivative once to the confirmed output condition and run print preflight.

## Normalized pictorial regions

Coordinates use `left%, top%, right%, bottom%` of trim geometry and are starting regions requiring visual confirmation.

| Order | Name | Normalized box |
|---:|---|---|
| 1 | `right_cleanup` | `76.20%, 28.66%, 100.00%, 56.01%` |
| 2 | `boy_body` | `8.47%, 43.64%, 39.51%, 61.87%` |
| 3 | `girl_body` | `56.44%, 43.64%, 85.61%, 62.52%` |
| 4 | `boy_face` | `11.67%, 30.61%, 36.69%, 48.20%` |
| 5 | `girl_face` | `51.74%, 31.26%, 77.14%, 48.85%` |
| 6 | `hands_pair` | `31.98%, 27.35%, 63.03%, 44.94%` |
| 7 | `robot` | `31.98%, 45.59%, 63.03%, 65.78%` |
| 8 | `gifts_left` | `1.88%, 55.36%, 33.87%, 69.04%` |
| 9 | `gifts_center` | `28.22%, 54.71%, 66.79%, 69.04%` |
| 10 | `gifts_right` | `60.21%, 54.06%, 97.84%, 69.04%` |

Treat interacting hands jointly. Generate/restore near the calculated region pixel requirement. Preserve identity, pose, subject count, lighting, object placement, and source style; prohibit text, logos, codes, watermarks, and new decoration.

## Scale-aware compositing

- Start edge-channel correction conservatively; the old tutorial's ±10 RGB-channel bound is evidence, not a universal value.
- Convert old feather values to proportional starting widths or recalculate them for the current subject edge and canvas. Never copy fixed pixel radii across canvas sizes.
- Scale sharpening radius with output pixel density and subject scale; inspect halos/noise rather than copying a fixed radius/amount/threshold.
- Composite order: background cleanup → bodies → faces → hands pair → robot → gifts → cross-region seam review.

## Background repair

Use approximately `0–28.92%` of trim height for the rebuilt top region and `28.92–32.04%` as a starting transition band. Adjust when content or aspect ratio changes. Preserve gradient, circuits, decorations, halftone detail, and natural subject transitions. With text hidden, the background must remain continuous.

## Normalized text/design modules

Coordinates use `x%, y%, width%, height%` of trim geometry.

| Module | Normalized geometry |
|---|---|
| `brand` | `7.62%, 2.21%, 24.46%, 6.77%` |
| `event_header` | `24.84%, 3.39%, 55.32%, 6.77%` |
| `main_title` | `1.88%, 9.38%, 95.58%, 12.24%` |
| `subtitle` | `13.73%, 21.49%, 68.67%, 7.42%` |
| `right_labels` | `79.40%, 29.83%, 19.57%, 22.53%` |
| `main_slogan` | `5.08%, 67.47%, 89.93%, 11.59%` |
| `info_panel` | `5.27%, 79.46%, 89.56%, 17.45%` |

These ratios preserve the source hierarchy only when the aspect ratio remains compatible. Recompose modules for A-series, landscape, narrow, or unusually tall formats rather than distorting typography. Build live text/vectors at final geometry, proofread all facts, and place authoritative exact assets.

## Output and QA

- Keep an editable working master and a separate printer derivative.
- Use the confirmed ICC/output intent, color mode, total-ink limit, format, PDF/X condition if applicable, and proof requirements.
- Validate trim/bleed/safe area, effective PPI, normalized-to-pixel mapping, content fidelity, seams, anatomy, text, logos/codes, color, separations, and viewing-distance quality.
- If the size/PPI contract or aspect-ratio adaptation is unresolved, return `print_ready: conditional`.

## Source-derived operating aids

Recommended layer order remains text modules above gifts/robot/hands/faces/bodies/background, with the source reference locked and hidden at delivery. Keep source, region references, generated/restored assets, text modules, editable master, printer derivative, and QA proofs in separate versioned folders. Use dynamic naming such as `{trim_w}x{trim_h}_{ppi}PPI_{profile}_{revision}` rather than a fixed-size token. Training may progress from size calculation, to one local region, to one text module, to the full workflow.
