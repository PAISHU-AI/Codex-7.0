---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-05-SKILL-WORKFLOW-INTEGRATION-02A8DDCFB3BD"
knowledge_id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-05-SKILL-WORKFLOW-INTEGRATION-02A8DDCFB3BD"
title: "Codex Skill 与 PAISHU 工作流适配"
version: "1.0"
status: "deprecated"
freshness_status: "deprecated"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: null
last_reviewed: "2026-09-23"
review_due_at: "2026-09-17"
effective_until: null
tags: ["打造第二大脑", "Building a Second Brain", "Tiago Forte", "CODE", "PARA", "渐进式总结", "Obsidian", "个人知识管理", "知识资产", "RAG", "JD-72", "internal", "已弃用"]
supersedes: null
superseded_by: null
---

# Codex Skill 与 PAISHU 工作流适配

## Applicable scope

- Proposed mapping: `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# Codex Skill 与 PAISHU 工作流适配

## Read When

需要判断《打造第二大脑》是否应改写为 skill、是否优化现有 skills、或如何让 Codex 在内容生产/知识库任务中复用本资产时。

## Owner

Rule Governor + Knowledge Base Architect.

## Update Trigger

连续出现同类书籍蒸馏任务、知识库入库结构重复、内容生产需要固定第二大脑 grounding、或用户明确授权修改 Portable/Live skills 时。

## Validation

不得把知识资产自动提升为 skill；不得未经授权修改 Portable / Live runtime；skill 候选必须比普通知识库条目更适合执行。

## 当前结论

本次不修改任何 skill。

理由：

- 用户目标是“把这本书蒸馏进知识库”，主成果应是源知识资产。
- `knowledge-base-architect` 已经具备方法论 Wiki、RAG 卡、元数据和治理结构能力。
- `paishu-vector-knowledge-service` 可以在后续授权后做派生检索投影，不需要改 skill 才能同步。
- “如果有必要优化 skills”不是对 Portable/Live runtime 的明确变更授权。

元数据：{id: BASB-SKILL-001 | title: 本次 skill 优化判断 | category: 06_RESEARCH / building-second-brain-methodology | owner: Rule Governor | status: review | source_ref: project-rules, knowledge-base-architect | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: skill治理, Portable, knowledge-base-architect | confidence: 高}

## Skill 触发建议

| 未来任务 | 应用方式 |
|---|---|
| 继续蒸馏一本书 | 先用 `knowledge-base-architect`，按本资产结构复用。 |
| 多本书形成统一读书库 | 可考虑建立 `06_RESEARCH/book-methodology-library/`，不一定编译 skill。 |
| 每周固定读书卡输出 | 先做本地知识库模板，再考虑内容生产 skill 或 SOP。 |
| 要让 Codex 自动按第二大脑方法整理资料 | 先形成项目 SOP；连续高频后再评估 user-skill 或 professional skill 优化。 |
| 要把这套方法给同事安装 | 使用 `knowledge-graph-skill-builder` 编译 `.skill`，但需单独授权。 |

## 候选优化包

若未来批准优化，可采用以下最小方案：

1. 在 `knowledge-base-architect` 增加参考模板：`book-methodology-distillation.md`。
2. 模板字段固定为：书目信息、来源边界、核心模型、方法卡、SOP、术语表、RAG 问答卡、PAISHU 适配、待补充原文证据。
3. 新增 validator 检查：不得保存长版权文本；必须有 `source_ref`；必须有 `review_state`；必须声明是否 vector sync。
4. 不创建第三路由；仍归 `PAISHU Source Route`。

## 与现有工作流的接法

```text
用户材料 / 公开来源
-> knowledge-base-architect
-> knowledge-retrieval/06_RESEARCH/<book-methodology>
-> optional paishu-vector-knowledge-service
-> content production knowledge gate
-> Obsidian cleaned note / user-facing output
```

## 使用边界

- 本资产可以指导知识库设计，不可以替代项目规则。
- 本资产可以作为内容生产 grounding，不可以自动生成公开文章里的事实声明。
- 本资产可以产生 skill 候选，不可以绕过 Portable-first 和 A2 授权。
- 本资产可以进入向量投影候选，不可以直接改 `paishu-global-v2`。

<!-- PAISHU_META updated_at=2026-07-29T17:00+08:00 last_verified_at=2026-07-29T17:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/05-skill-workflow-integration.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
