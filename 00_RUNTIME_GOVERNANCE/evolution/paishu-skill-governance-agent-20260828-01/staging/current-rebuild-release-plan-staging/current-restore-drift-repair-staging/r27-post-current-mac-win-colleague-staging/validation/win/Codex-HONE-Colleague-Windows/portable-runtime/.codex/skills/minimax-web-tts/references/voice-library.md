# MiniMax Common Voice Library

Read this when `minimax-web-tts` handles a semantic or explicit Mandarin speech request that uses a common <UserName> male, female, or host voice.

Voice ID selection and Voice settings are separate. After resolving an alias in this file, read [voice-settings.md](voice-settings.md) and apply the matching MiniMax `Speed`, `Pitch`, and `Volume` profile before generation.

## Voice IDs

| Alias | Use when the user says | MiniMax voice ID |
|---|---|---|
| `host-male` | 主持人男声, 主持男声, 主播男声, host male, presenter male | `moss_audio_58e89be2-9491-11f1-8b69-8ad3eb5b7ab5` |
| `main-male` | 主要男声, 男声, 默认男声, main male | `Chinese_deep_voiced_male_nv1` |
| `secondary-male` | 次要男声, 备用男声, secondary male | `Chinese (Mandarin)_Reliable_Executive` |
| `main-female` | 主要女声, 女声, 默认女声, main female | `Chinese_wenrounvxing` |
| `secondary-female` | 次要女声, 备用女声, secondary female | `Chinese (Mandarin)_Wise_Women` |

## Selection Rules

- Ordinary defaults are `main-male` and `main-female`; do not use `host-male` as the default male voice.
- `secondary-male` and `secondary-female` are multi-speaker overflow voices, not ordinary defaults.
- If the user does not name a voice and the task calls for a standard male voice, use `main-male`.
- If the user does not name a voice and the task calls for a standard female voice, use `main-female`.
- If the script has clear male and female speaker roles and no custom voice map, use `main-male` for ordinary male roles and `main-female` for ordinary female roles unless the user asks for a different split.
- In multi-speaker mode, assign `main-male` and `main-female` first. Only after both primary voices are already assigned and the script still needs more distinct voices, assign `secondary-male` to an additional male role and `secondary-female` to an additional female role.
- Do not call secondary voices for a one-speaker job, a generic "男声/女声" request, or an unspecified voice request.
- If the user asks for `主持人男声`, `主持男声`, or `主播男声`, use `host-male`.
- If the user only asks for `男声`, use `main-male`.
- If the user only asks for `女声`, use `main-female`.
- If the user asks for `次要`, `备用`, or `secondary`, use the matching secondary voice only when the current job is multi-speaker or the user explicitly assigns that secondary voice to a named role.
- If the script has multiple speakers but the speaker gender/role is unclear, ask for speaker assignment before generation.
- If the script needs more than four common voices, ask for a speaker-to-voice map before generation.
- Use `host-male` only when explicitly requested, or when the current task specifically requires a presenter/host voice and `main-male` is not the right operational fit.
- Preserve the exact ID text, including spaces, capitalization, and parentheses.
- If MiniMax does not expose the requested ID in the current UI, stop before generation and report the unavailable ID. Substitute only after user approval.

## Result Reporting

Include the resolved voice in the result envelope:

```yaml
voice:
  alias: main-male
  id: "Chinese_deep_voiced_male_nv1"
  availability: selected | unavailable | substituted
  substitution_reason: null
```

Also include `voice_settings` from [voice-settings.md](voice-settings.md), especially for `host-male`, whose default `Speed` is `1.35` and must be higher than `1.3`.

<!-- <UserName>_META updated_at=2026-08-10T22:30+08:00 last_verified_at=2026-08-10T22:30+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
