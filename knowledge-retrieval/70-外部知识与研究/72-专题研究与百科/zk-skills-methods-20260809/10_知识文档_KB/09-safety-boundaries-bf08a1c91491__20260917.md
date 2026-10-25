---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491"
knowledge_id: "KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491"
title: "外部来源安全边界卡"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["外部Skill蒸馏", "方法论Wiki", "来源治理", "设计方法", "内容方法", "产品方法", "视频方法", "Agent工作流", "JD-72", "internal", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "internal_external_skill_intake_safety_boundaries_only"
---

# 外部来源安全边界卡

## Applicable scope

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Core knowledge

# 外部来源安全边界卡

## Read When

当任务涉及外部平台、账户、浏览器、脚本、下载、发布、人格/身份资料或强制性 Agent 提示时读取。

## Owner

PAISHU CDO + Rule Governor。

## Update Trigger

外部来源结构或风险标记变化；用户请求实际执行、安装、登录、发布、下载或身份相关操作。

## Validation

来源 ID、风险标记与治理矩阵一致；任何实际外部动作均另行检查平台权限、当前规则与用户授权。

以下来源没有进入默认“可执行”知识。它们只贡献安全边界、证据方法或待审问题。

| ID | 来源 | 风险标记 | 保留的安全方法 |
|---|---|---|---|
| ZK-001 | `agent-browser.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留‘先观察、再最小交互、再证据回收’的浏览器工作法；登录、表单提交、下载与远程变更必须逐项取得权限。 |
| ZK-012 | `baoyu-post-to-wechat.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-017 | `clone-website.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留研究页面信息架构、交互状态与验收的办法；禁止复制第三方品牌、内容、资产或绕过权限。 |
| ZK-018 | `colleague-skill.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, identity-persona-privacy, license-review-required, never-adopt-verbatim | 仅保留角色能力建模所需的字段化提炼思路；禁止以真人、私人关系、身份信息或人格仿真作为训练或产出对象。 |
| ZK-023 | `daily-ai-news.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-024 | `douyin-creator.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-034 | `feishu-cli-toolkit.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 仅记录协作工具操作需先限定用户、空间、权限与目标的原则；不保存账号、令牌、登录或远程写入指令。 |
| ZK-036 | `find-skills.zip` | external-action-or-sensitive-pattern, external-source, license-review-required | 把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。 |
| ZK-038 | `good-mp-post.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-046 | `jianying-editor.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-051 | `mcp-builder.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 保留接口契约、工具边界和测试的工程方法；不复制或运行服务端配置、凭据或安装命令。 |
| ZK-065 | `pua.zip` | bundled-script-not-reviewed-or-executed, coercive-prompting, external-action-or-sensitive-pattern, external-source, license-review-required, never-adopt-verbatim, nonstandard-structure-review | 仅保留‘停止重复尝试、列证据、提出异质假设、最小验证、复盘交接’的调试框架；剔除羞辱、心理施压、无限坚持、越权与任何操控性话术。 |
| ZK-070 | `skill-creator.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留意图收集、最小触发面、测试用例和效果评估的设计方法；任何运行时 Skill 创建仍需单独走 PAISHU Portable 治理。 |
| ZK-071 | `skill-vetter.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required, nonstandard-structure-review | 保留外部 Skill 在安装前应做多维安全、依赖、权限与来源审查的原则；不执行其安装脚本。 |
| ZK-082 | `vectcut.zip` | external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-085 | `video-expert-analyzer.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-088 | `yt-dlp-downloader.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 仅记录媒体获取涉及来源权利、授权范围、格式与存储边界；不提供绕过平台限制或自动下载流程。 |

## 共通红线

- 不复用来源中的辱骂、催逼、心理操控、人格仿真或“无条件持续执行”规则。
- 不保存/复现账号、密码、Token、浏览器状态、联系人、私人身份或第三方素材。
- 不把发布、上传、下载、爬取、远程 API、CLI、MCP、登录或安装指令变成自动化流程。
- 不把未核验的电商、SEO、新闻、平台政策、收益或效果数字用于 PAISHU 对外主张。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/zk-skills-methods-20260809`
- Legacy KB: `kb/09-safety-boundaries.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` when unstated.
