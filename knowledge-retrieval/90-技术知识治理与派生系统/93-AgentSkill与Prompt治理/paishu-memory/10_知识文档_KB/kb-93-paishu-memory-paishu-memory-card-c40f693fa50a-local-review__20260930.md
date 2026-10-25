---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A"
knowledge_id: "KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A"
title: "PAISHU记忆"
version: "1.2"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "public"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/paishu-memory.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-15"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-93", "public", "待复核"]
supersedes: "10_知识文档_KB/paishu-memory-card-c40f693fa50a__20260930.md"
superseded_by: null
---

# PAISHU记忆

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/paishu-memory`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

个人记忆/偏好资产混有身份与历史规则；只保留可复用非敏感工作偏好，不自动升级为当前runtime指令。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# PAISHU记忆

## Metadata

- Source: ima `Prompt库`
- Source ref: `source/paishu-memory.md`
- Imported at: 2026-07-15 (migrated from IMA asset)
- Original format: note / code blocks
- Status: `carded`
- Sensitivity: `public-authorized-review`
- Owner: PAISHU

## What It Does

This is a personal memory/profile prompt asset. It captures standing instructions, identity context, career/project context, and durable working preferences.

## Best Used For

- Auditing whether current runtime preferences match older PAISHU prompt assets.
- Extracting durable, non-sensitive, cross-project preferences into `yonghu-preferences`.
- Detecting obsolete, duplicated, or overly broad preference instructions.
- Rebuilding a clean personal overlay after privacy review.

## Inputs

| Field | Required | Notes |
|---|---|---|
| Current global profile | yes | Compare against installed `yonghu-preferences/references/profile.md`. |
| Current user-skill rules | yes | Check whether instructions already exist as executable user-skills. |
| Publication decision | yes | PAISHU has authorized public use; content review still determines factual framing and reuse boundaries. |

## Outputs

- Preference diff report.
- Candidate global-memory updates.
- Superseded/duplicate instruction list.
- Personal overlay update plan.

## Core Workflow

1. Split raw text into instructions, identity, career, projects, and preferences.
2. Classify each line as active, candidate, project-local, sensitive, obsolete, or duplicate.
3. Compare active candidates against current installed `yonghu-preferences`.
4. Promote only explicit, durable, non-sensitive preferences.
5. PAISHU has explicitly authorized public use; preserve source and review boundaries when publishing identity/career/project facts.

## Reusable Modules

| Module | Description | Reuse Potential |
|---|---|---|
| Preference classifier | Active / candidate / sensitive / obsolete / duplicate. | high |
| Personal overlay gate | Separates owner-local identity from distributable skill pack content. | high |
| Prompt-memory audit | Compares old system prompt memory against current runtime memory. | high |
| Distribution safety check | Prevents owner-specific content from entering commercial default package. | high |

## Constraints

- Do not write raw identity/career details into global memory automatically.
- Public distribution is authorized by PAISHU, but preserve source, owner, review state, and factual boundaries.
- Do not use this file as direct runtime truth without verifying against current installed preferences.
- Do not expose the raw text in user-facing summaries unless requested.

## Existing Skill Overlap

| Existing Skill | Overlap | Decision |
|---|---|---|
| `yonghu-preferences` | High overlap with durable preference handling. | Use as current canonical runtime layer. |
| `global-memory-capture-style.md` | High overlap with preference capture gates. | Keep current user-skill as authority. |
| `skill-lifecycle-governance-style.md` | Overlap for distribution safety. | Use for promotion/distribution decisions. |
| `output-location-style.md` | Overlap with output-folder preference. | Current user-skill supersedes older variants. |

## Promotion Decision

Judgment: `public-authorized RAG asset` + `candidate-source-for-profile-audit`

Reason:
- The asset contains useful preference history.
- It also contains identity, career, and project details whose public use is authorized by PAISHU, but they must not replace current runtime rules.
- Current `yonghu-preferences` is a safer executable runtime layer than reusing this raw note directly.

## Review Notes

- Needs content/review-state completion before default retrieval or active-skill packaging.
- Good candidate for a one-time preference diff against current profile/user-skills.
- Do not install as an active skill.

## Evidence and source mapping

- Legacy KB: `kb/paishu-memory-card.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/paishu-memory.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:742b3047319ce654002fefa72aec4bb8771a6c6ed1823a6b7efdac7dc2824748 freshness_status=pending_review supersedes=10_知识文档_KB/paishu-memory-card-c40f693fa50a__20260930.md superseded_by=none -->
