---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-PAI-ZONG-NB-V5-8-INTAKE-CLEAN-ROOM-INTAKE-LESSONS-EB1F5EE26EC4"
knowledge_id: "KB-93-PAI-ZONG-NB-V5-8-INTAKE-CLEAN-ROOM-INTAKE-LESSONS-EB1F5EE26EC4"
title: "外部 Skill 摄取的两条 clean-room 方法卡"
version: "1.2"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/README.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-19"
review_due_at: "2026-09-17"
effective_until: null
tags: ["external-skill-intake", "clean-room", "memory-boundary", "ux-evidence", "skill-factory", "JD-93", "internal", "待复核"]
supersedes: "10_知识文档_KB/clean-room-intake-lessons-eb1f5ee26ec4__20260928.md"
superseded_by: null
---

# 外部 Skill 摄取的两条 clean-room 方法卡

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/pai-zong-nb-v5-8-intake`
- 登记主题：《外部 Skill 摄取的两条 clean-room 方法卡》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# 外部 Skill 摄取的两条 clean-room 方法卡

Read When: 评估外部记忆/知识产品，或设计新手阻力型 UX 验证时。
Owner: `paishu-ceo-agent` (`ceo-skill-factory`).
Update Trigger: 来源哈希、canonical memory/UX owner、证据门槛或分类结论变化。
Validation: 每张卡包含定义、流程、边界、示例和元数据；不含来源原句或可执行内容。

## SF-KB-001 · 外部记忆系统的分层放置判断

- 定义：先确定信息属于哪一层，再选择最小且可验证的集成方式，避免把所有“记忆”都塞进同一个外部脑或全局提示层。
- 判断顺序：
  1. 识别信息类型：跨项目用户偏好、项目事实、受治理长知识、短期运行缓存，或外部服务数据。
  2. 为该层指定唯一权威源，并写清读取触发、写入触发、保留期、删除/失效方式和失败降级。
  3. 比较 `不接入 / 项目文档或本地知识 / 现有内建记忆 / 可替换工具或 MCP / 独立外部服务`，选择满足需求的最小方案。
  4. 检查隐私、跨机可移植性、过期召回、重复真相、厂商锁定和服务不可用时的行为。
  5. 只有在责任边界、权限、可验证性和退出路径都清楚时，才形成后续集成计划。
- 示例：某“长期脑”会把项目内容上传远端，但无法说明删除传播和离线失败行为。当前结论应是“不接入运行时”；仅把需求与风险留在项目知识中，待来源、权限和删除验证补齐后重评。
- 边界：不得存储 secrets、账号状态、私有身份或原始会话；不得因工具已安装就把它认作权威源。
- 元数据：`{id: SF-KB-001 | category: external-memory-placement | owner: paishu-ceo-agent | status: active | source_ref: source/README.md#agent-memory-system-evaluation | tier: internal | confidence: high}`

## SF-KB-002 · 新手阻力假设的证据化 UX 过滤

- 定义：用低技术熟悉度视角产生“可能卡住”的假设，但不把角色抱怨直接当作产品缺陷；结论必须回到真实任务与可复现证据。
- 判断顺序：
  1. 锁定一个具体任务、起点、成功条件和可用环境。
  2. 以首次使用者视角记录找不到入口、术语误解、反馈缺失、恢复困难等候选摩擦。
  3. 对每个候选点复现，并记录步骤、观察结果、影响、恢复路径和证据位置。
  4. 按阻断程度、发生可能性、可恢复性和受影响用户范围定级。
  5. 删除只反映个人偏好、无法复现或与目标任务无关的噪声；其余才进入 Finding / 工单候选。
- 示例：测试者说“这个按钮看不懂”只是线索；只有在规定任务中多次误选、无法恢复，并有录屏/截图或事件证据时，才可写成“标签导致关键任务失败”的问题。
- 边界：不自动浏览未授权页面，不自动创建远程 issue，不以虚构角色证言代替用户研究或可观察证据。
- 元数据：`{id: SF-KB-002 | category: novice-resistance-ux | owner: paishu-ceo-agent | status: active | source_ref: source/README.md#adversarial-ux-test | tier: internal | confidence: high}`

## Evidence and source mapping

- Legacy KB: `kb/clean-room-intake-lessons.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/README.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but its knowledge status remains review/pending_review/internal; source applicability, rights, and owner acceptance are pending.

## Usage boundary

- Use only as an internal review reference. An embedded legacy active label is historical metadata, not the current formal status; do not treat this version as verified or eligible for active retrieval, external publication, or provider/vector/runtime delivery.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:cff74c79d215aa50a5d40a492eb04d2b8670d5b8137d85fa1975699b61e0aac4 freshness_status=pending_review supersedes=10_知识文档_KB/clean-room-intake-lessons-eb1f5ee26ec4__20260928.md superseded_by=none -->
