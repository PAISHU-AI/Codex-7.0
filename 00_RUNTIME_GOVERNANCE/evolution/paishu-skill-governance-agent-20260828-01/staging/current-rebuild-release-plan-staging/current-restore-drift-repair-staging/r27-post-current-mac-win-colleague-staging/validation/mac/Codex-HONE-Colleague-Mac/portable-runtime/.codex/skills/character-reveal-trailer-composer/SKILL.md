---
name: character-reveal-trailer-composer
description: Use when the user explicitly invokes this Skill or specifically requests either a mapped-image character, identity, or product reveal trailer, or an immersive sensory experience narrative built around anticipation, approach, sensory peak, and aftertaste. Do not use for generic video prompts, ordinary ads, storyboards, actual video generation, or provider operations.
license: Proprietary
metadata:
  version: "3.3.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  source_attribution: "user-supplied CRT-Composer v2.0 and IEN-Composer v1.0 prompts"
---

# Creative Video Dual Composer

Compile one production-ready Chinese, cut-by-cut video-generation Prompt through exactly one selected composer. The deliverable is Prompt text only: never generate video, call a media provider, log in, upload, publish, spend credits, or claim that media was created.

## COMPOSER_SELECTOR

Resolve the composer before reading a branch contract or asking branch-specific intake questions.

1. If the request 同时出现 `COMPOSER=CRT` 与 `COMPOSER=IEN`, treat the conflict 按未选择处理: ask the single A/B choice question below and stop.
2. Direct `CRT` when the user writes only `COMPOSER=CRT` or clearly requests a 角色揭幕、身份揭晓、产品身份预告、个人 IP 宣言, or equivalent reveal-trailer outcome.
3. Direct `IEN` when the user writes only `COMPOSER=IEN` or clearly requests 沉浸式体验、五感叙述、感官联觉, or the arc 期待→靠近→感官爆破→回味.
4. If the user only invokes `$character-reveal-trailer-composer`, says “用这个提词器”, or asks it to “生成创意视频提示词” without choosing a branch, only ask this one choice question and stop:

   `请选择提词器：A. 角色揭幕预告片（CRT） / B. 沉浸式体验叙述（IEN）`

   只问这一个选择问题。Do not mix the two branches' intake questions into this reply.
5. If the request genuinely matches both branches or remains ambiguous, ask the same single choice question. Never blend both contracts into one Prompt.

After selection, 只读取所选分支 completely:

- `CRT`: read [references/crt-composer-v2.md](references/crt-composer-v2.md). It is the executable contract for `MODE_IP` and `MODE_PRODUCT`. It defaults to `CRT_TEXT_MODE=NATIVE`: Seedance renders the actual complete copy through controlled status cards, action/typography alternation, and the final character/product identity card with explicit aesthetic specifications. Use `CRT_TEXT_MODE=POST` only when the user explicitly requests a glyph-free master, or `CRT_TEXT_MODE=MINIMAL` only when the user explicitly requests tightly bounded short text.
- `IEN`: read [references/ien-composer-v1.md](references/ien-composer-v1.md). It is the executable contract for dynamic five-sense experience narratives with `POV_COUNT` 0, 1, or 2. It defaults to `TEXT_MODE=NONE`; use `TEXT_MODE=MINIMAL` only when the user explicitly requests a small amount of on-screen text.

Do not read or apply the unselected branch正文. `CRT` must not inherit IEN's sensory arc, and `IEN` must not inherit CRT reveal, identity-card, declaration, or slogan-resolve syntax.

## Shared Seedance delivery contract

Before delivering either branch as Seedance-ready, read [references/seedance-prompt-length.md](references/seedance-prompt-length.md) and validate the final code block with `scripts/count_prompt_chars.py`. The counter, after Unicode NFC normalization, owns the four statuses:

- `<=3200`: `target`;
- `3201-3800`: `compress_warning`;
- `3801-4000`: `near_hard_limit`;
- `>4000`: `blocked` and not deliverable.

Never estimate the count manually. Preserve branch-required timestamps, fixed Cut totals, image-role mapping, subject authority, generated copy, compliance, and critical sound/edit nodes during compression.

Read [references/source-attribution.md](references/source-attribution.md) only when auditing, revising, redistributing, or tracing this Skill.

## Invocation policy

Implicit invocation remains enabled, but selection requires central intent. Isolated phrases such as “视频提示词”, “创意视频”, “产品广告”, “个人 IP”, “预告片”, or “沉浸感” outside an explicit Skill call do not justify automatic capture. Generic text-to-video, ordinary advertising, social scripts, storyboards, provider selection, actual generation, editing, and publishing remain outside scope.

<!-- <UserName>_META updated_at=2026-08-20T22:00+08:00 last_verified_at=2026-08-20T22:00+08:00 authority_scope=portable source_hash=sha256:2a1885538c4fed6ee8375a4867654c6cc5fa5e1f025af43471051e750997e792 freshness_status=current supersedes=character-reveal-trailer-composer-v3.2.0 -->
