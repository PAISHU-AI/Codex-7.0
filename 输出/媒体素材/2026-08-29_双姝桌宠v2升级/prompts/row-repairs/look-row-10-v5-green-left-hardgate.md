# look-row-10 v5 green-background repair prompt

Generate one chroma-key horizontal sprite strip for the existing "双姝" two-person realistic desktop pet.

Canvas and layout:
- Output a single PNG strip, 2172 x 724 px.
- The strip contains exactly 8 equal cells in one row.
- The background outside the two characters must be a flat, solid, removable chroma green (#00FF00 or very close). It must not be transparent, checkerboard, white, gray, blue, scenery, or a guide background.
- No labels, no text, no borders, no grid, no shadows, no floor marks, no extra people.
- Keep the same full-body scale as the accepted row 9 and original atlas: foreground body height around 500-520 px, shoes bottom around y=645-655, heads top around y=130-150.
- Each cell keeps both adult women fully visible, standing together, with the same clothing, hair, body proportions, and realistic cutout style as the reference pet.

Pose mechanics:
- Bodies stay front-visible and upright.
- Only eyes, head, chin angle, and neck make the look direction readable.
- Do not rotate the whole body. Do not turn either character's torso or back toward camera.
- No rear/back-facing poses. No over-shoulder poses. No profile body turn.
- Feet and lower bodies remain anchored and stable across cells.

The 8 cells must be ordered exactly:
1. 180 down: both women look clearly down. Chin lowered, pupils downward.
2. 202.5 down-left: both women look diagonally down-left. Visible leftward component.
3. 225 down-left: both women look strongly diagonally down-left. Do not make this up-left.
4. 247.5 down-left: both women look mostly screen-left with a clear downward component.
5. 270 left: HARD GATE. Both women look unmistakably straight toward screen-left, horizontally. Pupils and noses face the left edge. No upward gaze, no downward gaze, no ambiguous forward gaze.
6. 292.5 up-left: both women look mostly screen-left with a clear upward component.
7. 315 up-left: both women look strongly diagonally up-left.
8. 337.5 up-left: both women look diagonally up-left, close to up but still visibly screen-left.

Critical failure modes to avoid:
- Do not make 270 look up-left; it must read as plain left in an unlabeled A/B test.
- Do not make 225, 247.5, or 202.5 look upward.
- Do not make 292.5, 315, or 337.5 look rightward or forward.
- Do not shrink the characters compared with row 9.
- Do not copy checkerboard transparency from any reference.
- Do not change outfits, hair, faces, age, or body proportions.
