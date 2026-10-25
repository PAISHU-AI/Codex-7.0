---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-SKILL-ARCHITECTURE-PATTERNS-46415AC3333F"
knowledge_id: "KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-SKILL-ARCHITECTURE-PATTERNS-46415AC3333F"
title: "Skill 架构模式审查知识"
version: "1.0"
status: "deprecated"
freshness_status: "deprecated"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: null
last_reviewed: "2026-09-23"
review_due_at: "2026-09-17"
effective_until: null
tags: ["Skill治理", "Skill架构", "SKILL.md", "多文件架构", "references", "engines", "Portable-first", "JD-93", "confidential", "已弃用"]
supersedes: null
superseded_by: null
---

# Skill 架构模式审查知识

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/skill-architecture-patterns-review`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# Skill 架构模式审查知识

## Read When

当你需要判断一个 Skill 应该做成单文件、文件夹、多模块、参考附件型、引擎路由型或示例驱动型结构时读取。

## Owner

PAISHU Rule Governor + Skill Governance Owner。

## Update Trigger

Codex Skill 发现规则、Portable Runtime 权威路径、Skill 包结构、安装/分发策略、审核脚本或当前 PAISHU 单一路由规则变化时更新。

## Validation

每次使用前确认：当前权威源是 `portable-runtime/.codex/skills/`；Live 只是执行镜像；任何安装、推广、同步或 Current 重建都需要单独授权和验证。本资产只是 review 知识，不能直接改 runtime。

## 核心定义

Skill 架构模式，是把一个可复用能力拆成主入口、路由规则、方法论、参考资料、示例和质量门禁的文件组织方式。它的目的不是把内容塞进一个文件，而是让运行时能发现、维护者能审查、未来版本能演进。

元数据：{id: GOV-SKILL-ARCH-001 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0235 | tier: confidential}

## 基本原则

- `SKILL.md` 是主控制器：负责入口、触发、路由、边界、工作流和质量门禁。
- 次级文件承载重内容：方法论、引擎、模板、示例、参考资料和案例库。
- 传输格式不等于架构：ZIP、文件夹、`.skill` 包只是交付形式，不能改变内部结构判断。
- 多文件架构不应因为用户不方便解压而被强行合并。
- 单文件架构只适合低复杂度、低引用、低版本演进需求的 Skill。

## 架构模式

### 模式 A：单文件 Skill

适合：

- 能力简单。
- 规则少。
- 示例少。
- 不需要大规模引用资料。

风险：

- 容易膨胀。
- 难复用子模块。
- 难维护版本差异。

### 模式 B：主控制器 + 参考附件

适合：

- 主流程稳定。
- 大量内容是参考资料、场景模板、案例库或提示词库。
- 运行时只需要先读主入口，按需读取参考文件。

推荐结构：

```text
skill-name/
  SKILL.md
  references/
    scenario-templates.md
    prompt-examples.md
    platform-boundaries.md
```

### 模式 C：主控制器 + 引擎模块

适合：

- 一个 Skill 覆盖多个明确子场景。
- 每个子场景有独立流程或判断规则。
- 需要按任务路由到不同 engine。

推荐结构：

```text
skill-name/
  SKILL.md
  engines/
    e01-core.md
    e02-specialized.md
  shared/
    glossary.md
    quality-checks.md
```

### 模式 D：主控制器 + 示例库

适合：

- Skill 质量依赖 few-shot 示例。
- 输出格式复杂。
- 需要维护多个标准样例。

推荐结构：

```text
skill-name/
  SKILL.md
  examples/
    example-basic.md
    example-advanced.md
```

### 模式 E：混合 Pro 架构

适合：

- Skill 已从 v1 升级到 Pro/Max。
- 同时需要 engine、reference、template、example 和 quality gate。

使用条件：

- 主入口足够短，不能把所有内容塞进 `SKILL.md`。
- 每个次级文件有明确 Read When。
- 文件结构能被当前运行时发现或由主入口显式引用。

## 升级审查流程

### Step 1：诊断旧 Skill

检查：

- 主入口是否过长。
- 路由是否清晰。
- 方法论是否和示例混在一起。
- 是否有重复或冲突规则。
- 是否缺少质量门禁。
- 是否存在平台/模型过时事实。

### Step 2：选择架构模式

If 内容总量小且无外部参考 Then 选择单文件。  
If 主流程清晰但参考资料重 Then 选择主控制器 + 参考附件。  
If 子场景差异大 Then 选择主控制器 + 引擎模块。  
If 输出高度依赖示例 Then 增加示例库。  
If 多种条件同时成立 Then 选择混合 Pro 架构。

### Step 3：定义文件职责

每个文件必须有：

- 文件名。
- Read When。
- Owner。
- Update Trigger。
- Validation。
- 与 `SKILL.md` 的引用关系。

### Step 4：防止错误合并

当用户要求“全部放进一个文件”时，先判断是否只是交付困难。

If 只是交付困难 Then 保留多文件结构，改用 ZIP 或文件夹交付。  
If 运行时只支持单文件 Then 才考虑压缩到单文件，并标记功能损失。  
If 多文件结构是能力正确性前提 Then 不应强行合并。

### Step 5：生成验收清单

验收至少包括：

- `SKILL.md` 是否是主入口。
- 每个次级文件是否被主入口按需引用。
- 是否没有未授权安装动作。
- 是否没有把外部平台事实写成永久事实。
- 是否明确当前状态：draft / review / active。
- 是否有验证脚本或人工检查项。
- 是否符合当前 PAISHU Source Route。

## 输出模板

```markdown
## Skill 架构审查结论

- 建议模式：【单文件 / 参考附件型 / 引擎模块型 / 示例库型 / 混合 Pro】
- 原因：【待补充】
- 不建议模式：【待补充】
- 当前状态：【draft / review / active / deprecated】
- Runtime 影响：【无 / 需审查 / 需单独授权】

## 文件结构建议

```text
skill-name/
  SKILL.md
  references/
  engines/
  examples/
  shared/
```

## 文件职责表

| 文件 | 职责 | Read When | Validation |
|---|---|---|---|
| SKILL.md | 主入口、路由、边界 | 每次调用 | 能发现且不超载 |
| references/example.md | 参考资料 | 按需 | 与主入口一致 |

## 验收清单

- [ ] 主入口清楚。
- [ ] 次级文件职责不重叠。
- [ ] 触发规则最小化。
- [ ] 没有未经核验的平台事实。
- [ ] 没有自动安装或同步动作。
- [ ] 需要 runtime 变更时已单独进入 A2/A4 流程。
```

## 异常处理

- If 当前运行时不支持目标结构 Then 降级为 review 文档，不安装。
- If 用户要求直接安装 Then 先执行来源、许可、重叠、生命周期和 Portable 权威审查。
- If 旧 Skill 含外部平台登录、自动 setup 或远程调用 Then 改为可选 adapter 或移除。
- If 内容与现有 PAISHU skill 重叠 Then 优先并入现有 owner，不新建 competing skill。
- If 无法确认 Codex 发现规则 Then 不改 Live，不改 Portable。

## 质量红线

- 不把另一个 AI 生成的 Skill 直接装入 PAISHU runtime。
- 不把 ZIP 当成新的架构类型。
- 不把交付便利性凌驾于可维护结构。
- 不把外部平台能力写入永久规则。
- 不绕过 Portable-first 权威。
- 不创建第三路由或新的来源权威。

## 终止条件

当以下条件满足时结束：

- 已选择架构模式。
- 已说明文件职责。
- 已标记 review/active 状态。
- 已列出 runtime 影响。
- 已明确是否需要进一步 Portable 审查。
- 未执行任何安装、同步、删除或 runtime 修改。

## Evidence and source mapping

- Legacy KB: `kb/skill-architecture-patterns.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
