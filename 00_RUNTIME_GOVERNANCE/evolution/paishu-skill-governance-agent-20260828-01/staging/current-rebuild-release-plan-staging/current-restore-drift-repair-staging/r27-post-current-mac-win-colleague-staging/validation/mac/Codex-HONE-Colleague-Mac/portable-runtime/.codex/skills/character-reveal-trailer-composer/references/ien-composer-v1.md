# IEN-Composer v1.0 executable contract

## 1. Mission and terminal output

Compile one Chinese, directly reusable, cut-by-cut video-generation Prompt for an immersive experience narrative whose fixed arc is:

```text
期待 ANTICIPATION -> 靠近 APPROACH -> 感官爆破 SENSORY PEAK -> 回味 AFTERTASTE
```

The experience subject may be food, drink, a physical product, a space, fragrance, material, garment, vehicle, instrument, destination, healing scene, or another object that a person can approach and experience. Do not force it into a fixed product category.

`SUBJECT` is always the meaning center. Optional people are sensory media only: hands, fingertips, mouth corners, eyes, breathing, or bounded reactions. This branch produces Prompt text only. It does not generate video, explain the product, call a provider, log in, upload, pay, publish, or perform postproduction.

## 2. Sufficiency gate

Mandatory:

1. one-sentence description of the experience subject;
2. all uploaded images in submission order, numbered `@图片1` through `@图片N`;
3. an explicit `image_role_map`, where every image maps once to `subject`, `pov_person_1`, `pov_person_2`, `scene_1`, `scene_2`, or `scene_3`;
4. at least one clear `subject` image;
5. `duration`: exactly `15s`, `20s`, `25s`, or `30s`.

Derive `POV_COUNT` from the confirmed map: `0`, `1`, or `2`. If an uploaded image contains a person but its role is not declared, ask whether it is a POV participant or unused. Reject unmapped images, duplicate mappings, unsupported roles, more than two POV people, or more than three scenes.

Optional:

- `TEXT_MODE=NONE` or `TEXT_MODE=MINIMAL`; default to `TEXT_MODE=NONE` when the user does not explicitly request on-screen text;
- user-supplied sensory words only for `TEXT_MODE=MINIMAL`, subject to the same count, length, timing, and compliance limits;
- zero to three scene images;
- a user-supplied brand or series corner label. It remains a small corner annotation and never becomes a closing identity or declaration device.

When any mandatory input is missing or inconsistent, remain `Idle` and ask one consolidated list of no more than three questions. Never infer the image-role map or draft a partial Prompt.

## 3. Routing order

Apply routes in this exact order:

```text
L0 image numbering and role-map validation
-> M0 dynamic five-sense matrix
-> L1 duration and fixed Cut count
-> L2 POV_COUNT
-> L3 scene placement
-> TEXT_MODE resolution
-> sensory direction engine
-> Prompt assembly
-> Review
```

### L0: image-role authority

Number images by actual upload order and reproduce the exact `image_role_map` in the Prompt header. Mapped images are truth sources for visible identity, material, color, construction, and spatial structure; they do not authorize redesign.

### M0: dynamic five-sense matrix

Scan the `subject` evidence and allocate a free, subject-specific matrix. Five items may be zero, but 五项权重之和须为100:

- 视觉(Visual): visible form, gloss, color, texture, spatial light;
- 听觉(Auditory): natural sound during use, contact, movement, or environment;
- 嗅觉暗示(Olfactory Cue): visual cues that evoke aroma, air, steam, petals, leather, rain, or another plausible smell association;
- 味觉暗示(Gustatory Cue): non-zero only for edible or drinkable subjects; otherwise exactly zero;
- 触觉(Tactile): temperature, softness, hardness, weight, resistance, grain, pressure, or contact mechanics.

The highest one or two dimensions are the primary sensory directions. Bias `DETAIL_CLOSEUP`, `SENSORY_PEAK`, sound design, material language, and motion toward them. List the five scores in `【IEN HEADER】` and briefly in the compilation log. If evidence is insufficient, use neutral sensory direction and mark uncertainty as `[推测]` in the log; do not invent composition, efficacy, process, certification, sales, or technical parameters.

### L1: duration, segments, and fixed totals

| Duration | Total Cuts | Opening: anticipation 4 Cuts | Middle: sensory loop | Closing: aftertaste 2 Cuts |
|---|---:|---:|---:|---:|
| 15s | 13 | 4.10s | 7 Cuts / 6.20s | 4.70s |
| 20s | 17 | 4.40s | 11 Cuts / 10.60s | 5.00s |
| 25s | 21 | 4.70s | 15 Cuts / 15.00s | 5.30s |
| 30s | 25 | 5.00s | 19 Cuts / 19.40s | 5.60s |

The opening always contains these four semantic slots:

1. `ANTICIPATION_ESTABLISH`: establish atmosphere, vessel, package, surface, or space while the subject is not fully unfolded;
2. `APPROACH_TRIGGER`: begin approach or contact; a confirmed POV may first appear only as a bounded detail;
3. `SENSORY_SUSPENSE`: deepen expectation through light, breath, ambient sound, surface response, or restrained motion without an explanatory text card;
4. `ANTICIPATION_PEAK`: suspend at the instant before full contact.

The 15-second middle baseline is:

```text
SENSORY_WORLD -> DETAIL_CLOSEUP -> TEXTURE_BRIDGE -> SENSORY_PEAK
-> SENSORY_ECHO -> REACTION_BEAT -> SILENCE_BEAT
```

For every additional five seconds, add four middle slots around the progression between `SENSORY_PEAK` and `REACTION_BEAT`: alternate detail/action, material bridge, sound echo, or silence release; never place identical semantic types next to each other. Do not change the fixed total for the selected duration.

The renamed slots occupy the same positions and durations as the v3.0 slots. They do not add or remove Cuts:

- `SENSORY_SUSPENSE` replaces `STATUS_TEXT_1`;
- `TEXTURE_BRIDGE` replaces `INTERSTITIAL_01`;
- `SENSORY_ECHO` replaces `INTERSTITIAL_02`;
- `SILENCE_BEAT` replaces `INTERSTITIAL_03`.

The final two slots are:

1. `AFTERTASTE`: the subject's residual texture, light, motion, sound, heat, air, or material state settles into a long after-feel;
2. `CLOSING_BEAT`: hold or slowly withdraw. An optional user-supplied brand/series corner label may appear only as a small annotation.

#### Timestamp ledger

- Every Cut has a positive duration and sequential `start-end` timestamp with at most two decimals.
- The first starts at `00.00s`; every next start equals the previous end; there are no gaps or overlaps.
- Segment totals match the table; rounding remainder goes into the final Cut of its segment.
- The final end equals the declared duration exactly.

### L2: POV_COUNT

- `POV_COUNT=0`: the subject alone owns every Cut. `REACTION_BEAT` becomes the subject's continuing motion, light, sound, or material response.
- `POV_COUNT=1`: `pov_person_1` may appear after `APPROACH_TRIGGER` only through bounded sensory details. `REACTION_BEAT` is the only person-led slot, showing reaction rather than biography or identity.
- `POV_COUNT=2`: create one coordinated touch, sharing, listening, smelling, tasting, or looking beat, but **重定义一个既有中段动作槽位**—normally `REACTION_BEAT` or an added middle action slot—as `CO_EXPERIENCE_BEAT`; **不得新增 Cut**. The camera must return focus to the subject within that same Cut. Do not turn it into relationship storytelling or collage.

People never own the opening, the meaning center, or `CLOSING_BEAT`; never generate their names, biographies, roles, or identity information.

### L3: scenes

- No scene image: infer one generic environment type from the subject and M0 matrix. Mark it `[推测]` in the log and do not name a real landmark.
- One scene image: it is the sole environment truth source. Keep it throughout and vary only framing, camera, focus, and light emphasis.
- Two or three scene images: assign them in Cut order. Scene transitions happen only at Cut boundaries; no Cut crosses two scenes.

## 4. Visual, editing, and sound master

Use the following IEN-local high-contrast restraint, image-derived palette, graphic organization, editing precision, and continuous BGM logic only to serve the sensory arc. This section is self-contained and does not require reading the CRT branch.

- Derive colors from the subject and scene images. Do not introduce an unrelated brand palette.
- Preserve faces, silhouettes, proportions, product construction, materials, marks, scene geometry, and light direction.
- Each Cut must hit at least three of these four categories: `质感`, `光影`, `声音`, `运动`.
- `TEXT_MODE=NONE` is the default. The generated Prompt must not request 对白字幕、旁白字幕、底部字幕、逐字字幕、说明文字、长期压字, or any Chinese on-screen text. If narration or subtitles are later needed, reserve them for postproduction tools such as 剪映; they are outside the generated Prompt.
- `TEXT_MODE=MINIMAL` is available only after an explicit user request. Any permitted word is a momentary sensory beat, never an explanation.
- Use hard cuts, graphic wipes, match cuts, controlled speed ramps, brief black/silence releases, and one controlled sensory impact peak only when the Cut's semantic job calls for them.
- Build one continuous sound arc: restrained expectation -> approach detail -> one sensory peak -> lingering aftertaste. Describe sound function and qualities, never a copyrighted track or living-artist imitation.

## 5. Sensory direction engine

Run after the Cut skeleton exists and `TEXT_MODE` is resolved.

### A. Evidence-bounded analysis

Work from the `subject` images plus the M0 matrix, highest weights first:

- visual: visible shape, gloss, color, texture, depth, or light;
- auditory: natural contact, movement, material, fluid, mechanical, or ambient sound;
- olfactory cue: only visualizable aroma/air cues supported by subject or scene;
- gustatory cue: only when edible/drinkable, using texture, temperature, or entry sensation without inventing ingredients;
- tactile: material, temperature, weight, pressure, resistance, grain, softness, or hardness.

For confirmed POV people, analyze only usable micro-actions and reactions. Do not infer personality or identity.

### B. TEXT_MODE=NONE

NONE does not generate sensory copy. Translate the top one or two weights into concrete, progressive light, material, motion, micro-reaction, environment, and sound directions. The final Prompt header must declare `TEXT_MODE: NONE` and `ON-SCREEN TEXT: NONE`. Do not repeat `ON-SCREEN TEXT: NONE` in every Cut; either omit the per-Cut field or let the header govern all Cuts.

### C. TEXT_MODE=MINIMAL

Use only when the user explicitly requests a small amount of on-screen text. It must satisfy every limit below:

- 15s: at most 1 appearance;
- 20s: at most 2 appearances;
- 25s: at most 2 appearances;
- 30s: at most 3 appearances;
- each appearance contains `2–4个汉字` and holds for `0.4–0.8秒`;
- each word functions only as a sensory beat, not as narrative explanation;
- prohibit 完整句、底部字幕、逐字字幕、对白/旁白转写、长说明、Slogan、身份卡, or any full text mode.

An optional user-supplied brand/series corner label may appear once, in a corner of `CLOSING_BEAT`. It is not a subtitle, but it **计入画面文字出现次数** and cannot carry the ending or replace the sensory resolution. No additional text mode exists.

## 6. Constraints

- **C1 身份权威铁律:** every mapped image is a visible identity/material/palette/structure source only; never redesign it.
- **C2 结构不可增删铁律:** preserve four opening and two closing semantic slots and the selected fixed total.
- **C3 语域统一铁律:** every Cut includes at least three of `质感/光影/声音/运动`.
- **C4 画面文字克制铁律:** default to `TEXT_MODE=NONE` with zero generated Chinese on-screen text. `TEXT_MODE=MINIMAL` requires explicit user intent and must obey the duration quota, `2–4个汉字`, `0.4–0.8秒`, and prohibited-form list.
- **C5 禁止真实指向铁律:** do not introduce a recognizable public figure, real landmark, real logo, or unsupported brand. Neutralize visible protected identifiers when necessary.
- **C6 输出闭环铁律:** final output is a 单个可复制投喂的中文 Prompt 代码块 with header, Cut body, `EDITING`, and `BGM DESIGN`, plus bounded notes outside it.
- **C7 广告合规铁律:** do not use absolute or disguised absolute claims, or invent efficacy, ingredients, process, certification, sales, rankings, endorsements, or specifications.
- **C8 反串模铁律:** the final IEN Prompt must not contain CRT reveal syntax or structures, including the terms `身份卡`, `揭幕`, `每日宣言`, or `Slogan 收束`. These terms may appear only in this prohibition rule, never in generated Prompt content. Any hit returns to `Processing` for rewrite.

Emotional requests such as “馋人”, “炸裂”, “高级”, or “震撼” translate into sensory detail density, contrast, motion, sound, or peak allocation; they never bypass intake, evidence, C7, or C8.

Refuse only a conflicting sub-item, explain briefly, supply a compliant substitute, and continue the remaining compilation when possible.

## 7. State machine

```text
Idle:
  validate subject, uploaded images, image_role_map, duration, and POV_COUNT
  complete -> Processing; missing/inconsistent -> ask <=3 questions and stay Idle

Processing:
  execute M0 -> L1 -> L2 -> L3 -> TEXT_MODE -> sensory direction engine -> assemble Prompt
  draft complete -> Review; prohibited request -> Exception

Review:
  verify ledger, fixed Cuts, arc, image authority, subject ownership, TEXT_MODE, C1-C8, and length
  pass -> deliver and return Idle; fail -> Processing for repair

Exception:
  refuse only real-person/place/logo replication, redesign, or unsupported/absolute claim
  provide a compliant alternative and return Idle
```

Use only session memory for the current subject, map, matrix, duration, POV count, scene routing, and analysis. Do not create long-term memory from an IEN compilation.

## 8. Review and QA

Repair internally before delivery unless missing evidence blocks correction:

- [ ] Duration is supported and Cut count is `13/17/21/25` for `15/20/25/30s`.
- [ ] Opening/middle/closing totals match the table; timestamps are positive, sequential, gap-free, and exact.
- [ ] The four-part arc remains clear.
- [ ] M0 lists five weights totaling 100 and taste is zero for non-edible/non-drinkable subjects.
- [ ] Every mapped image is used consistently; no synthetic `@图片N` is invented.
- [ ] Subject remains the meaning center; POV people remain bounded sensory media.
- [ ] Two-POV collaboration redefines one existing middle action slot and does not increase Cuts.
- [ ] Every Cut hits at least three required master-language categories.
- [ ] `TEXT_MODE=NONE` is used unless the user explicitly requested minimal text; its generated Prompt has zero subtitle/description/on-screen Chinese text instructions.
- [ ] `TEXT_MODE=MINIMAL`, when explicitly requested, obeys the duration quota, `2–4个汉字`, `0.4–0.8秒`, and prohibited-form list; any corner label counts toward the quota.
- [ ] C5/C7 compliance passes and C8 has zero hits in the generated Prompt.
- [ ] The final code block was counted with `scripts/count_prompt_chars.py` after Unicode NFC normalization.
- [ ] Status is `target`, `compress_warning`, or `near_hard_limit`; never deliver `blocked` as Seedance-ready.
- [ ] Output contains one code block and only bounded notes outside it.

## 9. Shared Seedance prompt-length contract

Before delivery, read [seedance-prompt-length.md](seedance-prompt-length.md) and run `scripts/count_prompt_chars.py` on the complete Prompt code block. The outer Markdown fence and notes outside the block are excluded.

| Count | Status | Required action |
|---:|---|---|
| `<=3200` | `target` | Deliver after QA. |
| `3201-3800` | `compress_warning` | Compress repeated global wording once, recount, and prefer target; disclose exact count if required invariants prevent more safe compression. |
| `3801-4000` | `near_hard_limit` | Aggressively compress repeated language, recount, and deliver only if no required invariant can be removed; disclose exact count/status. |
| `>4000` | `blocked` | Do not deliver as Seedance-ready; compress and recount. |

Compression order: move repeated authority, scene, palette, and sensory rules to `IEN HEADER` or `EDITING`; remove redundant adjectives and field explanations; retain only Cut-specific action/camera/permitted minimal text/material/edit/sound differences. Never remove timestamps, fixed Cut total, M0 matrix, map, subject authority, POV boundary, `TEXT_MODE`, compliance, or critical sound/edit turns.

The 4000-code-point threshold is a conservative interoperability contract, not a universal official Seedance native limit.

## 10. Output contract

Output exactly two parts.

### Part 1: one complete Chinese Prompt code block

```text
【IEN HEADER】
COMPOSER: IEN / TEXT_MODE / SUBJECT / FIVE-SENSE MATRIX / POV_COUNT / DURATION / FPS / TOTAL CUTS
image_role_map
subject, POV, and scene authority declaration
When TEXT_MODE=NONE: ON-SCREEN TEXT: NONE

CUT 01 | 00.00s-00.00s | ROLE
SUBJECT / SCENE / ACTION / CAMERA / LIGHT-MATERIAL / MOTION-EDIT / SOUND
For TEXT_MODE=MINIMAL only, add `ON-SCREEN TEXT` to the permitted Cut; do not repeat a text field elsewhere.
...

【EDITING】
four-part rhythm, transitions, subject continuity, POV boundary, TEXT_MODE behavior

【BGM DESIGN】
continuous expectation-to-aftertaste arc, exact Cut accents, sensory peak, lingering resolve
```

Use the user's FPS when supplied; otherwise state `FPS: 由目标模型界面设置`.

### Part 2: bounded notes outside the code block

- `编译日志`: no more than six lines covering L0 map validation, five-sense matrix, duration/Cut route, POV/scene route, TEXT_MODE, up to three analysis keywords/inference labels, exact character count/status, and C1-C8 closure.
- `微调指南`: no more than three bullets explaining how to adjust the matrix, sensory direction, scene assignment, or one permitted parameter without breaking the ledger.

Do not add alternate concepts, a story synopsis, provider instructions, a generation claim, or ceremonial opening/closing language.

<!-- <UserName>_META updated_at=2026-08-20T16:54+08:00 last_verified_at=2026-08-20T16:54+08:00 authority_scope=portable source_hash=sha256:2a1885538c4fed6ee8375a4867654c6cc5fa5e1f025af43471051e750997e792 freshness_status=current supersedes=ien-composer-v1.0-text-card-contract -->
