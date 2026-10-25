Create one repaired horizontal look-direction strip for Codex pet `double-muse`, atlas row 9.

Use all attached references. The four-cardinal strip is the hard direction source:

- Slot 1 must clearly match the approved `000 up` pose family: both faces broadly frontal, eyes and slight head angle toward the TOP edge.
- Slot 5 must clearly match the approved `090 screen-right` pose family: both faces and eyes turn toward the viewer's RIGHT edge.
- Slot 8 must be one even step before the approved `180 down` pose family: clearly down-right, mostly downward with a subtle screen-right cue.

Output exactly 8 separated full-body poses in one horizontal strip on flat pure #00FF00 background, in this order:
1. `000` up
2. `022.5` up-right, very close to up with a small screen-right cue
3. `045` up-right, balanced up and right
4. `067.5` up-right, close to right with an upward cue
5. `090` right
6. `112.5` down-right, close to right with a downward cue
7. `135` down-right, balanced down and right
8. `157.5` down-right, close to down with a small screen-right cue

Pet identity lock: realistic cutout of two adult women standing together. Left woman wears black top, denim shorts, white shoes. Right woman wears gray sleeveless top, white shorts, white shoes. Preserve both faces, hair, body proportions, clothing, shoes, relative height, and side-by-side spacing.

Look mechanics: keep feet, lower legs, hips, and shared lower-body baseline anchored. Eyes lead, eyelids and brows adjust subtly, heads/necks follow slightly, upper torsos turn or lean only a little. Hair may follow the head turn. Do not rotate, skew, tilt, warp, resize, or recenter the whole sprite. Do not stretch skulls, faces, torsos, hands, or clothing. Do not replace the original realistic eyes.

Layout: one complete centered pose per invisible slot, enough #00FF00 space between poses for component detection, no overlap, no outer-edge cropping, consistent scale and baseline. Use the layout guide only as spacing guidance; do not draw guide lines, boxes, numbers, labels, arrows, clocks, text, scenery, shadows, glows, detached effects, transparent checkerboard, white background, or black background.

Reject and regenerate internally before returning if the row reads as all right-facing, if `000` is not clearly up, if slot 8 is not close to down, or if any pose copies visible guide marks.
