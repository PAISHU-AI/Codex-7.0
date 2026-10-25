---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D"
knowledge_id: "KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D"
title: "Skill Factory Lifecycle Review"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: "2026-09-23"
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["Skill治理", "SkillFactory", "生命周期", "Portable-first", "验证门禁", "JD-93", "confidential", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "confidential_local_skill_candidate_lifecycle_and_portable_first_gate_only"
---

# Skill Factory Lifecycle Review

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/skill-factory-lifecycle-review`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# Skill Factory Lifecycle Review

## 1. 定位

Skill Factory 不是“把所有好想法都做成 Skill”的流水线，而是把重复、清晰、可验证、可交付的能力沉淀为最小可维护资产的治理流程。

本资产只作为 review 知识使用。它不能替代当前 PAISHU Portable Runtime、`AGENTS.md`、`routing-core.md` 或任何正式验证脚本。

## 2. 生命周期

### 2.1 Intake

先判断候选是否真的需要 Skill 化：

- 是否存在重复任务，而不是一次性内容产出。
- 是否有稳定输入、处理步骤和输出验收标准。
- 是否能明确不做什么。
- 是否会与现有 Skill、Custom Agent、项目规则或平台工具重叠。

不满足这些条件时，应优先沉淀为 SOP、案例、研究卡或治理 review 资产。

### 2.2 Scope Freeze

冻结范围时记录：

- 用户场景。
- 触发条件。
- 输入材料。
- 输出形态。
- 权限边界。
- 验证方式。
- 明确排除项。

如果 Skill 同时想做策略、文案、图片、部署、文件写入和治理，说明范围过宽，应拆成 owner handoff 或多个窄资产。

### 2.3 Structure Selection

结构选择按复杂度递增：

- `SKILL.md` 单文件：适合短流程、少量规则、无复杂模板。
- `SKILL.md + references/`：适合规则主体稳定，但需要领域附件或长表格。
- `SKILL.md + scripts/`：适合可验证的机械处理。
- `SKILL.md + templates/assets/examples`：适合重复交付格式。

不要为了看起来完整而添加空目录。结构必须服务触发、执行和验证。

### 2.4 Design Draft

设计草稿应包含：

- 何时使用。
- 输入要求。
- 执行步骤。
- 质量门禁。
- 安全边界。
- 不确定事实的处理方式。
- 失败或缺资料时的降级策略。

Runtime-adjacent Skill 必须额外标明：不能自动覆盖 Portable、不能同步 Live、不能替代 Custom Agent 权威。

### 2.5 Validation

最小验证清单：

- Frontmatter 或 metadata 可解析。
- 触发语义不过宽。
- 文件路径、脚本路径和相对引用存在。
- 示例输出不包含 secret、账号、私人身份信息或未授权专名。
- 与已安装 Skill 没有冲突的 active route。
- 如果涉及当前项目，必须经过项目验证脚本。

验证不等于 promotion。通过本地结构检查后，仍然需要单独授权才能进入 Portable 或 Live。

### 2.6 Release Boundary

Release 边界必须拆开：

- review asset：本地知识可读。
- candidate skill：可审查但不可自动发现。
- portable promotion：需要当前计划、验证和授权。
- live mirror：只作为执行镜像。
- current package：只作为交付衍生物。

任何旧对话中出现的安装动作、命令、路径或工具状态都不能直接作为当前执行依据。

## 3. 常见失败

- 把一次性提示词包装成永久 Skill。
- 把 provider 专属能力写成通用能力。
- 把外部文档中的登录、安装或调用步骤默认执行。
- Skill 自称能修改 Runtime，但没有 Portable-first 计划和验证。
- 只写“适合所有内容生产”，没有边界和验收。
- 用旧导出中的模型、平台或工具状态当作当前事实。

## 4. 复用结论

当未来处理外部 AI 导出的 Skill 相关材料时，优先把机制拆成：

- 可吸收的治理原则。
- 可落地的 SOP。
- 可复用的模板。
- 需要另行核验的 provider adapter。
- 必须拒绝的 runtime mutation。

只有在重复价值、边界、验证和权威路径都明确后，才进入 Skill candidate。

## Evidence and source mapping

- Legacy KB: `kb/skill-factory-lifecycle.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
