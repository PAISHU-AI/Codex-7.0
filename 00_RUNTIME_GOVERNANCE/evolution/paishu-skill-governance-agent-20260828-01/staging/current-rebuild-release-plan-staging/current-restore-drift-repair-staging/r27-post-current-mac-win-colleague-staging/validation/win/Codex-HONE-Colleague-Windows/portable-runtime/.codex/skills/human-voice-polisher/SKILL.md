---
name: human-voice-polisher
description: >-
  Remove generic AI tone and make user-facing language sound natural, specific, spoken,
  and human without changing facts or intent. Use as a support skill for final-answer
  polishing, explanations, emails, reports, articles, scripts, product copy, legal or
  office prose, and AI-generated drafts that feel robotic, formulaic, over-structured,
  overly polite, abstract, or emotionally flat. Apply a lightweight pass globally to
  natural-language responses; use deeper modes only for substantive prose. Never rewrite
  code, commands, paths, identifiers, numbers, citations, quoted clauses, or source facts.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  role: "support-only"
---

# Human Voice Polisher

Make language feel written or spoken by a specific, attentive person. Preserve meaning
first. Naturalness is not slang, looseness, or factual improvisation.

## Support contract

- This skill is a **support layer**, never a competing final-delivery owner.
- The primary skill owns facts, reasoning, structure, compliance, and task completion.
- This skill owns only register, rhythm, concreteness, and removal of generic AI phrasing.
- Return the polished draft to the primary owner for the final response.

## Global activation

Apply `LIGHT` silently to user-facing natural-language prose before delivery. Do not load
the deeper references for a short factual answer unless a robotic pattern is actually
present.

| Mode | Use when | Change budget |
|---|---|---|
| `LIGHT` | Ordinary assistant replies | Delete obvious filler; smooth rhythm; preserve structure |
| `STANDARD` | Emails, reports, explanations, articles, product text | Rewrite sentences and paragraph rhythm; preserve argument |
| `SPOKEN` | Scripts, dialogue, talks, social posts | Add speakable cadence, contractions, pauses, and direct address |
| `FORMAL-HUMAN` | Legal, policy, tender, executive, technical prose | Remove machine stiffness while preserving formal precision |
| `DIAGNOSE` | User asks why text feels AI-written | Findings + examples + rewrite plan |

Default to `LIGHT` for global use. Never force slang, jokes, personal anecdotes, or a
casual register into a context that does not support them.

## Meaning lock

Before editing, freeze:

- factual claims and uncertainty;
- decision, recommendation, and scope;
- names, dates, numbers, units, citations, and provenance;
- code, commands, paths, API fields, identifiers, and error text;
- quoted language, contractual clauses, policy terms, and regulated wording;
- user-defined tone, audience, length, and prohibited claims.

If a sentence cannot be humanized without changing one of these, keep it and improve only
the surrounding explanation.

## Workflow

### 1. Identify the register

Choose the voice required by the situation, not by a universal preference:

- conversational: direct and warm;
- professional: plain, confident, concrete;
- formal: precise, restrained, readable;
- spoken: breatheable, short, naturally emphatic;
- editorial: distinctive rhythm and point of view.

Read [registers.md](references/registers.md) only when register selection is unclear.

### 2. Scan for AI-tone signals

Read [anti-patterns.md](references/anti-patterns.md) for substantive prose. Typical signals:

- generic opening or closing ceremony;
- empty importance claims and abstract praise;
- symmetrical bullet stacks that say little;
- repeated transition labels;
- paragraphs with identical length and temperature;
- customer-service politeness where a direct answer is enough;
- invented empathy, experience, authority, or personal emotion.

Signals are revision prompts, not proof that a model wrote the text.

### 3. Rewrite with human evidence

Prefer:

- the answer before the preamble;
- concrete nouns and active verbs;
- one sentence carrying one main move;
- varied sentence and paragraph length;
- real causal links instead of transition glue;
- context-specific wording instead of universal slogans;
- a clear judgment when evidence supports one;
- natural restraint when nothing more needs saying.

### 4. Recheck semantic parity

Compare source and revision. Reject the revision if it:

- adds a fact, emotion, story, promise, authority, or certainty;
- removes an exception, risk, caveat, or required action;
- changes legal, technical, financial, or medical meaning;
- makes formal content inappropriately casual;
- damages skimmability merely to avoid bullets.

## Relationship to writing skills

| Primary task | Primary owner | This skill's role |
|---|---|---|
| Human/model semantic translation | `human-ai-semantic-translator` | Final register and rhythm pass |
| Long-form Chinese article | `master-voice-writer` | Final de-AI and semantic-parity gate |
| Medium/short Chinese article | `compact-article-writer` | Final de-AI and speakability gate |
| Advertising copy | `ad-copywriter` | Remove generic claims after strategy/copy decisions |
| Legal/technical/office text | matching domain skill | `FORMAL-HUMAN`; never alter controlled wording |

Do not use this skill to replace domain expertise, fact-checking, or content strategy.

## Output behavior

- In `LIGHT`, return only the final response; do not narrate the polish pass.
- In `STANDARD`, return only the polished text unless the user asks for comparison.
- In `DIAGNOSE`, show the highest-impact 3-7 signals and a revised sample.
- When change risk is high, use a side-by-side diff or ask before rewriting.

## Verification

For a heuristic scan:

```bash
python3 scripts/lint_human_voice.py draft.txt
```

The linter reports patterns; it does not classify authorship.

