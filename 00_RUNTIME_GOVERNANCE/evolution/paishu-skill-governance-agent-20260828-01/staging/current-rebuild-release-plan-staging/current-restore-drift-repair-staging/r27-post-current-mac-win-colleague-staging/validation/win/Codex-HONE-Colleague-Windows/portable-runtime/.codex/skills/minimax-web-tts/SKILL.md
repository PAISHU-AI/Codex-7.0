---
name: minimax-web-tts
description: Use when the user asks to turn a supplied script or稿件 into generated speech, spoken audio, voiceover, narration, 配音, 朗读, 生成语音, 生成音频, or TTS, even if MiniMax is not named, because this <UserName> system's only registered voice-generation execution model is minimax-web-tts. Also use when the user explicitly asks for MiniMax, MiniMax Audio, or https://www.minimax.io/audio/text-to-speech. Includes <UserName> common voice IDs for host/main/secondary Mandarin male/female voices plus provider, login, cost, data-transfer, and voice-rights gates; do not use for music, sound effects, audio editing, transcription, podcast planning, or unauthorized voice cloning/imitation.
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "user-provided-tutorial-and-official-minimax-pages"
---

# MiniMax Web TTS

Turn a standard MiniMax voiceover script into audio through MiniMax Audio's web text-to-speech page while keeping <UserName> responsible for purpose, rights, privacy, output naming, and verification.

## Before Use

Use this only after one of these is true:

- The user semantically asks to turn supplied text, copy, or稿件 into generated speech, spoken audio, voiceover, narration, 配音, 朗读, 生成语音, 生成音频, or TTS.
- The user explicitly asks for `minimax-web-tts`, MiniMax / MiniMax Audio / the MiniMax TTS page.
- <UserName>'s multimedia owner confirms that a speech-generation task should use the system's only current voice-generation execution model.
- The user provides a MiniMax tutorial, screen, or account workflow and asks to operationalize it.

If carrying out the browser session, read [web-workflow.md](references/web-workflow.md). If the user asks for a male/female/common <UserName> voice, read [voice-library.md](references/voice-library.md) and preserve the exact voice ID. If the task uses a common <UserName> voice or asks for pace, speed, pitch, volume, emotion, or Voice settings, read [voice-settings.md](references/voice-settings.md) and apply the visible MiniMax controls after voice selection. If checking source boundaries or updating the skill, read [source-attribution.md](references/source-attribution.md).

Do not require the user to write `$minimax-web-tts` or the MiniMax name for ordinary script-to-speech requests. Do not route unrelated audio tasks here: music/BGM generation, sound effects, audio cleanup/editing, transcription, podcast planning, video dubbing strategy, or any real-person voice clone/imitation request without the current voice-rights confirmation.

## Upstream Script Gate

The default voice generation chain is:

```text
配音稿 / 文稿文案 / raw copy
-> minimax-voiceover-script
-> 标准 MiniMax 配音文案
-> minimax-web-tts
-> audio file
```

If the user supplies raw copy, an unmarked稿件, a general voiceover draft, or a script that has not already been normalized for MiniMax, run or request the `minimax-voiceover-script` step first. This skill should receive only the standardized MiniMax settings and the pasteable script block from `【可直接粘贴到 MiniMax 的配音文稿】`.

Do not paste QA notes, source notes, Markdown labels, commentary, or unsupported emotion/sound annotations into MiniMax. If the incoming text already contains valid MiniMax pause markers, supported sound tags, and a separate emotion/voice setting, this gate may accept it as already standardized.

## Common Voice Library

Use `main-male` and `main-female` as <UserName>'s ordinary default MiniMax voices when the user does not name a different MiniMax voice. Do not use `host-male` as the general male default; reserve it for explicit or necessary presenter/host use. Do not use `secondary-male` or `secondary-female` for ordinary default calls; reserve them for multi-speaker mode after both primary voices have already been assigned and more distinct voices are still needed.

| User intent | MiniMax voice ID |
|---|---|
| 主持人男声 / host male / presenter male | `moss_audio_58e89be2-9491-11f1-8b69-8ad3eb5b7ab5` |
| 主要男声 / main male / default male | `Chinese_deep_voiced_male_nv1` |
| 次要男声 / secondary male | `Chinese (Mandarin)_Reliable_Executive` |
| 主要女声 / main female / default female | `Chinese_wenrounvxing` |
| 次要女声 / secondary female | `Chinese (Mandarin)_Wise_Women` |

Default selection:

- If the user asks for ordinary male speech, a male speaker, or gives no voice but the script clearly calls for a standard male voice, use `main-male`.
- If the user asks for ordinary female speech, a female speaker, or gives no voice but the script clearly calls for a standard female voice, use `main-female`.
- If the script has clear male and female speaker roles and no custom voice map, use `main-male` for ordinary male roles and `main-female` for ordinary female roles unless the user asks for a different split.
- In multi-speaker mode, assign `main-male` and `main-female` first. Only after both primary voices are already in use and the script still needs more distinct voices, use `secondary-male` for an additional male role and `secondary-female` for an additional female role.
- Do not use secondary voices just because a request is unspecified, ordinary, or single-speaker. If the script needs more than these four common voices, ask for a speaker-to-voice map before generation.
- Use `host-male` only when the user explicitly asks for 主持人男声 / 主播男声 / host male / presenter male, or when the task specifically requires a presenter/host voice and `main-male` is not the right operational fit.

Do not translate, normalize, or remove spaces/parentheses from these IDs. If the UI does not expose direct ID search or the ID is unavailable, stop before generation and report the exact missing voice ID unless the user approves a substitution.

## Voice Settings Profiles

Voice ID selection and Voice settings are separate steps. After choosing a common <UserName> voice, apply the matching settings profile from [voice-settings.md](references/voice-settings.md) before generating.

- `host-male`: set `Speed` to `1.35` by default; the actual value must be higher than `1.3`. If MiniMax exposes only stepped values, choose the nearest available value above `1.3`.
- `main-male`, `main-female`, `secondary-male`, and `secondary-female`: keep MiniMax's default/current `Speed`, `Pitch`, and `Volume` unless the user gives a setting, a script brief clearly requires a paced adjustment, or a later profile overrides this rule.
- User-explicit settings win over <UserName> defaults unless they violate provider limits, safety gates, or voice-rights requirements.
- If a visible control is unavailable or cannot be confirmed, report that limitation instead of claiming the setting was applied.

## Gates

Before opening or using MiniMax, identify:

- Script source and whether it is confidential, personal, unpublished, or third-party material.
- Target language, voice style, accent, emotion, pace, and output purpose.
- Requested common voice alias and its exact MiniMax voice ID, when applicable.
- Whether official preset voices are enough, or whether voice cloning / custom voice features are requested.
- Whether the user's current request authorizes sending this script to MiniMax and possibly spending account credits.
- Output filename and local save destination.

Ask before proceeding when the script is sensitive, when cost/credits may be consumed, when the user has not clearly authorized upload to MiniMax, or when login/verification is required. Voice cloning or imitation always needs the user's current confirmation that they own the voice or have informed permission from the speaker.

## Web Execution

1. Open `https://www.minimax.io/audio/text-to-speech` in the available browser-control surface.
2. Let the user complete login, CAPTCHA, payment, age, or account checks. Do not read, copy, print, or store cookies, tokens, browser profiles, QR codes, passwords, or account identifiers.
3. Paste only the approved standardized MiniMax voiceover script into the TTS input. Use the content inside `【可直接粘贴到 MiniMax 的配音文稿】`; keep settings, clip labels, QA notes, and source notes outside the text box. If the page rejects length, split into labeled sections and generate separate clips.
4. Select a suitable official voice or the user's named voice option. For common <UserName> voice requests, use the exact ID from [voice-library.md](references/voice-library.md). Do not choose clone/custom voice features unless the rights gate passed in this task.
5. Apply the selected voice's settings profile from [voice-settings.md](references/voice-settings.md), then set other visible controls such as language, accent, emotion, speed, pitch, volume, or output format only when the UI exposes them and they match the user's brief.
6. Generate, preview, and listen enough to verify basic success: correct language, no obvious truncation, no wrong voice mode, and no silence.
7. Download/export the audio if the UI allows it. Save locally using a clear name such as `minimax-tts-<topic>-YYYYMMDD-HHMM.<ext>`.
8. Verify the downloaded file exists and is non-empty. When local tools are available, confirm duration and container format without uploading the file elsewhere.

If the web UI changes, inspect the current page rather than following stale labels. If browser automation cannot interact with the page safely, provide the exact manual steps and stop before claiming generation.

## Result Envelope

Return a concise result with:

- `capability`: MiniMax web text-to-speech.
- `provider`: `MiniMax Audio web`.
- `availability`: available-authorized, available-unauthorized, missing, or unknown.
- `authorization`: account/login and script-submission status without sensitive details.
- `operation`: web TTS generation and optional download.
- `data_leaves_device`: true when script text is submitted to MiniMax.
- `cost`: observed free trial, credit use, paid-plan risk, or unknown.
- `voice`: requested alias plus exact MiniMax voice ID, or the unavailable/substituted voice with reason.
- `voice_settings`: selected `Speed`, `Pitch`, `Volume`, profile name, or any control that could not be confirmed.
- `result`: local audio path or unexecuted reason.
- `verification`: file existence, non-empty size, preview/listen result, duration/format check, or limitation.

## Refusals

Refuse or stop for covert impersonation, unauthorized voice cloning, account bypass, CAPTCHA bypass, credential export, automated background generation, bulk scraping, publishing, deleting account assets, changing account settings, or sending sensitive material without current approval.

<!-- <UserName>_META updated_at=2026-08-10T22:39+08:00 last_verified_at=2026-08-10T22:39+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
