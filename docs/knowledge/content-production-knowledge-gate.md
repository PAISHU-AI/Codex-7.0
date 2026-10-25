# Content Production Knowledge Gate

## Read When

Before producing final or near-final Office / Creative content in this workspace.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: Project assistant + Rule Governor + Office Expert +
Content Expert under the sole `PAISHU Source Route`.

## Update Trigger

Content-production policy, local knowledge categories, source-submission rules, or routing files change.

## Validation

`content-knowledge-gate-style.md` exists in Canonical Portable and its authorized Live execution mirror, the active V7.0 prompt pair and routing files mention it, and `bash scripts/final_release_check.sh` passes.

## Purpose

Content production must be grounded in the user's local knowledge base.

The assistant should not produce final user-specific content from generic assumptions when the workspace has no related knowledge entry.

## Applies To

This gate applies before producing final or near-final:

- articles, speeches, scripts, social posts, newsletters, copywriting, ads;
- cards, posters, group newspapers, brand publishing content;
- PPT/deck/courseware text, reports, proposals, strategy memos, business analysis;
- legal/policy/tender drafts, FAQ, SOP, customer-facing material;
- product, case, people, research, culture, IP, ecommerce, or event materials.

## Does Not Apply To

- code-only work, debugging, release, migration, or runtime governance;
- mechanical formatting, conversion, translation, or proofreading when the user supplied all source content and no new factual claims are added;
- pure brainstorming, outline, or question-list work that is not a final content deliverable.

## Gate Sequence

1. Identify the subject, audience, deliverable type, and required knowledge categories.
2. Query the current `KNOWLEDGE_INDEX.md` and `TAG_INDEX.md` for new-contract assets, then use `SOURCE_INDEX.md` and `VERSION_INDEX.md` to resolve source and version authority. Legacy assets remain discoverable through their governed metadata.
3. Query the global vector service with `paishu-kb search "<subject or factual question>"` when its health check passes; use the result only to locate likely governed knowledge.
4. Search the matching folders under `knowledge-retrieval/` when the service is unavailable, has no relevant results, or source verification needs more context. Exclude WORKSPACE, ARCHIVE, EXPORT, INBOX, source-evidence folders, staging, and derived projection copies from default fact retrieval.
5. Read the returned or discovered formal knowledge Markdown and, when the claim is important, conflicting, stale, or incomplete, read the registered original source. Vector chunks and filename dates do not replace source validation.
6. State the used knowledge file, source date, verification/freshness state, source ID, and registered location when reporting internal facts.
7. If relevant knowledge exists but is incomplete, ask for missing source material before making unsupported claims.
8. If no related knowledge exists, stop content production and ask the user to submit source material.

## Ask-User Requirement

When no related knowledge exists, ask the user to submit or point to:

```text
1. 主题/对象
2. 产品、人物、案例、制度、FAQ、SOP 或研究资料
3. 允许引用的来源或禁用内容
4. 交付格式
```

The assistant may provide the checklist above, but must not produce final content until usable source material exists.

## Relationship To Passive Trigger Discipline

This gate does not make `knowledge-retrieval/` a background ingestion system.

The folder and global service remain passive. The gate activates only after the user's request is identified as content production; the service is a retrieval accelerator, not an automatic ingestion daemon.

## Validation Checklist

- `content-knowledge-gate-style.md` exists in the canonical portable runtime:
  - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/`
  - live `$HOME/.codex/skills/yonghu-preferences/user-skills/`
- `INDEX.md`, `routing-core.md`, `skill-router-style.md`, and the runtime-version-declared V7.0 prompt pair mention the gate.
- `docs/knowledge/local-knowledge-base-workflow.md` and `knowledge-retrieval/README.md` explain the gate.
- When the global service is deployed, `paishu-kb health` and a relevant `paishu-kb search` succeed before retrieved content is used.
- `bash scripts/final_release_check.sh` passes.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T04:50:23+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
