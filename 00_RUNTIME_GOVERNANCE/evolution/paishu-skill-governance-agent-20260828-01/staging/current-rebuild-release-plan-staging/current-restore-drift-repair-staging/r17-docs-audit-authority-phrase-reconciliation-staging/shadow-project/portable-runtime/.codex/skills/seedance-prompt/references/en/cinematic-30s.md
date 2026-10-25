# Seedance 2.5 — 20-30s Cinematic Multi-Shot Workflow (English)

> On-demand module. Use when the user provides an idea, theme words, a story/script/novel excerpt, or asks for a polished 20-30 second film, shotlist, or multi-shot Seedance 2.5 prompt. Read `seedance-2-5.md` first.

## Purpose

This mode turns vague creative material into one copy-ready Seedance 2.5 multi-shot prompt plus text-to-image prompts for subject and scene asset images. It is for short cinematic pieces with continuity and rhythm, not every Seedance task.

Use other modules for simple 8-15 second clips, local edits, R2V motion copying, product image animation, beat-sync clips, or narrow prompt repair.

## Output Shape

Deliver four blocks:

```text
[Script Overview]
[Asset Image T2I Prompts]
[Video Prompt]
[Post Voiceover Suggestion] optional
[Length] about N characters, <=4000
```

Inside `[Video Prompt]`, keep one copy-ready prompt block:

```text
Subject: subject1, subject2
Scene: scene name
Sound design: voiceover/speech clear and forward; BGM stays lower than the voice and matches the mood; foley follows actions and transitions; exact subtitles and lyrics are left for post
On-screen text rule: default to no generated Chinese or long text; if text must appear, use icons or 2-4 character short labels only, with no group longer than 4 characters; exact titles and subtitles are left for post
Shot 1 | 0.0-6.0s | ...
Shot 2 | 6.0-9.5s | ...
```

The sound-design line is the default talking-head/commercial-short workflow for this mode: voiceover, sound effects, and low-level BGM may coexist. Use a no-BGM line only when the user explicitly asks for no music, ambience only, or pure visuals. Still avoid repeating sound notes inside every shot; put sound in the global sound-design line, timed voiceover beats, or a post voiceover suggestion.

The on-screen text rule is a hard constraint for this mode: default to no generated Chinese or long text. If text must appear, use icons or 2-4 character short labels only, and no label group may exceed 4 characters. Titles, subtitles, knowledge points, prices, contact details, QR codes, and long card copy belong in post-production.

## 1. Parse and Expand

Classify the input:

- Story/script/novel excerpt: keep the most visual beats and remove unfilmable inner monologue.
- One-line plot: add cause, action progression, turn, and landing.
- Theme words: build a short arc with beginning, development, turn, peak, and ending.
- Product/brand film: turn claims into visible actions, use cases, or emotional changes; do not invent unsupported facts.

Internally define the subject, scene, genre/tone, and rhythm before writing.

## 2. Duration and Shot Count

Default to 20-30 seconds. Use 25-30 seconds for a complete narrative, 20-24 seconds for a simple action. Compress overlong ideas to 30 seconds unless the user explicitly asks for beta long-video structure.

Shot count is the result of story beats plus shot types, not a target chosen first.

| Shot type | Duration | Use |
|---|---:|---|
| Close-up / fast cut | 2-3s | expression turns, hand details, fight/montage peaks |
| Medium / narrative | 3-6s | action progression, relationships, product use |
| Wide / establish / land | 5-7s | setting, scene reset, final stable landing |

A 30-second piece usually lands at 8-14 shots; a 20-second piece usually lands at 6-10 shots.

Anti-chaos-cut rules:

- Cut only for a reason: space, time, viewpoint, information layer, emotional break, or action phase.
- If a push-in, pull-out, tilt, or follow shot can say it in one shot, do not split it.
- Fast cuts should appear as a group, then settle with a longer medium or wide shot.
- Keep long-short rhythm variation.

## 3. Asset Anchors

Asset anchoring is the consistency lock. Fixed subject and scene traits live in the profile and T2I asset prompts. Video shots use only the short asset name plus the delta in that shot.

Subject anchors: age/build/face/hair/outfit/material/signature prop, or product structure/color/material/logo position/key parts.

Scene anchors: place, layout, time, weather, light, color temperature, and repeatable environmental motion.

Give every subject and scene a short name. Use those names in the video prompt header and every shot.

## 4. Asset Image T2I Prompts

Always provide T2I prompts for subjects and scenes before the video prompt.

Subject asset rules:

- Clean solid or white background.
- Only the subject, no narrative scene.
- Clear front, half-body, or full-body view.
- Full anchor description + unified style + quality terms.

Scene asset rules:

- Representative wide view.
- No people and no temporary props.
- Same light, layout, weather, and color as the scene anchor.

## 5. Write Sound Design

Write the global sound plan before the shot bodies. Default to three layers:

- Voiceover/speech: clear and forward, paced with the visual beats.
- BGM: lower than the voice, with mood and texture named, such as light dry humor tech, controlled premium commercial, or warm documentary.
- Foley/SFX: follows actions, popups, clicks, paper/card swipes, transition hits, and ambience; short silence may mark a comic pause.

Keep exact subtitles, lyrics, contact details, QR codes, prices, and long title copy for post-production.

## 6. Write On-Screen Text

Generated Chinese and long model-rendered text are fragile. Unless the user explicitly requires in-frame words, use icons, colors, arrows, glowing nodes, card movement, and blank title space instead.

Any visible text must follow these limits:

- 2-4 characters per group, never more than 4 characters.
- Labels only, not sentences.
- No title walls, subtitle strips, paragraphs, or long card text.
- Do not ask the model to render exact course lines, brand slogans, contact details, QR codes, prices, or complex knowledge points.

For Chinese knowledge-base shorts, useful short labels include:

```text
选题 / 脚本 / 素材 / 复盘 / 回流 / 事实 / 故事 / 判断 / 禁区 / 结构
```

When a shot needs richer meaning, write "icon form," "short-label form," or "blank space for post-production title" instead of giving the model full Chinese text.

## 7. Write Shots as Moving Pictures

Shot bodies should mostly describe what the camera captures and how it moves. Do not write plot purpose or abstract interpretation. Sound is already handled in the global sound-design line; add a per-shot sound note only when it creates a deliberate sound-picture contrast.

Each shot must include:

- Time range; final shot ends exactly at total duration.
- Scene short name if multiple scenes exist.
- Subject short name plus this-shot delta; do not repeat fixed appearance.
- Framing plus camera movement direction and speed.
- Action progression: at least two progression verbs for shots over 3 seconds; one clear action for 2-3 second shots.
- Time-based environmental, lighting, or material change.
- Composition and foreground/background relationship.

Self-check every shot:

```text
strong verb + camera movement + environmental/light dynamic
```

## 8. Character Budget

Keep the whole output under 4000 characters, including asset T2I and video prompt. If over budget, compress repeated style/environment words and merge minor shots first. Do not remove camera movement or action verbs just to save space.

## QA

- Total duration is 20-30 seconds, unless beta long-video was explicitly selected.
- Shot durations add up exactly.
- Shot count follows story rhythm, not average division.
- Subject and scene T2I prompts are included.
- Video prompt keeps the `Subject / Scene / Sound design / On-screen text rule / Shot N` structure.
- Sound design includes voiceover/speech, low-level BGM, and necessary foley unless the user explicitly asks for no music.
- Generated Chinese or long on-screen text is avoided by default; any required label stays within 2-4 characters and never exceeds 4 characters.
- Shot bodies stay picture-led: no plot-purpose notes and no abstract explanation.
- Every shot has a strong verb, camera movement, and environmental/light dynamic.
- Subject/product/scene consistency is locked through asset short names.
- Exact subtitles, prices, QR codes, contact details, and long copy are left for post.
