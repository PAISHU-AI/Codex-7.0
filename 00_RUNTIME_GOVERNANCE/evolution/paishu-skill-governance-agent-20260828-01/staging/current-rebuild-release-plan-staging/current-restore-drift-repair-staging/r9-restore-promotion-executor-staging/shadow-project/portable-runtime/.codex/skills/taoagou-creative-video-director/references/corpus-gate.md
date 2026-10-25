# Corpus Gate

## Purpose

Decide whether a source may influence creative video generation.

## Labels

### CREATIVE_WORK

Use when a video, image set, or promptable reference contains a transferable creative mechanism:

- camera-facing distance or perspective rule;
- transition engine;
- object/interface/graphic logic;
- transformation structure;
- music-edit map;
- product or fashion visual system;
- proof-frame ending.

Allowed use:

- `COPY_VIDEO_GENERATION`;
- `REPLICA`;
- `PSEUDO_ORIGINAL`;
- `HYBRID`;
- creative mechanism analysis.

### PERSONAL_STYLE_ONLY

Use for wedding, relationship, family, private ceremony, private friends, personal milestones, or any source where the valuable part is private self-presentation rather than public creative machinery.

Allowed use:

- presentation distance;
- tone;
- restraint/playfulness;
- degree of self-disclosure.

Prohibited use:

- hook;
- transition;
- visual metaphor;
- story structure;
- BGM edit map;
- private location/event structure;
- montage mechanism.

`PERSONAL_STYLE_ONLY` never enters `COPY_VIDEO_GENERATION`.

### ASSET_REFERENCE

Use for user-uploaded protagonist images, product images, outfit boards, packaging photos, style boards, or other static references.

Allowed use:

- identity lock;
- product lock;
- outfit/category lock;
- color/material reference;
- scene or graphic reference.

Route effect:

- image-only asset sets trigger `CREATIVE_VIDEO_GENERATION`;
- mixed with video, they become replacement/lock layers inside `COPY_VIDEO_GENERATION`.

### AUDIO_REFERENCE

Use for uploaded audio or sound from a reference video.

Allowed use:

- rhythm density;
- energy curve;
- cue placement;
- mix hierarchy;
- sound-effect layer.

Route effect:

- audio never chooses the route;
- audio-only requests remain `CREATIVE_VIDEO_GENERATION`.

## Fail-Closed Rules

Fail closed and ask for clarification or a creative-work reference when:

- the only source is `PERSONAL_STYLE_ONLY`;
- the user asks to copy private-life mechanisms;
- the request depends on unverified rights to a recognizable IP/brand/real person;
- the source is too ambiguous to separate personal/private material from creative mechanism;
- the user wants exact text/lyrics/captions generated inside the video.

## Route Decision

Use this order:

1. If any uploaded source is a video reference and is not `PERSONAL_STYLE_ONLY`, route to `COPY_VIDEO_GENERATION`.
2. If the user asks for 复制/复刻/照它, use `REPLICA`.
3. If the user asks for 伪原创/参杂复制/机制迁移, use `PSEUDO_ORIGINAL` unless they explicitly specify separate copied/original layers, then use `HYBRID`.
4. If there are only images/text/assets, route to `CREATIVE_VIDEO_GENERATION` with `ORIGINAL`.
5. If there is only audio, route to `CREATIVE_VIDEO_GENERATION`; use audio only as sound reference.
6. If the only source is private-life, route to `NO_GENERATION_ROUTE`.

## Required Output Line

Always include:

```text
语料判定：<label>；进入/不进入 <route>，原因：...
```
