# G 批 CIO 公共 Host schema 取证

日期：2026-10-04 Asia/Shanghai（UTC 抓取时间见 JSON）。
Scope：remaining-license-and-host-evidence-20261004。
结果：公共接口研究 complete；HostMemory 字节验收与真实后台身份验收 partial / unsupported evidence。
本报告不证明 actual backend、Memory byte acceptance、privacy 或 global green。

## 本机原始证据

- CLI：`/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex`。
- 实际版本：`codex-cli 0.159.0-alpha.12.1`；SHA-256 见 `local-source.json`。
- 官方文档允许按本机版本导出 schema；命令为 `app-server generate-json-schema --out <owned>/schema`，实验导出另加 `--experimental`。
- 两次导出 exit 0。稳定 314 JSON、104 ClientRequest RPC；实验 440 JSON、167 ClientRequest RPC。导出保存完整 schema 和方法列表。
- 没有启动 app-server、建立会话、发送 RPC、调用账户/权限入口、读账号或私有会话、读取 HostMemory 正文。
- CLI 三次调用提示 PATH aliases 创建 Operation not permitted；没有升级权限或重试写入该位置。该 warning 不能证明完全零写副作用；指定导出目录以外没有获准写入。

## 源码和命令边界

公开 OpenAI GitHub commit 见 `local-source.json`，已保存 `upstream-cli-main.rs`、`upstream-protocol-lib.rs`、`upstream-precomputed-exports.rs`。
CLI `GenerateJsonSchema` 分支调用 `generate_json_with_experimental`；该函数选择嵌入的稳定/实验预计算导出，解压、反序列化并写 schema 输出。
这个公开版本的分支不启动 server。公开 commit 与本机 alpha binary 的精确源码对应未验证；本机 schema 是实际 binary 导出，不能据此断言本机就是 upstream main。
两次猜测源码文件 `src/schema.rs`、`src/protocol/v2.rs` 返回 404，已停止该猜测并跟随实际 lib.rs 指向取得 precomputed_exports.rs。没有源码 clone 或安装。

## 能力矩阵

| 命名能力 | 实际公开接口证据 | 能否接受本任务缺口 |
|---|---|---|
| model/list | 稳定 RPC；模型目录和 effort 选项 | 否。目录可能 bundled/cached；不证明本轮实际执行或账户权限 |
| thread/start / turn/start 的 model 与 reasoning | 请求配置；thread/start 返回 model/modelProvider/reasoningEffort | 否。配置与本轮执行证明不同 |
| item/agentMessage/delta | delta 文本和 threadId/turnId/itemId | 否。Agent 自报身份是生成内容 |
| turn/completed | turn 生命周期 status、items、时间 | 否。Turn 未见 executedModel/backendIdentity 字段 |
| model/rerouted | fromModel,toModel,reason,threadId,turnId | 可提供某次服务改路由通知；不能覆盖整轮所有 inference 身份 |
| model/verification | verifications；枚举 trustedAccessForCyber | 否。官方解释为账号验证要求 |
| attestation/generate | ServerRequest；客户端返回 opaque token | 否。客户端宿主身份 attestation，非 server-attested executed model |
| memory/status | 实验 RPC；v2Ready,v2ConsolidatedThreads | 否。仅合并就绪/计数，无字节/哈希/覆盖清单 |
| memory/reset | 实验 RPC，空响应 | 否。reset 会修改，未调用 |
| thread/memoryMode/set | 实验 RPC；enabled/disabled | 否。开关不提供原始字节 |
| MemoryCitation | path,lineStart,lineEnd,note 和 threadIds | 否。引用信息不等于原始 Memory 字节导出 |
| rawMemory read/append/replace/export/compare | 两套导出未发现专用 RPC/响应契约 | 无支持证据；不能声称 Host 全系统永远不存在 |
| fs/readFile | 泛用文件读，dataBase64 | 可读获授权普通文件字节；不是 HostMemory 平台管理接口，不证明覆盖或权限，未调用 |

## 下一安全接口条件

Memory 需要 Host 原生、获支持的只读导出或完整 digest snapshot，明确权威字节集合、路径/编码、快照版本和覆盖范围，返回 expected/observed exact hash 对比收据。
append、reset、摘要合并或 UI 引用不能替代原始字节相等。

后台身份需要 Host 原生执行收据，绑定 threadId/turnId/requestId，并来自可信服务端，包含 executed model/version/provider/backend、reasoning policy、改路由链和时间。
UI 显示、请求配置、目录、生成内容和 opaque client attestation 不能替代该收据。
本任务没有授权启动真实会话获取此类收据，也没有尝试任何全局权限入口。

## 官方来源

已实际打开并抓取，2026-10-04 Asia/Shanghai：
- [Codex App Server](https://learn.chatgpt.com/docs/app-server)：schema 版本对应、RPC、model/verification、model/rerouted、requestAttestation。全文公共快照 `official-app-server.md`；来源 hash 见 readset。
- [SIWC Codex app-server](https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server)：model/list 可能使用 bundled catalog；成功 inference 才验证该请求的访问。公共 HTML 快照已保存。
- OpenAI 公开代码 URL/commit：`local-source.json`。源码生成分支与 precomputed exporter 均已保存。

## 写集与交付

所有研究成果写入本 `host-schema/`；Source/Live/Current/Queue/Memory/Root 零写。
机器可复核主结果：`capability-matrix.json`；readset 每文件 size/SHA-256：`readset-sha256.json`。
子任务没有运行项目 closeout，因为其写入 memory_staging 超出唯一写集；交由 Primary 按其授权决定总交付 closeout。
