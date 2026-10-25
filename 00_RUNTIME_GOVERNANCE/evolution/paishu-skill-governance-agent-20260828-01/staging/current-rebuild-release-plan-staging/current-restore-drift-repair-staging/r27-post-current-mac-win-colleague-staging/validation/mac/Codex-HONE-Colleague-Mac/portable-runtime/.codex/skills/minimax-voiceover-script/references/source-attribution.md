# Source Attribution

Read this before redistributing, packaging, or materially changing `minimax-voiceover-script`.

## Sources Checked On 2026-08-10

- User-provided Notion tutorial:
  `https://catnip-shrimp-ddd.notion.site/Minimax-Audio-Tutorial-23309b780289800f88f4e5f0b1f7fa6a#23609b78028980df98a5f5a72d781bdd`
  - Status: the page body was not retrievable through available web fetch in this task. Do not claim any unobserved tutorial step as verified. If the user later supplies exported text or screenshots, update this reference from that material.
- MiniMax T2A HTTP docs:
  `https://platform.minimax.io/docs/api-reference/speech-t2a-http`
  - Used to verify text length boundaries, paragraph handling, pause marker syntax and limits, inline pronunciation parentheses, Speech 2.8 interjection support, and the supported interjection allowlist.
- MiniMax Speech 2.8 announcement:
  `https://www.minimax.io/news/minimax-speech-28`
  - Used to verify that Speech 2.8 introduces native sound tags for more natural breath, hesitation, and conversational pacing.
- MiniMax AI Voice Generator page:
  `https://www.minimax.io/audio/text-to-speech/ai-voice-generator`
  - Used to verify the public web product boundary: text input, generation, sign-in-gated features, emotion control, downloads, voice library, and voice cloning marketing boundary.
- Secondary platform/model pages were consulted only to cross-check common emotion labels. Treat exact emotion values as live UI/API dependent and verify during production generation.

## Adaptation Boundary

This is a <UserName>-authored script-preparation skill. It contains no MiniMax code, no credentials, no account state, no API client, no copied private tutorial body, and no generated audio. It does not submit text to MiniMax; downstream generation remains the responsibility of `minimax-web-tts` and its provider gates.

<!-- <UserName>_META updated_at=2026-08-10T22:33+08:00 last_verified_at=2026-08-10T22:33+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
