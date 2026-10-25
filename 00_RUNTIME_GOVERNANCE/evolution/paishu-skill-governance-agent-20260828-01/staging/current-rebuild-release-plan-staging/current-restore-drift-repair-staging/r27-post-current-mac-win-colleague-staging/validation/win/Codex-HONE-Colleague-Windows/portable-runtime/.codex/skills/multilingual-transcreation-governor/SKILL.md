---
name: multilingual-transcreation-governor
description: >-
  Govern multilingual transcreation that preserves approved intent, factual claims, brand
  voice, terminology, reader action, and compliance boundaries while adapting culture,
  rhetoric, examples, length, and channel conventions. Use when marketing, editorial,
  product, campaign, script, report, or public-facing content needs a locale brief,
  terminology lock, unit-level adaptation, back-translation, semantic-delta ledger, native
  review, or cross-market QA. Do not use for technical software i18n, unreviewed legal or
  regulated translation, unsupported cultural stereotypes, or silent changes to facts.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Multilingual Transcreation Governor

Create target-language content that performs the same approved job without pretending that
literal wording, cultural effect, and legal meaning are automatically equivalent.

## Ownership boundary

This Skill owns the cross-language intent contract, adaptation, semantic-delta review, and
handoff. It does not own app internationalization, source facts, legal approval, brand
strategy, or automatic publication.

| Need | Owner |
|---|---|
| Locale brief, transcreation, back-translation, semantic-delta QA | `multilingual-transcreation-governor` |
| UI strings, locale formatting, pluralization, RTL, translation keys | `i18n` |
| Brand voice contract and channel overlay | `brand-voice-governor` |
| Claim and citation verification | `content-evidence-auditor` as support |
| Legal or regulated local-market conclusion | selected qualified domain owner |

Keep one final artifact owner. Reviewers and support Skills may block or calibrate wording,
but they do not emit a competing translated artifact.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `BRIEF` | Market, audience, intent, or locks are unclear | locale and adaptation brief |
| `TRANSCREATE` | An approved source is ready | governed target-language artifact |
| `COMPARE` | Several target directions need a decision | evidence-backed variant comparison |
| `QA` | Existing localized content may have semantic drift | delta ledger and repair set |
| `REFRESH` | Source, glossary, claims, or market rules changed | impacted units and new version |
| `HANDOFF` | Design, publishing, or implementation will follow | bounded locale packet |

Choose one primary mode. Do not rebuild an entire locale system for a single literal label.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured
transcreation packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Workflow

### 1. Lock source authority

Freeze the exact source version, owner, approval state, rights, source locale, material
claims, mandatory disclosures, and prohibited changes. Generated or unapproved source text
cannot become semantic authority merely because it is well written.

### 2. Build the locale brief

Record target locale, market, audience, channel, reader state, intended action, register,
length and layout constraints, cultural context, distribution boundary, reviewer roles,
and release date. Treat language and market as separate fields; one language can serve
several markets with different expectations and rules.

### 3. Segment and classify meaning units

Assign stable IDs to headlines, claims, paragraphs, CTAs, captions, disclosures, labels,
and scripted lines. Classify each unit as:

- `locked`: names, numbers, claims, legal text, product terms, or approved identifiers;
- `adapted`: meaning stays fixed while wording and examples may change;
- `recreated`: rhetorical form may change to reproduce the approved effect.

Do not recreate a unit whose factual or legal meaning is locked.

### 4. Govern terminology and claims

Build an approved glossary with source term, target term, context, do-not-translate rule,
forbidden rendering, owner, and version. Link every material claim to approved sources and
record whether the target wording is equivalent, deliberately qualified, or blocked.

Numbers, dates, guarantees, prices, performance, eligibility, policy, and safety language
remain locked until an authorized owner approves a change.

### 5. Adapt culture without stereotyping

Evaluate idioms, humor, metaphors, examples, social norms, taboo topics, formality,
pronouns, units, date and currency display, reading direction, accessibility, and platform
conventions. Replace a reference only when the new reference performs the same approved
function and does not introduce an unsupported claim or stereotype.

### 6. Produce bounded target variants

Create one primary target plus alternatives only where a real decision exists, such as a
headline, slogan, CTA, or spoken line. Explain the tradeoff in effect, register, length,
and risk. Do not present arbitrary synonyms as meaningful strategic options.

### 7. Back-translate and record semantic deltas

Back-translate material units independently enough to expose meaning drift. Record each
delta as intentional or unresolved, with affected unit, claim, rationale, risk, and
approver. Check omissions, added promises, weaker disclosures, changed agency, altered
certainty, and different reader action.

An intentional delta is not automatically acceptable; it needs an owner and reason.

### 8. Run native, brand, domain, and format review

Require a competent target-language reviewer for release-ready content. Add brand, domain,
legal, or compliance review when the material requires it. Then check line length,
truncation, typography, names, links, subtitles, captions, placeholders, right-to-left
behavior, and channel rendering with the implementation owner.

AI review can identify risks but cannot invent organizational or legal approval.

### 9. Version and hand off

Freeze source and target versions, glossary, unit map, claims, deltas, approvals, unresolved
questions, and refresh triggers. Design and publishing owners receive the approved target
artifact plus the meaning locks they must preserve.

## Delivery

Return:

1. source authority and locale brief;
2. unit classification and terminology glossary;
3. approved target artifact and bounded variants;
4. claim-equivalence map;
5. back-translation and semantic-delta ledger;
6. cultural, compliance, and format risks;
7. reviewer decisions and unresolved questions;
8. version and implementation or publication handoff.

Validate a JSON packet with:

```bash
python3 scripts/validate_transcreation_packet.py transcreation-packet.json
```

## Quality gate

- Source version, target locale, market, channel, audience, and reader action are explicit.
- Every unit has a declared locked, adapted, or recreated treatment.
- Claims and controlled terminology remain source-linked and reviewable.
- Back-translation covers every material unit and records intentional deltas.
- Ready status contains no blocked claim, unresolved delta, pending term, or open unknown.
- Target-language and brand reviews pass; domain and legal review are added when applicable.
- Cultural adaptation avoids stereotypes and does not invent proof.
- Layout or publishing changes cannot silently alter approved meaning.

