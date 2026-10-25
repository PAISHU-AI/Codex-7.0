---
name: mimo-v2-5-tts
description: Use when the user explicitly selects Xiaomi MiMo V2.5 TTS, or when <UserName>'s multimedia expert selects this adapter after capability, data-transfer, cost, and voice-rights checks for preset speech, voice design, or consented voice cloning.
license: MIT
metadata:
  version: "1.0.0"
---

# MiMo V2.5 TTS

Generate local WAV outputs through Xiaomi's official MiMo API while enforcing consent, privacy, and external-upload boundaries.

## Activation and dependency gate

Use only when MiMo is explicitly selected or <UserName>'s multimedia expert selects it after
a capability matrix. The <UserName> role owns the media purpose, rights, provider choice,
output contract, and handoff. This adapter never self-selects from generic audio intent,
does not replace the system image model, and does not send audio to chat platforms.

```bash
python3 --version
python3 -c 'import openai; print(openai.__version__)'
```

If `openai` is missing, do not install automatically; request approval for a network install. Require `MIMO_API_KEY` in the environment and check presence without printing it.

## Choose a mode

- Preset voice: `scripts/mimo_tts.py` with one verified preset voice.
- Voice design: `scripts/mimo_tts_voicedesign.py` with a generic voice description; do not name a real person or protected character as the target voice.
- Voice clone: `scripts/mimo_tts_voiceclone.py` only after the rights gate below.

Capabilities and preset voices: [model-capabilities.md](references/model-capabilities.md).

## External data and rights gates

- Text, style instructions, and for cloning the source audio are uploaded to `https://api.xiaomimimo.com/v1`. Warn before sending sensitive, confidential, personal, or unpublished material.
- For voice cloning, require the user to state that they own the voice or have the speaker's informed permission for this use. Refuse covert impersonation, fraud, authentication bypass, harassment, or cloning a public/private person without authorization.
- The clone script additionally requires `--rights-confirmed`; never add it unless the confirmation occurred in the current task.
- Keep outputs local unless the user separately authorizes a destination and a supported connector exists. The reviewed Feishu upload/send script is intentionally excluded.
- Do not put the API key, source voice, or generated voice into Portable, logs, examples, or project memory.

## Execution

Use an explicit output path inside a user-approved workspace or `/private/tmp`:

```bash
python3 scripts/mimo_tts.py --text "你好。" --voice "茉莉" --output /private/tmp/mimo-output.wav
```

Before any API call, summarize model, text sensitivity, voice/mode, source-audio rights where relevant, output path, and that the call may incur vendor usage charges. A direct user request for ordinary preset TTS authorizes that bounded generation after disclosure; voice clone always needs the separate rights confirmation.

After generation, verify the file exists, is non-empty, and has the expected WAV header. Do not claim success from exit code alone.

Source and adaptation record: [source-provenance.md](references/source-provenance.md).

## <UserName> result envelope

Return `capability`, `provider=mimo-v2-5-tts`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`, plus voice mode, rights basis, output path, and
verified audio format.
