thread_id: 019f83b2-20e1-70e2-811a-4d59112177e5
updated_at: 2026-07-30T04:05:31+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/21/rollout-2026-07-21T16-01-56-019f83b2-20e1-70e2-811a-4d59112177e5.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# Token Rank 接入、归档补扫与本地端点故障排查

Rollout context: 在 `/Users/hinchamtsang/GPT Codex PAISHU HONE ` 上接入并维护 Token Rank。用户要求执行安装/同步、纳入归档会话，并始终打码 `znt_trk_` 令牌。

## Task 1: 官方线上 Token Rank 安装

Outcome: success

Preference signals:
- 用户明确要求“执行官方安装命令”“执行后请运行一次同步检查”，并要求汇报时令牌打码 -> 后续外部服务接入应同时报告实际验证结果、数据边界和脱敏状态。

Reusable knowledge:
- 配置目录为 `/Users/hinchamtsang/.znt-tokenrank`，客户端为 `/Users/hinchamtsang/.znt-tokenrank/client.mjs`。
- 安装和手动同步曾成功返回 `synced 23 records`、`status=0`、`accepted=23`。
- 客户端不在 PATH，直接使用 `node /Users/hinchamtsang/.znt-tokenrank/client.mjs`。
- 安装会创建用户 LaunchAgent：`/Users/hinchamtsang/Library/LaunchAgents/group.znt.tokenrank.plist`，默认每小时运行。

Failures and how to do differently:
- 不要把 `curl URL | bash` 的整体退出码当作安装成功；curl 失败时 bash 可能空跑并返回 0。必须检查 curl 输出、配置文件、客户端和同步回执。

References:
- 配置目录：`/Users/hinchamtsang/.znt-tokenrank`
- LaunchAgent label：`group.znt.tokenrank`

## Task 2: 归档会话漏算修复

Outcome: success

Preference signals:
- 用户指出“货不对版”“是不是没把归档的项目消耗加进去”并要求检查“一个月内…包括归档的对话历史” -> 不能只验证接口 accepted 数量，必须核对扫描范围、文件过滤、解析覆盖和归档目录贡献。

Reusable knowledge:
- 原版客户端虽包含 `~/.codex/archived_sessions`，但限制为每个工具最多 320 个文件、单文件 8MB，导致归档和大项目漏扫。
- 持久修复后的客户端参数为：30 天窗口、最多 20,000 文件、单文件 512MB；LaunchAgent Node 增加 `--max-old-space-size=4096`。
- 修复后 30 天候选文件统计为 921 个：普通 sessions 365 个（361 个解析成功），archived_sessions 556 个（556 个解析成功），超过 512MB 的文件为 0。
- 本地预演解析到普通会话约 763,550,649 tokens、归档会话约 7,532,869,926 tokens，聚合为 31 条 `date|tool|model` 记录。`31 records` 不是 31 个对话。
- 修复后的手动上传和 LaunchAgent 自动上传均曾返回 `accepted=31`、`replaced=31`。

Failures and how to do differently:
- 仅把补丁脚本放在 `/tmp` 不够：每小时 LaunchAgent 会继续运行正式客户端并覆盖高值。修复必须落到正式 `client.mjs`，并重载/验证 LaunchAgent。
- `accepted` 只证明接口接收，不证明榜单展示逻辑或历史累计正确；应检查服务端替换字段、客户端聚合粒度和后台日志。

References:
- `MAX_FILE_SIZE = 512 * 1024 * 1024`
- `MAX_FILES_PER_TOOL = 20000`
- `LOOKBACK_MS = 30 * 24 * 60 * 60 * 1000`
- 数据源：`~/.codex/sessions`、`~/.codex/archived_sessions`

## Task 3: localhost:3017 安装命令失败与恢复

Outcome: success

Reusable knowledge:
- 当时 `localhost:3017` 没有任何监听进程；`http` 和 `https` 直连均为 `connection refused`，`lsof -nP -iTCP:3017 -sTCP:LISTEN` 无输出。
- `HTTPS_PROXY` 曾把 localhost 请求送到 `127.0.0.1:7897`，造成 TLS 握手错误；排查 localhost 应使用 `curl --noproxy '*'`。
- 项目内没有可启动 3017 的本地服务入口，因此不能凭空创建或声称 localhost 安装成功。
- 旧配置持续出现 `401 {"status":401,"message":"上报 token 无效"}`。使用用户后来提供的新令牌，但切换到可达线上 endpoint `https://znt.group/api/token-rank/upload` 后，手动上传成功 `accepted=31`，LaunchAgent kickstart 后成功 `accepted=31, replaced=31`。
- 最终恢复状态：线上 endpoint、完整 30 天扫描参数、LaunchAgent 每小时运行；3017 仍未监听，且不影响线上上传。

Failures and how to do differently:
- 不应在本地服务未启动时写入 localhost endpoint；先检查监听、协议、代理和服务入口，再决定是否切换配置。
- 配置切换应先备份，验证新 token/endpoint 成功后保留，失败恢复备份。

References:
- 错误：`LibreSSL SSL_connect: SSL_ERROR_SYSCALL`、`connection refused`、`上报 token 无效`
- LaunchAgent 参数：`/Users/hinchamtsang/.local/bin/node --max-old-space-size=4096 /Users/hinchamtsang/.znt-tokenrank/client.mjs`

## Task 4: 最终完整性检查

Outcome: partial

Reusable knowledge:
- 最后验证确认客户端配置仍包含普通和归档目录，921 个候选文件低于扫描上限，无文件超过 512MB，最近一次已知成功上传为 `31 records / accepted=31 / replaced=31`。
- 后台任务状态曾显示 `last exit code = 0`、每小时运行；但 `sync.err.log` 仍包含历史 401，不能把历史错误误报为当前失败，也不能仅凭旧日志断言实时榜单状态。

Failures and how to do differently:
- 用户此前反馈“数据又降了，没有实际推送”，说明“接口接收成功”与“榜单最终展示正确”不是同一验证层。未来应增加服务端读回/榜单页面核对；若无读回接口，应明确只能证明上传回执，不能证明展示端已更新。
- rollout 最后的“完整上传”结论基于 2026-07-30 的已知日志，不是当前实时状态；后续必须重新运行同步并验证最新回执。

References:
- 最后已知成功回执：`synced 31 records`，`{"status":0,"accepted":31,"replaced":31}`
- closeout 候选：`memory_staging/post-delivery/20260730-115814-334321-Token-Rank-localhost安装失败后的上传修复.md`
- 重要安全边界：任何 `znt_trk_` 令牌均不得明文写入记忆、日志摘要或最终回复。
