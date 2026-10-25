---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-RAG-CARDS-95E4CEB16F9A"
knowledge_id: "KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-RAG-CARDS-95E4CEB16F9A"
title: "Skill 架构模式 RAG 卡片"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-27"
review_due_at: "2026-09-17"
effective_until: null
tags: ["Skill治理", "Skill架构", "SKILL.md", "多文件架构", "references", "engines", "Portable-first", "JD-93", "confidential", "待复核"]
supersedes: "10_知识文档_KB/rag-cards-95e4ceb16f9a__20260930.md"
superseded_by: null
---

# Skill 架构模式 RAG 卡片

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/skill-architecture-patterns-review`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

主入口承载触发边界和验证，重参考资料按需加载；方法不自动创建安装Skill。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# Skill 架构模式 RAG 卡片

## Card 1：Skill 的主控制器是什么？

Q：Skill 里的 `SKILL.md` 应该负责什么？  
A：`SKILL.md` 是主控制器，负责入口、触发、路由、边界、工作流和质量门禁。方法论、引擎、模板、示例和重参考资料可以放到次级文件，由主入口按需引用。  
同义问法：SKILL.md 要写什么？Skill 主入口怎么设计？Skill 主控制器和参考文件怎么分工？  
元数据：{id: GOV-SKILL-ARCH-RAG-001 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 2：什么时候用多文件 Skill？

Q：Skill 什么时候应该拆成多个文件？  
A：当内容包含大量参考资料、场景模板、案例库、引擎模块或质量体系时，应拆成多文件结构。主入口保持短而清晰，次级文件承载重内容，并用 Read When 控制按需读取。  
同义问法：Skill 要不要拆文件？什么时候用 references 或 engines？多文件 Skill 有什么好处？  
元数据：{id: GOV-SKILL-ARCH-RAG-002 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 3：ZIP 和 Skill 文件夹有什么区别？

Q：ZIP 格式和 Skill 文件夹有什么区别？  
A：ZIP 是传输方式，文件夹是展开后的内容结构。两者可以承载同一套 Skill 架构。不能因为 ZIP 方便下载，就把它理解成新的架构类型；也不能因为用户不想解压，就把本应多文件的 Skill 强行合并成单文件。  
同义问法：.skill 包和文件夹一样吗？Skill ZIP 是架构吗？能不能把多文件 Skill 合并成一个文件？  
元数据：{id: GOV-SKILL-ARCH-RAG-003 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 4：Skill 升级时怎么选架构？

Q：Skill 从 v1 升级到 Pro/Max 时怎么选结构？  
A：先诊断旧 Skill 是否主入口过长、路由混乱、方法论和示例混杂、缺少质量门禁或含过时平台事实。内容少用单文件；参考资料重用主控+references；子场景差异大用 engines；高度依赖示例用 examples；复杂能力用混合 Pro 架构。  
同义问法：Skill Pro 版怎么重构？旧 Skill 怎么升级？Skill 文件结构怎么选？  
元数据：{id: GOV-SKILL-ARCH-RAG-004 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 5：外部 AI 生成的 Skill 可以直接安装吗？

Q：另一个 AI 生成的 Skill 能不能直接装？  
A：不能直接装。应先做来源、许可、重叠、生命周期、平台事实和 Portable 权威审查。可复用方法可以提炼为 review 知识资产；真正安装、Portable promotion、Live mirror 或 Current 重建需要单独授权和验证。  
同义问法：外部 skill 怎么吸收？AI 生成的 skill 能不能直接放进 runtime？Skill 安装前要审什么？  
元数据：{id: GOV-SKILL-ARCH-RAG-005 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Evidence and source mapping

- Legacy KB: `kb/rag-cards.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:1b49106a0e2cf314675b333c11e9c8c041afb69a110f566b2655cb787fd08a4d freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-95e4ceb16f9a__20260930.md superseded_by=none -->
