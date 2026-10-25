---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-03-PARA-PAISHU-ADAPTATION-605A3AF39BAC"
knowledge_id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-03-PARA-PAISHU-ADAPTATION-605A3AF39BAC"
title: "PARA 到 PAISHU 知识系统的映射"
version: "1.2"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-29"
review_due_at: "2026-09-17"
effective_until: null
tags: ["打造第二大脑", "Building a Second Brain", "Tiago Forte", "CODE", "PARA", "渐进式总结", "Obsidian", "个人知识管理", "知识资产", "RAG", "JD-72", "internal", "待复核"]
supersedes: "10_知识文档_KB/03-para-paishu-adaptation-605a3af39bac__20260928.md"
superseded_by: null
---

# PARA 到 PAISHU 知识系统的映射

## Applicable scope

- Proposed mapping: `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology`
- 登记主题：《PARA 到 PAISHU 知识系统的映射》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# PARA 到 PAISHU 知识系统的映射

## Read When

需要整理 Obsidian、`knowledge-retrieval/`、Codex 项目记忆、输出文件夹或长期知识主题时。

## Owner

Knowledge Base Architect + Project Assistant.

## Update Trigger

项目知识根、Obsidian vault、输出根、Codex runtime authority 或内容生产闭环发生变化时。

## Validation

不得混淆源资产、个人笔记、派生向量投影和 runtime authority。

## PARA 原则

PARA 的核心不是四个文件夹名字，而是按行动关系组织信息：

- Projects：有明确目标和结束条件的短期工作。
- Areas：需要长期维护的责任领域。
- Resources：未来可能使用的主题资源。
- Archives：暂时不用但需要保留的历史材料。

元数据：{id: BASB-PARA-001 | title: PARA 行动组织原则 | category: 06_RESEARCH / building-second-brain-methodology | owner: PAISHU Knowledge Steward | status: review | source_ref: src-004 | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: PARA, 行动组织, 知识分类 | confidence: 中}

## PAISHU 映射表

| PARA | PAISHU 对应 | 说明 |
|---|---|---|
| Projects | 当前 Codex 任务、`output/` 当前交付线、正在写的专栏/方案/报告 | 有 deadline、有交付物、有验收条件。完成后沉淀到知识库或归档。 |
| Areas | `knowledge-retrieval/` 里的长期领域、Obsidian 长期主题、PAISHU 内容系统/电商系统/知识系统 | 长期维护，不一定结束。需要 owner、review cycle、更新触发。 |
| Resources | 书籍方法论、研究卡、案例、公开来源索引、素材库 | 当前不一定立即用，但未来能支持项目和输出。 |
| Archives | 已完成旧版本、历史任务笔记、过时但需保留的证据 | 默认不进入当前检索，除非有复审或历史溯源需求。 |

元数据：{id: BASB-PARA-002 | title: PAISHU PARA 映射 | category: 06_RESEARCH / building-second-brain-methodology | owner: PAISHU Knowledge Steward | status: review | source_ref: src-004, project-rules | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: PAISHU, knowledge-retrieval, Obsidian, Codex | confidence: 中}

## 关键分层

| 层 | 权威性 | 允许做什么 | 不能做什么 |
|---|---|---|---|
| `knowledge-retrieval/` | 项目本地知识源资产 | 保存 source、kb、metadata、governance | 不能自动证明向量库已同步。 |
| `paishu-global-v2` | 派生向量投影 | 提供检索召回和 source pointer | 不能反向覆盖源资产。 |
| Obsidian `Codex自动写入/` | 个人复习与长期笔记 | 保存清洗后的任务知识和内容成品 | 不能替代 RAG 源资产或 runtime memory。 |
| `.ai_project.md` / `docs/` | 项目记忆与规则索引 | 保存项目状态、规则、证据入口 | 不存储完整书籍知识正文。 |
| Portable runtime | Skill / Agent / memory canonical authority | 管理可执行运行时能力 | 不因一本书知识资产自动改动。 |

元数据：{id: BASB-PARA-003 | title: PAISHU 知识分层边界 | category: 06_RESEARCH / building-second-brain-methodology | owner: PAISHU Knowledge Steward | status: review | source_ref: project-rules, local-knowledge-workflow | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: 权威层级, RAG, Obsidian, Portable | confidence: 高}

## 实操规则

1. 正在输出的东西放 Projects，不要提前变成永久分类。
2. 长期维护的系统放 Areas，需要 owner 和 review cycle。
3. 书籍、方法论、公开研究先放 Resources；被频繁使用后再升级为 SOP、模板或 skill 候选。
4. 完成但仍有价值的项目材料进入 Archives；不要为了“清爽”删除可追溯证据。
5. 每次内容生产后，把真正可复用的判断回流到 `knowledge-retrieval/` 或 Obsidian，而不是只存在成品里。

## PAISHU 文件落点建议

| 知识对象 | 默认落点 |
|---|---|
| 书籍方法论蒸馏 | `knowledge-retrieval/06_RESEARCH/<slug>/` |
| 可直接检索问答底料 | 对应资产的 `kb/rag-cards.md`，必要时再发布到 `10_GOVERNANCE/vector-publish/` |
| 内容成品的个人复盘 | Obsidian `Codex自动写入/` |
| 项目协作规则 | `AGENTS.md` 或 `docs/operations/` |
| skill 行为规则 | Portable-first skill/user-skill 变更，需另走治理授权 |

<!-- PAISHU_META updated_at=2026-07-29T17:00+08:00 last_verified_at=2026-07-29T17:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/03-para-paishu-adaptation.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but its knowledge status remains review/pending_review/internal; source applicability, rights, and owner acceptance are pending.

## Usage boundary

- Use only as an internal review reference. An embedded legacy active label is historical metadata, not the current formal status; do not treat this version as verified or eligible for active retrieval, external publication, or provider/vector/runtime delivery.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12 freshness_status=pending_review supersedes=10_知识文档_KB/03-para-paishu-adaptation-605a3af39bac__20260928.md superseded_by=none -->
