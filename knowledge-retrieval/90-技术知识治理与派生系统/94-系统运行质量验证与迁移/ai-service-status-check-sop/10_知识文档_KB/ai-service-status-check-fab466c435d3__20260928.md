---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-94-AI-SERVICE-STATUS-CHECK-SOP-AI-SERVICE-STATUS-CHECK-FAB466C435D3"
knowledge_id: "KB-94-AI-SERVICE-STATUS-CHECK-SOP-AI-SERVICE-STATUS-CHECK-FAB466C435D3"
title: "AI Service Status Check SOP"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-28"
updated_at: "2026-09-28"
last_verified_at: null
last_reviewed: "2026-07-28"
review_due_at: "2026-09-17"
effective_until: null
tags: ["服务状态", "事故核验", "AI平台", "云服务", "JD-94", "confidential", "待复核"]
supersedes: "10_知识文档_KB/ai-service-status-check-fab466c435d3__20260917.md"
superseded_by: null
---

# AI Service Status Check SOP

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/94-系统运行质量验证与迁移/ai-service-status-check-sop`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# AI Service Status Check SOP

## 1. 核验顺序

1. 确认本地网络和账号状态。
2. 查询目标服务官方状态页。
3. 查询上游云服务状态页。
4. 查看产品公告或官方社交渠道。
5. 对照可信新闻源，但不把二手传闻当事实。
6. 记录时间、地区、影响范围和证据链接。

## 2. 判断分类

- 本地环境问题。
- 账号或权限问题。
- 产品服务故障。
- 上游云服务事故。
- 地区网络或政策因素。
- 未证实传闻。

## 3. 输出模板

```text
当前时间：
受影响服务：
本地检查：
官方状态：
上游依赖：
可信来源：
结论：
建议动作：
待复查时间：
```

## 4. 边界

不要把旧对话中的事故当成当前事实。涉及新闻、金融、法律、安全或生产决策时，必须重新核验。

## Evidence and source mapping

- Legacy KB: `kb/ai-service-status-check.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:f257e11b7bac39cce85c0cb14655019f4f079246826a521fd9f5b610b46bb9e7 freshness_status=pending_review supersedes=10_知识文档_KB/ai-service-status-check-fab466c435d3__20260917.md superseded_by=none -->
