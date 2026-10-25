# Seedance Boyfriend POV Prompter

Production-oriented Agent Skill for generating variable boyfriend-POV Seedance video prompts from themes, reference images, character sheets, wardrobe assets, scene ideas, dialogue, or existing failed prompts.

## What stays fixed
The skill preserves the *grammar* of boyfriend POV rather than any example story:
- camera equals boyfriend viewpoint;
- reference identity and look continuity;
- bidirectional speech/action → perception → emotional reaction/reply → reciprocal acknowledgment → interaction timing;
- physically plausible first-person camera placement;
- natural couple micro-interactions;
- timeline and shot continuity checks.

## What is variable
Duration, aspect ratio, scene count, locations, outfits, dialogue, props, products, emotional tone, interaction intensity, camera movement, audio design, and ending beat.

## Installation
Copy the entire `seedance-boyfriend-pov-prompter` directory into the skill directory recognized by your Agent runtime. Keep relative folders intact because `SKILL.md` references supporting files.

## Recommended invocation examples
- “用这个角色参考图做一个25秒雨夜便利店男友视角 Seedance 视频。”
- “把这份30秒三场景脚本编译成男友第一人称 Seedance 提示词。”
- “这个电梯镜面视频总是多出一个摄影师，按男友视角规则修复 Prompt。”
- “用图1人物、图2服装、图3产品，做15秒情侣居家产品植入。”

## Package layout
- `SKILL.md` — routing, defaults, compilation rules, output contract
- `references/` — specialized rules loaded only when needed
- `templates/` — single-scene and multi-scene output skeletons
- `tests/` — acceptance checklist, pressure tests, package validator
- `examples/` — compact reference outputs demonstrating variable behavior

## Version
See `VERSION` and `CHANGELOG.md`.
