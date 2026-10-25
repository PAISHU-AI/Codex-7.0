# look-row-10 v6 parallel-left-gaze repair prompt

Generate one chroma-key horizontal sprite strip for the existing "双姝" two-person realistic desktop pet.

Canvas and background:
- Output a single PNG strip, 2172 x 724 px.
- The strip contains exactly 8 equal cells in one row.
- Background outside the two characters must be a flat, solid, removable chroma green (#00FF00 or very close).
- No transparency checkerboard, no white/gray background, no labels, no text, no borders, no grid, no scenery, no shadows, no floor marks, no extra people.

Identity and scale:
- Same two adult women as the reference pet, with the same clothing, hair, body proportions, and realistic cutout style.
- Keep both full bodies visible.
- Keep foreground body height around 500-520 px, shoes bottom around y=645-655, heads top around y=130-150.
- Keep the same body scale as accepted row 9. Do not shrink the characters.

Critical direction mechanics:
- The two women must NOT look at each other in any cell.
- Their gaze lines must be parallel and point to the same global canvas direction in each cell.
- "screen-left" means the left edge of the image from the viewer's perspective, not the character's own left.
- Bodies and shoulders stay front-visible and upright. Heads/eyes/chins can turn strongly; torsos and legs do not rotate.
- No rear/back-facing poses. No over-shoulder poses. No whole-sprite rotation.
- Feet and lower bodies remain anchored and stable across cells.

The 8 cells must be ordered exactly:
1. 180 down: both women look clearly down, parallel downward gaze, chins lowered.
2. 202.5 down-left: both women look diagonally toward the lower-left corner of the canvas, parallel gaze lines.
3. 225 down-left: both women look strongly diagonally down-left, parallel gaze lines. Do not make this up-left.
4. 247.5 down-left: both women look mostly toward screen-left with a visible downward component, parallel gaze lines.
5. 270 left: HARD GATE. Both women look unmistakably straight toward the left edge of the canvas. Their noses and pupils point horizontally left. The left-side woman looks away from her companion toward the left edge. The right-side woman also looks across/through the same leftward direction, not at the left woman. This cell must pass an unlabeled A/B test as screen-left, not ambiguous.
6. 292.5 up-left: both women look mostly toward screen-left with a visible upward component, parallel gaze lines.
7. 315 up-left: both women look strongly diagonally up-left, parallel gaze lines.
8. 337.5 up-left: both women look diagonally up-left, close to up but still visibly toward screen-left.

Critical failure modes to avoid:
- Do not make the women look at each other.
- Do not let one woman look left while the other looks right or forward.
- Do not make the 270-left cell look up-left, down-left, forward, or at the companion.
- Do not make 202.5, 225, or 247.5 look upward.
- Do not make 292.5, 315, or 337.5 look rightward or forward.
- Do not shrink, crop, redesign, or restyle the pet.
