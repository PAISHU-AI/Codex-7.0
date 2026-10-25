---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-HEURISTIC-REGISTER-2C1B9F1FEBDD"
knowledge_id: "KB-52-AI-CONTENT-ENGINEERING-COURSE-HEURISTIC-REGISTER-2C1B9F1FEBDD"
title: "AI内容工坊经验阈值与判断规则登记表"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004", "SRC-20260917-001-0005", "SRC-20260917-001-0006"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-52", "internal", "待复核"]
supersedes: "10_知识文档_KB/heuristic-register-2c1b9f1febdd__20260917.md"
superseded_by: null
---

# AI内容工坊经验阈值与判断规则登记表

## Applicable scope

- 登记主题：《AI内容工坊经验阈值与判断规则登记表》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# AI内容工坊经验阈值与判断规则登记表

元数据：{id: ACE-HEUR-REGISTER-001 | category: 经验阈值 | owner: PAISHU | status: active | source_ref: source/course-material-current-20260729.json | version: v1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: 阈值, 经验规则, 数据复盘, 验收, 时效}

## 状态说明

- `course-heuristic`：课程经验起点，需要用自己的数据校准。
- `acceptance-rule`：本课程作业验收标准，不等于行业标准。
- `needs-refresh`：与平台、工具或算法有关，30 天内复核。
- `owner-asserted`：负责人可按原口径使用，但未附独立证据。

## 阈值登记

| ID | 规则 | 类型 | 使用边界 | 复审 |
|---|---|---|---|---|
| ACE-H-001 | C端差评目标 500 条，课堂当晚先完成 100 条 | acceptance-rule | 500 是正式洞察目标，100 是最小练习样本；样本质量优先 | 90天 |
| ACE-H-002 | B端原话目标至少 100 条，五个来源覆盖至少三个 | acceptance-rule | 无公开评论时改用展会、流失、行业群、竞品客户、同行访谈 | 90天 |
| ACE-H-003 | 分析 3-5 个主要竞品 | course-heuristic | 品类过窄或过宽时调整，必须说明选择依据 | 90天 |
| ACE-H-004 | AI聚类输出 Top10 痛点，人工圈出 Top3 | acceptance-rule | Top10 是组织方式，Top3 是资源优先级，不等于真实市场份额 | 90天 |
| ACE-H-005 | 每个优先方向至少 5 条选题 | acceptance-rule | 每条都要有真实素材或案例支撑 | 90天 |
| ACE-H-006 | AI扩词到 50-100 条，按五层整理 | course-heuristic | 先去重，再用真实搜索/转化数据筛选 | 30天 |
| ACE-H-007 | 四类钩子每类先生成 5 条脚本 | acceptance-rule | 只用于测试，不能跳过人工事实和合规审核 | 90天 |
| ACE-H-008 | 核心词前 3 秒出现、全篇自然出现 4 次以上 | needs-refresh | 属于课件平台经验，不是永久算法规则 | 30天 |
| ACE-H-009 | 爆款候选：播放高于账号近 30 条平均值 3 倍 | course-heuristic | 只触发拆解，不自动证明因果或授权放量 | 30天 |
| ACE-H-010 | 完播率 >30% 为课程“及格”，<15% 先查前5秒 | course-heuristic | 按时长、品类、平台和流量来源校准 | 30天 |
| ACE-H-011 | 点赞率 >3% 为课程健康值，<1% 复查痛点 | course-heuristic | 不能替代评论质量、线索或成交指标 | 30天 |
| ACE-H-012 | 初期每周、中期每两周、成熟期至少30天复盘 | course-heuristic | 数据波动大时提高频率，长期稳定时可降低 | 90天 |
| ACE-H-013 | 先生成 10 张素材确认质感，再扩到 30-50 张 | acceptance-rule | 降低筛选浪费；数量根据成本与用途调整 | 30天 |
| ACE-H-014 | 产品白底图至少 3 个角度 | acceptance-rule | 用于提高还原稳定性，不保证文字和细节完全正确 | 30天 |
| ACE-H-015 | 90天未用的知识标待验证 | course-heuristic | 不删除；先查引用、唯一性和替代项 | 90天 |
| ACE-H-016 | 课程建议知识库保持 2-5 万字 | course-heuristic | 真实上限由模型、检索和分块方式决定，不能当硬上限 | 90天 |
| ACE-H-017 | 第1个月建地基，第2个月跑模板，第3个月验ROI | course-heuristic | 是阶段路线，不是效果保证 | 90天 |
| ACE-H-018 | 新人1周上手、1人产能等于5人 | owner-asserted | 只可按原案例口径使用，不作招聘或交付保证 | 90天 |
| ACE-H-019 | 账号前3天打标签、>500播放算“养活” | needs-refresh | 平台时效经验，必须按当期规则和账号实测复核 | 30天 |
| ACE-H-020 | 每账号独立设备/网络 | needs-refresh | 涉及平台规则、成本和风控；不能写成官方强制要求 | 30天 |

## 使用方法

1. 检索命中阈值时，同时返回类型和使用边界。
2. 实战前记录自己的基线。
3. 使用一个周期后比较课程阈值与真实结果。
4. 有差异时保留原阈值作历史来源，新增本业务校准值和日期。
5. 任何平台/算法阈值过期后，从默认外部话术中停用。

<!-- PAISHU_META updated_at=2026-07-29T20:14+08:00 last_verified_at=2026-07-29T20:14+08:00 authority_scope=project source_hash=sha256:a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `09_RAG_MATERIALS/ai-content-engineering-course`
- Legacy KB: `kb/cards/heuristic-register.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020 freshness_status=pending_review supersedes=10_知识文档_KB/heuristic-register-2c1b9f1febdd__20260917.md superseded_by=none -->
