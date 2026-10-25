# 第七阶段三份旧契约知识修订准备单

负责人：PAISHU。性质：来源与版本链准备，`mutation_authority=false`。绑定第七阶段队列摘要 `ed916aa0998cd16d2d9e28e10cd4dcb33f5ac81214da2f641e7ed6805cb084e3`。本单不改变正式知识、四索引或向量；以下哈希只是当前前置证据，执行前必须重新计算。

| 队列排名 | knowledge_id | 当前正式 MD SHA-256 | 明确冲突 | 修订出口 |
|---:|---|---|---|---|
| 4 | `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-RAG-CARDS-F616B08FDF48` | `b3f26d0813bf45014f6d1ace5d32c04d807614ee9090b38d1435e1dc411b10b8` | Card 2 把旧 `source/kb/metadata.yml` 当正式结构；Card 4 把 `paishu-global-v2` 当当前集合。 | 在新 MD 版本中区分“历史旧布局”与现行 SOURCE/KB/GOVERNANCE 三层；当前文本投影由注册根 marker/当前权威文件解析，不把旧集合写成活动目标。 |
| 8 | `KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42` | `1d8c989a9e8a8672af06eb98f18717a5434b44f0d5f0782de545aab84bc6a69b` | 更新触发器仍指向 v2；正文内“active”与正式 frontmatter `review` 冲突；旧路径是 legacy 路径。 | 保留 940 条段落历史统计的来源限定；把 v2 写成历史投影，不当作当前刷新目标；把当前正式状态明确为 `review`，不能被活动检索。 |
| 12 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776` | `05ec6f4af4906318efe2a9eab77375a10772f8f9a6442ddda3adc93693b521f8` | PAISHU RAG 适配步骤仍把 `source/`、`kb/`、`metadata.yml` 写成新资产现行结构。 | 新版使用三层 Markdown-first 结构；明确 Forte Labs 原有概念与 PAISHU 内部适配不是同一来源主张。 |

## 已核对的权威与证据

- `knowledge-retrieval/README.md` SHA-256 `13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658`：当前源权威与活动文本投影说明。
- `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` SHA-256 `ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551`：三层结构、正式版本和四索引契约。
- `docs/knowledge/local-knowledge-base-workflow.md` SHA-256 `e7d75c4b8bae65fe91acf47fe60df60ea50b079d6e3772050139bb1cc67862ac`：本地知识与向量投影边界。
- 注册根 marker SHA-256 `0c6394efe6ea949f7e7b7e7de0f17a2c732795554a44eb892d5cb683e21a7147`，当前集合名由 marker 与 README 确认；本单不测试数据库状态。
- 第 8 份的 `paragraphs.jsonl` 为 940 行；分组 JSONL 为 153、301、183、303 行，合计 940。行数匹配是结构核查，不证明段落事实、权限或公开可用性。
- 第 12 份资产已登记 2026-09-21 Forte Labs 概念核验记录；该记录只支持外部概念的限定使用，不将 PAISHU 的 RAG 适配归因给作者。

## 实施门禁

1. 重新计算 3 份 MD、现行权威文件、所在资产 SOURCE_INDEX、KNOWLEDGE_INDEX、VERSION_INDEX、TAG_INDEX 和全局目录的前置哈希。任一漂移则重做计划。
2. 对本次实质更新所依据的当前权威文件作来源登记，保留原文件名与真实字节 SHA-256，不更动旧 SOURCE 字节；来源编号与新版本 `source_ids` 必须明确绑定。
3. 每份以稳定 `knowledge_id` 生成新的 UTF-8 Markdown 版本，`generated_at` 取实际业务日期、`updated_at` 取内容更新日期，版本号单独递增；旧版保留为历史。不得用改文件名或覆盖旧版代替版本链。
4. 同一事务更新对应资产四索引和全局目录。3 份均保持 `status: review`、`last_verified_at: null`、原 `access_tier`；不能因纠正措辞而标记为已核验或有效。
5. 复验 Markdown-first、来源字节、四索引、全局目录及只读 G10。向量、数据库、集合、Provider、Portable、Live、Current 不在本次本地修订范围。

当前结论：已定位纠错内容，但尚未形成可执行的最终目标/前置哈希计划，也未登记新版所需来源，因此没有修改正式知识或索引。旧版继续保持 `review`，活动检索不得召回。

<!-- PAISHU_META updated_at=2026-09-24T03:25:20+08:00 last_verified_at=2026-09-24T03:25:20+08:00 authority_scope=project source_hash=ed916aa0998cd16d2d9e28e10cd4dcb33f5ac81214da2f641e7ed6805cb084e3 freshness_status=current supersedes=none superseded_by=none -->
