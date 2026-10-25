# Install And Bootstrap

Read When: The user separately authorizes installation, upgrade, authentication, or
registry/cache repair after `commerce-operations-workbench` reports a capability gap.

Do not use this reference during an ordinary commerce task. Every machine change,
login, and cache mutation requires its own authorization and postcondition check.

## 审查基线

- 官方公开 npm 包：`@accio-ai/cli`
- <UserName> 已核验版本：`0.1.33`
- Node.js：`>=16.7`
- npm 元数据：`UNLICENSED`，因此不把 CLI/npm tarball/二进制放进 Portable 或同事包。

上游 `postinstall` 会把 bundled skills 复制到多个 Agent/Codex home 并清理 `~/.workctl/cache/`。<UserName> 必须保持 Portable 为唯一 canonical authority，所以只安装 CLI 本体：

```bash
npm install -g --ignore-scripts @accio-ai/cli@0.1.33
workctl version --format json
```

不要改用历史包名 `@ali/work-agent-cli` 或 `work-agent-cli`，也不要运行上游 Skills 自动覆盖流程。

## 首次就绪检查

按顺序执行：

```bash
workctl version --format json
workctl auth status --format json
workctl schema --format json
```

未认证时，`auth status` 可能返回 `auth_not_found`、`missing_required_parameter` 或缺少 `--accio-id`。报告缺口；只有用户明确批准认证后才运行：

```bash
workctl auth login --provider alibaba --format json
workctl auth status --format json
```

登录命令只会检查本地 cache 和本地 MCP proxy；若授权尚未完成，应通过平台对应的 MCP 授权工具完成，不能要求用户把 token 粘贴到聊天里。

如果 schema 为空、缓存过期或 registry 状态异常，先报告状态；只有用户明确批准缓存修复后才运行：

```bash
workctl cache status --format json
workctl cache refresh --format json
workctl schema --format json
```

只在当前 auth partition 确认过期时刷新；不要因为安装时禁用 `postinstall` 就无条件清 cache。

## 配置目录

默认配置目录是 `~/.workctl/`，可用 `WORKCTL_CONFIG_DIR` 为诊断或测试隔离。不得把 token、gateway secret 或该目录复制到 Portable。
