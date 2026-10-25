# MiniMax Common Voice Settings

Read this after resolving a common <UserName> voice alias and before pressing Generate in the MiniMax web UI.

## Purpose

Voice ID selection decides which MiniMax voice to use. This file decides how to set visible Voice controls such as `Speed`, `Pitch`, and `Volume` for <UserName> common voices.

Only claim a setting was applied when the current MiniMax UI exposes that control and the selected value is visible or otherwise confirmable.

## Settings Profiles

| Alias | Speed | Pitch | Volume | Notes |
|---|---:|---|---|---|
| `host-male` | `1.35` | keep default/current | keep default/current | Must be higher than `1.3`; if the UI exposes only stepped values, choose the nearest available value above `1.3`. |
| `main-male` | keep default/current | keep default/current | keep default/current | <UserName> ordinary default male voice has no forced speed profile yet. |
| `main-female` | keep default/current | keep default/current | keep default/current | <UserName> ordinary default female voice has no forced speed profile yet. |
| `secondary-male` | keep default/current | keep default/current | keep default/current | Multi-speaker overflow voice; apply only after the voice is actually assigned. |
| `secondary-female` | keep default/current | keep default/current | keep default/current | Multi-speaker overflow voice; apply only after the voice is actually assigned. |

## Precedence

1. User-explicit settings in the current task.
2. <UserName> profile settings in this file.
3. Script brief settings such as faster host intro, slower explainer, lower energy, or stronger clarity, only when they do not conflict with the above.
4. MiniMax default/current values.

Do not override an explicit user setting unless it is impossible in the UI, outside provider limits, or blocked by the skill's safety gates.

## Execution Rules

- Apply settings after selecting the voice and before pressing Generate.
- In multi-speaker or multi-clip jobs, apply the profile separately for each assigned voice or clip.
- For `host-male`, do not silently leave `Speed` at `1.0` when the UI exposes a speed control.
- If the UI exposes a slider rather than direct numeric input, set the nearest visible/available value above `1.3` for `host-male`; prefer `1.35` when possible.
- If a profile says `keep default/current`, do not change that control unless the user asks for it or the script brief clearly requires the adjustment.
- If a setting cannot be found, set, or confirmed, continue only when that limitation is acceptable for the task and report it in `voice_settings`.

## Result Reporting

Include settings in the result envelope:

```yaml
voice_settings:
  profile: host-male
  speed: 1.35
  pitch: default-current
  volume: default-current
  limitations: []
```

If a control is not available:

```yaml
voice_settings:
  profile: host-male
  speed: unavailable-unconfirmed
  pitch: default-current
  volume: default-current
  limitations:
    - "MiniMax UI did not expose a confirmable Speed control in this session."
```

<!-- <UserName>_META updated_at=2026-08-10T22:30+08:00 last_verified_at=2026-08-10T22:30+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
