# Content Knowledge Gate Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.1 |
| Owner | 任务入口与路由专家 + 运行时治理专家 |
| Last Updated | 2026-07-15 |

## Purpose

Define the mandatory knowledge-base grounding gate before content production.

This is a content-production gate, not a background ingestion daemon. It preserves passive trigger discipline while preventing generic, hallucinated, or unsupported content deliverables.

## Trigger Conditions

Read before producing final or near-final Office / Creative content, including:

- articles, speeches, scripts, social posts, copywriting, ads, posters, cards, newsletters, group newspapers;
- PPT/deck/courseware text, reports, proposals, strategy memos, business analysis, research summaries;
- brand, product, case, people, culture, IP, ecommerce, event, tender, legal/policy, SOP, FAQ, or customer-facing materials;
- any deliverable that makes factual, brand, product, case, policy, operational, or institutional claims for the user.

Do not use this gate for:

- code-only implementation, debugging, release, migration, or runtime governance work;
- mechanical formatting, conversion, translation, or proofreading when the user supplied all source content and no new factual claims are added;
- pure brainstorming, outline, or question-list work that is explicitly not a final content deliverable.

## Mandatory Gate

Before producing content, do this in order:

1. Identify the content subject, audience, deliverable type, and required knowledge categories.
2. When `paihang-kb health` passes, query the global vector service with a subject-specific question to find likely evidence.
3. Search the project-local `knowledge-retrieval/` categories when the service is unavailable, has no relevant result, or more source context is needed.
4. Read the relevant source files before writing. A retrieved vector chunk is a pointer, not an authority by itself.
5. If relevant local knowledge exists but is incomplete, mark gaps and ask for the missing source before making unsupported claims.
6. If no relevant local knowledge exists, stop content production and ask the user to submit source material.

The assistant may provide an intake checklist or upload/request template, but must not produce the final content until the user provides usable source material or points to an existing knowledge entry.

## Search Targets

Default category mapping:

| Content need | Search first |
|---|---|
| FAQ / customer answers | `knowledge-retrieval/01_FAQ/` |
| SOP / operation process | `knowledge-retrieval/02_SOP/` |
| People / experts / roles | `knowledge-retrieval/03_PEOPLE/` |
| Products / services / SKUs | `knowledge-retrieval/04_PRODUCTS/` |
| Cases / testimonials / projects | `knowledge-retrieval/05_CASES/` |
| Research / market / topic background | `knowledge-retrieval/06_RESEARCH/` |
| Policies /制度 / compliance | `knowledge-retrieval/07_POLICIES/` |
| APIs / interfaces / technical docs | `knowledge-retrieval/08_TECH_INTERFACES/` |
| Retrieval-ready source packs | `knowledge-retrieval/09_RAG_MATERIALS/` |
| Metadata / schema / review rules | `knowledge-retrieval/10_GOVERNANCE/` |
| Compiled knowledge skills | `knowledge-retrieval/99_COMPILED_SKILLS/` |

Also read `knowledge-retrieval/README.md` and `docs/knowledge/local-knowledge-base-workflow.md` when category routing is unclear.

## Ask-User Template

When no related knowledge exists, ask briefly:

```text
我需要先读取相关本地知识库才能生产这类内容。当前没有找到可用条目，请提交或指定：
1. 主题/对象：
2. 产品、人物、案例、制度、FAQ、SOP 或研究资料：
3. 允许引用的来源或禁用内容：
4. 交付格式：
```

## Forbidden Behaviors

- Do not fabricate product, brand, case, policy, legal, research, people, or company facts when no local source exists.
- Do not use public/common knowledge as a substitute for the user's local knowledge base for user-specific deliverables.
- Do not silently skip the knowledge search for content production.
- Do not convert missing knowledge into confident final prose; ask for source material first.
- This gate belongs to `<UserName> Source Route`; do not create or imply another active route for it.

## Acceptance Checks

- Relevant `knowledge-retrieval/` categories were searched.
- When the global vector service was available, its results were verified against the referenced source files.
- Relevant knowledge files were read before final content production.
- Missing knowledge caused a user-source request instead of unsupported output.
- Any uncertainty or missing source is marked before continuing.

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-07-05 | Created mandatory content-production knowledge gate: read related local knowledge first; if none exists, ask the user to submit source material before producing final content. | User requested a mechanism forcing content production to read related knowledge-base content and ask for submission when none exists. |
| 2026-07-15 | Added global vector-service retrieval as a source-discovery step while retaining direct source verification. | User requested a complete global backend database-level vector knowledge base. |
