---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-RAG-CARDS-3455E7AD40E3"
knowledge_id: "KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-RAG-CARDS-3455E7AD40E3"
title: "RAG Cards"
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
tags: ["Skill治理", "SkillFactory", "生命周期", "Portable-first", "验证门禁", "JD-93", "confidential", "待复核"]
supersedes: "10_知识文档_KB/rag-cards-3455e7ad40e3__20260930.md"
superseded_by: null
---

# RAG Cards

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/skill-factory-lifecycle-review`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

重复稳定任务适合能力候选；设计、推广与安装权限分开。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# RAG Cards

## Card 1: 什么材料适合进入 Skill Factory？

适合进入 Skill Factory 的材料应具备重复任务、稳定输入、明确处理步骤、可验收输出和可维护边界。一次性文案、临时提示词、未经核验的平台能力或含大量项目事实的旧对话，应先进入 SOP、案例、研究或治理 review。

## Card 2: Skill 设计和 Portable promotion 有什么区别？

Skill 设计只产生候选结构和规则；Portable promotion 才是把资产纳入 `portable-runtime/.codex/skills/` 的权威动作。后者必须经过当前审计、授权、验证和平台权限，不能由旧 AI 导出直接触发。

## Card 3: Skill Factory 的核心门禁是什么？

核心门禁包括范围冻结、重叠检查、结构选择、引用完整性、敏感信息排除、验证脚本通过、runtime 权威核验和 release 边界确认。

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

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:18af6578b15203ae751e368e9f7c95b933704d8d4f451df87c28dd7710c489e3 freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-3455e7ad40e3__20260930.md superseded_by=none -->
