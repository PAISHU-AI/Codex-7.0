# 知识库架构 RAG 卡片

## Card 1：知识库应该扁平还是分层？

Q：PAISHU 知识库应该扁平化读取，还是按分类分多层级读取？  
A：采用混合架构：存储按分类和资产分层，召回用关键词、metadata、RAG 卡和向量做扁平候选，确认时回到资产 README、metadata、governance、kb 和 source。  
同义问法：知识库要不要全扁平？AI 读知识库先读什么？目录分层会不会影响检索？  
元数据：{id: GOV-KB-ARCH-RAG-001 | owner: PAISHU | status: active | source: GOV-KB-ARCH-001 | tier: internal}

## Card 2：一个正式知识资产的标准结构是什么？

Q：正式落盘的知识资产应该包含哪些文件？  
A：优先使用 `README.md + source/ + kb/ + metadata.yml + governance.md`。`README.md` 说明范围，`source/` 保存来源，`kb/` 保存结构化知识，`metadata.yml` 控制状态和检索，`governance.md` 定义使用边界和复审规则。  
同义问法：知识资产目录怎么建？知识库文件夹里要有什么？source 和 kb 怎么分？  
元数据：{id: GOV-KB-ARCH-RAG-002 | owner: PAISHU | status: active | source: GOV-KB-ARCH-001 | tier: internal}

## Card 3：AI 读取知识库的顺序是什么？

Q：AI 应该按什么顺序读取本地知识库？  
A：先明确任务，再用 `rg`、metadata、RAG 卡或向量检索召回候选；然后读分类/资产 README、metadata、governance 和相关 kb 正文；涉及事实、来源、权限、冲突或高风险输出时必须读 source。  
同义问法：AI 怎么检索知识库？什么时候读 source？RAG 返回片段能直接用吗？  
元数据：{id: GOV-KB-ARCH-RAG-003 | owner: PAISHU | status: active | source: GOV-KB-ARCH-001 | tier: internal}

## Card 4：knowledge-retrieval 和向量库是什么关系？

Q：`knowledge-retrieval/` 和 `paishu-global-v2` 谁是权威？  
A：`knowledge-retrieval/` 是源权威，保存 source、kb、metadata、governance 和 review state；`paishu-global-v2` 是派生检索投影，可以重建，不能反向覆盖源资产。不能因为源目录存在就声称向量后台已部署。  
同义问法：向量库是不是源知识库？知识库存在等于服务已部署吗？向量检索结果能覆盖源文件吗？  
元数据：{id: GOV-KB-ARCH-RAG-004 | owner: PAISHU | status: active | source: GOV-KB-ARCH-001 | tier: internal}

## Card 5：什么时候需要把知识库编译成 skill？

Q：知识资产什么时候要编译成 `.skill`？  
A：只有当知识需要安装、迁移、分发给同事，或需要 Codex 直接按 Skill 调用时才编译。普通沉淀、review 资产、临时草稿和小型专题不默认编译。  
同义问法：知识库要不要做成 skill？什么时候用 knowledge-graph-skill-builder？每个知识点都要安装吗？  
元数据：{id: GOV-KB-ARCH-RAG-005 | owner: PAISHU | status: active | source: GOV-KB-ARCH-001 | tier: internal}

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
