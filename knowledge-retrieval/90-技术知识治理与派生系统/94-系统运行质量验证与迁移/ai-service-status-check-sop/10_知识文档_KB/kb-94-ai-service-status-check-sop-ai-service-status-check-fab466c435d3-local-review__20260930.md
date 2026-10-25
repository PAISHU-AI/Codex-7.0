---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-94-AI-SERVICE-STATUS-CHECK-SOP-AI-SERVICE-STATUS-CHECK-FAB466C435D3"
knowledge_id: "KB-94-AI-SERVICE-STATUS-CHECK-SOP-AI-SERVICE-STATUS-CHECK-FAB466C435D3"
title: "AI Service Status Check SOP"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-28"
review_due_at: "2026-09-17"
effective_until: null
tags: ["服务状态", "事故核验", "AI平台", "云服务", "JD-94", "confidential", "待复核"]
supersedes: "10_知识文档_KB/ai-service-status-check-fab466c435d3__20260930.md"
superseded_by: null
---

# AI Service Status Check SOP

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/94-系统运行质量验证与迁移/ai-service-status-check-sop`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

故障判断先分本地、账号、服务与上游，记录时间地区证据；旧事故不作为当前故障。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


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

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:f257e11b7bac39cce85c0cb14655019f4f079246826a521fd9f5b610b46bb9e7 freshness_status=pending_review supersedes=10_知识文档_KB/ai-service-status-check-fab466c435d3__20260930.md superseded_by=none -->
