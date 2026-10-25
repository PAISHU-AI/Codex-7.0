# BGM and Sound Deconstruction

## Rule

Always deconstruct sound. Do not write a Taoagou-style prompt without a BGM/sound pass.

Never claim track identity, lyrics, artist, license, or exact genre unless independently verified. For user-provided videos, describe only observable or measured sound behavior.

## Output Fields

Use these fields in the final answer:

```text
BGM/sound fingerprint:
- BGM route: BGM_ON | BGM=0 | USER_AUDIO_REFERENCE
- tempo: exact/rough/unknown
- energy curve: low -> lift -> peak -> release
- edit sync map: which visual beats should land on audio accents
- sound layers: music / foley / interface / product / voice
- mix hierarchy: what stays in front
```

## BGM Routes

### BGM_ON

Use for:

- fashion montage;
- product wonderland;
- poster/graphic motion;
- interface world with energetic reveals;
- transformation sequences.

Default mix:

```text
背景音乐节奏清晰、轻快或带电子感，音量低于人声和关键产品音效；每次点击、开门、换装、产品放大、界面弹出都落在重音或短音效上。
```

### BGM=0

Use for:

- ASMR / 沉浸式吃东西;
- unpacking, tasting, skincare, desk work, quiet ritual;
- when product handling sound is more important than montage energy.

Default mix:

```text
BGM=0；保留包装摩擦声、开盖声、倒入声、咀嚼声、呼吸声、布料声、轻微环境声；声音贴近镜头，不能被音乐盖住。
```

### USER_AUDIO_REFERENCE

Use when user uploads audio or asks to follow the sound of an uploaded video/audio.

Do:

- map accents to visible triggers;
- state “only take rhythm/energy/cue density” unless rights are clear;
- keep final prompt from naming the track.

## Local Audio Study Inference

The observed local video set supports these practical rules:

- short product/fashion/interface pieces often need medium-fast cue density;
- a reveal should usually happen at the first energy lift after the hook;
- dense transformation loops work best with 0.5–1.0s visual accents;
- longer narrative or quiet pieces can use sparse cues and foley-first sound;
- snack/ritual videos should prefer `BGM=0` or extremely low ambience.

## Beat Mapping Templates

### 10–15s Fast Creative

```text
0–2s: hook object appears; one light cue
2–5s: trigger action; first beat hit
5–9s: transformation/reveal loop; 2–4 accents
9–12/15s: product or proof frame; music releases
```

### 20–30s Product / Fashion

```text
0–5s: ordinary state and hook
5–10s: trigger and first reveal
10–18s: repeated looks/products/worlds
18–25s: strongest visual escalation
25–30s: clean packshot/look card/proof object
```

### Quiet Fantasy

```text
0–5s: quiet reality; low ambience
5–12s: dream world opens; soft lift
12–22s: fantasy solves or visualizes the feeling
22–30s: return to reality; proof object remains
```

## Interface Sound

Use for phone/UI/software videos:

- click;
- swipe;
- notification;
- shutter;
- loading pulse;
- error beep;
- soft whoosh;
- system crash glitch.

Keep interface sounds short. They should mark triggers, not become noise.

## Product Sound

Use for product videos:

- cap twist;
- bottle squeeze;
- pour;
- box open;
- sachet tear;
- paper receipt print;
- photo ejection;
- fabric rustle;
- footsteps;
- prop collision.

## Avoid

- Do not write “配热门BGM” without rhythm behavior.
- Do not let music cover product or voice.
- Do not generate lyrics or long subtitles in the video.
- Do not use BGM identity as evidence of style.
