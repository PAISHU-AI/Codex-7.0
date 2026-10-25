# Double Muse Look Mechanics

Pet: 双姝 / double-muse.

This is a realistic two-person cutout desktop pet. Preserve both adult women as one paired pet: the left woman wears a black top and denim shorts, the right woman wears a gray sleeveless top and white shorts, both wear white shoes, and their relative height, spacing, face identity, hair, clothing, and shared pose relationship must stay consistent.

Natural gaze mechanism:

- Keep the feet, lower legs, hips, and shared lower-body placement anchored to the same baseline.
- Let the eyes lead the gaze, with restrained eyelid and brow participation.
- Let the head and neck follow subtly; the upper torso may turn or lean only a little.
- Keep arms, hands, clothing folds, hair, and the two-person spacing attached and continuous. Hair may follow the head turn slightly.
- Do not rotate, skew, tilt, or warp the whole sprite. Do not stretch skulls, faces, torsos, hands, or props.
- Do not replace the eyes with new round/googly eyes. Preserve the original realistic eye construction.

Cardinal pose families:

- `000 up`: both faces remain broadly frontal; eyes and slight chin/forehead angle look toward the top edge. Heads may tip upward a little, with shoulders stable.
- `090 screen-right`: both faces and eyes turn toward the viewer's right. Nose tips, pupils, and face attention move to the screen-right side of each head center; left/right means image coordinates.
- `180 down`: both faces remain broadly frontal; eyes and chins aim downward with a mild head dip. Bodies and feet stay planted.
- `270 screen-left`: both faces and eyes turn toward the viewer's left. Nose tips, pupils, and face attention move to the screen-left side of each head center.

Motion budget:

- Each 22.5-degree step should move the eyes/head/neck by a small, even amount.
- Near-vertical directions may have subtle horizontal cues, but the ordered loop must remain continuous.
- `157.5` should be one even step before `180`; `337.5` should be one even step before `000`.
- No direction may become a new character, new outfit, different body scale, or a separate pasted pose family.
