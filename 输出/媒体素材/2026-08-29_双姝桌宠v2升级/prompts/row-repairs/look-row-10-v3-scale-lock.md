Create one repaired horizontal look-direction strip for Codex pet `double-muse`, atlas row 10.

This repair fixes a hard scale failure. Match the attached `look-row-9` source strip scale, not the smaller failed row. The generated source image should have the same practical crop scale as row 9:

- Whole paired body foreground height in each of the 8 slots: about 500-520 px on the 724 px-tall source canvas.
- Top of hair: around y=130-150.
- Bottom of shoes: around y=645-655.
- Paired body width: about 195-215 px per pose group.
- Do not make the figures small, distant, or surrounded by extra empty green space.

Important direction correction: this is NOT a turntable body rotation. Do not show rear views, backs, or full-body side/back rotation. All eight poses must keep both women as front-visible realistic cutout characters. Express "down", "left", and "up-left" through eyes, eyelids, eyebrows, chin/head angle, neck, and restrained upper-torso follow-through only.

Use the attached references:

- `decoded/look-row-9.png` locks the source-canvas scale, vertical placement, body height, baseline, and first half of the loop.
- `canonical-base.png` locks the two-person identity and front-visible body construction.
- `look-anchors-approved.png` locks the four cardinal meanings.
- `contact-sheet.png` locks the original pet style, proportions, and standard rows.
- The layout guide is only invisible spacing guidance; never draw guide marks.

Output exactly 8 separated full-body poses in one horizontal strip on a flat pure #00FF00 background, in this order:
1. `180` down: both faces visible and broadly frontal, eyes and chins aim down. Match row 9 scale and baseline. Not a back view.
2. `202.5` down-left: mostly downward with a small screen-left eye/head cue, front-visible bodies.
3. `225` down-left: balanced down and screen-left, faces still visible.
4. `247.5` down-left: close to screen-left with a downward cue, faces visible.
5. `270` screen-left: match the approved 270 cardinal family; both faces and eyes turn toward the viewer's LEFT edge. Side profile is acceptable, back view is forbidden.
6. `292.5` up-left: close to screen-left with an upward cue.
7. `315` up-left: balanced up and screen-left.
8. `337.5` up-left: nearly up-facing, with only a subtle screen-left cue, ready to flow into row 9 slot 1 `000 up`.

Pet identity lock: realistic cutout of two adult women standing together. Left woman wears black top, denim shorts, white shoes. Right woman wears gray sleeveless top, white shorts, white shoes. Preserve both faces, hair, body proportions, clothing, shoes, relative height, and side-by-side spacing.

Look mechanics: feet, lower legs, hips, and shared lower-body baseline stay anchored. Eyes lead; eyelids and brows adjust subtly; heads and necks follow slightly; upper torsos turn or lean only a little. Hair may follow the head turn. Keep arms, hands, clothing folds, and two-person spacing attached and continuous.

Forbidden: small/distant scale, rear view, back-facing bodies, whole-sprite rotation, whole-cell rotation, skew, tilt, warping, changing outfits, changing faces, replacing the eyes, new round/googly eyes, pasted labels, arrows, clocks, text, guide marks, boxes, shadows, scenery, glows, transparent checkerboard, white background, black background, detached effects, or #00FF00 inside the pet.

Layout: one complete centered pose per invisible slot, enough green space between poses for component detection, no overlap, no outer-edge cropping, consistent row 9 scale and baseline. Reject internally before returning if the body height is far below row 9, if slot 1 is a back view, if slot 5 is not screen-left, if slot 8 does not approach up-left, or if any pose copies visible guide marks.
