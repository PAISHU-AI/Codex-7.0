# Two User-Supplied Skills: Local Global Installation Receipt

- Date: 2026-09-27T21:48:02+08:00
- Source ZIP SHA-256: `paishu-prompt-trace-guard.zip` = `fdd2b0dc71f934053b77eeee37d3dc9f096dc2886436b91e4c939118e67a126b`; `paishu-gpt-image-master.zip` = `59127969ec18cce398ab3e641a51fc705d02b0cc3c2027c91762192f1c2a32c0`.
- ZIP internal Skill names: `paishu-prompt-trace-guard` v1.0.0 and `paishu-gpt25-image-master` v1.0.2. Neither target existed in Portable or Live before this transaction.
- Canonical Portable: both promoted create-only under `portable-runtime/.codex/skills/`. Live: both mirrored under `$HOME/.codex/skills/`; the passive installed index was mirrored. Exact file parity: 18/18 and 27/27.
- Adaptation: both `agents/openai.yaml` policies set `allow_implicit_invocation: false`. Prompt trace Host rules remain an uninstalled example; GPT2.5 master is a creative/QA support Skill under the registered GPT-Image vertical Owner and sole visual engine, with no new demand class or direct image provider. Each added `PAISHU_RUNTIME_ADAPTER.md` records the precedence.
- Candidate script preflight: all Python compiled; isolated prompt trace `snapshot` and `scan` succeeded; image `validate_job.py` example succeeded. No optional dependency installation or image generation occurred.
- Portable checks: strict frontmatter 338/338; execution tier 338 active, 64 explicit-only; lifecycle audit pass; GPT-Image validator 264 checks and 12 unit tests pass; runtime routing controls pass. Portable/Live Skill content parity 338/338, custom Agent and Agent Skill differences zero.
- Fresh Host: default prompt omitted all 64 explicit-only Skills, including these two. Separate explicit read-only invocations loaded each Live `SKILL.md`; the image invocation also read its adapter and stated the sole engine boundary. These checks prove explicit discovery/use, not implicit invocation or produced-image quality.
- Whole-runtime audit: `audit_portable_runtime.py` remains non-green because of 221 pre-existing Host-memory differences; Skill content parity and route validation passed. Host Memory was not written.
- Rights and delivery: neither ZIP contains a license file. Local use is accepted for this request; redistribution remains `manual-review-required`. Current, Mac/Win delivery packages, provider access and image generation were not part of this install.

<!-- PAISHU_META updated_at=2026-09-27T21:48:02+08:00 last_verified_at=2026-09-27T21:48:02+08:00 authority_scope=project-evidence source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
