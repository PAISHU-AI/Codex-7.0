---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1"
knowledge_id: "KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1"
title: "来源与编译边界"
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
acceptance_scope: "internal_source_authority_and_compilation_boundary"
---

# 来源与编译边界

## Applicable scope

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Core knowledge

# 来源与编译边界

## 原始来源

- 文件：`knowledge-retrieval/02_SOP/ecommerce-six-blades/source/电商内容组合拳.md`
- 类型：用户提供的 Markdown Prompt 原型。
- SHA-256：`d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b`
- 用途：逐字保留的来源证据，不直接作为运行时指令。

## 语义权威

- 文件：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/ecommerce-six-blades-spec.md`
- 公共契约：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/pipeline-contract.md`
- 合规边界：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/compliance-reference.md`

原始 Prompt 中有价值的方法、门禁、格式与反作弊要求已经编译为可验证的 Skill 指令和 artifact contract。
角色表演、隐藏思维链要求、无来源体验、错误类比、静态“已合规”承诺及任何无法证实的事实不得进入运行时输出。

## 权威顺序

1. 用户当次明确指令与当次提交的真实资料。
2. 当前项目规则与 `ecommerce-six-blades-spec.md`。
3. canonical portable Skill：`portable-runtime/.codex/skills/<skill-name>/`。
4. 编译的 `.skill` 分发包。
5. live runtime 镜像。

事实或契约变更必须先更新知识资产，再重编 Skill 与分发包；不得从 `.skill` 反向覆盖语义权威。

## Evidence and source mapping

- Legacy asset: `02_SOP/ecommerce-six-blades`
- Legacy KB: `kb/source-attribution.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` when unstated.
