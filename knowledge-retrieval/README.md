# PAISHU Local Knowledge Retrieval

Read When: Before ingesting FAQ, SOP, people, product, case, research, policy, technical interface, RAG material, or knowledge-governance content into this workspace.
Owner: PAISHU — sole accountable knowledge-base owner.
Update Trigger: Knowledge categories, ingestion rules, metadata schema, or skill-compilation workflow changes.
Validation: Check each knowledge item is stored under the correct category, has enough metadata for retrieval or later `.skill` compilation, and passes the knowledge closed-loop validators when the workflow changes.

## Purpose

`knowledge-retrieval/` is the project-root **RAG 知识库**：它保存用户提供材料的权威源文件、清洗后的知识正文与治理元数据，是检索知识的源头，而不是临时文件夹或全局记忆。

`paishu-global-v4-siliconflow-qwen3-text06b` 是当前唯一活动的文本派生检索投影，支持 exact、lexical、semantic、relationship 与 hybrid 多路检索；它可重建，不能反向覆盖本目录的源资产与治理状态。历史 `paishu-global-v2` / `paishu-global-v3-siliconflow-qwen3vl` 只作为旧证据，不得出现在活动发布命令、Skill 默认值或验证通过条件中。

当前采用 `PAISHU Knowledge OS 2.0`：新建或实质更新的检索知识单元区分
`fact`（事实）、`judgment`（判断）、`action`（行动）；检索层组合精确/全文、
向量语义与受治理关系检索，再经过权限、状态、有效期、来源验证和治理重排，
最终向下游交付 `paishu-context-pack/v1`。完整契约见
`docs/knowledge/paishu-knowledge-os-2.0.md`。

当前运行态为 **Knowledge OS 2.0 runtime-active（有界）**：三项固定 ownership chain
`knowledge-base-architect -> structured-text-pipeline -> paishu-vector-knowledge-service`
已完成 Portable/Live 对齐，服务版本为 2.0.0，migration 003 与关系/外部 ID
索引存在，localhost health 正常。该结论不包含 Current、向量重建、外部
embedding、存量知识自动重分类或 cleanup；这些仍需各自独立授权和验证。

## 客户交付边界

非本系统既有品牌或项目的客户知识库属于**对外交付物**，不应直接落盘到本机 `knowledge-retrieval/`，也不进入当前默认文本派生向量库，不执行 Chunking（分块）或向量同步。

- 向客户交付的知识库可按需求输出为 Markdown、HTML、PDF 等文件格式。
- 只有在客户项目被明确批准作为案例沉淀，或其中的知识已完成脱敏、去品牌化、可复用性与权限审核后，才可将提炼后的通用知识作为新资产进入本 RAG 知识库。
- 案例沉淀不得以原客户交付文件为默认入库对象；应保留必要来源说明、审核状态与使用边界。

## 自有知识资产与同步要求

本系统自有的知识、方法论、SOP、案例、研究和可复用资料，可按本目录的元数据与治理要求直接落盘为 RAG 知识资产。

每个正式落盘且符合纳入范围的知识资产，应在同一前台交付闭环中完成到 marker 所声明唯一活动投影的派生同步，并验证源资产、发布投影与检索状态一致。若外部 embedding/provider 授权尚未取得，源资产仍可完成治理落盘，但必须明确记录 `projection_pending`；不得假装已向量化，也不得让派生投影反向阻塞或覆盖权威源。`review` / `draft` 状态必须保留且默认不可检索。同步是受治理的前台动作，不是后台扫描或自动入库。

The default workflow is:

```text
raw input
-> knowledge-base-architect builds a local knowledge asset
-> paishu-vector-knowledge-service syncs governed eligible assets to the current default text collection when projection is required
-> knowledge-graph-skill-builder compiles a .skill only when installable / portable / colleague reuse is needed
```

Do not over-compile every small note into a `.skill`. Use `.skill` compilation when the knowledge base should become portable, installable, or directly reusable by Codex and colleagues.

## 电商知识入口

当前电商知识库采用“平台地图—生命周期与产业演化—经营方法论—经验模式—真实业绩证据”五层动态体系；在无真实产品时保留真实字段空值，并用教学案例演练经营闭环：

- 检索总入口：`09_RAG_MATERIALS/ecommerce-operations-hub/`
- 平台矩阵总入口：`06_RESEARCH/ecommerce-platform-matrix/`
- 生命周期与产业演化：`06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system/`
- 四层十二环经营方法论：`06_RESEARCH/ecommerce-operating-methodology/`
- 26 张条件化经验模式卡：`05_CASES/ecommerce-practice-pattern-library/`
- 经营知识总图与指标：`06_RESEARCH/ecommerce-operating-system/`
- 全链路执行 SOP：`02_SOP/ecommerce-operations-playbook/`
- 产品事实接入模板：`04_PRODUCTS/ecommerce-product-intake-template/`
- 教学推演案例：`05_CASES/ecommerce-simulation-case-library/`
- FAQ：`01_FAQ/ecommerce-operations-faq/`
- 合规与平台规则复核：`07_POLICIES/ecommerce-compliance-reference/`
- 指标与事件契约：`08_TECH_INTERFACES/ecommerce-metrics-event-schema/`

生命周期系统覆盖需求、品类、产业、产业链/价值链、产品代际/产品线/SKU、渠道平台、品牌客户与组织能力，统一使用七阶段和迭代更新、替代淘汰、产业融合、重组再生四种机制。教学推演案例不代表真实产品、产业、店铺、客户或经营结果；经验模式当前统一标为 `practitioner_heuristic`，不等于 PAISHU 实店观测。真实产品、价格、资质、库存、账户、接口与观测数据继续使用【待补充】或【未观测】标记，只有 `verified_operational_evidence` 可支持真实业绩表述。

平台矩阵覆盖供给、综合货架、内容发现、微信生态交易、本地生活和扩展平台角色。淘宝/天猫不是全部电商；微信小店按微信生态内标准化商品、店面与交易节点管理，不等同传统微商。所有平台优先形成平台内原生闭环，跨平台链接、导流、身份、订单和用户数据不得未经规则与授权合并。

## Category Map

| Folder | Use |
|---|---|
| `00_INBOX/` | Temporary intake before classification. |
| `01_FAQ/` | FAQ, Q&A, customer support answers, common objections. |
| `02_SOP/` | SOPs, procedures, operation manuals, workflow playbooks. |
| `03_PEOPLE/` | People, experts, roles, biographies, stakeholder directories. |
| `04_PRODUCTS/` | Products, services, SKUs, feature docs, pricing/package knowledge. |
| `05_CASES/` | Cases, projects, examples, testimonials, retrospectives. |
| `06_RESEARCH/` | Research notes, market studies, topic encyclopedias, field knowledge. |
| `07_POLICIES/` | Policies,制度, compliance, HR rules, legal/policy source notes. |
| `08_TECH_INTERFACES/` | APIs, technical interfaces, schemas, integration docs. |
| `09_RAG_MATERIALS/` | RAG source chunks, retrieval-ready entries, Q&A source packs. |
| `10_GOVERNANCE/` | Metadata schema, lifecycle rules, review logs, index and quality reports. |
| `99_COMPILED_SKILLS/` | Generated knowledge-base `.skill` packages and build records. |

## Item Contract

New knowledge assets and materially updated assets use the Markdown-first shape:

```text
<category>/<knowledge-item-slug>/
  README.md
  00_知识源文件_SOURCE/
    SRC-YYYYMMDD-001/<original files with original filenames>
  10_知识文档_KB/
    <知识主题>__YYYYMMDD.md
  20_治理索引_GOVERNANCE/
    GOVERNANCE.md
    KNOWLEDGE_INDEX.md
    SOURCE_INDEX.md
    VERSION_INDEX.md
    TAG_INDEX.md
```

Original sources and formal knowledge Markdown must not share a directory.
`00_知识源文件_SOURCE/` is an immutable evidence layer after registration;
`10_知识文档_KB/` accepts only UTF-8 `.md`; its frontmatter supplies the
machine-readable metadata that legacy assets store in `metadata.yml`. Read
`docs/knowledge/markdown-first-knowledge-ingestion-standard.md` for naming,
hash, date, index, review, conflict, and migration rules.

The repository uses prospective double-read/single-write compatibility:

- new writes use only the Markdown-first shape;
- existing `source/` + `kb/` + `metadata.yml` assets remain readable legacy
  assets and are not invalid merely because their directory names differ;
- do not mix legacy and new formal layouts inside one asset;
- migrate one bounded asset only after source hashes, IDs, references, indexes,
  and retrieval dependencies are verified. Never bulk infer or rewrite them.

## Skill Routing

- Use `knowledge-base-architect` as the primary skill for local knowledge base creation.
- Use `structured-text-pipeline` only when repeated forms, tables, logs, quizzes, or semi-structured exports need deterministic parsing and quality signals.
- Use `paishu-vector-knowledge-service` only after source assets are governed and approved for derived retrieval projection to the current default text collection.
- Use `paishu-knowledge-pipeline` as an optional project-local coordinator for inventory, cleaning, review gates, vector-publish preparation, ingestion coordination, and retrieval smoke tests; it is not a fourth required member of the cross-platform deployment package.
- Use `knowledge-graph-skill-builder` when converting the local knowledge base into an installable `.skill`.
- Use `knowledge-alchemist` first only when raw material is messy and needs extraction or distillation.
- Use `prototype-distiller` when the goal is to turn a project, process, or method into a reusable methodology.

This routing is passive. Do not ingest or compile folder contents just because they exist; act only when the user feeds knowledge, asks for search/reuse/compilation, or the current task clearly depends on stored knowledge.

For the compact decision sequence, read
`docs/knowledge/knowledge-skill-closed-loop-run-card.md`.

## Content Production Gate

For final or near-final Office / Creative content production, `knowledge-retrieval/` becomes a required grounding source.

Before writing articles, copy, PPT/deck text, reports, proposals, strategy memos, policy/tender drafts, FAQ, SOP, cards, posters, speeches, scripts, or customer-facing material:

1. Search the matching category folders.
2. Read relevant knowledge files.
3. If no related knowledge exists, ask the user to submit source material before producing the content.

This gate prevents unsupported final content. It does not mean the folder should be scanned or ingested in the background.

## Governance

- Do not store secrets, private identifiers, account data, tokens, or unreleased sensitive data without explicit permission and a desensitization rule.
- Mark unknowns as `待补充`; mark inferred or conflict-prone content as `待审核`.
- For new-contract assets, compute every source SHA-256 from the actual source
  bytes, preserve the original filename, create a new source batch for a new
  revision, and keep all formal knowledge/index files in Markdown.
- Query current internal facts through `KNOWLEDGE_INDEX.md`, `SOURCE_INDEX.md`,
  `VERSION_INDEX.md`, and `TAG_INDEX.md`; exclude WORKSPACE, ARCHIVE, EXPORT,
  source evidence, staging, and derived projection duplicates. A latest-looking
  filename is not authority.
- Use project-specific source references. Do not invent source documents or verification status.
- New or materially revised retrieval units use `fact` / `judgment` / `action`
  typing and source-supported effective dates/relationships. Legacy assets remain
  readable; missing fields enter the manual migration queue and are never
  automatically inferred or backfilled.
- The deterministic legacy-coverage snapshot is
  `docs/knowledge/knowledge-os-2-legacy-coverage.md`; its append-only human review
  intake is `docs/knowledge/knowledge-os-2-legacy-review-queue.json`. Neither
  artifact grants mutation authority.
- The frozen production evaluation contract is
  `docs/knowledge/knowledge-os-2-production-benchmark.md`, backed by the 30-question
  offline dataset at
  `services/paishu-vector-knowledge-service/evals/knowledge-os-2-production-benchmark-v1.jsonl`.
  It contains no fabricated Recall@5, MRR, or NDCG result and makes no embedding
  or provider call during structural validation.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T04:50:23+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=knowledge-os-2-readme-20260812 superseded_by=none -->
