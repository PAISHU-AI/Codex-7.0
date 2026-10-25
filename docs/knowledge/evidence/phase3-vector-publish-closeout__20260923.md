# PAISHU 知识库第三阶段向量发布闭环

## 结果

- 知识库负责人：PAISHU
- 执行计划：`ee3ef099df70dd55bbe20352e866e5f74701ef1ef0017f95e33394d595cc89f4`
- 集合：`paishu-global-v4-siliconflow-qwen3-text06b`
- Provider / 模型 / 维度：SiliconFlow / `Qwen/Qwen3-Embedding-0.6B` / 768
- enabled：52 → 60
- 精确新增：8 份 internal
- confidential 投影：0
- 既有文档禁用或删除：0
- 集合、Provider、模型、维度、Schema 变更：0
- Current 重建：0

## 数据保护

- 写入前备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260923-100842.dump`
- 格式：PostgreSQL CUSTOM
- 大小：134170983 bytes
- SHA-256：`af80e96fa0686c9adaef183b43dbf426eecc4ba2cb929025df4e8d1f18ea6abd`
- `pg_restore --list`：PASS
- `vector`、`pg_trgm` 扩展：均存在
- 未删除历史备份。

## 60 份全量对账

| 检查 | 结果 |
|---|---:|
| expected enabled | 60 |
| actual enabled | 60 |
| missing | 0 |
| extra | 0 |
| hash mismatch | 0 |
| metadata mismatch | 0 |
| confidential enabled | 0 |
| disabled non-deprecated | 1323 |
| deprecated disabled | 6 |

新增 8 份均为 `owner=PAISHU`、`status=active`、`access_tier=internal`、`enabled=true`、revision 1，并保留正式知识文件 `source_uri`。

## G10 与检索

- G10：`ok=true`，Finding 0，Repair Plan 0。
- source documents 60；database manifest documents 1383。
- missing / changed / enabled extras / unknown extras 均为 0。
- exact、hybrid、semantic 三类检索均命中本阶段新增文档，无 fallback，并返回正式 `source_uri`。
- 全库 Markdown-first 验证：80 资产、848 来源、763 正式 Markdown、320 索引、0 错误。

## 证据

- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase3-governance/VECTOR_PUBLISH_RECEIPT.json`
- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase3-governance/VECTOR_RETRIEVAL_ACCEPTANCE.json`
- `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`

<!-- PAISHU_META updated_at=2026-09-23T10:18:15+08:00 last_verified_at=2026-09-23T10:18:15+08:00 authority_scope=project source_hash=ee3ef099df70dd55bbe20352e866e5f74701ef1ef0017f95e33394d595cc89f4 freshness_status=current supersedes=none superseded_by=none -->
