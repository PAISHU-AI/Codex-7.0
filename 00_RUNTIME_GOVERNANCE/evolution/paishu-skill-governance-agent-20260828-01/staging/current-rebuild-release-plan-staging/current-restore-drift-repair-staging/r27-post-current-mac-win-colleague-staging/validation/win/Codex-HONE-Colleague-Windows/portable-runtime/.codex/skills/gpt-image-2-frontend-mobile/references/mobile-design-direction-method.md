# Mobile Design Direction Method

Read When: a mobile image job needs a coherent multi-screen series rather than a single isolated screen.

Owner: `gpt-image-2-frontend-mobile`.

Validation: `python3 scripts/validate_pai_zong_nb_full_intake.py` and `python3 scripts/validate_gpt_image_2_skill_system.py --run-tests`.

## Intake contract

Freeze these fields before compiling any image job:

- platform mode: iOS-native, Android-native, or deliberately neutral cross-platform;
- device/frame policy, orientation, safe-area and system-region assumptions;
- complete screen inventory, state inventory, and the logical transition between screens;
- exact UI copy and glyph ledger, including text that must not be invented;
- visual goal, audience, category, reference constraints, and forbidden motifs;
- whether a presentation board, device mockup, or clean full-screen reference is required.

If the brief cannot establish a plausible flow, return a clarification packet. Do not
invent missing product logic just to make a polished board.

## Screen-series method

1. Build the app bible first: layout grid, type hierarchy, spacing/density, palette,
   surfaces, icon family, imagery, signature components, and motion implication.
2. Generate enough complete screens to prove the requested flow. A board is an overview,
   not a source for cropping fake individual screens.
3. Keep navigation, system regions, component identity, color logic, and state changes
   consistent. Vary hierarchy and composition only where the user task changes.
4. Make the first screen focused: one dominant task, clear entry point, plausible touch
   targets, no decorative dashboard clutter, and no text placed across unsafe regions.
5. For every screen, record `screen_id`, purpose, preceding/following state, exact copy,
   required controls, image role, and consistency dependencies.

## Variation engine

Choose and record one value for each axis instead of relying on generic adjectives:

| Axis | Example choices |
|---|---|
| theme paradigm | editorial, utility, immersive, playful, calm, premium |
| typography character | compact grotesk, humanist, serif-led, display-led |
| structure bias | list, card, full-bleed, split, timeline, map, canvas |
| image direction | documentary, product macro, abstract material, illustration |
| surface treatment | flat, paper, glass used sparingly, soft material, high contrast |
| palette logic | restrained neutral, category signal, dark luminous, warm tactile |
| signature components | one to three reusable components, not a random collection |
| decorative assets | bounded motifs that support the task rather than cover the UI |
| motion implication | transition, depth, continuity, or progress cues only |

Reject combinations that produce illegible copy, implausible touch behavior, or competing
focal points. “Creative” is not permission to sacrifice the product task.

## Category bias

- Fintech: trust, legibility, state certainty, restrained data density.
- Health and fitness: progress, body-safe imagery, readable status, non-judgmental cues.
- Productivity: action priority, clear states, keyboard/shortcut realism where relevant.
- Social: identity and conversation hierarchy without fake engagement claims.
- Commerce: product focus, price/variant clarity, credible checkout progression.
- Wellness/lifestyle: calm rhythm and tactile imagery without hiding core controls.

These are priors, not templates. The approved product brief wins.

## Regeneration rule

Regeneration must name the failed variable: glyph accuracy, screen completeness, flow,
navigation, platform convention, hierarchy, composition, density, or consistency. Preserve
the accepted app bible and unaffected screens; do not randomize the entire system.

## QA scorecard

Require evidence for platform plausibility, full-screen completeness, logical flow, safe
areas, navigation consistency, touch plausibility, exact glyphs, readability, hierarchy,
visual distinctiveness, cross-screen identity, and absence of common image-model artifacts.
The vertical only compiles and evaluates `paihang-image-job/v1`;
`gpt-image-2-visual-engine` remains the sole GPT-Image-2 executor.

## Provenance note

This is a clean-room <UserName> method absorption from the user-owned source asset
`imagegen-frontend-mobile`. No alternate model, provider, code-rendered fallback, or direct
image invocation was retained.

## Final evaluation binding

Accept only when the current registry remains single-owner, all protected execution-path
metrics remain unchanged, the screen-series scorecard passes, and the source snapshot hash
is unchanged. Evidence status is `observed` only for local structure/tests; generation
quality remains `planned` until an authorized image task supplies a result packet.
