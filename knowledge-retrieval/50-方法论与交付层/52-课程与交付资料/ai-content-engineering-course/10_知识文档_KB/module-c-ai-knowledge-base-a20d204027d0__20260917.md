---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0"
knowledge_id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0"
title: "模块 C · AI知识库搭建（课程扩展版）"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004", "SRC-20260917-001-0005", "SRC-20260917-001-0006"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml"
source_date: "2026-07-29"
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
acceptance_scope: "internal_owner_authored_course_extension_and_kb_sop_not_original_deck_text"
---

# 模块 C · AI知识库搭建（课程扩展版）

## Applicable scope

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Core knowledge

# 模块 C · AI知识库搭建（课程扩展版）

元数据：{id: ACE-MOD-C-EXT-001 | category: 课程模块 / AI知识库搭建 | owner: PAISHU | status: active | source_ref: source/module-c-owner-authored-20260729.md + kb/course-architecture.md + kb/sop/execution-playbook.md + 06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system + 06_RESEARCH/ecommerce-platform-matrix + 06_RESEARCH/ecommerce-operating-methodology | version: v1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: 模块C, AI知识库, 三层知识, IP知识库, 项目知识库, 生命周期, 平台矩阵, 课程扩展版}

## 来源边界

本文件是 PAISHU 在 2026-07-29 批准补入的课程扩展版，用来修复当前课件中模块 C 正文缺失造成的教学断点。它不是当前 227 页 PPTX/PDF 中已经存在的原始正文，也不能冒充旧版课件、课堂录音或讲师原稿。

允许使用口径：

- 对内授课、教练辅导和课程知识库检索时，可作为模块 C v1.0 教学正文使用。
- 对外宣传时，只能表述为“课程扩展版已补入 AI知识库搭建方法”，不能表述为“原课件已有完整模块 C”。
- 若后续拿到旧版课件、录音转写或讲师原稿，应以原始材料重新审校，并把本扩展版标注为 superseded 或教学补充。

## 核心判断

知识库不是资料夹，而是业务判断系统。模块 B 产出的用户洞察如果不进入知识库，后续选词会靠感觉，脚本会靠模板，素材会靠临时查找，分发和复盘也无法形成复利。

模块 C 的任务，是把“用户洞察”变成后续 D/E/F/G/H/J 都能调用的知识底座：

```text
用户原话、差评、竞品、案例、产品事实
        ↓
信息层、故事层、判断层
        ↓
IP知识库、项目知识库、产品/品类/产业链生命周期库、平台矩阵库
        ↓
选词、脚本、素材、分发、复盘、回流
```

## 教学位置

| 项目 | 内容 |
|---|---|
| 前置模块 | B 用户洞察方法论 |
| 后续模块 | D 选词工程化、E/F 脚本工程化、G 素材工程化、H 分发矩阵、J 数据回流 |
| 学员输入 | Top10 痛点、Top3 机会方向、用户原话、竞品记录、自身案例、产品/服务事实 |
| 课堂输出 | IP知识库 v1.0、项目知识库 v1.0、判断规则 v1.0、缺口清单、下轮采集清单 |
| 核心验收 | 任意一条选词或脚本，都能回溯到知识条目和人工判断理由 |

## 三层知识

| 层 | 定义 | 放什么 | 不放什么 | 用途 |
|---|---|---|---|---|
| 信息层 | 可核对、可更新的事实 | 产品参数、流程、价格口径、服务范围、平台条件、FAQ、资质、限制 | 无来源的夸张卖点、未经确认的数据 | 保证 AI 不编事实 |
| 故事层 | 能让内容变具体的场景材料 | 创始人经历、客户原话、使用场景、失败教训、案例片段、对比前后 | 没授权的客户隐私、无法脱敏的原始聊天 | 让内容有真实语境 |
| 判断层 | 遇到某类情况时如何取舍 | 选题规则、禁用表达、卖点优先级、用户顾虑处理、平台适配、停止条件 | 单纯口号、没有条件的绝对判断 | 让 AI 调用人的判断力 |

三层必须分开。信息层错了，内容会失真；故事层薄了，内容会空；判断层缺了，内容会像通用模板。

## IP知识库与项目知识库

### IP知识库

IP知识库服务于长期表达一致性，解决“我是谁、我为什么可信、我坚持什么”的问题。

必备字段：

```yaml
ip_knowledge_card:
  id: ""
  identity: ""
  audience: ""
  expertise_boundary: ""
  core_positions: []
  stories: []
  proof_assets: []
  forbidden_claims: []
  tone_boundary: ""
  source_refs: []
  review_state: draft | review | active
  owner: ""
```

使用原则：

- IP 不是人设词堆叠，而是稳定观点、经历、证据和表达边界。
- 没有证据的履历、服务结果、客户数量和行业地位一律标【待补充】或【待审核】。
- 观点可以锋利，但必须知道哪些话题不能越界。

### 项目知识库

项目知识库服务于某个产品、服务、客户或经营项目，解决“这件事怎么做成”的问题。

必备字段：

```yaml
project_knowledge_card:
  id: ""
  project_name: ""
  business_goal: ""
  target_user: ""
  user_pains: []
  product_or_service_facts: []
  competitive_gap: []
  delivery_capability: []
  content_angles: []
  evidence_refs: []
  open_questions: []
  next_action: ""
  owner: ""
  review_state: draft | review | active
```

使用原则：

- 项目知识库必须承接模块 B 的洞察，不从空白处生成方向。
- 每个项目至少要区分事实、假设、推断和建议。
- 能力边界必须写入知识库，防止脚本和销售表达超过真实交付能力。

## 扩展版六层框架

当前源课件只声明“六层框架”存在，但没有展开正文。本扩展版采用以下六层，作为教学 v1.0：

| 层 | 名称 | 解决的问题 | 输出 |
|---|---|---|---|
| 1 | 来源层 | 这条知识从哪里来，能不能追溯 | source_ref、日期、采集人、授权状态 |
| 2 | 对象层 | 这条知识属于谁、属于什么业务对象 | IP、产品、品类、平台、用户、案例、流程 |
| 3 | 事实层 | 哪些内容可以被核对 | 信息层条目、FAQ、产品事实、平台条件 |
| 4 | 场景层 | 事实在什么真实情境中发生 | 用户原话、差评、故事、案例、反例 |
| 5 | 判断层 | 遇到什么条件时如何决策 | 规则、优先级、禁区、停止条件、复盘结论 |
| 6 | 调用层 | AI、团队和后续模块如何使用它 | 提示词、选词接口、脚本接口、素材接口、复盘接口 |

判断标准：如果一个知识库只有第 1-3 层，它只是资料库；只有第 4 层，它只是素材库；没有第 5-6 层，就不能稳定驱动内容工程化。

## 生命周期知识必须进库

电商和内容项目不是静态对象。品类、产业、产业链、产品、SKU、渠道平台、品牌和客户关系都有生命周期。模块 C 必须把这些变化写进知识库，否则后续内容会持续使用过期判断。

| 对象 | 知识库要记录什么 | 决策问题 |
|---|---|---|
| 需求/场景 | 用户任务、触发条件、替代方案、表达方式 | 需求是在萌芽、成长、成熟、迁移，还是消失/重生 |
| 品类 | 品类边界、选择标准、价格带、信任门槛 | 该教育市场、进入细分，还是收割成熟需求 |
| 产业/产业链 | 上游、制造、品牌、渠道、服务、瓶颈和利润池 | 价值是在扩张、集中、迁移、重组，还是融合 |
| 产品代际 | 核心架构、能力、使用方式和替代关系 | 是同代迭代，还是新一代接替 |
| 产品线/SKU | 引流、主销、利润、复购、防御等角色 | 该试销、放量、维持、清仓，还是退市 |
| 平台渠道 | 平台角色、规则、闭环、成本和数据权限 | 该探索、验证、放大、降级，还是退出 |
| 品牌/客户 | 认知、信任、首次购买、复购、沉睡、流失 | 内容要解决理解、信任、交易，还是关系维护 |

生命周期条目模板：

```yaml
lifecycle_knowledge_card:
  object_id: ""
  object_type: demand_scene | category | industry | value_chain | product_system | channel_platform | brand_customer | capability_knowledge
  current_stage: ""
  observed_signals: []
  conflicting_signals: []
  decision_gate: G0-G10
  decision: proceed | experiment | hold | pivot | harvest | stop | reconfigure
  next_action: ""
  stop_condition: ""
  evidence_refs: []
  confidence: 高 | 中 | 低
  next_review_at: ""
  owner: ""
```

## 电商平台矩阵知识卡

电商不是淘宝的同义词。模块 C 要把平台作为“渠道与交易对象”写入知识库，而不是把平台当成发布清单。

平台矩阵最小记录：

```yaml
platform_matrix_card:
  platform: ""
  role: supply | shelf_transaction | content_discovery | weixin_ecosystem | local_life | extension
  business_task: ""
  native_loop:
    discovery: ""
    product_display: ""
    transaction: ""
    fulfillment: ""
    service: ""
  shared_facts_allowed: []
  platform_specific_rules_to_verify: []
  forbidden_cross_platform_assumptions: []
  metrics_native: []
  lifecycle_stage_for_this_business: ""
  enter_condition: ""
  exit_condition: ""
  owner: ""
```

平台角色边界：

- 淘宝/天猫、京东、拼多多：综合货架、搜索承接、商品比较和平台内交易，不等于全部电商。
- 抖音、快手、小红书：内容发现、直播/短视频/笔记与平台内商品经营，不只是投流或种草。
- 微信小店：微信生态内标准化商品、店面、交易与支付节点，不等同传统微商。
- 1688：供给、批发、代发和供应协同候选，不是终端零售主阵地。
- 美团、抖音本地生活等：本地服务、团购、核销、到店/到家等本地履约节点。

矩阵硬边界：

1. 共享产品事实，不共享未经核验的平台规则。
2. 可按平台改标题、素材顺序和卖点优先级，不得改产品事实。
3. 各平台优先建立平台内原生闭环，不预设允许跨平台导流。
4. 用户身份、订单、会员和联系方式不得未经规则与授权合并。
5. 复盘时保留统一业务指标和平台原生指标，不能直接把不同口径相加。

## 搭建 SOP

| 步骤 | 动作 | 产出 | 验收 |
|---|---|---|---|
| 1. 冻结对象 | 明确本次建设的是 IP库、项目库、产品库、平台库还是案例库 | 建库范围卡 | 不把所有材料混进一个库 |
| 2. 收集来源 | 收集用户原话、差评、竞品、案例、产品事实、流程和平台规则 | source register | 每条材料有来源、日期和权限 |
| 3. 清洗分层 | 分成信息层、故事层、判断层 | 三层知识表 | 事实、故事和判断不混写 |
| 4. 对象建模 | 绑定 IP、项目、产品、品类、平台、客户等对象 | 对象索引 | 同名对象不重复、关系清楚 |
| 5. 生命周期判断 | 给关键对象标阶段、信号、相反证据和下次复审 | 生命周期卡 | 阶段有证据，不用年龄或感觉贴标签 |
| 6. 生成调用接口 | 为选词、脚本、素材、分发、复盘设置可调用字段 | Prompt 与接口清单 | 后续模块能直接读取 |
| 7. 建问答种子 | 用真实口语问题写 RAG 问答 | Q&A seeds | 答案自包含，能指回来源 |
| 8. 复盘回流 | 每轮实验后更新有效结构、失败原因和失效规则 | change log | 能说明改了什么、为什么改、下次何时复核 |

异常处理：

- 来源不足：标【待补充】，只输出采集计划，不输出确定结论。
- 来源冲突：并列保留，标【待审核：来源冲突】，由负责人裁定。
- 平台规则不确定：标【需当次核验】，不得写成当前平台官方规则。
- 涉及个人信息、客户隐私或未授权案例：先脱敏和权限确认，再进入故事层。

## 课堂练习

### 练习 1：把洞察变成三层知识

输入：模块 B 产出的 Top10 痛点、Top3 方向、用户原话和竞品记录。

动作：

1. 选一个 Top3 方向。
2. 把原始材料拆成信息层、故事层、判断层。
3. 给每条知识补来源、状态、负责人和缺口。
4. 写出 3 条后续选词可调用的判断规则。

验收：

- 至少能回溯到一条用户原话或竞品证据。
- 至少有一条“不能这样讲”的边界规则。
- 至少有一条可以直接服务模块 D 选词的判断。

### 练习 2：没有真实产品时的电商推演

输入：教学案例、平台矩阵模型、生命周期模型。

动作：

1. 选一个模拟品类或使用课程案例中的电商场景。
2. 写出需求、品类、产品、平台、客户五类对象。
3. 给每类对象标“已知、假设、待补充”。
4. 选择一个主交易平台、一个内容增长平台和一个关系/复购节点。

验收：

- 不把模拟结果写成真实业绩。
- 不把淘宝当成全部电商。
- 能说明微信小店为什么是微信生态交易节点，而不是传统微商。
- 能列出真实执行前必须补的产品事实、平台规则和主体条件。

### 练习 3：让知识库驱动脚本

输入：三层知识表、判断规则、平台矩阵卡。

动作：

1. 写一个脚本生成提示词。
2. 提示词必须指定调用哪些信息层事实、故事层素材和判断层规则。
3. 生成 1 条脚本后，反向标注每个关键句来自哪条知识。

验收：

- 脚本没有超出产品事实和交付能力。
- 脚本中的平台表达符合该平台的内容形态假设，并标注待核验规则。
- 任意一句卖点都能追溯到知识条目或明确标【待补充】。

## 提示词模板

### 三层知识抽取提示词

```text
你是课程知识库整理助手。请把以下材料拆成三类：
1. 信息层：可核对事实、流程、参数、FAQ、限制。
2. 故事层：用户原话、场景、案例、失败教训、可脱敏叙事。
3. 判断层：遇到什么条件时如何取舍、什么不能说、优先级和停止条件。

要求：
- 不要丢弃原话。
- 每条保留 source_ref、日期、owner、review_state。
- 缺来源标【待补充】。
- 推断内容标【待审核】。
- 输出 Markdown 表格。

材料：
<<<在这里粘贴材料>>>
```

### 脚本调用提示词

```text
你是 AI内容工程化脚本助手。请只使用以下知识库内容生成脚本：
- 信息层事实：<<<粘贴或引用>>>
- 故事层素材：<<<粘贴或引用>>>
- 判断层规则：<<<粘贴或引用>>>
- 平台适配边界：<<<粘贴或引用>>>

任务：
生成 1 条面向【平台/场景】的内容脚本。

硬约束：
- 不添加知识库没有的产品事实、客户结果、价格、平台规则或功效承诺。
- 每个关键卖点后标注来源知识 ID。
- 如果缺关键事实，用【待补充】占位，不自行编造。
- 最后列出“需要人工确认的 3 件事”。
```

## 模块 C 验收表

| 验收项 | 合格标准 |
|---|---|
| 三层分离 | 信息、故事、判断没有混写 |
| 来源可追溯 | 关键事实、案例、规则有 source_ref 或明确缺口 |
| 对象清楚 | IP、项目、产品、品类、平台、客户等对象不混称 |
| 生命周期进入知识库 | 至少一个关键对象有阶段、信号、决策门和下次复审 |
| 平台矩阵有角色 | 至少说明主交易平台、内容增长平台、关系/复购节点的不同角色 |
| 可调用 | 能为选词、脚本或素材输出明确调用字段 |
| 有边界 | 明确哪些内容不能对外说，哪些规则需要当次核验 |
| 可回流 | 知识库有变更记录和复盘回写位置 |

## 与后续模块的接口

| 后续模块 | 模块 C 提供什么 |
|---|---|
| D 选词工程化 | 用户任务、痛点词、场景词、产品事实、平台角色、禁用词 |
| E 脚本工程化 | 信息层事实、故事层素材、判断层规则、单一 CTA 边界 |
| F 爆款改造 | 爆款结构拆解结果、可复用判断、不可复制内容边界 |
| G 素材工程化 | 场景、人物、产品、授权、提示词变量和素材分类规则 |
| H 分发矩阵 | 平台角色、账号角色、内容形态、规则待核验项 |
| J 复盘回流 | 指标口径、有效结构、失败原因、失效规则和下轮实验 |

## 复审节奏

- 信息层事实：产品、价格、平台、资质、服务边界发生变化时立即复审。
- 故事层素材：授权、脱敏和对外使用场景变化时复审。
- 判断层规则：每次数据复盘、平台变化或用户反馈发生结构性变化时复审。
- 生命周期条目：周度看 SKU/实验异常，月度看平台和产品线，季度看品类、产业链和组合。

Copyright © 2026 by PAISHU. All rights reserved.

<!-- PAISHU_META updated_at=2026-07-29T21:00+08:00 last_verified_at=2026-07-29T21:00+08:00 authority_scope=project source_hash=sha256:2e7c75588f86c271ac4c8cf3665c831f81e8909196b0369512b8b6df4cf991e5 freshness_status=current supersedes=ACE-GAP-C-teaching-gap-partial -->

## Evidence and source mapping

- Legacy asset: `09_RAG_MATERIALS/ai-content-engineering-course`
- Legacy KB: `kb/modules/module-c-ai-knowledge-base.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` when unstated.
