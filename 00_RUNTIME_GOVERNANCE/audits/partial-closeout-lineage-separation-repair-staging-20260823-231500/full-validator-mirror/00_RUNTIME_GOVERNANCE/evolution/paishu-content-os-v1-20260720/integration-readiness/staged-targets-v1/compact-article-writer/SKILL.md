---
name: compact-article-writer
description: >-
  Create, rewrite, compress, or diagnose Chinese micro, short, and medium-length articles
  of roughly 100-2500 Chinese characters for social posts, public-account notes, opinion
  pieces, explainers, product stories, knowledge posts, newsletters, and spoken-friendly
  content. Use when one core idea must land quickly with a hook, concrete scene, clear
  value, natural voice, and platform-appropriate rhythm. Route long-form work above about
  2500 Chinese characters or multi-section deep essays to master-voice-writer. Do not use
  for advertising strategy, unsupported current facts, or exact imitation of a living
  author's style.
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# Compact Article Writer

Write one clear thing that a reader can understand, feel, or act on before attention runs
out. Short does not mean shallow; it means every sentence has a job.

## Length router

| Form | Default length | Best for |
|---|---:|---|
| `MICRO` | 100-300 Chinese characters | one observation, one turn, one takeaway |
| `SHORT` | 300-800 | social article, compact story, sharp explanation |
| `MEDIUM` | 800-2500 | developed argument, product story, knowledge article |
| `COMPRESS` | target supplied by user | shorten without losing claim, evidence, or action |
| `REWRITE` | preserve source scope | rebuild clarity, rhythm, and human voice |
| `DIAGNOSE` | no fixed length | identify why a draft drags, blurs, or feels AI-written |

If the task needs more than one major thesis, a deep multi-section narrative, or more than
about 2500 Chinese characters, route to `master-voice-writer`.

## Core contract

1. Lock one reader, one situation, and one central proposition.
2. Put the tension, result, or concrete scene near the front.
3. Use actions, objects, examples, and consequences before abstract labels.
4. Keep only evidence and context that earn space.
5. End when the promise is fulfilled; do not add a ceremonial summary.
6. Run `human-voice-polisher` as the final support pass without changing meaning.

## Intake

Recover from the user's material before asking:

- topic and central claim;
- target reader and reading scene;
- desired effect: understand, feel, decide, remember, or act;
- platform, length, tone, source facts, and prohibited claims;
- required CTA, if any.

Ask at most two questions. If safe, proceed with labeled assumptions instead of blocking.

## Five-beat engine

### 1. Pin the one-line truth

Write a sentence that contains the article's object, reader relevance, and real change.
If it contains two “and” clauses or several promises, narrow it.

### 2. Choose the opening move

Use one, not all:

- concrete scene;
- reader's real question;
- counter-intuitive judgment;
- visible result or cost;
- action already in progress;
- contrast grounded in evidence.

Avoid “随着……发展”“在当今时代”“众所周知” and generic importance claims.

### 3. Build the smallest sufficient spine

| Form | Default spine |
|---|---|
| `MICRO` | scene/judgment -> turn -> takeaway |
| `SHORT` | hook -> one proof/example -> meaning -> action/landing |
| `MEDIUM` | hook -> reader situation -> 2-4 evidence moves -> implication -> landing |

Structure serves the proposition. Do not force numbered sections into a short article.

### 4. Draft with the four craft lenses

Read [method-kernel.md](references/method-kernel.md) when drafting:

- **precision and omission**: active verbs, exact nouns, selected detail, no over-explaining;
- **meaning in use**: show how a term works in the reader's actual situation;
- **reader value**: translate features or ideas into a concrete change for the reader;
- **voice and rhythm**: one specific speaker, varied sentence length, no generic AI cadence.

### 5. Cut and land

Delete:

- repeated thesis statements;
- adjectives that carry no evidence;
- examples that prove the same point twice;
- transition labels that do not express a real relation;
- endings that merely announce the article is ending.

Land on one of: decision, action, image, consequence, question worth keeping, or a concise
line that genuinely follows from the article.

## Platform and purpose routing

Read [format-matrix.md](references/format-matrix.md) when the platform or purpose changes
the structure. Platform conventions never override source truth, compliance, or the user's
voice.

## Style-source boundary

Author style material is a technique library, not an identity costume. Translate requests
for exact imitation into a bounded craft profile such as:

- explanatory comic rhythm;
- literary allusion plus current event;
- narrative finance explanation;
- investigative scene and evidence chain;
- emotionally direct social commentary;
- concise observation and restrained implication.

Do not claim an author wrote, endorsed, or authorized the result. Do not inherit political,
commercial, or moral positions from a style source.

## Evidence and risk

- Current events, laws, figures, product claims, and quotations require source verification.
- Never invent a consumer pain, testimonial, performance result, price, or statistic.
- Label composite examples and fictional scenes.
- For legal, medical, financial, employment, or safety content, preserve caveats and route
  factual conclusions to the matching domain skill.

## Delivery

Default output:

1. title only when the format needs one;
2. finished article;
3. no process commentary unless the user asks.

For `DIAGNOSE`, return the central proposition, highest-impact 3-5 problems, cut/rebuild
plan, and one revised passage.

## Quality gate

- The first 20% earns the next 80%.
- One sentence can state the central proposition.
- Every paragraph either advances, proves, turns, or lands.
- Abstract terms are grounded in use, scene, or consequence.
- The draft contains no unsupported facts or invented reader psychology.
- The last paragraph adds value rather than repeating the opening.
- `human-voice-polisher` finds no blocker-level AI-tone pattern.

For structured briefs:

```bash
python3 scripts/validate_article_brief.py brief.json
```

## Routing boundaries

| Need | Route |
|---|---|
| 100-2500 character Chinese article with one main proposition | `compact-article-writer` |
| Long-form, multi-section, deep narrative or essay | `master-voice-writer` |
| Final expression polish only | `human-voice-polisher` |
| Sales strategy and conversion copy | `content-strategy-master` -> `ad-copywriter` |
| Speech or stage delivery | `speech-writing-master` |

## PAISHU Content OS controlled support hook

<!-- PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:article.compact -->
This Skill is the single final owner for `article.compact`. After the host has selected `compact-article-writer` as that owner, use `$paishu-content-production-engine` only for an explicit PAISHU Content OS request or a host-controlled system-level support pass.

Compile `paishu-content-job/v1` with `vertical_id=article.compact`, `primary_owner=compact-article-writer`, and `single_final_owner=true`. Accept only `paishu-content-engine-result/v1` whose `primary_owner` and `return_to.owner_skill` both equal `compact-article-writer` and whose `engine_user_visible_final_allowed` is `false`. This vertical validates the returned invariants and emits the only user-visible final.

Do not use registry presence as proof of invocation, do not let the engine select or dispatch a vertical, and do not invoke the engine for simple one-off work that does not meet the controlled support gate.

