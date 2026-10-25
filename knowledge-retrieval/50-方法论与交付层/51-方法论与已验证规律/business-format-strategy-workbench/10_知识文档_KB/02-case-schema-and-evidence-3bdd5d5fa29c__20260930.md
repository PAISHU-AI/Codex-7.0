---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-02-CASE-SCHEMA-AND-EVIDENCE-3BDD5D5FA29C"
knowledge_id: "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-02-CASE-SCHEMA-AND-EVIDENCE-3BDD5D5FA29C"
title: "案例字段与证据等级"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004", "SRC-20260917-001-0005", "SRC-20260917-001-0006", "SRC-20260917-001-0007", "SRC-20260917-001-0008", "SRC-20260917-001-0009", "SRC-20260917-001-0010", "SRC-20260917-001-0011", "SRC-20260917-001-0012"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/cases/public-cases.json"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-51", "internal", "待复核"]
supersedes: "10_知识文档_KB/02-case-schema-and-evidence-3bdd5d5fa29c__20260917.md"
superseded_by: null
---

# 案例字段与证据等级

## Applicable scope

- 登记主题：《案例字段与证据等级》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# 案例字段与证据等级

## Evidence levels

| 等级 | 定义 | 允许用途 | 禁止用途 |
|---|---|---|---|
| E0 | 合成或教学情境 | 边界测试、模板演练 | 现实公司或行业事实 |
| E1 | 官方分类、登记或标准 | 名称、分类、登记状态 | 企业经营效果或因果 |
| E2 | 企业正式披露或监管平台中的企业文件 | 特定公司/业务线/地区/期间的经营形态画像 | 独立效果证明、盈利或因果 |
| E3 | 多源、多期、口径可比的公开证据 | 条件比较、趋势假设 | 自动最佳推荐或强因果 |
| E4 | 获授权的内部原始指标 | 内部条件决策与实验复盘 | 无权限使用、跨口径拼接、个人健康数据 |

证据等级不是“事实一定正确”的分数。E2 仍是公司自述；E3 必须保留来源差异；E4 仍需质量、权限和口径审查。

## Case schema

公开案例必须包含：

- `case_id`, `industry`, `subcategory`；
- `company`, `business_line`, `geography`, `period`；
- `source_id`, `source_type`, `url`, `publication_date`, `observation_date`；
- `evidence_level`, `format_profile`；
- `allowed_use`, `forbidden_inference`；
- `conflicts`, `unknowns`, `status`。

`format_profile` 至少覆盖已披露的客户、供给、经营责任、交易、履约与空间/渠道；未披露字段必须是 `unknown`，不得用行业常识补齐。

## Conflict protocol

同一业务线出现多份披露时，先按公司/业务线/地区/期间对齐。若口径、控制责任或收入确认不同，不合并为单一事实；分别登记并在 `conflicts` 描述。若事实只来自标题或二手摘要，状态为 `waiting_evidence`。

📍 Next: [大健康边界](03-healthcare-boundary.md)

↩ Back: [工作台方法](01-workbench-method.md)

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/business-format-strategy-workbench`
- Legacy KB: `kb/02-case-schema-and-evidence.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006, SRC-20260917-001-0007, SRC-20260917-001-0008, SRC-20260917-001-0009, SRC-20260917-001-0010, SRC-20260917-001-0011, SRC-20260917-001-0012`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6 freshness_status=pending_review supersedes=10_知识文档_KB/02-case-schema-and-evidence-3bdd5d5fa29c__20260917.md superseded_by=none -->
