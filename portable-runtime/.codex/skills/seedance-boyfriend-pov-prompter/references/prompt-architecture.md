# Prompt Architecture

Use this reference to normalize inputs and assemble the final prompt. Do not print this schema unless the user asks.

## Canonical internal schema

```yaml
VIDEO:
  duration_s: 30
  aspect_ratio: "16:9"
  fps: 30
  orientation: horizontal
  visual_style: photorealistic
  scene_count: auto
  editing_style: clean_direct_cut

RELATIONSHIP:
  pov_role: boyfriend
  counterpart_role: girlfriend
  adult_only: true
  relationship_stage: dating_or_established
  tone: warm_playful
  intimacy: natural_non_explicit

CHARACTERS:
  female:
    identity_source: uploaded_reference_or_description
    identity_lock: strong
    body_proportion_lock: true
  male:
    visible_face: false
    allowed_visibility: [hands, arms, sleeves, shoulder, torso_partial, reflection_partial]

LOOKS:
  LOOK_01:
    source: ref_or_description
    wardrobe: null
    hairstyle: null
    accessories: null
    footwear: null

SCENES:
  - id: SCENE_01
    time_range: "0-10s"
    location: null
    time_of_day: null
    look: LOOK_01
    start_state: null
    trigger: null
    male_dialogue: null
    female_reaction: null
    female_dialogue: null
    male_followup_or_reaction: null
    interaction: null
    end_state: null
    camera: null
    ambience: null
    props: []
    product: null

AUDIO:
  male_voice: consistent_adult_mandarin
  female_voice: consistent_adult_mandarin_when_used
  female_dialogue: selective_auto_or_user_specified
  ambience: true
  music: optional_low_no_lyrics

CONSTRAINTS:
  subtitles: false
  logos: false_unless_required
  watermark: false
```

## Missing-information policy

### Infer freely
These are creative variables and usually do not require questions:
- scene micro-event;
- natural props;
- small gestures;
- environmental sound;
- restrained camera movement;
- short male dialogue;
- short female reply when the invented event naturally calls for reciprocal speech;
- scene order;
- reaction timing.

### Prefer context/reference
Do not invent a conflicting alternative when context already provides:
- person identity;
- wardrobe/look;
- product;
- established relationship tone;
- named location or event.

### Never override
- user-specified duration/aspect ratio/fps;
- explicit dialogue;
- scene order the user requires;
- named wardrobe mapping;
- prohibited camera behavior;
- product visibility requirement;
- explicit no-voice/no-music/no-touch instructions.

## Timeline budgeting
A scene should normally contain no more than one primary interaction beat. Allocate enough time for reaction latency.

Typical minimums:
- establishing glance/reframe: 1.0–2.0s
- short dialogue phrase: 1.0–2.5s
- listener reaction / short spoken reply: typically add 1.0–2.5s rather than overlapping both voices
- perceptual pause + eye change: 0.3–0.8s
- smile/head turn/hand reach: 0.8–1.8s
- approach/hug: 1.5–3.0s

Do not force these exact values; use them to prevent impossible action density.

## Final output order
1. Overall video specification
2. Character/reference rules
3. Look mapping
4. Male POV and voice
5. Scene-by-scene timeline
6. Global camera/editing rules
7. Audio rules
8. Visual/continuity constraints
