---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54"
knowledge_id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54"
title: "AI内容工程化执行 SOP"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004", "SRC-20260917-001-0005", "SRC-20260917-001-0006"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["JD-52", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# AI内容工程化执行 SOP

## Applicable scope

- Current governed knowledge; active in the local knowledge base and published to the approved internal vector collection on `2026-09-23`.

## Core knowledge

# AI内容工程化执行 SOP

## 目标

把一次性内容生产变成可复用闭环：洞察、知识沉淀、选词、脚本、素材、分发、复盘和回流。

## 执行合同

| 阶段 | 必要输入 | 关键动作 | 必须产出 | 验收标准 | 异常处理 |
|---|---|---|---|---|---|
| 1. 用户洞察 | 评论、差评、客户原话、流失原因、竞品反馈、成交记录 | 保留原话与来源，再做痛点、场景、顾虑和机会聚类 | 洞察样本表、主题簇、证据链接 | 原始记录可回溯，AI 总结没有替代原文 | 样本不足时标注“探索性”，不输出确定性市场结论 |
| 2. 机会判断 | 洞察主题、竞品内容、自身案例与交付能力 | 用“用户痛点 × 竞品空白 × 自身竞争力”筛选 | 机会优先级表、不能承诺清单 | 每个方向同时有需求证据和兑现路径 | 只有痛点、没有交付能力时进入观察池 |
| 3. 知识入库 | 已核验事实、案例、判断规则、待核验主张 | 分开信息库、故事库、判断库并记录来源、权限、日期；按模块 C 扩展版补充生命周期和平台矩阵对象 | 可检索知识条目、证据状态、缺口记录 | 事实与判断分离，敏感信息已脱敏，后续选词/脚本能回溯到知识 ID | 模块 C 扩展版可用于教学，但不声称是原课 PPT/PDF 完整正文 |
| 4. 选词工程化 | 知识条目、搜索词、用户问题、平台数据 | 划分核心词、场景词、痛点词、长尾词和转化词 | 词库、意图标签、内容选题 | 关键词含来源、平台、日期和用户意图 | 无当前平台数据时标记 `needs-refresh` |
| 5. 脚本工程化 | 单一目标、目标用户、关键词、证据与 CTA | 组织钩子、问题、判断、卖点、证据、边界和行动召唤 | 可拍摄脚本、事实清单、人工审校记录 | 一个脚本一个主目标；事实、语气、合规均已人工确认 | 示例数字不得自动替换成客户事实 |
| 6. 素材工程化 | 脚本、镜头需求、人物与品牌资产 | 采集或生成素材，记录版本、授权、提示词和变量 | 素材清单、授权记录、版本关系 | 所有第三方资产可追溯；变量实验可复现 | 授权不明的素材禁止进入公开成片 |
| 7. 分发与矩阵 | 成片、账号角色、平台要求、权限 | 按平台与账号角色分发，记录发布时间和素材版本 | 发布台账、账号—内容映射 | 发布记录可追溯；平台口径已复核 | 不把养号、流量阈值等经验当作平台保证 |
| 8. 数据复盘 | 曝光、完播、互动、线索、成交、成本和时间范围 | 对照目标与基线，定位有效结构、失败原因和异常 | 复盘表、结论置信度、下一轮实验 | 指标定义一致，结论有时间窗和样本边界 | 小样本只生成假设，不生成因果结论 |
| 9. 知识库回流 | 已核验复盘结论、用户新原话、失败原因 | 更新原知识条目或新增判断规则，标记版本与来源 | 新版本知识、失效记录、下一轮触发条件 | 能说明“改了什么、为何改、何时再验” | 冲突结论并存并标注适用条件，不直接覆盖 |

## 对外事实门

- 事实或数字：查 `../evidence-register.yml`。
- `source-backed`：可以按登记口径使用。
- `owner-asserted`：可以按 PAISHU 确认口径使用，但不得扩写或暗示独立审计。
- `needs-refresh`：暂停对外使用，先更新证据。

## 验收清单

- [ ] 目标用户、场景、内容目标和下一动作明确。
- [ ] 关键事实、案例、数字和授权边界有来源记录。
- [ ] 关键词、脚本、素材和发布版本可回溯。
- [ ] 复盘指标包含时间范围和计算口径。
- [ ] 对外承诺没有超出证据登记范围。
- [ ] 复盘结论已回流知识库并标注日期。

## 责任分工

- 业务负责人：定义目标、承诺边界和最终取舍。
- 洞察负责人：维护样本、聚类和机会证据。
- 内容负责人：维护选词、脚本、素材和发布版本。
- 数据负责人：维护指标定义、基线和复盘记录。
- 知识负责人：维护来源、版本、缺口、失效和回流。
- 讲师/教练：把流程转换成学员任务，并按可交付成果验收，不只按“听懂”验收。

<!-- PAISHU_META
created_at: 2026-07-15
updated_at: 2026-07-29
last_verified_at: 2026-07-29
authority_scope: knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course
freshness_status: current
source_hash: a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356
-->

## Evidence and source mapping

- Legacy asset: `09_RAG_MATERIALS/ai-content-engineering-course`
- Legacy KB: `kb/sop/execution-playbook.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- Published to `paishu-global-v4-siliconflow-qwen3-text06b` under the approved internal-access plan; further provider, vector, runtime, or selection changes require separate authorization.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` because the original states no date.
