---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6"
knowledge_id: "KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6"
title: "电商六把刀执行规范"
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
---

# 电商六把刀执行规范

## Applicable scope

- Current governed knowledge; active in the local knowledge base and published to the approved internal vector collection on `2026-09-23`.

## Core knowledge

# 电商六把刀执行规范

Read When: 实现或审查六刀职责、阶段数据契约、全局闭环路由及最终事实溯源时。
Owner: PAISHU 内容能力负责人 + 规则师。
Update Trigger: 任一阶段的输入、输出、证据门、数量参数或串联顺序改变。
Validation: 六个独立 validator、组合 artifact validator、正负触发与端到端走查全部通过。

## 1. 产品定义

“电商六把刀”是六个独立 Codex Skills 组成的电商内容生产系统。每个 Skill 都有独立触发、输入门、输出契约和失败状态；完整闭环通过统一 artifact 传递执行，不依赖第七个业务 Skill。

闭环范围止于可拍摄的口语化脚本交付，不包含发布、投流、转化数据采集与发布后复盘。

## 2. 固定顺序

```text
review-pain-map
→ niche-entry-map
→ content-whitespace-map
→ commerce-master-kb
→ hook-script-batch
→ spoken-script-batch
```

阶段不可静默跳过。若用户缺少某阶段材料，返回 `needs-input` 并列出缺口；只有用户明确要求单刀调用时才只执行对应阶段。

## 3. 公共 Artifact Envelope

每个阶段输出以下字段：

```yaml
schema_version: commerce-content-pipeline/v1
artifact_type: review-pain-map | niche-entry-map | content-whitespace-map | commerce-master-kb | hook-script-batch | spoken-script-batch
artifact_id: 稳定且唯一的 kebab-case 或 UUID 标识
source_refs: []
assumptions: []
unknowns: []
warnings: []
status: ready | needs-input | needs-review
payload: {}
```

- `source_refs` 必须能定位原始评论、竞品材料、产品资料或上游 artifact。
- `assumptions` 只记录明确标注的推断；不得伪装成事实。
- `unknowns` 记录阻止可靠输出的缺失项。
- `warnings` 记录样本限制、合规复核、时效或证据风险。
- `ready` 只表示满足本阶段契约，不表示平台合规、市场效果或商业结果已获保证。

## 4. 六阶段职责

### 4.1 差评官

- 输入：差评原文、图片转写或文件；每条尽量带 `review_id` 与来源。
- 处理：删除同一提交的精确/重复副本；不同用户表达同一痛点时归为同主题但分别计数。
- 输出：有效评论数、主题数、每主题 frequency、代表原话、证据引用、内容方向、关键词。
- 禁止：把语义聚类误当记录去重；无来源画像推断；为凑 Top10 拆主题。

### 4.2 锐角切入官

- 输入：产品/品类、适用人群、review-pain-map、竞品主打场景。
- 输出：痛点集中度与情绪证据、三个或更少的互斥细分切入口、竞品覆盖对照。
- 禁止：无证据人群画像、市场份额数字、把排序位置当情绪强度。

### 4.3 空位测绘官

- 输入：竞品内容分析原文；组合模式还必须接收 niche-entry-map。
- 处理：测绘饱和/空白、排除伪空白、分级需求证据，并验证或否决阶段二候选。
- 输出：竞品场景矩阵、候选验证结果、需求证据等级、可支持的优先方向。
- 禁止：把“竞品没做”直接等同机会；证据不足时凑足三个方向。

### 4.4 总知识库编译官

- 输入：真实产品资料、可供验证的 UTF-8 证据快照及前三阶段 artifacts。
- 输出：基本信息、客户画像、竞品对比、成交案例、FAQ、内容素材库六模块；同时输出 `audience_terms`、`pain_terms`、`category_terms`、`verified_numbers`、`claims`。
- 每个原始来源登记实际证据文件的 SHA-256 与精确摘录；每个原始事实必须逐字存在于摘录，并有唯一 `fact_id` 和 `source_ref`。组合上游 artifact 仍由真实 `--upstream` 校验，不得伪装成原始文件。
- 每个 `ready` 原始来源必须通过 `--source-file 'source_ref=path'` 绑定实际 UTF-8 文件；同步修改事实、模块、数字与 claim 而真实文件未变时必须失败。
- 冲突并列标 `needs-review`；缺失标【待补充】。
- 禁止：用模糊套话掩盖缺口；虚构价格、案例、评价、数据或竞品事实。

### 4.5 钩子脚本锻造官

- 输入：commerce-master-kb，默认每类钩子词生成 5 条，可参数化。
- 输出：三段式 hook-script-batch、核心词段落/句序/估计秒位与频次、全部事实
  `fact_id`、数字来源和风险检查。
- 缺少真实数字时不得编数字，也不得标记为“可直接拍摄”；返回 `needs-input` 或显式占位。
- number mention 的数字值必须存在于绑定事实陈述，不能把台词和 mention 一起
  篡改来绕过追溯。
- 静态风险词表只作预筛，不得承诺覆盖最新平台、地区和品类规则；发布前必须
  当次复核官方/平台规则。当次规则未确认或存在静态风险标记时，顶层为
  `needs-review`。

### 4.6 脚本口语化改写官

- 输入：1–15 条 hook scripts 及其基线与事实引用。
- 输出：spoken-script-batch、逐条修改对照、核心词前后频次与段落/句序一致性、
  估计秒位、数字来源复核和风险复核。
- 只做精修，不更换主题、卖点逻辑或事实；不得新增无来源人群、场景、体验、数字或效果。
- 前后数字值必须不增不减；秒位可按改写语速重新估算，不作为严格不变量。
- `input_flags` 必须继承第五刀 `static_flags`，不得清空输入风险基线。
- 改写后风险不得高于输入；无法安全改写时返回 `needs-review`。

## 5. 全局编排规则

- 只有用户点名“电商六把刀”“六刀闭环”“从差评到口语脚本完整跑完”或表达等价完整意图时，才加载六刀链。
- 单刀意图只加载对应 Skill，不能因为出现“电商”“脚本”“差评”等孤立词而启动全链。
- 每阶段只有一个最终产物所有者；上游 Skill 只交付 artifact，不重复向用户输出竞争版本。
- 下游读取 `status`：`ready` 才继续；`needs-input` 停止并一次列出可合并收集的缺口；`needs-review` 由用户或明确证据裁定后继续。
- 全链最终所有者为第六刀；最终 spoken script 的每个产品事实必须经 `fact_id` 回溯到第四刀，再回溯到原始 `source_ref`、证据文件哈希与精确摘录。

## 6. Release Blockers

- 六个 Skill 任一缺 SKILL.md、agents/openai.yaml、pipeline contract 或 artifact validator。
- 六份 `pipeline-contract.md` 内容不一致。
- 第五刀输出数量与第六刀输入批量不兼容。
- 评论主题频次无法回溯证据原话。
- 知识库或脚本存在无来源事实、数字、用户体验或效果承诺。
- 第四刀 `ready` 原始事实缺少实际 UTF-8 文件、匹配 SHA-256、精确摘录，或事实陈述不在摘录中。
- 静态词表被表述为最新或完整合规结论。
- 全链路由替代 `PAISHU Source Route` 或成为第二个全局 meta-router。

## Evidence and source mapping

- Legacy asset: `02_SOP/ecommerce-six-blades`
- Legacy KB: `kb/ecommerce-six-blades-spec.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- Published to `paishu-global-v4-siliconflow-qwen3-text06b` under the approved internal-access plan; further provider, vector, runtime, or selection changes require separate authorization.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` because the original states no date.
