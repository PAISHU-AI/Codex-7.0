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
