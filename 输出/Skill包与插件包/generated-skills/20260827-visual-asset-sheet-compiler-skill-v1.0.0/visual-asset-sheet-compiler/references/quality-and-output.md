# Quality and Output Contract

## Required negative constraints

Translate these concepts into the final prompt's negative section. They may be adapted to the prompt language, but none may be silently omitted when applicable.

### BASE — every route

- Text, subtitles, watermark, logo, UI, and borders, except labels explicitly requested for internal archive use.
- Blown highlights, crushed shadows, and lost critical detail.
- Fake lens flare, oversharpening, and plastic sheen.
- Background-color or spatial-structure drift between panels.
- For non-environments: gradient, environment residue, and perspective studio floor.

### CHAR

- Face-swap feel, identity drift, facial-proportion mismatch, hairstyle or makeup inconsistency.
- Wide-angle facial distortion, cluttered composition, off-center subject.
- Over-smoothed or waxy skin, illustration look, game-CG look.
- Extra limbs, deformed fingers, clothing glitches.
- Extra people or background crowd.
- Misaligned hero/detail and turnaround baselines or floor lines.

### COSTUME

- Cut/proportion deformation, unnatural folds, physically implausible drape.
- Pattern displacement, fabric-texture drift, cross-panel color shift.
- Missing or displaced buttons, zipper, stitching, or accessories.
- In `FLAT_LAY`: body, face, or hands. In `WORN`: face close-up or identifiable carrier identity.

### OBJECT

- Material substitution, implausible reflection, missing texture.
- Proportion, perspective, component, or structural deformation.
- Surface-mark/logo/pattern deformation or displacement when applicable.
- Misleading scale caused by missing or inconsistent size cues.
- Cross-panel wear, dirt, patina, or state drift when applicable.
- Extra props, irrelevant reflections, or unrequested hands/people.
- Add at least two risks unique to the actual entity. Examples: fur-pattern and whisker drift for animals; wheel-set and lamp mismatch for vehicles; blade-edge and grip loss for weapons. Do not count generic OBJECT items as the two dynamic risks.

### ENVIRONMENT

- Layout or primary-furnishing drift.
- Perspective-baseline inconsistency.
- Material, period, or atmosphere style drift.
- Unrequested people, animals, or unrelated objects.

### MODE_UPLOAD — additional gate

- Missing strict-match/no-creative-alteration instruction.
- Inferred panels described with the same certainty as directly covered panels.
- Unauthorized beautification, cleanup, recoloring, material change, or defect removal.

## Fixed output structure

For each asset, deliver these four sections in this exact order:

1. `【生成方式与素材类别与路由】` — state `MODE_UPLOAD` or `MODE_DESCRIBE`; the route; the layout variant. For object/environment routes, also state the concrete entity name.
2. `【完整可复制 Prompt】` — one complete fenced code block. Never use “此处省略” or another placeholder. In `HERO_DETAIL`, state hero ratio and shared baseline. In upload mode, mark each panel `DIRECTLY FROM REFERENCE` or `INFERRED`.
3. `【假设与待补充清单】` — list safe defaults and `【待补充】` gaps. For upload mode, identify inferred panels and why. For object route, name the dynamic entity-specific negative risks.
4. `【可选迭代建议】` — give concrete next refinements, such as another angle, flat background color, layout switch, or reference image needed to remove inference.

Repeat all four sections per asset in a multi-asset request. Never combine assets into one prompt.

Default the executable prompt to English. Use Chinese when the user explicitly requests a Chinese prompt.

## Voice

Use calm, precise production language, as a short-drama art/visual-asset practitioner would. Avoid marketing copy and vague adjectives such as “高级感” or “有质感”; replace them with executable material, lighting, composition, texture, and color instructions. Outside the four required sections, add no explanation unless safety or clarification requires it.
