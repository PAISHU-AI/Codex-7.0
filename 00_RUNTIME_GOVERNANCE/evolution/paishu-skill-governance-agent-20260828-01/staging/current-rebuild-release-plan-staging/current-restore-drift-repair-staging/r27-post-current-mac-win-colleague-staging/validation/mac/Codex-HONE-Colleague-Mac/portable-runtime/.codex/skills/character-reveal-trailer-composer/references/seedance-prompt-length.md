# Seedance prompt-length evidence boundary

## Operational contract

As of 2026-08-18, no verified source establishes one official character hard limit shared by every native Seedance entry. This Skill therefore uses a conservative cross-interface delivery contract rather than representing 4000 characters as a universal native-model limit.

- Count the complete Prompt inside the one Markdown code block after Unicode NFC normalization.
- Count Python `len()` code points, including Chinese and English characters, digits, punctuation, spaces, and internal line breaks.
- Exclude the outer Markdown fence and all compilation logs or tuning guidance outside it.
- `<=3200`: `target`.
- `3201-3800`: `compress_warning`.
- `3801-4000`: `near_hard_limit`.
- `>4000`: `blocked` and not deliverable as Seedance-ready.

The deterministic authority is `scripts/count_prompt_chars.py`, not a visual estimate or editor byte count.

## Evidence boundary

1. BytePlus ModelArk's official Seedance 2.0 API guidance recommends keeping prompts under 1000 English words. This is a recommendation, not a character-level hard limit: <https://docs.byteplus.com/en/docs/modelark/1520757>.
2. Dreamina's official Seedance 2.0 prompting guide recommends roughly 30-100 English words for focused prompts. This is a best-practice range, not a character-level hard limit: <https://dreamina.capcut.com/resource/seedance-2-0-prompt>.
3. A 4000-character maximum appears in mainstream third-party Seedance interface contracts. That is useful interoperability evidence but is not native universal authority.

Accordingly, this Skill prefers 3200 or fewer code points and blocks delivery above 4000. Interface-specific limits supplied by the user or exposed by the actual target surface remain authoritative for that invocation when stricter.

<!-- <UserName>_META updated_at=2026-08-18T23:40+08:00 last_verified_at=2026-08-18T23:40+08:00 authority_scope=portable source_hash=official-byteplus-and-dreamina-links-plus-third-party-compatibility-boundary freshness_status=current supersedes=none -->
