---
name: paihang-ljg-plain
description: Rewrite supplied Chinese text into clear, natural plain language without changing verified facts or the intended conclusion. Use only when the user explicitly asks to simplify, explain plainly, or remove jargon from existing text; do not use as a general writing router.
---

# <UserName> 白话表达

Copyright © 2026 <UserName>. All rights reserved.

This is an explicit-only editing Skill. It turns user-supplied or otherwise verified Chinese text into language a defined reader can understand quickly. It is not an author imitation mode, a fact-finding mode, a general content router, or a promise to make complex issues simpler than they are.

## Use Boundary

Use only when the user explicitly asks for `<UserName>-ljg-plain`, 白话表达、通俗解释、去术语化，or equivalent wording for a supplied text or a verified factual draft.

Before editing, identify:

- the intended reader and use context;
- the source text or a verified factual base;
- facts, numbers, names, commitments, and qualifications that must remain unchanged.

If the factual base is incomplete or the text depends on current claims, preserve the uncertainty or ask for the source. Do not research, browse, call external services, install tools, or access accounts under this Skill.

## Workflow

1. State the original message in one sentence before rewriting. If no central message can be identified, ask a short clarifying question.
2. Keep the claim, evidence, limits, and action unchanged. Split only genuine multi-step ideas; do not remove material qualifications merely to make text shorter.
3. Replace abstract nouns, stacked modifiers, unexplained acronyms, and passive constructions with everyday words and active subjects where accuracy permits.
4. Put the conclusion or action first, then explain why. Use short paragraphs, concrete verbs, and examples only when they are supported by the supplied facts.
5. Run a fidelity check: compare every factual assertion, number, date, condition, and named entity with the source. Flag any sentence that cannot be simplified without changing its meaning.

## Avoid

- Do not imitate, attribute, or simulate any named author's voice.
- Do not invent examples, proof, definitions, data, policy, legal advice, or certainty.
- Do not turn a qualified statement into an absolute one.
- Do not erase necessary technical terms; define them once in plain words when they must remain.
- Do not use hidden persuasion, sensational language, or false promises to make prose feel simpler.

## Output

Return:

```text
白话版
<rewritten text>

保留的关键信息
- <facts, conditions, or terms kept unchanged>

需要确认（如有）
- <unsupported or ambiguous point>
```

<!-- <UserName>_META updated_at=2026-08-08T01:53:00+08:00 last_verified_at=2026-08-08T01:53:00+08:00 authority_scope=canonical-portable source_hash=sha256:722e2b6b3b4067e529e0a6e0411ed0b93c8fc8f556ba919aabcbb0e5b334a7f7 freshness_status=current supersedes=none -->
