---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-03-METADATA-AND-GOVERNANCE-697DF84557E4"
knowledge_id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-03-METADATA-AND-GOVERNANCE-697DF84557E4"
title: "知识库架构专题资产"
version: "1.0"
status: "deprecated"
freshness_status: "deprecated"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: null
last_reviewed: "2026-09-23"
review_due_at: "2026-09-17"
effective_until: null
tags: ["知识库架构", "knowledge-retrieval", "RAG", "元数据治理", "AI读取协议", "向量投影边界", "JD-92", "internal", "已弃用"]
supersedes: null
superseded_by: null
---

# 知识库架构专题资产

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# 元数据与治理

## Read When

当创建、更新、审查或复用正式知识资产时读取。

## Owner

Project assistant + Knowledge Base Architect + Rule Governor.

## Update Trigger

资产状态、权限等级、复审周期、source_ref、vector_projection、active_route 或证据规则变化时更新。

## Validation

新资产应通过 `python3 scripts/audit_knowledge_governance.py`；涉及知识 skill 链时同时运行 `python3 scripts/validate_knowledge_skill_closed_loop.py`。

## 元数据的作用

元数据不是装饰字段，而是知识库能长期可用的控制层。它回答：

- 这个资产是谁负责。
- 当前能不能直接使用。
- 来源在哪里。
- 是否已脱敏。
- 是否可对外。
- 是否已进入向量投影。
- 什么时候需要复审。

元数据：{id: GOV-KB-ARCH-003 | owner: PAISHU | status: active | source: SRC-GOV-KB-ARCH-001 | tier: internal}

## 推荐字段

```yaml
id: GOV-KB-ARCH-001
title: 知识库架构专题资产
category: 10_GOVERNANCE
genre: knowledge-governance
type: governance-knowledge-asset
owner: Project assistant + Knowledge Base Architect
status: active
language: zh-CN
source_type: local-project-governance
source_ref:
  - source/source-reference.md
version: v0.1
last_reviewed: "2026-07-29"
access_tier: internal
confidence: high
tags:
  - 知识库架构
  - knowledge-retrieval
  - RAG
  - 元数据治理
vector_projection: paishu-global-v2
vector_publish_status: active
retrieval_policy: active-default-retrieval
active_route: PAISHU Source Route
compatibility_group: Content / Creative
```

## 状态规则

| 状态 | 含义 | 默认使用边界 |
|---|---|---|
| `active` | 已审核并可作为默认依据。 | 可直接用于同范围任务。 |
| `review` | 已结构化，但仍需按场景复核。 | 可参考，但关键结论要回源或复核。 |
| `draft` | 草稿或来源不完整。 | 不作为最终依据。 |
| `deprecated` | 已被替代。 | 只作历史追溯。 |

## 权限等级

| 等级 | 含义 |
|---|---|
| `public` | 可公开复用。 |
| `internal` | PAISHU 内部使用。 |
| `confidential` | 含敏感治理、客户、账号或内部策略边界。 |
| `restricted` | 只有明确授权任务可读或复用。 |

## 治理说明应写什么

每个正式资产的 `governance.md` 至少说明：

- 权威边界：它是不是源资产、runtime 规则、Skill、向量投影或客户交付物。
- 来源处理：哪些来源被提炼，哪些内容被排除。
- 允许用途：哪些任务可以读取和复用。
- 禁止用途：不能把它当成什么。
- 维护规则：复审周期、owner、更新触发条件。
- 待办项：待补充、待审核、待同步或待编译。

## 证据规则

正式项目记忆或长期知识变更应有证据：

- 文件路径或命令结果作为 evidence。
- 重要源文件尽量有 SHA-256。
- 不把 raw transcript、secrets、token、账号信息写入证据。
- 当旧规则被替代，应写 supersedes / superseded_by 或 invalidation。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/03-metadata-and-governance.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
