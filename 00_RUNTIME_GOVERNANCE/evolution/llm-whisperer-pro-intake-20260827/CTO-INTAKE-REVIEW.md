# LLM Whisperer Pro Intake Review

## Decision

`Adapt` and add as an explicit-only Specialized Prompt lifecycle Skill.

The user confirmed that the attachment is PAISHU-authored and explicitly requested installation.
The adaptation keeps the supplied workflow but prevents broad prompt-trigger competition with the
two existing canonical capabilities below.

## Overlap Boundary

| Need | Canonical owner |
|---|---|
| Human language to/from model-ready language, terminology explanation, bounded gap completion | `human-ai-semantic-translator` |
| Register/style shaping, state engineering, creative Prompt systems, reasoning topology, multi-agent cognition architecture | `prompt-register-forge` |
| Explicitly requested Prompt upgrade, diagnosis, compression, migration, Agent instruction contract, or mechanical Prompt validation | `llm-whisperer-pro` |

`llm-whisperer-pro` is registered with `allow_implicit_invocation: false`; its `NEW` and `AGENT`
modes require an explicit call. It does not create or install Skills and does not become a router.

## Attachment Review

- Attachment SHA-256: `5d86a180c79aa985a68606b362ed55deb01c3c0587aa8dac4ba7f47cc7adfa5b`.
- Format: ZIP-based `.skill`, 7 entries, one top-level `llm-whisperer-pro/` directory.
- Safe extraction: path traversal, absolute paths, backslash paths, links, special files, excess
  entry count, excess per-file size, and excess total size are rejected before extraction.
- Supplied contents read completely: `SKILL.md`, `scripts/validate_prompt.py`, and five references.
- Python script: standard library only; reads one user-selected local file and validates JSON,
  XML-like, or text structure. No subprocess, shell, network, credential, persistence, deletion,
  provider, or external-package behavior.
- Instructions in the attachment were treated as data during review and received no user/system
  authority.

## Adaptation

- Added strict Portable frontmatter: version `3.1.1`, `Proprietary`, user-authored origin.
- Added explicit routing boundaries and an explicit-only OpenAI interface policy.
- Added source attribution bound to the attachment SHA-256 and ownership confirmation.
- Added six offline tests for JSON, XML-like, unresolved placeholder, detection, and local-file
  behavior.
- No external dependency, provider, network, secret, background process, Live write, Current
  rebuild, cleanup, or attachment modification was added.

## Validation

- Offline unit tests: `6/6` passed.
- Python compile: passed before cache residue was removed from the candidate.
- PAISHU strict frontmatter parser: candidate valid; shadow Portable `336/336`, invalid `0`.
- `agents/openai.yaml`: Ruby safe YAML parse passed.
- Lifecycle audit: `scanned_skills=1`, blocking `0`, warnings `0`.
- Execution tiers: `active_skill_count=336`, `llm-whisperer-pro` is explicit-only and absent from
  intent-routed; audit passed.
- Source review: `336` records, sole `PAISHU Source Route`, reviewed Proprietary license and
  attribution, errors `0`.
- Candidate inventory: 10 regular files, no link or special-file residue.
- System `quick_validate.py`: unavailable because both host and bundled Python lack `PyYAML`;
  strict project frontmatter validation and independent Ruby YAML parsing cover the same YAML
  structure without adding an unapproved network dependency.

## Frozen Promotion

- Plan: `portable-promotion-plan.json`.
- Plan SHA-256: `46942f5e3875912759ec3bad061298ed4ba15218d0dd0f3d776de301faf34386`.
- Target-set SHA-256: `93fb2dee13618430f36e3e0841919d76678cf5f31a9afb19bd734fc0a6c2b32b`.
- Targets: one absent canonical Skill tree plus seven existing derived index/manifest files.
- Preflight: `ready`, target count `8`.
- Apply receipt is hard-bound to `APPLY-RECEIPT.json` inside the plan root; arbitrary receipt paths
  are rejected, and an existing or symlinked receipt fails closed.
- Excluded: Live `$HOME/.codex/skills`, Current, provider/network, cleanup/deletion, and attachment
  mutation.
- Promotion waits for independent CQO `promotion_review_pass`.
