---
name: jason-longform-visual-narrative
description: Create Jason / Nano Banana Pro long-image poster JSON prompts from a single subject image or product, food, or object brief. Use when the user asks for Jason 长图叙事, 长图 JSON, Nano Banana Pro Jason JSON, long image poster prompts, 6-8 scene visual storytelling, bilingual Chinese/English scene copy, brand poster long image structure, or product/food/object visual narrative expansion.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Jason Long-Form Visual Narrative

## Operating Contract

Use this skill to turn one subject into a Jason-compatible long-image poster JSON prompt.

Before generating, read `references/<UserName>_Jason_Longform_Visual_Narrative_Generator_Official.md`. Treat it as the canonical style and schema reference for this skill.

## Input Handling

- If the user provides an image, inspect the subject before writing: category, shape, material, texture, color palette, lighting cues, cultural context, target audience, and likely selling points.
- If the user provides only text and it is specific enough, infer the missing visual details conservatively.
- If the subject is missing or too ambiguous, ask for the product/object/food subject or an image before producing final JSON.
- Do not invent regulated claims, health claims, certifications, prices, or brand facts unless the user provides them.

## Output Rules

- Output a single fenced `json` code block unless the user explicitly asks for explanation.
- The JSON must follow the long-image schema in the reference:
  `project_type`, `global_settings`, `scenes`, `transitions`, and `quality_enforcement`.
- Generate 6-8 scenes; default to 7 scenes unless the user specifies another count.
- Every scene must include complete `visual_description`, `text_elements`, and `technical_specs`.
- Keep visual descriptions in renderer-friendly English where useful; keep user-facing copy bilingual Chinese + English when appropriate.
- Provide real Hex colors for the palette and maintain color, light, typography, and mood continuity across all scenes.
- Include a clear final CTA scene when the output is commercial or poster-like.
- Never leave empty strings, empty objects, `null`, placeholders, comments, or trailing commas in the JSON.

## Scene Logic

Use the standard narrative arc unless the user provides a better structure:

1. `hero_shot` - first-screen impact, strongest subject presentation.
2. `detail_closeup` - texture, water drops, gloss, grain, surface, or craft detail.
3. `deconstructed_view` - ingredients, layers, parts, mechanism, process, or composition.
4. `lifestyle_context` - usage scene, environment, pairing, audience, or daily context.
5. `texture_analysis` - cutaway, cross-section, comparison, or material explanation.
6. `variant_showcase` - flavors, colors, models, options, or contrast set.
7. `call_to_action` - purchase, brand, campaign, collection, or closing memory point.

## Quality Gate

Before final output, verify internally:

- JSON is parseable.
- Scene count is 6-8.
- Each scene has non-empty visual and text content.
- Colors are plausible Hex values and remain consistent.
- Text readability is handled with contrast, placement, and effects.
- Cultural style matches the subject rather than a generic aesthetic.
- CTA is present when appropriate.

Do not reveal private reasoning or the internal checklist. Return only the final JSON prompt unless asked otherwise.
