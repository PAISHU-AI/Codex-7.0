---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D"
knowledge_id: "KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D"
title: "工具 / 集成边界方法卡"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json"
source_date: "2026-08-09"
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
acceptance_scope: "internal_safe_rewrite_tool_integration_boundaries_no_source_redistribution_or_execution_authority"
---

# 工具 / 集成边界方法卡

## Applicable scope

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Core knowledge

# 工具 / 集成边界方法卡

## Read When

当任务需要浏览器、协作工具、MCP 与能力发现的受限使用边界。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。

### agent-browser（ZK-001）

- 来源：`agent-browser.zip` → `agent-browser/SKILL.md`；归档指纹 `sha256:ccbf9dbbed2293fc…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=4；流程/验证类结构信号=0。
- PAISHU 重述方法：保留‘先观察、再最小交互、再证据回收’的浏览器工作法；登录、表单提交、下载与远程变更必须逐项取得权限。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### feishu-cli-toolkit（ZK-034）

- 来源：`feishu-cli-toolkit.zip` → `feishu-cli-toolkit/SKILL.md`；归档指纹 `sha256:e9f7596d5dcd7cac…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=138；流程/验证类结构信号=7。
- PAISHU 重述方法：仅记录协作工具操作需先限定用户、空间、权限与目标的原则；不保存账号、令牌、登录或远程写入指令。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### find-skills（ZK-036）

- 来源：`find-skills.zip` → `find-skills/SKILL.md`；归档指纹 `sha256:b88aecbc9e361f34…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=13；流程/验证类结构信号=6。
- PAISHU 重述方法：把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### mcp-builder（ZK-051）

- 来源：`mcp-builder.zip` → `mcp-builder/SKILL.md`；归档指纹 `sha256:be6ade97e9679061…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=2。
- PAISHU 重述方法：保留接口契约、工具边界和测试的工程方法；不复制或运行服务端配置、凭据或安装命令。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/zk-skills-methods-20260809`
- Legacy KB: `kb/06-tools-integration-boundaries.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`

## Conflicts, uncertainty, and missing information

- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Usage boundary

- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.

## Review record

- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` when unstated.
