---
name: taoagou-creative-video-director
description: Distill Taoagou-style short-video mechanisms from uploaded reference videos or images, then write Chinese shootable scripts and Seedance 2.5 prompts. Use when the user mentions 陶阿狗君, 陶阿狗, taoagou, 复制视频生成, 伪原创视频, 原创创意视频, Seedance/即梦视频提示词, multi-@素材 references, uploaded protagonist/product/style assets, or wants a creator-style ecommerce/fashion/product/AI-workflow short video. Supports COPY_VIDEO_GENERATION from uploaded videos, PSEUDO_ORIGINAL mechanism transfer, and CREATIVE_VIDEO_GENERATION from image-only/text inputs.
---

# Taoagou Creative Video Director

## Purpose

Convert Taoagou-style creative video patterns into usable scripts and Seedance 2.5 prompts.

This skill is not a generic “pretty video” writer. It must identify the visual mechanism, route the input by modality, deconstruct BGM/sound, assign exact semantic `@` references, and output a prompt that can be pasted into Seedance / 即梦.

## Mandatory Reading

Read these files before drafting:

1. `references/corpus-gate.md`
2. `references/director-principles.md`
3. `references/method-kernel.md`
4. `references/bgm-deconstruction.md`
5. `references/script-to-seedance.md`
6. `references/output-contract.md`

Read `references/source-notes.md` when the user asks why the method works, when revising the skill, or when grounding a new pattern in observed local videos.

Use `scripts/analyze_reference_audio.py` for local video/audio rhythm evidence when a reference video is provided and ffmpeg is available.

## Mandatory Input Modality Router

Decide the route before writing any script.

### COPY_VIDEO_GENERATION

Use when the current request includes at least one uploaded video file, video path, or explicit `@视频` reference that the user wants to learn from, copy, imitate, adapt, or “按帧拆解”.

Default mode:

- `REPLICA` when the user says 复制、复刻、照它、同款、按这个视频来.
- `PSEUDO_ORIGINAL` when the user says 伪原创、参杂复制、学它但换创意、像她但不要一模一样、机制迁移.
- `HYBRID` when the user explicitly asks to copy one layer and originalize another layer.

In COPY_VIDEO_GENERATION, copy only declared mechanism layers:

- camera path and camera distance;
- physical transition engine;
- edit rhythm and beat placement;
- object/portal/interface logic;
- frame geometry and reveal order.

Always replace unauthorized or undesired surface layers:

- original face/body identity;
- private-life context;
- product/brand/IP if not supplied by the user;
- exact dialogue, captions, lyrics, slogans, and scene details;
- any recognizable protected character/IP unless the user supplies rights-cleared assets.

### CREATIVE_VIDEO_GENERATION

Use when the current request contains no uploaded video and is based on images, product photos, character references, text ideas, scripts, or theme words.

Default mode:

- `ORIGINAL`.

Creative generation must use the distilled Taoagou method kernel, not any specific video’s shot-for-shot structure.

### NO_GENERATION_ROUTE

Use when the only source is a private-life/personal video marked `PERSONAL_STYLE_ONLY`, or when required assets/rights are missing and any derived creative mechanism would be unsafe.

Allowed output: explain the blocked layer and ask for a creative-work reference or rights-cleared assets.

## Personal-Life Boundary

If a source video is wedding, relationship, family, private ceremony, personal milestone, private friend interaction, or similar:

- label it `PERSONAL_STYLE_ONLY`;
- extract only public-facing presentation distance, emotional restraint, and personal tone if useful;
- do not extract hook, visual metaphor, transition, BGM edit map, story structure, or montage as a creative kernel.

## Reference Cardinality Lock And Semantic @ Alias Rule

For Seedance output, every uploaded asset must be represented by exactly one unique semantic `@` alias.

Rules:

- If the user uploads N assets, final Seedance prompt must contain exactly N unique semantic `@` asset aliases.
- Do not create extra synthetic `@` placeholders.
- Do not omit an uploaded asset.
- Raw upload names such as `@图片1`, `@视频1`, `@音频1` are allowed only in the mapping table, not as the final prompt’s active references.
- Identify protagonist/person references as `@主角`; multiple protagonists become `@主角1`, `@主角2`.
- Identify product, outfit, SKU, package, accessory-for-sale, or commercial object references as `@产品`; multiple products become `@产品1`, `@产品2`.
- Identify other references as `@素材`; multiple other references become `@素材1`, `@素材2`.
- Uploaded videos used as motion/style references are semantic `@素材` references.
- Uploaded audio used as rhythm/sound reference is semantic `@素材`; audio never chooses the route.

Example:

```text
原始上传 -> 语义@
@图片1 -> @主角：锁定人物身份
@图片2 -> @产品1：黑色通勤穿搭
@图片3 -> @产品2：白色休闲穿搭
@视频1 -> @素材1：只取鱼眼推拉与伸手抓物机制
@音频1 -> @素材2：只取节拍密度与重音位置
```

Final prompt may mention only `@主角`, `@产品1`, `@产品2`, `@素材1`, `@素材2`.

## Mode Definitions

### REPLICA

Use for authorized copy tasks. Preserve the reference video’s timing grammar and mechanism order. Replace identity, product, setting, text, brand, and any private or protected material unless supplied and rights-cleared.

### PSEUDO_ORIGINAL

Use for “伪原创/机制迁移”. Preserve the hidden mechanism family, but change surface execution enough that the new video has a new premise and visual payoff.

Minimum transformation:

- new subject/product;
- new narrative reason;
- new visual container or environment;
- new prop/transition object;
- new ending proof or reversal;
- no shot-for-shot recreation unless the user explicitly owns the source.

### ORIGINAL

Use Taoagou’s observed method as a design grammar only. Invent a fresh visual law, transition engine, action sequence, and ending.

### HYBRID

Use only when the user declares which layer to copy and which layer to invent. State both layers explicitly.

## Director Principle Gate

Before writing or finalizing any script, apply `references/director-principles.md`.

Minimum pass:

- every shot must justify what the viewer experiences;
- emotional impact comes before background explanation;
- performance, physical action, and edit timing must carry the effect;
- constraints from available assets, duration, and `@` references must shape the idea;
- the final prompt must separate camera storytelling, edit magic, and post-production text.

If a shot exists only because it “looks cool”, rewrite or remove it.

## Core Workflow

1. Identify input modality and route.
2. Classify every source as `CREATIVE_WORK`, `PERSONAL_STYLE_ONLY`, `ASSET_REFERENCE`, or `AUDIO_REFERENCE`.
3. Build the semantic `@` registry with exact cardinality.
4. Run the director principle gate.
5. Extract or choose one governing visual law.
6. Select one mechanism family from `method-kernel.md`.
7. Deconstruct BGM/sound with `bgm-deconstruction.md`; decide whether `BGM=0`.
8. Write a timed Chinese script with visible actions, not abstract adjectives.
9. Convert it to Seedance 2.5 with `script-to-seedance.md`.
10. Apply the `output-contract.md` QA checklist.

## Observed Taoagou Mechanism Families

Use one primary family per clip; do not stack three unrelated gimmicks in one prompt.

- interface becomes world: phone UI, chat, camera app, system crash, software panels, AI workbench;
- object portal/mask: bottle silhouette, photo paper, receipt, boarding pass, ticket, package, door, wardrobe, box;
- fish-eye scale lab: top-down/ultra-wide lens, foreground hand/object giant, character miniature, push-pull breathing;
- poster/graphic world: typography, arrows, traffic lights, barcode, measurement lines, icons, spec cards;
- transformation stage: wardrobe/door/box/occlusion causes outfit, product, makeup, role, or world change;
- product wonderland: product ingredients, packaging colors, SKU shapes, props, and floating objects become the scene;
- lookbook/manual: full-body orthographic views, color swatches, outfit cards, numbered looks, practical catalog logic;
- quiet emotional fantasy: realistic life problem enters dream/TV/moon/cloud world, then returns to a proof object.

## Avoid

- Do not write “陶阿狗君风格” as the only instruction.
- Do not treat private-life videos as creative mechanism sources.
- Do not assign more or fewer semantic `@` aliases than uploaded assets.
- Do not invent unuploaded `@主角`, `@产品`, or `@素材`.
- Do not copy protected IP characters, brand logos, exact captions, lyrics, or private events unless supplied and rights-cleared.
- Do not rely on generated Chinese frame text; precise titles, subtitles, prices, claims, QR codes, and captions belong in post-production.
- Do not let BGM override voice/product sound unless the chosen format is an MV/fashion montage.

## Output

Follow `references/output-contract.md`. The final user-facing answer must include:

1. route and mode;
2. source/corpus decision;
3. semantic `@` registry;
4. visual mechanism fingerprint;
5. BGM/sound fingerprint;
6. timed script;
7. Seedance 2.5 prompt;
8. post-production notes;
9. QA flags.
