# 向量检索投影交接

仅当用户明确要求全局可检索、向量同步、RAG 发布，或当前任务验收明确要求时读取。本文件定义知识资产与 `paihang-vector-knowledge-service` 的边界；不替代该服务 skill 的运维说明。

## 职责边界

| 层 | Owner | 负责 |
|---|---|---|
| 权威源资产 | `knowledge-base-architect` | 结构、切块前质量、`source_ref`、owner、status、access tier、复审日期和治理说明 |
| 派生检索投影 | `paihang-vector-knowledge-service` | content-hash 增量入库、embedding、PostgreSQL/pgvector、混合检索、审计、备份与服务健康 |
| 上下文编译 | `paihang-vector-knowledge-service` | 查询路由、权限/状态/有效期过滤、融合与治理重排、来源验证、`paihang-context-pack/v1` |

向量库不是事实权威。任何最终陈述仍须读取命中的 `source_uri` 或对应源文件验证。

## 触发与前置条件

只有以下任一条件成立才交接：

- 用户明确要求“向量化、全局搜索、RAG 发布、同步到知识服务”或同义目标；
- 当前任务验收条件明确要求该知识资产可以被全局检索。

交接前确认：

1. 源根已落在受治理的 `knowledge-retrieval/` 分类中，且没有把草稿或临时材料伪装成正式知识。
2. 每个待发布资产都有可追溯来源、owner、status、access tier 和 last reviewed 信息；冲突或缺口保持【待审核】/【待补充】。
3. 仅将可用于检索的已审核资产发布为 active；draft、deprecated 或权限未定内容不得进入默认生产检索。
4. 在 <UserName> workspace 中，先由 `paihang-vector-knowledge-service` 运行 `paihang-kb health`；失败时报告服务不可用，不直接改数据库或凭据。

## 交接步骤

1. 完成知识库正文和治理说明，并通过本 skill 的质检门。
2. 读取 `paihang-vector-knowledge-service` skill；其运行边界、密钥保护和部署规则优先。
3. 对批准的源根执行增量 ingest。服务以 content hash 跳过未变内容，并对内容变化保留可审计修订；不要手动删除旧向量或绕过该流程。
4. 使用真实用户问法做至少一条检索烟测，核对 query route、retrieval channels、`source_uri`、access tier、effective time 与返回内容一致。
5. 若下游需要回答、写作、研究或数字员工消费，编译 `paihang-context-pack/v1`；数字员工仍须另行满足 SOP、权限、审批和审计门禁。
6. 交付时记录：源根、collection、增量/重建决定、健康结果、检索问题和来源路径。不得记录 token、密码或连接串。

## 非触发与异常

- 用户只要求整理、审校、设计或本地存放知识时：完成权威源，不自动入库；可标记“向量投影待用户要求”。
- 服务不可用、检索无来源、权限元数据缺失或审核未完成时：停止发布，保留源资产与具体阻塞原因。
- embedding 模型或向量维度需要改变时：交给向量服务 skill 创建新 collection 并全量重建；知识库架构师不修改生产 schema。
