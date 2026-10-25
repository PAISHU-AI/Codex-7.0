# Source Attribution

Read this before updating or redistributing `minimax-web-tts`.

## Sources Checked On 2026-08-10

- User-provided Notion tutorial: `https://catnip-shrimp-ddd.notion.site/Minimax-Audio-Tutorial-23309b780289800f88f4e5f0b1f7fa6a#23609b78028980df98a5f5a72d781bdd`
  - Status: the page body was not retrievable through the available web fetch in this task. Do not claim any unobserved tutorial step as verified. If the user supplies exported text or screenshots later, update this reference from that material.
- MiniMax web TTS page: `https://www.minimax.io/audio/text-to-speech`
  - Used only as the canonical browser destination for this skill.
- MiniMax AI Voice Generator page: `https://www.minimax.io/audio/text-to-speech/ai-voice-generator`
  - Public page describes a web TTS flow with text input, generation, free trials, sign-in for additional features, voices, languages, emotion controls, and downloads.
- MiniMax T2A HTTP API docs: `https://platform.minimax.io/docs/api-reference/speech-t2a-http`
  - Used only to understand product-family boundaries such as speech models, synchronous T2A, output formats, subtitles, and model-specific options. This skill does not call the API.
- <UserName> user-supplied common voice ID library:
  - Added on 2026-08-10 from direct user instruction in this Codex task.
  - Initial IDs: `Chinese_deep_voiced_male_nv1`, `Chinese (Mandarin)_Reliable_Executive`, `Chinese_wenrounvxing`, `Chinese (Mandarin)_Wise_Women`.
  - Added host male on 2026-08-10: `moss_audio_58e89be2-9491-11f1-8b69-8ad3eb5b7ab5`.
  - Updated default voice policy on 2026-08-10 from direct user instruction: ordinary default voices are the main male and main female voices; host male is used only when explicitly requested or specifically necessary for a presenter/host role.
  - Updated secondary voice policy on 2026-08-10 from direct user instruction: secondary male and secondary female are used in multi-speaker mode only after main male and main female have both already been assigned and more distinct voices are still needed.
  - Updated Voice settings policy on 2026-08-10 from direct user instruction: when `host-male` is used, MiniMax `Speed` must be higher than `1.3`; <UserName> default execution value is `1.35` unless the user explicitly sets another valid speed.
  - Treat these as user-provided operational IDs, not independently verified MiniMax availability claims. During generation, verify the current UI exposes the requested ID before using it.
- <UserName> semantic routing instruction:
  - Added on 2026-08-10 from direct user instruction that `minimax-web-tts` is this system's only voice-generation execution model.
  - Semantic script-to-speech requests may route to this skill without the user naming MiniMax or `$minimax-web-tts`.
  - This is a <UserName> runtime routing decision, not an official MiniMax product claim.

## Adaptation Boundary

This is a <UserName>-authored browser workflow and provider-adapter skill. It contains no MiniMax code, no credentials, no account state, no copied private tutorial content, and no scripts that call MiniMax APIs. Local use and redistribution remain separate review decisions.

<!-- <UserName>_META updated_at=2026-08-10T22:30+08:00 last_verified_at=2026-08-10T22:30+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
