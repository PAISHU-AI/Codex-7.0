---
name: search-content-optimizer
description: >-
  Audit, brief, restructure, and refresh useful content for organic search and generative
  answer discovery. Use when an article, landing page, knowledge page, FAQ, report, or
  content cluster needs search-intent mapping, entity and question coverage, source-backed
  content gaps, metadata, internal-link guidance, structured-data candidates, or a
  measurement plan. Do not promise rankings, stuff keywords, mass-produce doorway pages,
  replace technical SEO implementation, or optimize unsupported claims.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Search Content Optimizer

Improve discoverability by making an asset more useful, answerable, attributable, and easy
to navigate. Search visibility is an outcome to measure, never a guaranteed deliverable.

## Ownership boundary

This Skill owns content-level search optimization. It does not own crawling fixes, site
performance, CMS deployment, schema implementation, link buying, or the underlying subject
matter.

| Need | Owner |
|---|---|
| Search intent, content gaps, answer structure, metadata brief | `search-content-optimizer` |
| Content strategy and audience proposition | `content-strategy-master` |
| Finished article or copy | matching writing or copy Skill |
| Claims and citations | `content-evidence-auditor` as support |
| Technical implementation | frontend, web, performance, or deployment Skill |

Keep one user-facing final-delivery owner. When optimization is support for a finished
article, return a brief or bounded revisions to that owner.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `AUDIT` | An asset already exists | prioritized search-content findings |
| `BRIEF` | A new asset or cluster is planned | source-backed content brief |
| `OPTIMIZE` | Structure and wording need revision | bounded optimized draft or change set |
| `REFRESH` | Rankings, facts, products, or questions changed | freshness plan and updated sections |
| `CLUSTER` | Several related assets need roles | topic and internal-link map |

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured
brief. Read [source-attribution.md](references/source-attribution.md) for provenance or
redistribution questions.

## Workflow

### 1. Establish the real search task

Recover:

- target audience, market, language, and decision stage;
- asset type and business or public-service purpose;
- primary question and the action after the answer;
- existing page, competing assets, analytics, and query evidence;
- publication constraints, sources, freshness date, and prohibited claims.

Do not treat a keyword list as user intent. Separate informational, comparative,
transactional, navigational, troubleshooting, and post-purchase needs.

### 2. Verify current platform constraints

When recommendations depend on current search-engine, structured-data, publisher, or AI
answer behavior, inspect current official documentation before advising. Distinguish:

- documented platform requirement;
- observed performance signal;
- industry hypothesis;
- unknown.

Do not present a correlation, anecdote, or tool score as a ranking rule.

### 3. Build query and question clusters

Group queries by the answer and next action they require, not by superficial word overlap.
For each cluster, record:

- primary intent and reader state;
- representative questions and terminology variants;
- required answer depth;
- decision, proof, comparison, or action the page must support;
- whether this asset should own the query or link to another owner.

One page should not absorb incompatible intents merely to increase keyword coverage.

### 4. Map entities and evidence

Identify the people, products, organizations, concepts, places, dates, standards, and
relationships the reader needs. Use stable terminology and define ambiguous entities in
context. Link factual sections to current primary or authoritative sources.

Use `content-evidence-auditor` for material current, comparative, legal, financial,
medical, policy, or performance claims. Search optimization cannot make weak evidence
publishable.

### 5. Diagnose content gaps

Compare the intended answer against the current asset, source corpus, user questions,
analytics, and credible competing coverage. Classify each gap:

- missing answer;
- unclear definition or entity;
- unsupported claim;
- weak comparison or decision aid;
- stale fact;
- poor information hierarchy;
- missing internal path;
- format mismatch;
- technical handoff.

Give every material gap evidence. Do not copy competitor text or reproduce their outline
mechanically.

### 6. Design the smallest useful page plan

Order sections by reader need:

1. direct answer or outcome;
2. context and boundaries;
3. evidence, examples, process, or comparison;
4. exceptions and risks;
5. next action and related internal path.

Use headings that describe real questions or decisions. Add tables, steps, FAQs, examples,
or media only when they improve comprehension. Avoid formulaic FAQ bloat.

### 7. Specify discovery surfaces

Provide only evidence-backed recommendations for:

- title and meta description;
- visible page heading and summary;
- internal links and anchor purpose;
- image or media context and alt-text intent;
- structured-data candidates for technical review;
- author, date, source, update, and ownership signals;
- concise passages that answer questions without stripping necessary caveats.

Structured-data suggestions are candidates, not implementation claims. Never add markup
for content that users cannot see or that the page does not actually contain.

### 8. Define measurement and refresh

Track a baseline and a decision window. Choose metrics that match intent, such as qualified
impressions, relevant queries, engagement with the answer, assisted conversion, internal
path use, citations or mentions where observable, and content freshness. Record what would
trigger revision or retirement.

Do not declare success from a single ranking screenshot or a short-term traffic spike.

## Delivery

For an audit, return prioritized findings with evidence, expected reader impact, effort,
and owner. For a brief, return query clusters, entity map, gaps, page plan, source map,
discovery surfaces, technical handoff, and measurement plan.

Validate a JSON brief with:

```bash
python3 scripts/validate_search_brief.py search-brief.json
```

## Quality gate

- Primary intent, audience, market, and next action are explicit.
- Every major factual gap has source evidence or is labeled unknown.
- Query clusters represent different answer needs, not keyword permutations.
- Page structure serves readers before algorithms.
- No ranking guarantee, keyword stuffing, doorway pattern, or copied competitor outline.
- Metadata and structured-data guidance match visible page content.
- Technical changes are handed to the correct implementation owner.
- Measurement includes a baseline, decision window, and refresh trigger.

## <UserName> Programmatic Page Viability Gate

Before proposing scaled pages, define the unique reader job, distinct evidence,
meaningful variation, canonicalization rule, editorial review sample, and
retirement signal. Do not publish keyword permutations, cloned competitor
outlines, thin location pages, or doorway pages merely because a template can
generate them.

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
