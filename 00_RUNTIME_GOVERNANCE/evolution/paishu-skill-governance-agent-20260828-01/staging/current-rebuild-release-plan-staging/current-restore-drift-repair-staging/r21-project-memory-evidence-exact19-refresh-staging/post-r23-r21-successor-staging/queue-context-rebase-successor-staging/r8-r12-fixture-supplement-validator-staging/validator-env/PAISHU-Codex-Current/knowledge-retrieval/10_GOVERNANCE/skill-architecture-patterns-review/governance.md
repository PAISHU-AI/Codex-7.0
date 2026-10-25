# Governance

元数据：{id: GOV-SKILL-ARCH-001-GOV | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Authority

This asset is a local knowledge governance review item. It is not a Skill, not a runtime prompt, not a Portable Runtime mutation, not a Live mirror instruction, and not a Current package source.

## Source Handling

- Raw transcript remains only in the governed intake source package.
- This folder contains no raw conversation text, account identifiers, thinking content, tool result content, generated Skill bodies, install commands, or attachment content.
- Source hashes are retained for audit traceability.

## Use Boundary

Allowed:

- Use as a review checklist for Skill architecture design.
- Use as a source for future PAISHU-owned Skill Factory guidance after current Portable verification.
- Use to explain why a Skill should be single-file or multi-file.

Not allowed without separate review:

- Installing any generated Skill.
- Promoting any asset to `portable-runtime/.codex/skills/`.
- Mirroring to `$HOME/.codex/skills`.
- Rebuilding Current.
- Treating external platform facts or historical tool outputs as current facts.
- Creating a third route or competing source authority.

## Maintenance

- Status remains `review` until PAISHU Rule Governor approves active governance use.
- Before any runtime use, compare against current `portable-runtime/.codex/skills/`, `AGENTS.md`, `.ai_project.md`, and active audit scripts.
- If converted into a real Skill or governance rule, create a separate exact-plan task with Portable-first verification.
- If vector projection is later requested, preserve `review/confidential` state and verify source/projection parity.

## Open Review Items

- 【待审核】Whether this should merge into an existing Skill Factory governance asset.
- 【待审核】Whether current Codex nested skill discovery supports every proposed structure.
- 【待补充】Current validated examples from PAISHU-owned skills.
