# PAISHU IP Personal Knowledge Architecture v2

## Read When

Before classifying, creating, refreshing, linking, retrieving, reviewing, or
publishing PAISHU personal-IP knowledge, content assets, product knowledge,
growth evidence, methodology, AI assets, external research, or knowledge
governance records.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: CIO / Data Governance Owner + Knowledge Base Architect.
Domain reviewers retain product, content, brand, growth, compliance, data, and
AI review responsibility within their own scope.

## Update Trigger

The Johnny.Decimal areas/categories, entry-number ledger, IP business model,
content production lifecycle, cross-category relationship model, source/rights
policy, or current knowledge migration mapping changes.

## Validation

- Every item has one semantic home and one stable identity.
- Workflow state changes do not require moving the authoritative knowledge file.
- Every formal knowledge asset obeys the Markdown-first three-zone contract.
- High-volume card libraries use stable record IDs without exhausting the
  Johnny.Decimal address space.
- Existing knowledge assets are mapped by meaning and authority, never by old
  numeric folder name or vector publish sequence.

## Decision

The user's 00–69 architecture is retained as the business spine, but upgraded
into three independent coordinate systems:

```text
Semantic address:     Johnny.Decimal says where knowledge belongs.
Physical governance:  SOURCE / KB / GOVERNANCE says how evidence is stored.
Workflow state:       metadata says where work is in the production lifecycle.
```

These systems must never be collapsed into one directory tree. A file can keep
one stable physical path while its workflow state changes from idea to script,
shooting, editing, published, and reviewed.

## Why The Original Architecture Needed Upgrading

The original design has a strong commercial loop, but five structural risks:

1. **Classification and workflow are mixed.** `32 脚本创作中`、`33 待拍`、
   `34 已拍待剪` are states, not durable knowledge categories. Moving files
   between them repeatedly would break stable paths, source references, indexes,
   links, and vector source URIs.
2. **Binary assets and knowledge are mixed.** BGM, footage, images, spreadsheets,
   and raw metrics are evidence/data assets. They need Markdown catalog cards,
   but the binary files themselves do not belong in the formal KB folder.
3. **The high-volume card system can exhaust JD numbers.** A viewpoint, hook,
   topic, script, or content-performance library can exceed 99 records. JD
   addresses should identify stable collections; individual records need their
   own record IDs.
4. **External research and governance have no professional home.** The existing
   corpus contains industry reports, policies, technical interfaces, governance,
   source rights, and vector/retrieval records that do not belong in content,
   growth, methodology, or AI areas.
5. **RAG is treated like a content category in the old corpus.** `RAG` is a
   delivery/retrieval projection, not a semantic knowledge domain. Knowledge is
   classified by meaning first and projected later.

## Numbering Standard

### Johnny.Decimal Address

```text
Area:      00–09, 10–19, 20–29 ...
Category:  01, 11, 21, 31 ...
Entry:     21.01, 21.02 ... 21.99
```

Rules:

- An assigned JD entry is never reused, even after retirement.
- JD numbers indicate semantic location, not publication order, database ID,
  vector sequence, or workflow status.
- Existing paths such as `01_FAQ`, `02_SOP`, or vector files numbered `01–91`
  are not JD evidence and must not be mapped by numeric similarity.
- A topic and applicability scope retain one stable `knowledge_id` across
  versions; the JD entry and `knowledge_id` are related but not interchangeable.

### Scalable Record Identity

Use JD entries for bounded collections and independent knowledge documents.
High-volume collections use a separate immutable record ID:

```text
21.01  观点卡库
        POV-000001
        POV-000002

21.02  钩子卡库
        HOOK-000001
        HOOK-000002

31.01  选题主档
        TOPIC-000001
```

Canonical references are written as `21.01/POV-000001`. `21.01` remains the
single JD format; `POV-000001` is an entity identity, not another hierarchy.
Retired record IDs also remain unused.

## Physical Storage Contract

Each durable semantic asset is stored inside its JD category using the same
three-zone contract:

```text
knowledge-retrieval/
  20-资产层/
    21-内容资产库/
      <asset-slug>/
        README.md
        00_知识源文件_SOURCE/
        10_知识文档_KB/
        20_治理索引_GOVERNANCE/
```

The directory numbers above are semantic navigation. The three subfolders are
physical governance zones inside each asset:

- SOURCE stores original evidence and binary/raw material.
- KB stores only current UTF-8 Markdown knowledge.
- GOVERNANCE stores the four Markdown indexes and governance receipt.

This does not authorize renaming or moving current legacy assets. It defines the
target architecture for the reviewed refresh plan.

## Formal Architecture

### 00–09 System And Navigation

| Category | Name | Professional responsibility |
|---|---|---|
| `01` | 收集箱 | Temporary intake only. Every item has a next action and expiry; it is not a permanent knowledge home. |
| `02` | 知识库说明书 | Numbering, classification rules, naming, review cadence, access, and maintenance protocol. |
| `03` | 总索引与导航 | Derived current navigation across JD, knowledge IDs, tags, sources, and relationships; it is not factual authority. |
| `04` | 待审核与缺口队列 | Missing sources, conflicts, overdue reviews, permission gaps, and proposed relationships awaiting human decision. |
| `05–09` | Reserved | Remain unassigned until a stable repeated need exists. |

### 10–19 Strategy — Who I Am And What I Sell

| Category | Name | Core modules |
|---|---|---|
| `11` | 身份、定位与品牌边界 | Target audience, pain/question library, positioning statement, differentiation, personal story bank, brand voice, prohibited claims, and “do not do” boundary. |
| `12` | 产品与商业化体系 | Product ladder, course/salon/service cards, offer and delivery boundary, pricing/package evidence, transaction path, and product-version relationships. |
| `13` | 用户与需求洞察 | Interview/research evidence, voice of customer, scenario/jobs, objection taxonomy, demand changes, and verified need hypotheses. |
| `14–19` | Reserved | Future strategy modules require a stable owner and non-overlapping scope. |

Improvement: frequently changing conversion metrics do not live in product
cards. Product documents link to the authoritative measurement definitions and
period records in Area 40.

### 20–29 Reusable Asset Layer — Ammunition, Not Work-In-Progress

| Category | Name | Core modules |
|---|---|---|
| `21` | 内容表达资产 | Viewpoint cards, hook cards, narrative frameworks, metaphor/meme register, quote cards, teaching blocks, and reusable proof fragments. |
| `22` | 成交与关系资产 | Objection handling, private-domain conversation patterns, sales enablement, follow-up, and service transition language. |
| `23` | 多媒体素材目录 | BGM, footage, empty shots, clothing, locations, props, image/video references, usage history, and rights status. KB contains catalog cards; binary files remain SOURCE. |
| `24` | 证据、案例与声明 | Authorized customer cases, testimonials, outcome evidence, permission status, claim boundaries, and citation-ready proof. |
| `25` | 模板与组件 | Reusable outlines, production briefs, checklists, visual components, delivery skeletons, and channel templates. |
| `26–29` | Reserved | No new category without proving non-overlap with 21–25. |

Improvement: customer evidence is separated from sales wording. A testimonial
or case cannot become a sales claim unless authorization, scope, and evidence
are valid.

### 30–39 Content Production — Stable Records Plus State Views

Area 30 is a workflow control plane, not a chain of physical folders.

| View | Name | `workflow_state` |
|---|---|---|
| `31` | 选题池 | `idea` / `scored` / `selected` |
| `32` | 脚本工作台 | `outline` / `draft` / `reviewed_script` |
| `33` | 待拍队列 | `ready_to_shoot` |
| `34` | 后期队列 | `shot` / `editing` / `ready_to_publish` |
| `35` | 已发布作品索引 | `published` / `updated` / `withdrawn` |
| `36` | 复盘与实验结论 | `review_pending` / `reviewed` / `method_candidate` |

Every content project keeps one immutable `content_id`, for example
`CONTENT-000123`. The authoritative content project record remains at one
stable path. The six JD views are generated from metadata and indexes; changing
state updates metadata, not the file's semantic home.

Required content-project fields:

```text
content_id
workflow_state
channel
topic_id
product_ids
audience_ids
viewpoint_ids
hook_ids
source_ids
publish_ids
metric_record_ids
review_id
owner
due_at
```

### 40–49 Growth — Measurement, Intelligence, And Experimentation

| Category | Name | Core modules |
|---|---|---|
| `41` | 数据与指标体系 | Metric dictionary, content/ad/sales/attribution data sources, governed weekly insight, and data-quality notes. Raw XLSX/CSV/database exports remain SOURCE or the governed data system. |
| `42` | 对标与外部情报 | Account profiles, benchmark tracking, viral-content decomposition, transferable patterns, and evidence freshness. |
| `43` | 用户反馈与关系信号 | Comments, consultation questions, FAQ signals, private-domain feedback, learner feedback, and privacy-controlled VOC summaries. |
| `44` | 增长实验库 | Hypothesis, variable, audience, period, result, confounders, conclusion, and next action. |
| `45` | 漏斗与归因 | Content-to-private-domain-to-transaction definitions, touchpoints, attribution confidence, and limitations. |
| `46–49` | Reserved | Add only after measurement ownership is clear. |

Improvement: “全部数据统一归口” means one authoritative metric definition and
data owner, not copying every raw number into Markdown. Markdown stores meaning,
insight, decision, and source location.

### 50–59 Methodology And Delivery — Proven Knowledge

| Category | Name | Core modules |
|---|---|---|
| `51` | 方法论与已验证规律 | Principles, operating frameworks, SOPs, decision rules, and method candidates promoted only after defined evidence. |
| `52` | 课程与交付资料 | Courseware, manuals, facilitator notes, participant materials, versions, audience, and delivery boundary. |
| `53` | 服务、FAQ 与学员支持 | Service SOP, Q&A, escalation, learner support, and recurring delivery issues. |
| `54` | 决策与经验记录 | Material decisions, context, options, evidence, result, invalidation trigger, and reusable lesson. |
| `55–59` | Reserved | Future durable practice domains only. |

A “verified rule” requires at least two independent uses only when two uses are
actually adequate for the claim. The record must also state scope, result,
counterevidence, confidence, and invalidation conditions. “Two uses” is a
promotion threshold, not universal scientific proof.

### 60–69 AI Capability Layer

| Category | Name | Core modules |
|---|---|---|
| `61` | 提示词资产 | Prompt purpose, model/provider, version, variables, examples, eval result, last tested date, failure cases, safety, and owner. |
| `62` | 风格与表达语料 | Approved voice examples, viewpoint selections, top-performing scripts, exclusions, consent/copyright, and monthly refresh receipt. |
| `63` | AI 产出审核队列 | Draft, human edits, accepted/rejected status, error type, and feedback to prompts. It is never source authority by default. |
| `64` | AI 评测与模型适配 | Test sets, model comparison, task fitness, cost/latency evidence, regression cases, and current verification date. |
| `65` | AI 工作流与智能体协作 | Bounded workflows, role contracts, tool/permission boundaries, handoffs, escalation, and acceptance evidence. |
| `66–69` | Reserved | New AI domains must not duplicate prompts, evals, or workflows. |

### 70–79 External Knowledge And Research

This area activates part of the user's reserved range because the current corpus
contains substantial research that does not belong in personal methodology
until reviewed and internalized.

| Category | Name | Core modules |
|---|---|---|
| `71` | 行业与市场研究 | Health, ecommerce, AI industry, market structures, trends, and dated reports. |
| `72` | 专题研究与百科 | Topic reviews, theory, concepts, historical timelines, and cross-source synthesis. |
| `73` | 外部用户与消费研究 | Public/authorized audience research, consumption behavior, demand signals, and dated external evidence. Internal PAISHU-owned user insight remains in `13`. |
| `74` | 技术与产业趋势 | External AI/technology landscape, industry evolution, capability claims, and currentness review. Executable interfaces and data contracts remain in `91`. |
| `75` | 外部案例与参考样本 | Benchmarks, public cases, source/rights status, transferability, and limitations. |
| `76–79` | Reserved | Preserve for future research domains. |

Research remains evidence-backed external knowledge. Only reviewed,
PAISHU-owned conclusions are promoted to Area 51; the source research remains
linked in Area 70.

### 80–89 Policy, Risk, Rights, And Sensitive Boundaries

This area separates authoritative constraints from ordinary research and
business assets.

| Category | Name | Core modules |
|---|---|---|
| `81` | 政策、法规与平台规则 | Authoritative regulations, platform rules, effective dates, jurisdiction/scope, and review deadlines. |
| `82` | 合规、安全与高风险边界 | Legal/compliance boundaries, security guidance, high-stakes anti-hallucination controls, and required professional review. |
| `83` | 版权、许可、隐私与授权 | License evidence, customer/testimonial consent, media rights, personal information, access, and allowed-use boundaries. |
| `84` | 对外声明与敏感信息审核 | Claim support, prohibited wording, disclosure requirements, desensitization, and publication approval. |
| `85` | 客户与第三方材料边界 | Client-owned assets, retention permission, de-identification, reusable extraction decisions, and non-ingestion rules. |
| `86–89` | Reserved | Future risk/right domains only. |

### 90–99 Technology, Knowledge Governance, And Derived Systems

| Category | Name | Core modules |
|---|---|---|
| `91` | 技术接口与数据契约 | APIs, event/metric schemas, technical interfaces, data contracts, and implementation-facing troubleshooting knowledge. |
| `92` | 知识库与 RAG 治理 | Architecture, Markdown-first, source protection, lifecycle, access, vector/search boundaries, and context compilation. |
| `93` | Agent、Skill 与 Prompt 治理 | Runtime/Portable ownership, role/route boundaries, Skill/Agent design knowledge, and Prompt-governance reviews. |
| `94` | 系统运行、质量、验证与迁移 | Service operation, validation standards, review queues, quality reports, migration ledgers, conflicts, and evidence receipts. |
| `95` | 检索、投影与上下文交付 | Vector/search manifests, retrieval evaluations, source readback, context-pack rules, and projection state. These are derived/control surfaces, not factual authority. |
| `96–98` | Reserved | Future technical/governance functions only. |
| `99` | 派生编译与交付产物 | Compiled knowledge Skills and generated delivery artifacts. This area is derived, excluded from default fact authority, and cannot write back to governed knowledge. |

## Recommended Entry Allocation

The following allocation preserves the user's original intent while improving
scale and clarity:

| JD entry | Collection / document |
|---|---|
| `11.01` | PAISHU identity and positioning |
| `11.02` | Audience and high-frequency questions |
| `11.03` | Personal story bank |
| `11.04` | Brand voice and prohibited wording |
| `12.01` | Product matrix |
| `12.02` | Offline course system |
| `12.03` | Salon / event product system |
| `12.04` | Transaction-path definition |
| `21.01` | Viewpoint-card collection |
| `21.02` | Hook-card collection |
| `21.03` | Narrative frameworks |
| `21.04` | Meme/metaphor register |
| `21.05` | Quote-card collection |
| `22.01` | Objection-handling collection |
| `22.02` | Private-domain conversation collection |
| `22.03` | Follow-up and service-transition language |
| `23.01` | BGM catalog |
| `23.02` | Visual/footage catalog |
| `23.03` | Appearance materials catalog |
| `24.01` | Authorized customer cases |
| `24.02` | Testimonials and permissions |
| `31.01` | Topic master registry |
| `35.01` | Published-work master index |
| `36.01` | Content-review records |
| `41.01` | Metric dictionary |
| `41.02` | Weekly insight collection |
| `42.01` | Benchmark account registry |
| `42.02` | Viral-content decomposition collection |
| `44.01` | Growth-experiment registry |
| `51.01` | Core principles |
| `51.02` | Commercial frameworks |
| `51.03` | Operating SOP collection |
| `51.04` | Verified-rule registry |
| `61.01` | Prompt registry |
| `62.01` | Approved style corpus |
| `63.01` | AI review registry |
| `64.01` | Model/task evaluation registry |

Unassigned numbers remain empty and never become generic “miscellaneous” bins.

## Cross-Cutting Metadata

Every current knowledge document adds or derives these fields in addition to
the Markdown-first schema:

```yaml
jd_area: "20-29"
jd_category: "21"
jd_entry: "21.01"
record_id: "POV-000001"  # null for a standalone entry
genre: "entity-directory"
knowledge_types: [judgment]
workflow_state: null
owner: "PAISHU"
access_tier: internal
rights_status: "待审核"
source_ids: []
related_ids: []
product_ids: []
channel: null
status: review
freshness_status: pending_review
```

JD is not a substitute for genre. The same semantic area may contain entity
cards, SOPs, Q&A, decisions, or research. `genre` selects the document
structure; JD selects the business home.

## Relationship Model

Use typed links instead of copying the same content into several categories:

```text
TOPIC uses VIEWPOINT
SCRIPT uses HOOK
CONTENT promotes PRODUCT
CONTENT published_as PUBLICATION
PUBLICATION measured_by METRIC_RECORD
REVIEW evaluates PUBLICATION
REVIEW proposes METHOD_CANDIDATE
METHOD supported_by EVIDENCE
METHOD invalidated_by COUNTEREVIDENCE
BENCHMARK inspires TOPIC
CASE authorizes CLAIM
PROMPT generates AI_DRAFT
AI_REVIEW improves PROMPT
```

The information flow becomes:

```text
01 intake
  -> 31 topic master
  -> one stable content project record
  -> workflow_state changes through script/shoot/edit/publish
  -> 35 publication index
  -> 41 metrics
  -> 36 review
  -> 51 method candidate / verified method

42 benchmark -> 31 topic
13 user insight -> 31 topic / 12 product
21 content assets -> content project
24 evidence -> 22 conversion / 12 product claims
63 AI review -> 61 prompt improvement
```

## Current Corpus Mapping

Existing top-level categories are genre/storage categories, not JD categories.
Map every asset by content meaning and final business responsibility:

| Current category | Primary JD destination | Decision rule |
|---|---|---|
| `00_INBOX` | `01` or `04` | Intake stays temporary; reviewed gaps go to the review queue. |
| `01_FAQ` | `22`, `53`, or domain category | Sales objections -> 22; learner/service FAQ -> 53; domain FAQ stays with its domain and carries FAQ genre. |
| `02_SOP` | `51.03`, `53`, `65`, `91`, or `94` | Classify by the process owner; “SOP” is a genre, not one semantic home. |
| `03_PEOPLE` | `11` or `13` | PAISHU identity/story -> 11; audience/stakeholder research -> 13. |
| `04_PRODUCTS` | `12` | Product/service facts and offers. |
| `05_CASES` | `24`, `42`, `44`, `51`, or `75` | Authorized own case -> 24; benchmark -> 42/75; experiment -> 44; distilled method -> 51. |
| `06_RESEARCH` | `71–75`, then optionally `51` | Research remains Area 70; only reviewed owned conclusions promote to methodology. |
| `07_POLICIES` | `81–85` | Map by regulation, compliance/security, rights/privacy, claims review, or client-material boundary. |
| `08_TECH_INTERFACES` | `91` or `41` reference view | Technical/data contracts live in 91; Area 41 may reference metric definitions without duplicating them. |
| `09_RAG_MATERIALS` | Meaning-dependent; projection -> `92`/`95` | Remove “RAG” as semantic home. Writing knowledge may map to 21/51/62; governance and projection controls map to 92/95. |
| `10_GOVERNANCE` | `82`, `92`, `93`, or `94` | Map high-risk controls, knowledge governance, Agent/Skill/Prompt governance, and system quality/migration separately. |
| `99_COMPILED_SKILLS` | `99` | Derived package output only; never current factual authority. |

Representative mappings:

- `03_PEOPLE/paishu-personal-ip` -> `11.01–11.04`
- `04_PRODUCTS/ecommerce-product-intake-template` -> `12` plus template link
  to `25`
- acquisition-copy and content frameworks -> `21`, `22`, or `51` after scope
  review
- ecommerce operating methodology -> `51`
- health-industry reports and WAIC research -> `71`
- ecommerce platform/compliance research -> `71` and `81–82`
- technical/event schemas -> `91`
- prompt libraries -> `61`
- style/writing corpora -> `62`
- knowledge architecture and migration governance -> `92` and `94`
- vector publish manifests and retrieval evaluations -> `95`

No current asset is migrated solely because its old folder number resembles a
new JD number. `09_RAG_MATERIALS` and vector publish files numbered `01–91` are
the highest-risk false mappings.

## Assignment Decision Tree

For each asset, answer in order:

1. Is it temporary/unreviewed intake? -> `01` or `04`.
2. Is it primarily about PAISHU identity, users, or products? -> Area 10.
3. Is it a reusable content, conversion, media, evidence, or template asset? ->
   Area 20.
4. Is it a content project currently moving through production? -> one stable
   content record with an Area 30 workflow view.
5. Is it measurement, intelligence, feedback, experiment, or attribution? ->
   Area 40.
6. Is it a reviewed owned method or delivery/service asset? -> Area 50.
7. Is it an AI prompt, corpus, review, evaluation, or workflow? -> Area 60.
8. Is it external research, topic evidence, trend, or benchmark knowledge? ->
   Area 70.
9. Is it policy, compliance, security, rights, privacy, claims, or client
   material boundary? -> Area 80.
10. Is it an interface/data contract, knowledge/RAG governance, Agent/Skill
    governance, system validation/migration, or retrieval control? -> Area 90.
11. If two answers compete, select the category responsible for the final
    decision/artifact and use typed relationships for the other dimension.

## Review And Promotion Rules

- `01` intake expires or receives a disposition; it never becomes permanent by
  neglect.
- `04` review items remain non-current until the source owner decides.
- Area 70 research does not automatically become Area 51 methodology.
- Area 36 review creates a method candidate, not an automatic verified rule.
- Area 63 AI output cannot become current knowledge without human review and
  source linkage.
- `active` and `review` are lifecycle statuses; JD location does not determine
  validity.
- Sensitive personal, customer, learner, employee, or private-domain records
  require access/consent/desensitization review before storage or projection.
- Media and style-corpus assets require rights status before external use.

## Migration Boundary

This architecture updates the target classification model only. It does not
move the current 91 assets. Apply it through
`docs/knowledge/existing-knowledge-markdown-first-refresh-plan.md`:

1. add proposed JD area/category/entry to the 91-row Phase 0 ledger;
2. require human review for ambiguous and cross-domain items;
3. migrate only the accepted pilot batch;
4. preserve source bytes and legacy provenance;
5. rebuild current indexes and optionally vector projection only under their
   separate authorization boundaries.

## Acceptance Criteria

- All current and future assets have one semantic home or an explicit review
  state.
- No content file moves merely because `workflow_state` changes.
- Binary/media/raw-data sources stay outside formal KB Markdown.
- High-volume libraries can exceed 99 records without breaking JD numbering.
- Area 70 contains external knowledge; Area 51 contains reviewed PAISHU-owned
  methods.
- Area 80 contains authoritative policy/risk/rights boundaries.
- Area 90 contains technical contracts, governance, and derived retrieval
  controls, not business knowledge.
- Every cross-domain reuse is a typed relation, not a duplicate knowledge copy.
- Existing numeric paths and vector sequence numbers are never interpreted as
  JD classifications.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T12:18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
