# PAISHU 知识库第二阶段本地激活收口

## 结果

- 知识库负责人及复核人：PAISHU
- 批准计划：`6e68d7a6e71bf53180f179b38a87ecf49f43f7a6f0fbcb3180508a0b54146af8`
- 激活日期：`2026-09-23`
- 复核到期日：`2027-03-23`
- 正式激活：13 份，其中 `internal=9`、`confidential=4`
- 全库状态：`active=56`、`review=707`、总数 `763`
- 修改文件：51
- 源文件修改：0
- SOURCE_INDEX 修改：0
- 知识正文核心内容修改：0
- 向量、数据库、集合、Provider 调用：全部为 0

## 验证

- Markdown-first 全库验证：80 个资产、848 个来源、763 份正式 Markdown、320 个索引、0 错误。
- 激活与队列相关测试：13/13 PASS。
- 13/13 文档状态为 `active/current`，`last_verified_at=2026-09-23`，`review_due_at=2027-03-23`。
- 13/13 文档均移除 `待复核` 标签并增加 `已核验` 标签。
- KNOWLEDGE_INDEX、VERSION_INDEX、TAG_INDEX 与正式文档状态一致；SOURCE_INDEX 及源文件保持原哈希。
- 全局目录已重建并与资产级索引一致。
- 本地向量服务健康：默认集合 `paishu-global-v4-siliconflow-qwen3-text06b`，SiliconFlow `Qwen/Qwen3-Embedding-0.6B`，768 维。
- 当前向量集合仍为 43 份，证明本次本地激活没有越权写入向量或数据库。

## 访问边界

- 9 份 `internal` 已进入独立向量授权候选计划。
- 4 份 `confidential` 只完成本地知识激活，不得进入 `access_tier=internal` 的现有集合。
- 向量计划摘要：`7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a`。
- 向量计划前态 43、精确新增 9、预期后态 52；禁止禁用或删除既有 43 份，禁止集合重建及 Provider、模型、维度、Schema 变更。

## 证据位置

- 激活收据：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/ACTIVATION_RECEIPT.json`
- Owner 复核计划：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/owner-review-plan.json`
- 向量授权计划：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_AUTHORIZATION_PLAN.json`

<!-- PAISHU_META updated_at=2026-09-23T00:30:21+08:00 last_verified_at=2026-09-23T00:30:21+08:00 authority_scope=project source_hash=7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a freshness_status=current supersedes=none superseded_by=none -->
