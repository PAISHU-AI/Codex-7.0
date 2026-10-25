# 本机6b静态内嵌协议目录：方法矩阵更新

本分支校验 complete，残余能力仍 manual_check；等待 Primary/Root 接受。
本轮没有 CLI/export/server/RPC、网络、再次解压、二进制重扫或账号/Memory观察。

Root 已对本机 SHA `6b582e8813ce7e8ed4c52814ee5cf230dba647bf2292df747a4003f2657ef201` 静态恢复两个内嵌 ZSTD frame。本轮只读取其公开 JSON、清单与已授权收据。

| 指标 | 校验结果 |
|---|---|
| stable-shaped公开JSON | 314/314 SHA、size、JSON通过 |
| experimental-shaped公开JSON | 440/440 SHA、size、JSON通过 |
| 两目录物理条目 | 754 |
| relativepath唯一并集 | 440，重叠314；不能叫754uniquefiles |
| ClientRequest方法 | 104/167；唯一并集167 |
| 对旧G方法差异 | added=0、removed=0，两组均相同 |
| 必要关键schema/bundle/request/response | 对旧G逐文件byte-equivalent，实际哈希在VALIDATION |

当前静态 Memory 方法准确为 experimental-shaped 的 `thread/memoryMode/set`、`memory/status`、`memory/reset`；stable-shaped 为0。
memory/status 参数仅可选 minConsolidatedThreads，响应仅 v2Ready/v2ConsolidatedThreads；没有精确原始字节 read/export/compare/import/write 通道证据。reset和memoryMode是写，未执行。

account/gatewayOAuth/read 在两组静态目录都有，ClientRequest params=null，响应 providerId/providerName/required/status/error。静态存在不证明实际Hostcallable，更不证明OAuth有效scope/lifecycle/privacy。
attestation/generate 是 ServerRequest，由客户端返回 opaque token；不是真实 inference 后台身份签证。model/rerouted通知与model请求配置边界保持。

CURRENT-CHANNEL-MATRIX.json共25行，重新从本机6b公开JSON读取精确request/response；CURRENT-PUBLIC-SCHEMA-FIELDS.json保留公开schema字段，不含实际账户或Memory值。

Root 的实际 built-in get_usage_limits 成功读取收据独立列一行：只继承成功、structured_response_available与limits_fields_available等布尔事实。没有重调工具，没有读取/保存限额数字、plan、identity或credentials；不用于OAuth/隐私全闭环。

第二帧v1拒绝事实保持：原guard错误要求internal_json_schema非空；Root在结构证据后只接受既定第二offset的v2结果。两组internal计数1/0。不能把静态恢复说成CLI导出成功，不能从公开commit afb推断本机源码对应；binding仍unknown。

旧REPORT/delta/matrix保持原样。VALIDATION、UPDATE-RECEIPT、READSET与OUTPUT哈希提供新证据边界。Source/Live/Current/Queue/Memory写入均0。下一动作是Primary/Root接受静态目录和矩阵，再决定是否另行取得实际Host原生精确只读通道；本分支一次有界后停止。
