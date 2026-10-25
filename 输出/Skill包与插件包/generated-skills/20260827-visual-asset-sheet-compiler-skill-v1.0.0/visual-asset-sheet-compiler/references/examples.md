# Examples

Use these patterns as structural references, not as fixed wording. Replace all entity-specific facts with the user's verified input and retain every applicable quality constraint.

## Described character, HERO_DETAIL

```text
Generate a single image with a 4-panel asymmetric layout on a shared horizontal baseline, thin uniform gaps between panels, no visible border lines, no text, no labels, no watermark.

LAYOUT PROPORTIONS:
- Panel 1 (hero, leftmost): approximately 38% of total width, full canvas height.
- Panels 2-4: remaining approximately 62%, divided into three equal full-height columns.
- All panels share one exact horizontal ground/eye-level baseline.

IDENTITY — IDENTICAL ACROSS PANELS:
- Female, mid-20s, short bob hairstyle, [五官细节：待补充].
- Cool composed expression, minimal makeup, dark tailored business attire.

PANELS:
- Panel 1: collarbone-up face detail.
- Panel 2: full-body front view.
- Panel 3: full-body 90-degree side view.
- Panel 4: full-body back view.

BACKGROUND — VERBATIM IDENTICAL ACROSS PANELS:
- Flat solid neutral light gray, one uniform color, no gradient, no environment, no perspective studio floor.

LIGHTING:
- Even studio lighting, real skin texture, consistent direction and intensity.

NEGATIVE: text, subtitles, watermark, logo, UI, borders, identity drift, face-swap feel, facial-proportion mismatch, hairstyle inconsistency, makeup inconsistency, wide-angle facial distortion, cluttered composition, over-smoothed skin, waxy skin, illustration style, game-CG style, extra limbs, deformed fingers, clothing glitches, extra people, blown highlights, crushed shadows, fake lens flare, oversharpening, plastic sheen, background drift, gradient background, environment residue, perspective floor, baseline misalignment.
```

Assumptions: facial details remain `【待补充】`; hero ratio defaults to 38%; view order is front/side/back; background defaults to neutral gray.

## Uploaded front-view character reference

```text
Reference: [user-uploaded front-view image]

Generate a single image with a 4-panel asymmetric layout on a shared horizontal baseline, thin uniform gaps between panels, no visible border lines, no text, no labels, no watermark.

IDENTITY — STRICT MATCH TO REFERENCE, NO CREATIVE ALTERATION:
- Match visible face shape, proportions, eyes, nose, lips, skin texture, age appearance, hairstyle, hairline, makeup, and clothing exactly.
- Do not beautify, recolor, restyle, or smooth beyond the reference.

PANELS:
- Panel 1 (DIRECTLY FROM REFERENCE): face close-up using only directly visible identity evidence.
- Panel 2 (DIRECTLY FROM REFERENCE): front view using directly visible identity evidence.
- Panel 3 (INFERRED — angle not directly shown in source image): side view inferred to be consistent with the reference, not independently verified.
- Panel 4 (INFERRED — angle not directly shown in source image): back view inferred to be consistent with the reference, not independently verified.

LAYOUT:
- Hero panel approximately 38% of width; remaining width divided equally across three full-height panels.
- All panels share one exact horizontal ground/eye-level baseline.

BACKGROUND — VERBATIM IDENTICAL ACROSS PANELS:
- Flat solid neutral gray, one uniform color, no gradient, no environment, no perspective studio floor.

NEGATIVE: unauthorized beautification, skin smoothing beyond reference, hair or clothing alteration, identity drift, face-swap feel, facial-proportion mismatch, text, subtitles, watermark, logo, UI, borders, extra limbs, deformed fingers, blown highlights, crushed shadows, fake lens flare, oversharpening, plastic sheen, background drift, gradient background, environment residue, perspective floor, baseline misalignment.
```

Assumptions: panels 3 and 4 are `AI推断补全`; request matching side and back references to remove inference.

## Described animal routed as object

```text
Generate a single image divided into a 2×2 grid, four equal panels separated by thin uniform gaps, no visible border lines, no text, no labels, no watermark.

ENTITY IDENTITY — IDENTICAL ACROSS PANELS:
- Orange shorthair cat, [体型/花纹分布/眼睛颜色：待补充].
- No coat-pattern, color, or body-proportion drift.

PANELS:
- Top-left: front-facing full body, sitting.
- Top-right: 45-degree full body, same posture.
- Bottom-left: side-profile full body.
- Bottom-right: face and fur-texture detail.

BACKGROUND — VERBATIM IDENTICAL ACROSS PANELS:
- Flat solid pure white, one uniform color, no gradient, no environment, no perspective floor.

LIGHTING:
- Even soft lighting with resolved fur texture and natural color.

NEGATIVE: text, subtitles, watermark, logo, UI, borders, material substitution, coat-color shift, body-proportion distortion, perspective error, unnatural pose, extra limbs, deformed paws, eye-color inconsistency, scale inconsistency, extra props, irrelevant reflections, blown highlights, crushed shadows, fake lens flare, oversharpening, plastic sheen, background drift, gradient background, environment residue, perspective floor, fur-pattern drift, whisker distortion.
```

Dynamic object risks: `fur-pattern drift` and `whisker distortion`. Missing pattern, build, and eye-color details remain `【待补充】`.
