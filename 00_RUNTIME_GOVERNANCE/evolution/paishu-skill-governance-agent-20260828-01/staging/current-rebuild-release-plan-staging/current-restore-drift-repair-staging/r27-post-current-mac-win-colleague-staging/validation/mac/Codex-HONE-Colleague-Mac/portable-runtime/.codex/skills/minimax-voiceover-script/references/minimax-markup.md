# MiniMax Markup Reference

Read this when generating or reviewing MiniMax-ready voiceover scripts that need emotion settings, parenthesized sound tags, pause markers, pronunciation cues, or long-script segmentation.

## Verified Product Boundary

- MiniMax API docs list T2A models including `speech-2.8-hd` and `speech-2.8-turbo`.
- MiniMax API docs state the text field must be under 10,000 characters, recommend streaming for texts over 3,000 characters, and use newline characters for paragraph breaks.
- Pause markers use `<#x#>`, where `x` is seconds from `0.01` to `99.99`, up to two decimal places. Markers must sit between speakable text and cannot be consecutive.
- Interjection tags are supported only on `speech-2.8-hd` and `speech-2.8-turbo`.
- MiniMax public Audio pages describe web TTS with voice selection, multilingual support, emotion controls, sign-in-gated features, and downloads. Treat UI labels as changeable and verify them during execution.

## Sound Tag Allowlist

Use these tags exactly, with half-width parentheses:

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

Do not translate the tags to Chinese. Do not use full-width parentheses. Do not create unsupported mood tags such as `(happy)`, `(sad)`, `(angry)`, `(whisper)`, `(excited)`, `(serious)`, or `(pause)`.

## Pause Patterns

Use pauses as precise timing, not punctuation replacement.

| Timing | Use |
|---|---|
| `<#0.3#>` | micro beat after a short phrase |
| `<#0.5#>` | normal spoken comma-like beat |
| `<#0.8#>` | emphasis before a key claim |
| `<#1.0#>` | paragraph or thought boundary |
| `<#1.2#>` | heavier reveal or transition |
| `<#1.5#>` | dramatic turn, scene break, or video sync gap |
| `<#2.0#>` | rare major separation |

Avoid long pauses unless the target video edit, meditation, suspense, or instructional step requires it.

## Emotion Handling

Emotion is a generation control or per-clip setting, not a parenthesized inline tag. Recommended working set:

```text
auto
neutral
calm
happy
sad
angry
fearful
disgusted
surprised
fluent
```

If the current MiniMax UI exposes a different emotion list, use the closest current option and keep the user's requested emotional intent in the script. Use `auto` only when the script itself clearly carries the tone or the user has not specified an emotion.

## Pronunciation Parentheses

MiniMax docs also support inline pronunciation guidance in half-width parentheses for Mandarin Pinyin with tone numbers, IPA, or Cantonese Jyutping. Keep this separate from sound tags:

```text
这个字读作(he2)平，不是另一个读音。
```

Use pronunciation hints only for names, brands, technical terms, polyphonic characters, or cross-language words likely to be misread. Do not add phonetics to ordinary text.

## Segmentation

Split scripts when:

- total text approaches MiniMax limits;
- the user needs different voices, emotions, languages, or speeds;
- a dialogue requires multiple speakers;
- video sync requires separately timed clips.

Each segment should include an external label, settings, and one pasteable script block. Keep labels outside the text that MiniMax will read aloud.

## Source Notes

- User-provided Notion tutorial URL: `https://catnip-shrimp-ddd.notion.site/Minimax-Audio-Tutorial-23309b780289800f88f4e5f0b1f7fa6a#23609b78028980df98a5f5a72d781bdd`. The page body was not retrievable through available web fetch in this task; do not claim unseen tutorial details as verified.
- MiniMax T2A HTTP docs checked on 2026-08-10: `https://platform.minimax.io/docs/api-reference/speech-t2a-http`.
- MiniMax Speech 2.8 announcement checked on 2026-08-10: `https://www.minimax.io/news/minimax-speech-28`.
- MiniMax AI Voice Generator page checked on 2026-08-10: `https://www.minimax.io/audio/text-to-speech/ai-voice-generator`.
- Secondary platform docs and model pages were used only to cross-check common emotion labels. Verify live UI/API options before production.

<!-- <UserName>_META updated_at=2026-08-10T22:25+08:00 last_verified_at=2026-08-10T22:25+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
