# Source attribution

## User-supplied sources

### CRT branch

- Title: `角色揭幕预告片提词器 CRT-Composer v2.0`
- Source type: user-supplied prompt text
- Intake path: `/Users/hinchamtsang/.codex/attachments/2aca921a-3174-4518-a4f6-04a99c69f64f/pasted-text.txt`
- Source SHA-256: `9c571ca6f6dfbf49034c6a18418ccd8553d2ea24b52ec0dc9e919283e144b67e`

### IEN branch

- Title: `沉浸式体验叙述提词器 IEN-Composer v1.0`
- Source type: user-supplied prompt text
- Intake path: `/Users/hinchamtsang/.codex/attachments/25e075ac-36ed-4296-84b0-ebe4b7ff34da/pasted-text.txt`
- Source SHA-256: `2a1885538c4fed6ee8375a4867654c6cc5fa5e1f025af43471051e750997e792`

Shared rights basis: user-directed conversion and fusion into a PAISHU-owned local Skill. Active route: `PAISHU Source Route`.

## Adaptation record

The frozen CRT executable branch remains in `references/crt-composer-v2.md` without content changes. Its two modes, image-role map, four duration tiers, fixed Cut totals, copy engine, identity authority, compliance, review, and text-only output remain authoritative for CRT requests.

Version 3.0.0 adds a top-level `COMPOSER_SELECTOR` and a separate IEN executable branch. The selector asks one A/B question when the Skill is invoked without branch intent, routes explicit or semantic CRT/IEN choices directly, and loads only the chosen branch正文. It never blends the two narrative grammars.

The IEN conversion preserves dynamic five-sense weighting totaling 100, the fixed anticipation/approach/sensory-peak/aftertaste arc, optional zero/one/two-person POV routing, image-role and scene authority, 15/20/25/30-second fixed Cut totals, sensory-synesthesia copy, C1-C8, state machine, QA, and output contract. Two-person collaboration redefines one existing middle action slot and never increases the total Cut count.

Version 3.1.0 keeps CRT byte-identical and revises only the IEN internal text behavior. IEN now defaults to `TEXT_MODE=NONE`, replaces the four former text-card slots with sensory action/sound/material slots at the same Cut positions and durations, and permits `TEXT_MODE=MINIMAL` only after an explicit request under duration, glyph-count, and hold-time limits. No full-text or subtitle mode exists.

Version 3.2.0 leaves the IEN v3.1 contract byte-identical and revises only CRT text rendering and the shared entry metadata. CRT now defaults to `CRT_TEXT_MODE=POST`: status, interstitial, and final-card positions keep their Cut positions and reveal meaning but render as typography-free graphic/layout-safe slots; complete IP declarations and product Slogan/ad copy move to a bounded postproduction text manifest outside the Seedance Prompt. Explicit `CRT_TEXT_MODE=MINIMAL` permits only duration-bound 2–4-Chinese-character native beats. No full/native-full text mode exists.

Version 3.3.0 leaves the IEN v3.1 contract byte-identical and corrects CRT back to the user-supplied source semantics. CRT now defaults to `CRT_TEXT_MODE=NATIVE`: `STATUS_TEXT_1/2`, `INTERSTITIAL_TEXT_1...N`, and final `CHARACTER_ID/PRODUCT_ID` render actual complete copy inside the Chinese Seedance Prompt. Every text Cut now binds exact copy, hierarchy, font category, weight, frame-height size ratio, color/Hex, contrast, alignment, tracking, safe margins, line count, and entry/hold/exit behavior. Explicit `POST` preserves the v3.2 glyph-free/postproduction fallback; explicit `MINIMAL` retains its bounded short-text behavior. Native text remains event-driven reveal typography, never continuous subtitles.

Both branches share the PAISHU-authored Seedance interoperability length contract, deterministic Unicode NFC code-point counter, and boundary tests. The 4000 threshold remains an operational interoperability limit, not a represented universal native Seedance limit.

No external repository, model API, executable dependency, video generator, provider operation, or third-party media asset was copied or invoked.

<!-- PAISHU_META updated_at=2026-08-20T22:00+08:00 last_verified_at=2026-08-20T22:00+08:00 authority_scope=portable source_hash=sha256:2a1885538c4fed6ee8375a4867654c6cc5fa5e1f025af43471051e750997e792 freshness_status=current supersedes=character-reveal-trailer-composer-source-attribution-v3.2.0 -->
