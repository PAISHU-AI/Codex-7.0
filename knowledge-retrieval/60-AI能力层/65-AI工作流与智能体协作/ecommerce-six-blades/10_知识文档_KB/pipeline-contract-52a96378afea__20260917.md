---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA"
knowledge_id: "KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA"
title: "`commerce-content-pipeline/v1` 公共契约"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/kb/LICENSE"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["电商内容", "差评洞察", "细分切入口", "内容空位", "电商知识库", "短视频脚本", "JD-65", "internal", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "internal_commerce_content_pipeline_v1_technical_handoff"
---

# `commerce-content-pipeline/v1` 公共契约

## Applicable scope

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Core knowledge

# `commerce-content-pipeline/v1` 公共契约

## 适用范围

本文件是“电商六把刀”六个 Skill 共用的字节级 canonical 契约。
六个 Skill 内的 `references/pipeline-contract.md` 必须与本文件完全一致。
阶段专属字段只能写入各 Skill 的 `references/output-contract.md`，不得修改公共 envelope。

## 固定阶段顺序

```text
review-pain-map
-> niche-entry-map
-> content-whitespace-map
-> commerce-master-kb
-> hook-script-batch
-> spoken-script-batch
```

完整闭环不得静默跳序、换序或并行合并阶段。
独立调用只执行用户点名的单个阶段，并仍输出符合本契约的 artifact。

## 精确公共 Envelope

每个 artifact 必须是 JSON 对象，并且公共层只能包含以下字段：

```json
{
  "schema_version": "commerce-content-pipeline/v1",
  "artifact_type": "review-pain-map",
  "artifact_id": "stable-unique-id",
  "source_refs": [],
  "assumptions": [],
  "unknowns": [],
  "warnings": [],
  "status": "ready",
  "payload": {}
}
```

- `schema_version`：固定为 `commerce-content-pipeline/v1`。
- `artifact_type`：只能是固定阶段顺序中的六种类型之一；每个 Skill 只生成自己负责的类型。
- `artifact_id`：当前交付范围内稳定且唯一的小写 kebab-case 字符串或小写 RFC 4122 UUID，最长 128 字符。
- `source_refs`：去重的非空字符串数组，用于定位原始材料或上游 artifact。
- `assumptions`：去重的非空字符串数组；没有假设时为空数组。
- `unknowns`：去重的非空字符串数组；没有未知项时为空数组。
- `warnings`：去重的非空字符串数组；没有风险提示时为空数组。
- `status`：只能是 `ready`、`needs-input` 或 `needs-review`。
- `payload`：阶段专属 JSON 对象，结构由该阶段 output contract 定义。

不得在公共层增加 `mode`、`upstream_artifact_ids` 或其他字段。
不得使用 `complete`、`partial`、`blocked`、`needs_input` 等替代状态。

## 状态语义

- `ready`：必需输入、证据和结构均满足当前阶段契约，可以交给下一阶段；不代表市场效果或发布合规已获保证。
- `needs-input`：缺少完成本阶段所必需的材料；`unknowns` 必须明确列出可补交项，不得补造结果。
- `needs-review`：存在来源冲突、事实争议、边界判断或高风险内容，需要人工或新增证据裁定；`unknowns` 或 `warnings` 至少一项非空。

只有 `ready` artifact 可以自动进入下一阶段。
`needs-input` 与 `needs-review` 都必须停止闭环，并一次汇总当前可识别的缺口或裁定事项。

## 来源与上游引用

原始材料引用必须能定位到文件、表格行、评论记录、截图区域、URL 或用户消息。
组合模式通过 `source_refs` 引用上游 artifact，格式固定为：

```text
artifact:<artifact_type>:<artifact_id>
```

下游必须验证上游 `schema_version`、`artifact_type`、`artifact_id`、`status` 和自身所需 payload 字段。
下游不得重写上游 `artifact_id`，也不得把展示用 Markdown 摘要冒充 artifact。

第四阶段为产品事实生成 `fact_id` 并保留原始 `source_ref`。
第五、六阶段引用事实时必须保留 `fact_id`；最终脚本应能沿 `fact_id` 回到第四阶段，再沿 `source_ref` 回到原始材料。

## 证据与安全边界

- 不得虚构评论、人物、体验、产品事实、竞品事实、案例、价格、数字或效果承诺。
- 推断必须写入 `assumptions`，缺失必须写入 `unknowns`，冲突或高风险判断必须进入 `needs-review`。
- 静态风险词表只能用于预筛，不得宣称覆盖最新法律、地区、品类或平台规则。
- 发布前必须按目标地区、品类和平台的当次官方规则复核。
- 不得输出或保留账号、电话、地址等不必要的个人敏感标识。

## 交接验收

每次交接前确认：

1. 公共 envelope 字段精确、版本正确且没有非法状态。
2. 当前 artifact 类型与执行阶段一致。
3. `source_refs` 覆盖当前阶段使用的原始材料与上游 artifact。
4. 阶段专属 validator 通过。
5. 所有数字、引语和产品事实可追溯，未知项没有被改写成事实。
6. 只有 `ready` 结果进入下一阶段。

## Evidence and source mapping

- Legacy asset: `02_SOP/ecommerce-six-blades`
- Legacy KB: `kb/pipeline-contract.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` when unstated.
