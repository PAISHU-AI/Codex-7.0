# Auth And Env

Read When: The user has explicitly authorized Workctl authentication or a bounded
authentication/environment diagnosis. Never begin login from a generic commerce request.

## 当前认证模型

`workctl auth login` 先检查本地认证 cache，再向本地 MCP proxy 请求授权状态；它不是一个可由 Agent 自行伪造成功的“测试登录”。

```bash
workctl auth login --provider alibaba --format json
workctl auth status --format json
```

如果返回 `auth_not_found`、`missing_required_parameter`、缺少 `--accio-id`，或说明授权尚未完成：

1. 原样报告 `error.reason` 与 `error.next_action`。
2. 让用户通过对应平台/MCP 的正式授权流程完成登录。
3. 不要求用户在聊天中粘贴 access token、cookie、Accio ID 或 gateway secret。
4. 完成授权后再重跑 login/status；不得把未认证状态当成功。

## Runtime 变量

常规调用不主动设置这些变量。仅在用户明确进行平台集成或诊断时读取当前环境，且不得输出其值：

- `WORKCTL_AUTH_PROVIDER`：默认 provider。
- `WORKCTL_AUTH_BACKEND_URL`：auth backend/MCP proxy 地址。
- `WORKCTL_BACKEND`：`phoenix-gateway` 或 `remote-registry`。
- `GATEWAY_PORT`：本地 Accio gateway 端口。
- `ACCIO_GATEWAY_TOKEN`：本地 gateway Basic auth 密码，属于 secret。
- `WORKCTL_CONFIG_DIR`：隔离配置目录。
- `WORKCTL_TRACE_ID`、`WORKCTL_MESSAGE_ID`、`WORKCTL_SOURCE`、`WORKCTL_METADATA`：链路追踪和元数据。

`WORKCTL_METADATA` 必须是合法 JSON。所有 token、secret、cookie、账号缓存和 `~/.workctl/` 都不得进入 Portable、日志、artifact 或同事包。
