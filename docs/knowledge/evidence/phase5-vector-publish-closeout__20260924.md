# PAISHU 知识库第五阶段向量发布闭环

## 最终结果

- 知识库负责人：PAISHU
- 执行计划：`7b6603f735378ad6a9a345d486d6e230de0f570b4b696a14fabae1a3ab5c257d`
- 集合：`paishu-global-v4-siliconflow-qwen3-text06b`
- Provider / 模型 / 维度：SiliconFlow / `Qwen/Qwen3-Embedding-0.6B` / 768
- enabled：69 → 78
- 精确新增：9 份 internal
- confidential 投影：0；计划列明的 4 份 confidential 均保持 local-only
- 既有文档禁用、删除或改写：0
- 集合、Provider、模型、维度、Schema 变更：0
- 知识正文、源文件、治理索引、Portable、Live、Current 变更：0

## 数据保护

- 写入前备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260924-003244.dump`
- 格式：PostgreSQL CUSTOM
- 大小：134522024 bytes
- SHA-256：`09f587cffc13ad9cf4ec160ffa285e9e3da05f27cff5ec7d6bba71c9b58438e4`
- `pg_restore --list`：PASS
- `vector`、`pg_trgm` 扩展：均存在
- 未删除历史备份。

## 78 份全量对账

| 检查 | 结果 |
|---|---:|
| expected enabled | 78 |
| actual enabled | 78 |
| missing | 0 |
| extra | 0 |
| hash mismatch | 0 |
| metadata mismatch | 0 |
| new revision mismatch | 0 |
| confidential enabled | 0 |
| disabled non-deprecated | 1323 |
| deprecated disabled | 6 |

新增 9 份均为 `owner=PAISHU`、`status=active`、`access_tier=internal`、`enabled=true`、revision 1，并保留正式知识文件 `source_uri`。既有 69 份文档保持原状。

## G10 与检索

- G10：`ok=true`，Finding 0，Repair Plan 0，证据摘要 `sha256:d8b16200cb893411274cda632ede71291fde93cc18de639a7135a09f55dd3dfc`。
- source documents 78；database manifest documents 1401。
- missing / changed / enabled extras / unknown extras 均为 0；disabled extras 为 1323。
- exact、hybrid、semantic 三类检索均以目标文档 rank 1 命中，无 fallback，并返回正式 `source_uri`。
- 全库 Markdown-first 验证：80 资产、848 来源、763 正式 Markdown、320 索引、0 错误。
- 服务健康：1 个集合、78 份启用文档、1323 份禁用文档、25182 个切片。

## 证据

- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase5-governance/VECTOR_PUBLISH_RECEIPT.json`
- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase5-governance/VECTOR_RETRIEVAL_ACCEPTANCE.json`
- `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`

<!-- PAISHU_META updated_at=2026-09-24T01:44:40+08:00 last_verified_at=2026-09-24T01:44:40+08:00 authority_scope=project source_hash=7b6603f735378ad6a9a345d486d6e230de0f570b4b696a14fabae1a3ab5c257d freshness_status=current supersedes=none superseded_by=none -->
