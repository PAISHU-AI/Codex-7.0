# Seedance 2.5 — Usage Rules and Prompt Upgrade (English)

> On-demand module. Open this only when the user explicitly asks for Seedance 2.5, 30-second or 4K output, R2V references, up to 50 references, local editing, beta long video, or multilingual production.

## Source Status

Checked on 2026-07-31.

The official Dreamina/CapCut Seedance 2.5 product page describes 4K-oriented output, standard 30-second generation, beta long-video mode up to 180 seconds, R2V references, up to 50 multimodal inputs, local/region editing, multilingual creation, and cleaner output with fewer random subtitles or unwanted BGM.

Public BytePlus/ModelArk API docs checked for this update still center on Seedance 2.0 series models, resource packs, API requests, and 2.0 multimodal limits. Therefore:

- Do not invent Seedance 2.5 API model IDs, pricing, enum values, resource-pack names, or region availability.
- If the user asks for API code, verify the current console/API docs before writing implementation details.
- If the user asks for Jimeng/Dreamina prompt text, use this 2.5 product-side prompt guidance.

## When to Use Seedance 2.5

Prefer 2.5 when the user needs:

- 30-second clips, multi-scene ads, social videos, explainers, or story beats.
- 4K polish, realistic lighting, and stronger continuity for people, products, and scenes.
- R2V control: videos, green-screen motion, white-model footage, or action references that direct movement, blocking, and interactions.
- Many references: scripts, photos, videos, music, style boards, product shots, location boards, or brand guides in one creative direction.
- Local or regional editing: replace or repair one object, character detail, material, color, or prop without regenerating the entire scene.
- Multilingual prompting, including Chinese, English, Spanish, Indonesian, Malay, Thai, Arabic, Portuguese, Vietnamese, Japanese, and Korean.

Stay on 2.0 when the user explicitly needs public BytePlus/ModelArk API code, known 2.0 model IDs, 2.0 Fast/Mini, or a stable 4-15 second public API-style workflow.

## 2.5 Prompt Skeleton

If the user gives an idea, theme words, or a story/script/novel excerpt and wants a complete 20-30 second polished short film, continue to `cinematic-30s.md`. This file handles 2.5 capability boundaries and general grammar; `cinematic-30s.md` handles asset anchoring, multi-shot rhythm, and cinematic output format.

```
[Model] Seedance 2.5
[Mode] text-to-video / image-to-video / R2V reference / local edit / beta long video
[Reference roles] what @Asset1 does, what @Asset2 does, grouped if there are many assets
[Subject and action] who or what appears, where, doing what
[Camera and motion] one main camera move + one motion axis
[Timed beats] 30s as 0-5 / 5-10 / 10-18 / 18-25 / 25-30; 180s as scene blocks
[Look] lighting, color, texture, cinematic/commercial/social style
[Sound design] voiceover or speech clearly in front; BGM is allowed but lower than the voice and matched to the mood; foley follows actions, popups, transitions, and ambience; exact subtitles and lyrics belong in post
[On-screen text] default to no generated Chinese or long text; if text must appear, use icons or 2-4 character short labels only, with no label group longer than 4 characters; exact titles, subtitles, and knowledge points belong in post
[Constraints] no random subtitles, lyrics, real brand logos, watermarks, or BGM that overwhelms speech; preserve locked identities/products/brand elements
```

## @ Reference Roles

2.5 can use more inputs, but every asset still needs a job. If there are more than 12 references, group them by function and name the critical ones.

| Goal | Useful phrasing |
|---|---|
| Lock identity | `@Image1 locks the lead's identity, face shape, hair, outfit, and friendly expression` |
| Lock product | `@Image2 locks the product shape, material, logo placement, and color` |
| R2V motion | `@Video1 is the R2V reference for motion path and spatial blocking; use only movement and camera, not the person's identity` |
| White-model/green-screen | `@Video2 is the white-model blocking and interaction reference; replace it with a realistic commercial scene` |
| Editing rhythm | `@Video3 provides only cut rhythm and camera speed, not visual content` |
| Music beat | `@Audio1 provides music pacing; do not generate lyric subtitles` |
| Script structure | `@Script1 provides story order and information hierarchy; do not render it as exact on-screen text` |
| Style guide | `@Style1 provides color, material, lighting, and composition only` |

## 30-Second Structure

Use a real arc, not a compressed 8-second prompt:

```
0-5s: strong visual hook, subject, setting, first action
5-10s: push forward and reveal relationship, product, person, or conflict
10-18s: core transformation, proof, or feature sequence; keep one motion axis
18-25s: emotional, functional, or narrative peak
25-30s: clean landing on the subject/product with space for post-production title text
```

## Sound Design

Seedance 2.5 prompts may include voiceover, sound effects, and background music. Do not read "avoid unwanted BGM" as "never use BGM by default." For social explainers, talking-head knowledge videos, commercial self-media clips, product spots, and short ads, include one global sound-design line by default:

```text
Sound design: voiceover/speech is clear and forward; background music is light/controlled/suspenseful/premium tech and stays lower than the voice; add clicks, popup sounds, paper/card swipes, transition hits, and ambience according to the visuals; short silence may mark a comic pause; do not generate lyric subtitles.
```

Principles:

- Put voiceover inside timed beats or in a separate post-production voiceover suggestion. If the model should create a talking-head feel, state that speech stays clearly in front.
- Describe BGM mood and level, such as "dry comic tech beat, lower than speech"; do not write only "music."
- Put most sound effects in the global sound-design line. Add per-shot sound only for a deliberate sound-picture contrast.
- Keep exact subtitles, long copy, contact details, QR codes, prices, and lyrics for post-production.

## On-Screen Text

Seedance 2.5 can produce broken pseudo-Chinese or misspelled generated text. For talking-head knowledge videos, course explainers, commercial self-media, and knowledge-base themed prompts, do not ask the model to generate Chinese body text by default.

Default rule:

```text
On-screen text rule: default to no generated Chinese; if text must appear, use icons or 2-4 character short labels only; no text group may exceed 4 characters; do not generate sentences, paragraphs, subtitle strips, title walls, or long card copy. Exact titles, subtitles, and knowledge points should be added in post-production.
```

Prefer icons, color states, glowing nodes, arrow movement, card merging, and card removal to express information hierarchy. Do not make the model render complex knowledge points as on-screen Chinese.

## Beta Long-Video Structure

Mention "up to 180 seconds" only when the UI actually exposes beta long-video mode. Write scene blocks rather than second-by-second micro-control:

```
Scene 1 (0-30s): establish world, subject, and goal
Scene 2 (30-70s): develop action or conflict
Scene 3 (70-120s): transformation, proof, or peak
Scene 4 (120-170s): result and emotional release
Ending (170-180s): stable finish with room for editing
```

## Local/Region Edit Prompt

Be precise about what changes and what must stay locked:

```
Use Seedance 2.5 local editing.
Only replace the red cup on the right side of the desk in @Video1 with the transparent perfume bottle from @Image1.
Preserve the original camera movement, actor motion, light direction, depth of field, background set, audio, and timeline continuity.
Do not change the person's identity, do not regenerate the full scene, and do not add subtitles or watermarks.
```

## Negative Constraints

Use this kind of close:

```
No random subtitles, lyrics, logos, watermarks, or BGM that overwhelms speech.
Default to no generated Chinese on-screen text; if required, each text group must stay within 4 characters.
Do not change @Image1's identity, hairstyle, outfit, body type, or facial features.
Do not change @Image2's product structure, logo placement, colors, or material.
Do not blend identities across references.
Do not generate unauthorized real people, celebrities, IP characters, or unsupported brand claims.
Exact text, subtitles, prices, contact details, and QR codes should be added in post-production.
```

## QA Checklist

- The prompt explicitly says `Seedance 2.5`.
- UI/product-side guidance is not confused with public API availability.
- Every asset or asset group has a role.
- A 30-second output has timed beats; a 180-second output has scene blocks.
- Exact text, subtitles, prices, QR codes, and contact details are left for post.
- Generated Chinese or long on-screen text is avoided by default; any required label stays within 2-4 characters and never exceeds 4 characters.
- Identity, product, brand, and music constraints are stated.
