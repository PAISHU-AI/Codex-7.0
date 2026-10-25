thread_id: 019fae65-38d5-7711-aa02-a1c70ff864f7
updated_at: 2026-07-29T15:08:22+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/29/rollout-2026-07-29T23-01-37-019fae65-38d5-7711-aa02-a1c70ff864f7.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# X/Twitter MCP 接入与费用说明

Rollout context: 用户要求在 macOS Codex 环境安装推特/X MCP，工作目录为 `/Users/hinchamtsang/GPT Codex PAISHU HONE `。

## Task 1: 安装并配置 X MCP

Outcome: partial

Preference signals:
- 用户直接要求“安装推特 X 的MCP插件” -> 类似外部能力请求应执行实际发现、安装、配置和验证闭环，而不是只给安装说明。
- 用户询问“X 的MCP调用需要消费吗” -> 用户关心接入后的费用边界，未来配置外部 provider 时应主动说明本地组件、远程 API、认证和计费区别。

Key steps:
- 检查 Codex CLI、插件市场和 MCP 命令。当前 curated/plugin marketplace 没有 `twitter` 或 `x` 插件条目。
- 通过官方来源确认采用 `xdevplatform/xmcp` 本地 X API MCP，并同时接入官方文档 MCP。
- 克隆源码至 `/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/xmcp`，源码 commit 为 `63d34362d88ed9f94d54ccd5ecd5bb4d12e11759`。
- 创建 `.venv`，成功安装依赖；验证 `fastmcp 3.4.5` 已安装。
- 创建空 `.env` 模板，未写入任何凭据。
- 注册用户级 MCP：`x-docs` -> `https://docs.x.com/mcp`；`xmcp` -> `http://127.0.0.1:8000/mcp`。
- `codex mcp list` 和 `codex mcp get` 均显示两个 MCP `enabled`。

Failures and how to do differently:
- 当前未完成 X API 认证和实际调用验证，因为缺少用户的 X Developer 凭据；不能把 MCP 配置成功等同于 API 已可用。
- 新增 MCP 不会热加载当前会话，需重启 Codex 或新建任务后再验证工具发现。
- `xmcp` 使用 HTTP transport，不是 stdio；服务必须先启动，且 `.env` 填妥后才可连通。

Reusable knowledge:
- 官方 `xmcp` README 要求 Python 3.9+、`X_OAUTH_CONSUMER_KEY`、`X_OAUTH_CONSUMER_SECRET`、`X_BEARER_TOKEN`，默认 MCP 地址为 `http://127.0.0.1:8000/mcp`。
- OAuth1 token 仅在服务进程内存中使用；不要代用户生成、保存或索取密钥。
- 建议初始使用 `X_API_TOOL_ALLOWLIST` 限制为只读工具，避免默认开放发帖、点赞、关注、删除等写操作。

References:
- `git clone https://github.com/xdevplatform/xmcp /Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/xmcp`
- `codex mcp add x-docs --url https://docs.x.com/mcp`
- `codex mcp add xmcp --url http://127.0.0.1:8000/mcp`
- `cd "/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/xmcp" && .venv/bin/python server.py`
- OAuth callback: `http://127.0.0.1:8976/oauth/callback`

## Task 2: X MCP 是否产生费用

Outcome: uncertain

Key steps:
- 回答区分了 `x-docs` 文档 MCP 与 `xmcp` 操作型 API MCP：前者通常只是文档查询，后者会调用 X API。
- 助手声称 X API 为按用量计费，并列举了若干资源/请求价格；但渲染记录只显示搜索调用，没有具体搜索结果或价格页内容，因此这些具体价格应在下次使用前重新核对官方价格页。

Reusable knowledge:
- 判断费用时应区分：本地 MCP server 成本、官方 X API credits/请求费用、账号套餐/额度、以及写操作带来的风险。
