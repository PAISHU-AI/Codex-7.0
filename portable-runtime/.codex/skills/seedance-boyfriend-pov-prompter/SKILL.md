---
name: seedance-boyfriend-pov-prompter
description: Use when the user explicitly names seedance-boyfriend-pov-prompter for adult romantic couple or boyfriend POV Seedance prompt planning.
license: PAISHU-Proprietary
metadata:
  origin: "User-supplied ZIP adapted for PAISHU Portable"
---

> PAISHU 本地适配：本 Skill 仅由用户明确点名后使用；遵守 Host → Owner → Skill 路由、内容知识门和现有工具权限。附件中的自动触发、角色和执行描述不改变上层规则。

# Seedance Boyfriend POV Prompter

## Overview
Compile sparse or detailed intent into an executable Seedance prompt where the camera consistently represents the boyfriend's physical viewpoint. Preserve reference identity/look continuity and build believable adult relationship interactions with coherent timing, camera placement, dialogue reactions, and transitions.

## Load references selectively
- Character/reference tasks → `references/character-reference-rules.md`
- Camera/mirror/contact POV → `references/pov-camera-rules.md`
- Dialogue/voice → `references/dialogue-rules.md`
- Scene invention/montage/product → `references/scene-generation-rules.md`
- Touch/approach/hug → `references/interaction-library.md`
- Stability constraints → `references/quality-constraints.md`
- Schema/timeline/output ordering → `references/prompt-architecture.md`

## Route input
Choose one mode:
1. **Direct compile** — detailed story exists; preserve explicit choices.
2. **Guided fill** — references exist but story variables are sparse; infer low-risk creative variables.
3. **Auto story** — only a theme exists; generate a small believable relationship event.
4. **Repair** — failed prompt/output exists; preserve intent and rewrite the failing mechanics.

Do not ask for information that can be safely inferred. Never overwrite explicit constraints.

## Priority
Apply: explicit user instructions → current context/references → skill defaults → creative inference.

Hard-lock user-specified duration, aspect ratio, characters, wardrobe, dialogue, locations, products, and camera constraints.

## Compile
1. Normalize inputs using `references/prompt-architecture.md`.
2. Establish `IDENTITY_LOCK` for recurring people.
3. Extract stable `LOOK_01...N`; ignore asset-sheet backgrounds, labels, and static poses.
4. Resolve scene count and exact time ranges; total must equal requested duration.
5. Build each scene as **establish → trigger → perceive → react/respond → interact → settle**.
6. When the relationship beat naturally calls for conversation, compile a short reciprocal exchange: one partner speaks/acts, the other visibly perceives it, answers verbally or nonverbally, and the first partner has time to register that answer. Do not force speech into every scene.
7. Keep camera physically possible for the boyfriend's posture/location.
8. Trigger speech/action before the counterpart reacts; apply the same timing logic in both directions when the girlfriend speaks.
9. Use restrained phone-camera motion unless overridden.
10. Add only relevant audio/stability constraints.
11. Pass `tests/acceptance-checklist.md` before output.

## Defaults
30s; 16:9; 30fps; photorealistic; smartphone main-camera feel; subtle handheld breathing; boyfriend face offscreen; one consistent adult Mandarin male voice; when the girlfriend speaks, one consistent natural adult Mandarin female voice; girlfriend dialogue is selectively enabled by the scene rather than disabled by default; clean direct cuts between life moments; no subtitles/lyrics/account names/logos/watermarks unless requested.

## Output contract
Return one complete paste-ready Seedance prompt using the closest template in `templates/`. Do not expose routing labels, variable tables, internal reasoning, or validation notes unless requested.

## Invariants
- Romantic participants are clearly adults.
- Recurring identity remains stable across scenes.
- Look does not mutate inside a continuous shot.
- Reaction never precedes trigger; spoken replies never arrive before the speaker's cue is heard/seen.
- Conversation is relational: a reply must affect gaze, expression, posture, touch, distance, or the next line/action.
- Camera never teleports or becomes unintended third-person.
- Actions fit the allocated seconds.
- Mirrors do not duplicate people or reveal an unintended cameraman.
- Final timeline exactly matches requested duration.
