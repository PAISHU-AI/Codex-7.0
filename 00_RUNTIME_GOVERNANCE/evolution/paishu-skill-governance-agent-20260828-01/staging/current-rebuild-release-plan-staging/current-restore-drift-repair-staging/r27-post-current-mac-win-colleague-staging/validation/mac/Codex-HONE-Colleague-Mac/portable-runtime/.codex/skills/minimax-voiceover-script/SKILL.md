---
name: minimax-voiceover-script
description: Use when the user asks to create, rewrite, adapt, or QA a MiniMax-ready voiceover script, 配音文稿, TTS 文稿, narration script, spoken稿件, or script marked with emotion settings, parenthesized sound tags, timed pause markers, pronunciation cues, speaker/clip segmentation, or a handoff to minimax-web-tts. This skill prepares text for MiniMax speech generation; it does not generate audio, log in, upload text, clone voices, edit audio, write songs, or replace the minimax-web-tts execution skill.
license: Proprietary
---

# MiniMax Voiceover Script

Prepare copy for MiniMax speech generation by turning ordinary text into a paste-ready voiceover script with a clear emotion setting, supported parenthesized sound tags, and valid timed pauses.

## Scope

Use this skill to produce or repair the script layer before audio generation. If the user also asks to generate the actual audio, finish this script first, then hand off to `minimax-web-tts` only after MiniMax upload, login, cost, and voice-rights gates are satisfied.

Do not use this skill for generic copywriting unless the target output is a spoken MiniMax/TTS script. Do not imitate or clone a real person's voice unless the current task includes explicit rights confirmation; otherwise write for a generic preset voice.

Read [minimax-markup.md](references/minimax-markup.md) when exact supported tags, pause limits, emotion options, source boundaries, or QA examples are needed. Read [source-attribution.md](references/source-attribution.md) before redistributing, packaging, or materially changing this skill.

## Pipeline Contract

The default generation chain is:

```text
配音稿 / 文稿文案 / raw copy
-> minimax-voiceover-script
-> 标准 MiniMax 配音文案
-> minimax-web-tts
-> audio file
```

This skill owns only the second step: turning raw copy into the standard MiniMax voiceover script. The handoff payload to `minimax-web-tts` is the selected MiniMax settings plus the content inside `【可直接粘贴到 MiniMax 的配音文稿】`. Do not pass analysis, QA bullets, labels, or source notes into the MiniMax text box.

## Workflow

1. Capture the brief: language, audience, platform, desired length, speaker count, voice or voice alias, emotion, pacing, and whether the output is for draft, final render, or video sync.
2. Rewrite for speech: shorten long written sentences, remove non-spoken directions, preserve facts and names, and write numbers/dates in speakable form when needed.
3. Set emotion outside the pasteable script unless the user explicitly requests a parameter block. Use the closest available MiniMax emotion control, usually `auto`, `neutral`, `calm`, `happy`, `sad`, `angry`, `fearful`, `disgusted`, or `surprised`; if the live UI differs, keep the user's intent and select the current equivalent.
4. Add parenthesized sound tags sparingly and only from the supported list. They are performed sounds, not stage directions. Prefer none for formal narration, one or two for conversational delivery, and more only for character/dialogue work.
5. Add timed pauses only between speakable text segments. Use `<#0.3#>` to `<#0.6#>` for small beats, `<#0.8#>` to `<#1.2#>` for emphasis, and `<#1.5#>` to `<#2.0#>` for strong transitions. Avoid consecutive pause markers.
6. Split long or multi-speaker material into clips. Keep each pasteable block under MiniMax limits, preserve one voice/emotion per job when the execution surface cannot mix voices, and label clips outside the pasteable text.
7. Run the QA checklist before final output.

## Output Contract

Return the result in this order:

```text
【MiniMax 设置建议】
模型：speech-2.8-hd for final quality, or speech-2.8-turbo for fast drafts when available
语言：...
声音：...
情感：...
速度/音高/音量：default unless the user specifies otherwise

【可直接粘贴到 MiniMax 的配音文稿】
...

【QA】
- 情感已作为控制设置，不混入朗读正文。
- 声音标签只使用半角括号支持标签。
- 停顿均为 <#x#>，无连续停顿，且位于可朗读文本之间。
- 多角色/长文已按可生成片段拆分，或说明无需拆分。
```

For “一键复制” or “只要文稿”, output one complete code block containing the MiniMax settings and pasteable script. Do not include analysis, source notes, or hidden QA unless the user asks.

## Sound Tags

Use only these parenthesized tags unless newer MiniMax source evidence is supplied in the task:

```text
(laughs)
(chuckle)
(coughs)
(clear-throat)
(groans)
(breath)
(pant)
(inhale)
(exhale)
(gasps)
(sniffs)
(sighs)
(snorts)
(burps)
(lip-smacking)
(humming)
(hissing)
(emm)
(sneezes)
```

Apply tags inline where the sound should occur:

```text
这不是一次普通升级。<#0.6#>(breath) 它真正改变的是，声音开始有了现场感。
```

Do not invent tags such as `(excited)`, `(serious)`, `(whisper)`, `(dramatic pause)`, or Chinese full-width variants. Express emotion through the emotion control and wording instead.

## Pause Rules

- Valid form: `<#x#>`, where `x` is seconds with up to two decimal places.
- Valid range: `0.01` to `99.99`.
- Valid placement: between speakable text segments.
- Invalid: consecutive pause tags, leading-only pause tags, or pause tags inside a word.

Good:

```text
先别急着下结论。<#0.8#>真正的问题，是增长系统有没有被搭起来。
```

Bad:

```text
<#1#><#1#>先别急着下结论。
```

## Emotion Rules

Treat emotion as a MiniMax generation setting, not a parenthesized sound tag. Use a single primary emotion per clip unless the user explicitly requests separate character clips.

Common mappings:

| User intent | Emotion setting | Writing cue |
|---|---|---|
| 稳重专业 | `neutral` or `calm` | Short declarative sentences, no interjection tags |
| 温和讲述 | `calm` | Softer verbs, small pauses |
| 兴奋带动 | `happy` | Brighter wording, faster beats, few short pauses |
| 震惊反转 | `surprised` | One `(gasps)` only when justified |
| 失落反思 | `sad` | Slower cadence, longer pauses, possibly `(sighs)` |
| 强烈批判 | `angry` | Firm clauses, no shouting marks overload |
| 紧张悬疑 | `fearful` | Short sentences, controlled pauses, rarely `(breath)` |

If a requested emotion is not exposed by MiniMax, translate it to the nearest supported setting and preserve the nuance in the script text.

## QA Checklist

Before delivering, verify:

- The pasteable script contains only speakable text plus supported sound tags and valid pause markers.
- The emotion choice is separated into settings, not inserted as an unsupported inline tag.
- Parentheses are not overloaded: use supported sound tags for sounds, and pronunciation parentheses only when a word truly needs phonetic guidance.
- Pause markers do not appear back to back and do not exceed two decimal places.
- The script remains fact-faithful to the user's source material.
- Sensitive or unpublished text is not submitted to MiniMax unless the user later authorizes generation through `minimax-web-tts`.

<!-- <UserName>_META updated_at=2026-08-10T22:39+08:00 last_verified_at=2026-08-10T22:39+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
