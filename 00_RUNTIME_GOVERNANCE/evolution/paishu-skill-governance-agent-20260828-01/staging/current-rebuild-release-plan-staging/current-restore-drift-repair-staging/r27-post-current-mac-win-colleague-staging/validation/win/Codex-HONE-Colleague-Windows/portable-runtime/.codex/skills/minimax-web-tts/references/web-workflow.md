# MiniMax Web TTS Workflow

Read this when executing a MiniMax Audio browser session, adapting to current UI labels, selecting <UserName>'s common MiniMax voices, applying Voice settings, or splitting a long script into multiple audio clips.

## Session Setup

Open:

```text
https://www.minimax.io/audio/text-to-speech
```

Use only an available browser-control surface. If no browser-control tool is available, give the user manual steps and do not claim the audio was generated.

The MiniMax web product may allow a limited number of free trials and may require sign-in for full voice controls, downloads, or account features. Treat login, CAPTCHA, payment, plan upgrade, credit purchase, or account recovery as user-owned steps.

## Semantic Invocation

This workflow can be loaded from semantic script-to-speech intent. Treat user requests such as "把稿件生成音频", "生成语音", "做旁白", "配音", "朗读这段文案", "voiceover", "narration", or "TTS" as valid `minimax-web-tts` requests even when the user does not name MiniMax or the skill. This is a <UserName> routing decision because `minimax-web-tts` is the system's only registered voice-generation execution model.

The semantic default does not remove provider gates. Before submitting text, disclose that the稿件 will leave the device for MiniMax, check login/cost/credit risk, and confirm voice rights when custom cloning, imitation, or real-person targeting is involved.

## Script Preparation

Prepare the script before submission:

- Remove instructions that should not be spoken.
- Keep stage directions only if the selected MiniMax voice/model is expected to honor them.
- For long scripts, split by semantic section and name clips in order: `01-opening`, `02-main`, `03-closing`.
- Preserve names, numbers, product terms, and pronunciation cues from the user's稿件.
- Ask before sending private, confidential, customer, medical, legal, financial, or unreleased material to MiniMax.

## Voice Selection

Prefer official preset voices unless the user requests custom voice features.

When the user asks for a common <UserName> male/female/host voice, read [voice-library.md](voice-library.md) and use the exact MiniMax voice ID. Ordinary defaults are `main-male` and `main-female`; `host-male` is not the general male default and should be used only when explicitly requested or when a presenter/host voice is specifically necessary. Secondary voices are multi-speaker overflow voices, not ordinary defaults.

- host male / 主持人男声 -> `moss_audio_58e89be2-9491-11f1-8b69-8ad3eb5b7ab5`
- main male / 主要男声 -> `Chinese_deep_voiced_male_nv1`
- secondary male / 次要男声 -> `Chinese (Mandarin)_Reliable_Executive`
- main female / 主要女声 -> `Chinese_wenrounvxing`
- secondary female / 次要女声 -> `Chinese (Mandarin)_Wise_Women`

For unspecified voice requests, choose `main-male` or `main-female` from the script brief, speaker role, or user-provided gender cue. In multi-speaker mode, assign `main-male` and `main-female` first; only after both are already in use and more distinct voices are still needed, use `secondary-male` and `secondary-female` for additional male/female roles. If the script has unclear speaker assignment, ask before generation rather than defaulting to `host-male` or a secondary voice.

Keep the IDs byte-for-byte, including spaces and parentheses. If the MiniMax UI cannot search or select the exact ID, stop and report the unavailable ID before substituting.

## Voice Settings

After selecting a common <UserName> voice, read [voice-settings.md](voice-settings.md) and apply the matching profile before generation.

- `host-male` requires `Speed` higher than `1.3`; use `1.35` when the UI allows it, or the nearest available value above `1.3` when it does not.
- Do not silently leave `host-male` at `Speed=1.0` when the UI exposes a speed control.
- `main-male`, `main-female`, `secondary-male`, and `secondary-female` keep MiniMax's default/current `Speed`, `Pitch`, and `Volume` unless the user or script brief requires a change.
- If the MiniMax UI does not expose or confirm a requested setting, report that limitation in the result envelope.

Use the user's requested voice, language, accent, emotion, and pace when the UI exposes matching controls. If the requested voice is unavailable, pick the closest official voice and report the substitution before generation when it materially changes the result.

Voice cloning, voice design that targets a real person, or imitation of a protected/public/private person requires current rights confirmation. Without it, use a generic official voice.

## Generate And Download

1. Paste the approved script.
2. Select voice, apply the voice settings profile, and set any other visible controls requested by the brief.
3. Generate.
4. Preview the output for basic correctness.
5. Download/export the result when the UI supports it.
6. Move or save the file to the user-specified folder, or to the current project output convention if no destination was specified.

Recommended filename:

```text
minimax-tts-<short-topic>-YYYYMMDD-HHMM.<ext>
```

## Verification

At minimum, verify:

- The audio file exists locally.
- File size is greater than zero.
- The audio is not silent or obviously truncated from preview.
- Format and duration are plausible when local inspection tools are available.

If the only evidence is that the web page showed a completed state, report that as a UI observation rather than file verification.

## Failure Handling

- Login required: ask the user to complete login in the browser.
- Generation quota or paid-plan gate: stop and ask whether to proceed.
- UI changed: inspect current controls and continue with equivalent actions.
- Download blocked: provide manual export instructions and state no local file was verified.
- Content rejected: summarize the visible reason and ask for a revised script or compliant voice choice.

<!-- <UserName>_META updated_at=2026-08-10T22:30+08:00 last_verified_at=2026-08-10T22:30+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
