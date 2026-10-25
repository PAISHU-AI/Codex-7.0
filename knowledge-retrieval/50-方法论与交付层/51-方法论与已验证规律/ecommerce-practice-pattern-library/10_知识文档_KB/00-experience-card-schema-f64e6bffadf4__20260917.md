---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4"
knowledge_id: "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4"
title: "经验卡 Schema"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/pattern-basis.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-20"
last_reviewed: "2026-09-20"
review_due_at: "2026-12-20"
effective_until: null
tags: ["电商实战经验", "经营诊断", "战术卡", "失败模式", "转化", "履约", "利润", "生命周期", "产业融合", "JD-51", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# 经验卡 Schema

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-practice-pattern-library`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-20; internal use only.

## Core knowledge

# 经验卡 Schema

元数据：{id: ECO-PATTERN-SCHEMA-001 | knowledge_type: tool | owner: PAISHU Commerce Operations Owner | status: active | source: source/pattern-basis.md | tier: internal}

- `pattern_id`
- `title`
- `knowledge_type`：practitioner_heuristic / observed_practice / verified_operational_evidence
- `record_type`：experience / tactic / diagnostic_tree / experiment / review / failure_case
- `business_stage`
- `object_type`
- `lifecycle_scope`
- `lifecycle_stage_assumption`
- `evolution_event_type`
- `platform_scope`
- `product_scope`
- `trigger_signal`
- `applicable_conditions`
- `common_misdiagnosis`
- `diagnostic_order`
- `minimum_action`
- `primary_metric`
- `guardrail_metrics`
- `stop_condition`
- `counterexample`
- `evidence_refs`
- `confidence`
- `observation_status`
- `actual_result`：当前必须为 null
- `source_refs`
- `created_at`
- `last_verified_at`

本批全部为：

```yaml
knowledge_type: practitioner_heuristic
observation_status: not_observed_on_paishu_store
confidence: medium
actual_result: null
```

生命周期字段只描述该卡适用的对象与阶段假设，不证明当前业务真的处于该阶段。

若后续升级为 `observed_practice`，必须补齐场景、动作、真实观测、证据引用、有效边界和残余未知；若升级为 `verified_operational_evidence`，还必须补主体与权限、平台、时间窗、指标定义、分子/分母、单位、排除项、原始来源和 SHA-256。任一项不足，不得生成真实业绩表述。

## Evidence and source mapping

- Legacy KB: `kb/00-experience-card-schema.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/pattern-basis.md`
