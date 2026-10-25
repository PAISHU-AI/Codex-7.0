---
name: agent-skill-catalog-intake
description: Review large external Agent Skill catalogues such as awesome-agent-skills, select useful candidates, and route each candidate to skip, study, adapt, install-local, or distribute without bulk-installing unreviewed skills.
license: MIT
---

# Agent Skill Catalog Intake

## Purpose

Use this skill when a user provides a large Agent Skill catalogue, awesome list, marketplace index, or repository that mostly links to other skills rather than containing a small installable `SKILL.md` set.

The goal is to turn catalogue noise into a governed <UserName> intake decision. Do not treat a catalogue as an active runtime source by itself.

## Workflow

1. Inspect the provided repository or page before acting.
2. Confirm whether it contains installable `SKILL.md` folders or only links to external skill sources.
3. Record source evidence: URL, commit or retrieval date, license, entry count, catalogue sections, and whether any executable files are present.
4. Compare candidate skills against the current <UserName> portable runtime by capability, not by name alone.
5. Classify each meaningful candidate:
   - `skip`: duplicate, stale, unsafe, unsupported, too broad, unclear license, or not useful.
   - `study`: useful idea only; keep as source evidence or local knowledge, not runtime.
   - `adapt`: rewrite the mechanism into an existing <UserName>-owned skill or a new narrow <UserName> skill.
   - `install-local`: install a reviewed standalone skill into `portable-runtime/.codex/skills/` first, then sync live.
   - `distribute`: eligible for packaging only after license and attribution review.
6. Keep provider or vendor skills as adapters. Route generic user intent to the matching <UserName> capability owner first, then select a provider only after authority, auth, data, and cost checks.
7. For every accepted skill change, update the portable runtime first, generate manifests, run audits, then mirror to live runtime.
8. Remove checkout, staging, deferred candidates, and unselected source assets after validation unless the user explicitly asks to preserve a source copy.

## Required Checks

- No bulk install from a catalogue.
- No automatic remote setup, login, upload, spending, deployment, or provider mutation.
- No new active route beyond `<UserName> Source Route`.
- `Engineering` and `Content / Creative` remain lookup-only compatibility groups.
- Every accepted skill has concise frontmatter, a narrow trigger, local-use rationale, license evidence, and source attribution when derived from external material.
- Every skipped or unabsorbed source is cleaned from the workspace after the validated replacement exists.

## Output

Report:

```markdown
判断：Skip | Study | Adapt | Install-local | Distribute

吸收：
- ...

未吸收并清除：
- ...

验证：
- ...
```

## Source

This <UserName>-owned skill was adapted from the catalogue-review pattern in `VoltAgent/awesome-agent-skills`, not copied as a bulk install. See `references/source-attribution.md`.
