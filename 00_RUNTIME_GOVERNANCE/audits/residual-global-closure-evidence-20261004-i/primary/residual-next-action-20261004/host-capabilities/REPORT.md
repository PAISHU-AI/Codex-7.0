# CIO 当前 Host 能力有界核验

状态：公共证据研究 complete；当前二进制协议与残余能力闭环 manual_check。
唯一 Primary：/root/residual_primary_v3；本分支等待 Primary/Root 验收。

## 实际新事实

当前 CLI 两次 SHA-256 均为 `6b582e8813ce7e8ed4c52814ee5cf230dba647bf2292df747a4003f2657ef201`；G/此前 CTO 基线为 `1180e2d56ea06ec583092acd933345685da3441cb1769a436d76dbf320613e75`。二进制为普通文件、241555024 bytes，重读期间 stat 未变化。当前 CLI 版本没有执行查询，不能沿用旧 alpha 版本标签。

G 保存的 314/440 JSON、104/167 ClientRequest 方法及实验 bundle hash 未变化，但它们仅证明旧二进制导出基线。不能证明当前二进制接口相同，也不能用当前文档相同推断 API 无变化。

当前子会话 ALL_TOOLS 666 条；与此前 CTO 665 条相比，只增加 writing_style_retrieve，与此缺口无关。对 tool name 与完整公开 description 检索 gatewayOAuth、app-server、JSON-RPC、memory/status、attestation/generate 没有可调用通道。该结果仅覆盖当前子会话公开工具，不宣称 Host 全系统不存在接口。

## 作用域和矩阵

完整 `CHANNEL-MATRIX.json` 记录每个具体 name、消息方向、schema/request/response、读写、作用域、是否公开为当前工具与是否执行；`PUBLIC-SCHEMA-FIELDS.json` 保存精确字段 schema。

- memory/status：旧实验 ClientRequest，minConsolidatedThreads 可选；响应仅 v2Ready 与 v2ConsolidatedThreads。不是字节读取、导出或对账。
- memory/reset、thread/memoryMode/set：写操作，不执行。精确 read/export/compare/import/write 原生 Memory 通道未获支持证据。
- fs/readFile：path -> dataBase64 普通文件接口，不提供平台权威 Memory 快照、覆盖率或导入/对账收据，未发送。
- attestation/generate：ServerRequest 要求客户端返回 opaque token。不是后台真实模型签证；不读取、不保存实际 token。
- model/rerouted：threadId/turnId/fromModel/toModel/reason 通知；thread/turn 请求 model 字段只是请求配置。
- account/gatewayOAuth/read：旧稳定与实验 schema 均列出，params=null；返回 providerId/providerName/required/status/error，schema 说明不含 credentials。Root 新有限授权允许这些 metadata 的有界审核，但当前工具无 exact callable channel，当前 binary schema 也未验证，所以没有发送。
- account/gatewayOAuth/login/cancel、mcpServer/oauth/login、authTokens/refresh 均含账号或生命周期副作用，不执行。隐私/egress 完整收据没有支持证据。

精确调用提案见 `NEXT-CALLABILITY-PLAN.json`。它仅提出支持与作用域条件，不创造调用能力或授权。

## 官方公开文档复核

已实际读取 [App Server](https://learn.chatgpt.com/docs/app-server)、[Memories](https://learn.chatgpt.com/docs/customization/memories)、[SIWC app-server](https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server)。App Server Markdown 与 G 字节相同；Memories/SIWC 当前公开快照 hash 保存于 CAPABILITY-DELTA.json，无可比较原始基线时不声称差异为零。

公开文档仍说明 client opaque attestation、模型目录可能 bundled、Memory 是 generated state；没有建立精确 Memory 或独立每次 inference 后台签证入口。文档描述不能替代实际 OAuth/隐私行为验收。

## 验证与边界

本轮 CLI/help/export/server/RPC 均未执行。G 旧 CLI 曾尝试写 PATH aliases；新二进制没有无写契约证据，故未重导出。
Source/Live/Current/Queue/HostMemory 写入均为 0。没有数据库、profile、账号正文、session、token 或用于验收的 HostMemory 私正文/快照读取；没有重启、登录、付费 provider 或外部写入。

所有产出仅在本独占 host-capabilities 目录。没有更新 durable memory；未运行超出独占写集的 closeout。历史 exact70 只作为禁止推断提示，未用作当前验收证据。

下一安全动作：Primary/Root 接受新二进制漂移事实；获取当前 Host 受支持只读 exact-method 通道，或先建立新的二进制无写 schema 取证契约。未满足前保持 manual_check，不能全绿。

附：固定 Agent 记忆指引触发了 MEMORY.md registry 的轻量关键词检索；结果未用于能力判断，也未继续读取 rollout 或 Memory 原始正文。此搜索不构成 HostMemory 字节核验。
