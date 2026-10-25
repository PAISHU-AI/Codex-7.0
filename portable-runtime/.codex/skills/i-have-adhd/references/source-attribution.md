# Source Attribution

- Upstream repository: `https://github.com/ayghri/i-have-adhd`
- Pinned upstream commit: `58494af57962b2d7a996b4d419474380a299af5e`
- Upstream Skill path: `skills/i-have-adhd/`
- Upstream license: MIT, Copyright (c) 2026 Ayoub Ghriss
- Upstream `SKILL.md` SHA-256: `938d0e350a0c2b0e2e6c3a9032542e062846d108e0f89dd27c798ba5b436397e`
- Upstream `agents/openai.yaml` SHA-256: `2c51291283dcefdca43ca6b0c08172f225c7c26a9783ec444d6bdfa51ca96f8f`
- Upstream `agents/gemini.toml` SHA-256: `c35d2c2afd463cfc772bcc98bf45e1c549f1a62529477f9e7e204b1276a40c5c`
- Repository `LICENSE` SHA-256: `8acbb618089b738404f76ac60fca1aaa995d9a87995eddf95f0b777acd7f7d2c`

## Codex compatibility deltas

1. Removed the unsupported top-level `disable-model-invocation` frontmatter key.
2. Replaced the upstream explicit-only discovery description with discriminating semantic triggers and set `agents/openai.yaml` to `allow_implicit_invocation: true` at the user's request. Generic brevity, formatting, bullets, and ordinary tasks remain negative controls.
3. Added `metadata.active_route: "PAISHU Source Route"`, a pinned upstream identity, version metadata, and this attribution record.
4. Scoped semantic selection to the current task and its continuation turns, while preserving session persistence only for explicit `$i-have-adhd` invocation. Neither path grants startup, global, always-on, background, durable-memory, tool, or cross-session authority.
5. Clarified the existing harness-priority exception to include developer instructions, the current user request, and applicable project rules.
6. Copied the repository MIT license into this Skill directory so redistribution retains the required notice.
7. Added a PAISHU-authored positive/negative semantic-routing fixture; it is evaluation evidence, not an upstream file or a global routing rule.

The ten output-shaping rules, their examples, and the session stop phrases are otherwise preserved. Invocation policy is the intentional PAISHU delta described above. No repository plugin, hook, script, extension, or always-on installer was imported.
