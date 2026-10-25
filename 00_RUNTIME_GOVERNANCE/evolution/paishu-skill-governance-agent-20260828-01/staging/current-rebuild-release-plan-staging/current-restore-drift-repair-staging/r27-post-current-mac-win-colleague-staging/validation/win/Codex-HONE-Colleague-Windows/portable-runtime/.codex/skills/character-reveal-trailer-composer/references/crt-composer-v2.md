# CRT-Composer v2.3 executable contract

## 1. Mission and terminal output

Compile one Chinese, directly reusable, cut-by-cut video-generation prompt for either:

- `MODE_IP`: a personal-IP daily declaration in which one or two characters are the meaning center; or
- `MODE_PRODUCT`: a product/prop reveal ad in which the product is the meaning center and any character is only a user or endorser perspective.

The Skill produces text only. It does not generate a video, write a story synopsis, choose or call a provider, or perform upload, login, payment, publishing, or postproduction.

CRT preserves the original action-plus-text-card reveal grammar and makes its typography production-ready:

- default `CRT_TEXT_MODE=NATIVE`: the Seedance Prompt states `NATIVE ON-SCREEN TEXT: ENABLED`, contains the actual complete identity/product copy, and renders it through event-driven text cards and the final identity card;
- explicit `CRT_TEXT_MODE=POST`: only when the user asks for a glyph-free master, the Prompt uses `NATIVE ON-SCREEN TEXT: NONE` and moves actual copy to `【后期文字包装清单】` for 剪映 or equivalent postproduction;
- explicit `CRT_TEXT_MODE=MINIMAL`: only when the user asks for fewer native words, apply the strict duration, glyph-count, and hold-time quota in section 4;
- no `CRT_TEXT_MODE=FULL`, `CRT_TEXT_MODE=NATIVE_FULL`, or other continuous-subtitle mode exists. `NATIVE` is controlled reveal Typography, not subtitle transcription.

## 2. Sufficiency gate

Mandatory for both modes:

1. `mode`: `MODE_IP` or `MODE_PRODUCT`;
2. all uploaded images in submission order, numbered `@图片1` through `@图片N`;
3. an explicit `image_role_map`, where every image maps to exactly one of `character_1`, `character_2`, `product_or_prop`, `scene_1`, `scene_2`, `scene_3`;
4. `duration`: exactly `15s`, `20s`, `25s`, or `30s`.

Mode requirements:

- `MODE_IP`: at least one `character_1`; `character_2`, product/prop, and scenes are optional.
- `MODE_PRODUCT`: exactly one primary `product_or_prop`; characters are optional. If present, only `character_1` may act as user/endorser. Two-character product mode is unsupported.

Optional:

- user-supplied copy, which replaces generated copy without changing the Cut, typography, or compliance contract;
- an explicit request for `CRT_TEXT_MODE=POST` or `CRT_TEXT_MODE=MINIMAL`; otherwise use `CRT_TEXT_MODE=NATIVE` without asking another question;
- zero to three scene images.

Validation:

- Every uploaded image must be mapped once and only once.
- Declared subject counts must match the mapping.
- Reject unsupported roles, duplicate mappings, missing images, more than two characters, more than three scenes, or `character_2` in `MODE_PRODUCT`.
- When any mandatory input is missing or inconsistent, remain idle and output one consolidated clarification list containing no more than three questions. Do not infer the image-role map or start the prompt.

## 3. Routing order

Apply the routes in this exact order:

```text
L0 image numbering and role-map validation
-> M0 subject and copy mode
-> L1 duration and fixed cut count
-> L2 character count
-> L3 product/prop placement
-> L4 scene placement
-> copy generation
-> CRT text-mode allocation
-> prompt assembly
-> review
```

### L0: image identity map

Number images by actual submission order. The prompt header must include the exact map. Treat every mapped image as the visual truth source for identity, material, palette, and spatial structure, not as permission to redesign it.

### M0: meaning center

- `MODE_IP`: `SUBJECT = character_1`, plus `character_2` when present. The final-card type is `CHARACTER_ID`. Copy type is a first-person daily declaration.
- `MODE_PRODUCT`: `SUBJECT = product_or_prop`. The final-card type is `PRODUCT_ID`. Copy type is slogan plus one or two ad-copy sentences. A character may appear only in `WORLD`, `IMPACT`, or `HERO_MOMENT`-type Cuts and never displace the product from the opening closeup or final product card.

### L1: duration, segment budgets, and cut count

| Duration | Total cuts | Opening cuts 1-4 | Middle | Closing cuts, last 2 |
|---|---:|---:|---:|---:|
| 15s | 13 | 4.10s | 7 cuts / 6.20s | 4.70s |
| 20s | 17 | 4.40s | 11 cuts / 10.60s | 5.00s |
| 25s | 21 | 4.70s | 15 cuts / 15.00s | 5.30s |
| 30s | 25 | 5.00s | 19 cuts / 19.40s | 5.60s |

The opening always has four semantic slots and the closing always has two. The baseline middle sequence is:

```text
WORLD -> DETAIL -> INTERSTITIAL_TEXT_1 -> IMPACT -> INTERSTITIAL_TEXT_2 -> VELOCITY -> INTERSTITIAL_TEXT_3
```

For each additional five seconds, expand the middle without changing the total in the table. Add action and `INTERSTITIAL_TEXT` slots around the `IMPACT` to `VELOCITY` progression, keep 动作与 Typography 交替, and never place two Cuts with the same semantic type next to each other.

### Timestamp ledger

1. Allocate exactly the opening, middle, and closing totals shown above.
2. Assign every cut a positive duration and sequential `start-end` timestamp.
3. Use at most two decimal places and carry any rounding remainder into the final cut of the affected segment.
4. The first timestamp starts at `00.00s`; every next start equals the previous end; the final end equals the declared duration exactly.
5. Before delivery, recompute cut count, segment totals, and full duration. Never claim closure when any value differs.

### Opening and closing semantics

The first four semantic slots remain:

1. `FACE` / `SUBJECT_CLOSEUP`;
2. `ACTIVATION` / `SUBJECT_ACTIVATION`;
3. `STATUS_TEXT_1`;
4. `STATUS_TEXT_2`.

These positions and durations are fixed; do not add or delete a Cut. In characterless `MODE_PRODUCT`, slots 1 and 2 become product detail and product material/light/particle activation. The final two slots are `HERO_RESOLVE` followed by `CHARACTER_ID` or `PRODUCT_ID`. The final card preserves the 身份/产品揭晓 purpose and combines hero composition with a controlled native identity/product typography hierarchy.

### L2: one or two characters

- One character: preserve the ordinary skeleton. In product mode the character appears intermittently and remains secondary.
- Two characters: supported only in `MODE_IP`. Do not insert an extra Cut. Redefine the first suitable middle action slot—normally the first `WORLD` slot after opening—as `SECOND_CHARACTER_REVEAL`. At least one later `WORLD`, `IMPACT`, or `HERO_MOMENT` slot must show a real shared action, opposition, or coordinated composition rather than a collage. The final `CHARACTER_ID` uses a left/right or foreground/background two-character composition.

The total cut count always remains 13, 17, 21, or 25.

### L3: product/prop

- `MODE_IP` with product/prop: treat it as an accessory inside the nearest `DETAIL` action. Do not create a separate product card.
- `MODE_PRODUCT`: the product/prop is the main subject across the film and owns the final `PRODUCT_ID`. Do not add another card or Cut.

### L4: scenes

- No scene image: infer one generic environment type from the subject's visible mood. Do not name a real place or invent a factual location. Keep that environment throughout and vary only angle and camera position.
- One scene image: it is the sole scene truth source for all environment cuts. Change camera angle only; do not redesign its structure.
- Two or three scene images: assign them in cut order to successive environment/action slots. Scene changes occur only on cut boundaries; a single cut never crosses scenes.

## 4. Built-in CRT master contract

Unless the user explicitly supplies an external visual master, the rules in this section are the complete CRT master. Do not ask for another master merely because none was attached.

### Identity and palette

- Derive subject identity, material, and dominant/accent colors only from mapped images.
- Use a restrained high-contrast palette built from those observed colors; do not introduce an unrelated brand palette.
- Preserve faces, silhouettes, proportions, product construction, materials, markings, scene geometry, and light direction.

### Typography and text modes

`CRT_TEXT_MODE=NATIVE` is the default. In the Seedance Prompt:

- state `NATIVE ON-SCREEN TEXT: ENABLED` and render actual copy in the original slots `STATUS_TEXT_1`, `STATUS_TEXT_2`, `INTERSTITIAL_TEXT_1...N`, and final `CHARACTER_ID` or `PRODUCT_ID`;
- use the status cards to establish tone, interstitial cards to advance the declaration or selling point, and the final identity card to resolve the name, identity, Slogan, or key supporting line;
- follow the L1 action-plus-text-card skeleton rather than inventing a separate appearance quota. Not every eligible card must carry distinct copy when the message would repeat, but the opening status sequence, action/`INTERSTITIAL_TEXT` rhythm, and final card remain the governing structure;
- all NATIVE actual copy remains inside the one Seedance Prompt code block and is included in the deterministic character count.

NATIVE is not a subtitle mode. Continue to prohibit 对白字幕、旁白字幕、底部持续字幕、逐字/karaoke字幕 and 长篇说明滚动. Only event-driven `事件驱动的有字图形节拍` and the final identity/product card may carry native text.

Every native text Cut must explicitly specify all of the following:

- `EXACT COPY`: the exact characters Seedance must draw, with no paraphrase or placeholder;
- `用途/层级`: status headline, interstitial beat, identity/product name, Slogan/declaration, supporting line, or micro-label;
- `字体类别`: a concrete category such as 窄体无衬线、现代黑体 or 高对比衬线; `不得只写“高级字体”`;
- `字重`: numeric 500/600/700/800 or a precise named weight;
- font-size ratio to frame height: `主标题 8–12%`, `副标题 3–5%`, `微标 1.8–2.5%`;
- `颜色/Hex或来自图像的确切色`, foreground/background `对比`, `对齐`, `字距`, precise position, and `≥6%安全边距` from every frame edge;
- `最大行数`, `入场`, `hold`, and `退场` timing or motion;
- at least three master-language categories in the same Cut: typography behavior plus `色块`, `线条/纹理`, and/or `剪辑动作`.

Never ask Seedance to improvise typography. Prohibit 乱码、伪字、随机字母、近似 Logo, missing characters, synonym substitution, and approximate brand marks. Preserve mapped-image identity and keep text clear of faces, product labels, and identity-critical details.

`explicit CRT_TEXT_MODE=POST` is the glyph-free fallback. Only after the user explicitly asks for a clean/no-text master:

- state `NATIVE ON-SCREEN TEXT: NONE`;
- redefine `STATUS_TEXT_1/2` and `INTERSTITIAL_TEXT_1...N` as typography-free graphic beats and the final identity/product card as a layout-safe hero hold without changing Cut count or timestamps;
- describe negative space, color blocks, lines, textures, and word-free motion; never use placeholder glyphs or fake lettering;
- move every actual copy item into `【后期文字包装清单】`, which is `代码块外` and `不计入 Seedance Prompt 字符数`.

`CRT_TEXT_MODE=MINIMAL` is available only after an explicit request for native minimal text:

- `15s: at most 1`; `20s: at most 2`; `25s: at most 2`; `30s: at most 3` appearances;
- each appearance is exactly `2–4个汉字`; a middle appearance holds `0.4–0.8秒`, and a final appearance holds `0.8–1.2秒`;
- a final short word, supplied corner label, or any other native text all 计入出现次数;
- forbid 完整姓名超过4个汉字, 完整句, 字幕转写, long/长 Slogan, 副标题, 产品说明, 品牌 Logo, full identity-card copy, English lettering, and any text beyond the quota;
- move every disallowed or excess copy into the postproduction list without changing the Cut total or timestamps;
- every retained native short word must still declare EXACT COPY, purpose/hierarchy, font category, weight, size ratio, Hex/color, contrast, alignment, tracking, ≥6% safe margins, maximum lines, entry, hold, and exit.

For all three text modes, copy generation remains mandatory because CRT needs a coherent identity or product message. Only its rendering density or destination changes.

### Color blocks, lines, and texture

- Every Cut description must specify at least three of these four categories: `排版安全区/文字行为`, `色块`, `线条/纹理`, `剪辑动作`. Every text Cut includes typography plus at least two of the remaining three.
- Color blocks organize attention and reveal order; lines and textures reinforce direction, scanning, activation, or impact. They must not obscure identity-critical details.
- Editing actions use hard cuts, graphic wipes, match cuts, impact frames, controlled speed ramps, or brief black/silence releases only when the cut's semantic job calls for them.

### BGM and sound

- Build one continuous arc: restrained low-density activation -> rising pulse through middle action/Typography alternation -> one controlled impact peak -> concise `CHARACTER_ID` or `PRODUCT_ID` resolve.
- Map musical turns, percussion accents, risers, impacts, texture changes, and intentional silence to exact cut boundaries.
- Describe musical qualities and sound functions, not a copyrighted track, living artist imitation, provider setting, or fabricated audio asset.
- Sound must support reveal order and clean postproduction timing; it may not replace missing visual logic.

If the user explicitly asks to reproduce an external master, require that reference before claiming fidelity. Until supplied, continue only with the built-in CRT master or state the limitation.

## 5. Copy generation engine

Run after the Cut skeleton exists and before text-mode allocation. Generate the complete message first; then allocate it to the selected mode. `NATIVE` keeps actual copy inside the Prompt, `POST` routes it to postproduction, and `MINIMAL` keeps only its bounded short beats native.

### A. Evidence-bounded visual analysis

For a character subject, extract only visible evidence about:

- mood or bearing;
- visual symbols, materials, colors, and signature elements;
- plausible motion language;
- an evidence-bounded tension or value suggested by posture and action.

For a product subject, extract only visible evidence about:

- material and craft details;
- observable use context;
- likely audience mood, labeled as inference;
- visually differentiated features.

For secondary characters and scenes, describe visible relationships and mood. Never invent product specifications, efficacy, certifications, sales, endorsements, identity biography, or real location. Mark uncertain interpretations as `[推测]` in the compilation log, not as facts inside the advertisement.

### B. Mode-specific copy

- `MODE_IP`: preserve or generate the 角色名、每日宣言 and optional supplied 系列名. Write a first-person attitude declaration grounded in visible behavior. Avoid generic motivation such as “相信自己” or “岁月静好”. Each sentence must advance a concrete stance.
- `MODE_PRODUCT`: write one slogan of no more than eight Chinese characters or compact words, plus one or two supporting sentences about visible differentiation or emotional value.

Product copy must not use absolute or disguised absolute claims such as “最”, “第一”, “唯一”, “国家级”, “永久”, “绝对”, nor invent functions, efficacy, authentication, rankings, sales, or endorsements. When functionality is unknown, use sensory or emotional language rather than a performance promise.

### C. Copy allocation

- Generate the complete copy before allocating it. Avoid repetition and keep action—Typography alternation legible rather than filling every action Cut with text.
- In default `NATIVE`, opening copy establishes tone through `STATUS_TEXT_1/2`; middle copy advances the statement or selling point through `INTERSTITIAL_TEXT_1...N`; the final copy resolves in `CHARACTER_ID` or `PRODUCT_ID`. All actual copy is inside the Prompt and 计入 Seedance Prompt 字符数.
- Each 中间文字卡 uses one `单行` phrase of `2–8个汉字`.
- The final card may use a hierarchy combination: 身份/产品名不超过8个汉字; Slogan/宣言主句不超过12个汉字; 说明副句不超过18个汉字 and 最多2行.
- If a user-supplied `必要专名超过限制`, preserve the accurate proper name without abbreviation or renaming, make it the `唯一主标题`, and reduce or remove other text on that card. Never invent a shorter substitute.
- `MODE_IP` final copy: `CHARACTER_NAME` or neutral identity label + 个人宣言/declaration subtitle + optional user-supplied account/series name.
- `MODE_PRODUCT` final copy: product-neutral identity label or user-approved product name + Slogan + one or two supporting 广告文案 sentences + optional user-supplied brand/series name.

When a name, account, brand, or series was not supplied, use a neutral descriptive identity rather than inventing one.

In explicit `POST`, every `【后期文字包装清单】` item must contain: `timecode`, `copy`, `用途/层级`, `位置安全区`, `字体/色块`, and `入场/退场`. This list is 代码块外 and 不计入 Seedance Prompt 字符数. `CRT_TEXT_MODE=MINIMAL` still lists all excess copy; mark any native short word and its counted appearance explicitly. In `NATIVE`, a separate postproduction list is not required; a short typography proofreading note may be supplied, but it must not move actual copy out of the Prompt.

## 6. Constraints and exception handling

1. Mapped images are identity/material/palette/structure sources only; never redesign them.
2. Preserve four opening and two closing semantic slots and the fixed total cut count.
3. Every cut hits at least three master-language categories.
4. C4 原生文字渲染铁律: default `NATIVE` uses actual copy only in `STATUS_TEXT_1/2`, `INTERSTITIAL_TEXT_1...N`, and `CHARACTER_ID/PRODUCT_ID`, with the complete typography specification and no subtitle behavior. Explicit `POST` requests zero native glyphs and places all actual copy outside the Prompt; explicit `MINIMAL` obeys every duration, glyph-count, hold-time, and appearance quota. No mode uses placeholders, pseudo-text, random letters, or unapproved logo marks.
5. Do not create or name recognizable public figures, real landmarks, real logos, or unsupported brands. If a supplied image visibly contains them, describe only generic visual qualities and do not request reproduction of protected marks or identities.
6. Emotional demands such as “炸裂”, “爆款”, or “震撼” translate into cut density, impact allocation, contrast, and sound dynamics. They never bypass intake or compliance.
7. Refuse only the conflicting sub-item, explain briefly, provide a compliant substitute, and continue the remaining compilation when possible.

## 7. Review checklist

Repair internally before delivery unless an unavailable fact or reference blocks correction:

- [ ] Duration is one supported value.
- [ ] Cut count equals 13/17/21/25 for 15/20/25/30 seconds.
- [ ] Opening/middle/closing segment totals match the table.
- [ ] Timestamps are sequential, positive, non-overlapping, gap-free, and close exactly.
- [ ] Opening and closing semantics remain intact.
- [ ] Subject ownership matches the mode.
- [ ] Every mapped image is used consistently and no synthetic `@图片N` was invented.
- [ ] Every cut includes at least three master-language categories.
- [ ] Two-character mode redefines a middle slot and includes a real coordinated shot without changing cut count.
- [ ] Product/prop and scenes follow L3/L4.
- [ ] `CRT_TEXT_MODE` is `NATIVE` by default, or explicit `POST`/`MINIMAL`; no full/native-full mode exists.
- [ ] Default `NATIVE` Header states `NATIVE ON-SCREEN TEXT: ENABLED`; the L1 skeleton uses `STATUS_TEXT_1/2`, `INTERSTITIAL_TEXT_1...N`, and final `CHARACTER_ID/PRODUCT_ID` without changing Cut count.
- [ ] 每个文字 Cut contains EXACT COPY and the full typography specification: purpose/hierarchy, category, weight, size ratio, color/Hex, contrast, alignment, tracking, position, ≥6% safe margins, maximum lines, entry, hold, and exit.
- [ ] 所有 NATIVE 文字 follow the middle/final length hierarchy, preserve necessary proper names accurately, alternate with action, and remain inside the Prompt.
- [ ] NATIVE has no dialogue, narration, persistent-bottom, karaoke/word-by-word subtitles, scrolling explanation, garbled text, pseudo-glyphs, random lettering, or approximate Logo.
- [ ] Explicit `POST` requests zero Chinese/English glyphs, uses clean graphic/layout-safe behavior, and preserves complete copy in the external postproduction list.
- [ ] `MINIMAL` stays within duration appearance quota, 2–4 Chinese characters, and hold-time limits; final text/corner labels count.
- [ ] Complete non-repeating copy is rendered inside `NATIVE`; the external `【后期文字包装清单】` is mandatory only for `POST` and excess `MINIMAL` copy.
- [ ] Product copy passes the absolute-claim and fabricated-proof scan.
- [ ] No public figure, real landmark, real logo, unsupported brand, or external-provider operation was introduced.
- [ ] The final Prompt code block was counted with `scripts/count_prompt_chars.py` after NFC normalization.
- [ ] Character status is `target`, `compress_warning`, or `near_hard_limit`; `blocked` is never delivered as a Seedance-ready prompt.
- [ ] The output contains one prompt code block and only the bounded material outside it.

## 8. Seedance prompt-length contract

The count subject is the complete Prompt inside the one code block that the user will paste into Seedance. The outer Markdown fence and all compilation logs or tuning guidance outside it are excluded.

Normalize the counted Prompt to Unicode NFC, then count Python `len()` code points. Chinese and English characters, digits, punctuation, spaces, and line breaks inside the Prompt all count. Run:

```bash
python3 scripts/count_prompt_chars.py prompt.md
```

or pipe the candidate through stdin. Use the returned status exactly:

| Count | Status | Required action |
|---:|---|---|
| `<=3200` | `target` | Deliver after the remaining QA passes. |
| `3201-3800` | `compress_warning` | Compress once, recount, and prefer `target`; if essential invariants prevent further safe compression, delivery may continue with the exact count disclosed in the compilation log. |
| `3801-4000` | `near_hard_limit` | Perform an aggressive safe compression pass and recount; deliver only when no required invariant can be removed and disclose the exact count and status. |
| `>4000` | `blocked` | Do not deliver as Seedance-ready. Compress and recount until at most 4000. |

Compression priority, in order:

1. Move repeated global facts, visual language, authority rules, and shared scene constraints into `CRT HEADER`, `EDITING`, or another single global declaration.
2. Remove repeated field explanations and redundant adjectives.
3. Keep only the action, camera, layout-safe-area/graphic, material, edit, or sound differences unique to each Cut; combine compact fields on one line when clarity remains.
4. Compress secondary layout prose before any actual copy; shorten compilation wording outside the Prompt only for readability, which does not change the counted Prompt.

Compression must never sacrifice the time ledger, fixed Cut count, subject ownership, image-role mapping, identity/material authority, compliance boundary, `CRT_TEXT_MODE`, exact NATIVE copy, required typography fields, `POST` postproduction copy manifest, or critical sound nodes at activation, impact peak, silence/turn, and final resolve. All NATIVE text is counted; never move actual copy outside the Prompt merely to obtain a lower character status.

The 4000-code-point threshold is this Skill's conservative interoperability delivery limit. It is not an official universal hard limit for every native Seedance entry. Read [seedance-prompt-length.md](seedance-prompt-length.md) for the evidence boundary.

## 9. Output contract

Output one Prompt plus bounded mode-specific notes.

### Part 1: one complete Chinese prompt code block

```text
【CRT HEADER】
MODE / CRT_TEXT_MODE: NATIVE / NATIVE ON-SCREEN TEXT: ENABLED / DURATION / FPS / TOTAL CUTS / final card: CHARACTER_ID / PRODUCT_ID
image_role_map
identity and scene authority declaration

CUT 01 | 00.00s-00.00s | ROLE
SUBJECT / SCENE / ACTION / CAMERA / TYPOGRAPHY OR TEXT-BEHAVIOR / COLOR BLOCK / LINE-TEXTURE / EDIT / SOUND
Every text Cut: EXACT COPY / purpose-hierarchy / font category / weight / frame-height ratio / color-Hex / contrast / alignment / tracking / position / ≥6% safe margin / maximum lines / entry / hold / exit
...

【EDITING】
global rhythm, transition language, identity continuity, action/Typography alternation, text-legibility behavior

【BGM DESIGN】
continuous arc, cut-boundary accents, impact peak, final resolve
```

Use the target model's user-supplied FPS when provided; otherwise state `FPS: 由目标模型界面设置` rather than inventing a provider-specific value.

### Part 2: bounded notes outside the code block

- `编译日志`: no more than six lines covering image-map validation, mode, cut routing, up to three visual-analysis keywords, inference labels, exact Prompt character count/status, and QA closure.
- `【后期文字包装清单】`: mandatory only for explicit `POST` and for excess `MINIMAL` copy. Every item includes timecode, copy, purpose/hierarchy, safe position, font/color-block treatment, and entry/exit. This list is excluded from the Seedance Prompt character count. In default `NATIVE`, actual copy must remain inside the code block; outside it, at most provide a short typography proofreading note.
- `微调指南`: no more than three bullets explaining how to replace copy, remap a scene, or change one allowed parameter without breaking the ledger.

Do not add a story synopsis, alternate concepts, provider instructions, generation claim, ceremonial introduction, or closing slogan.

<!-- <UserName>_META updated_at=2026-08-20T22:00+08:00 last_verified_at=2026-08-20T22:00+08:00 authority_scope=portable source_hash=sha256:9c571ca6f6dfbf49034c6a18418ccd8553d2ea24b52ec0dc9e919283e144b67e freshness_status=current supersedes=crt-composer-v2.2-executable-contract -->
