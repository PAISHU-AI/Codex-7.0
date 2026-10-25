# PAISHU 知识库第四阶段向量发布闭环

## 最终结果

- 知识库负责人：PAISHU
- 执行计划：`728ff291bce65e916270382fd73e38e51944d05e985d4f9ca0f66e8fd3c05f90`
- 集合：`paishu-global-v4-siliconflow-qwen3-text06b`
- Provider / 模型 / 维度：SiliconFlow / `Qwen/Qwen3-Embedding-0.6B` / 768
- enabled：60 → 69
- 精确新增：9 份 internal
- confidential 投影：0
- 既有文档禁用、删除或改写：0
- 集合、Provider、模型、维度、Schema 变更：0
- Portable、Live、Current 变更：0

## 数据保护

- 写入前备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260923-230821.dump`
- 格式：PostgreSQL CUSTOM
- 大小：134351218 bytes
- SHA-256：`c144cfd9a338be57f33b32ed74b771232da18b771183684cffe23638eb9ad141`
- `pg_restore --list`：PASS
- `vector`、`pg_trgm` 扩展：均存在
- 未删除历史备份。

## 69 份全量对账

| 检查 | 结果 |
|---|---:|
| expected enabled | 69 |
| actual enabled | 69 |
| missing | 0 |
| extra | 0 |
| hash mismatch | 0 |
| metadata mismatch | 0 |
| confidential enabled | 0 |
| disabled non-deprecated | 1323 |
| deprecated disabled | 6 |

新增 9 份均为 `owner=PAISHU`、`status=active`、`access_tier=internal`、`enabled=true`、revision 1，并保留正式知识文件 `source_uri`。

## G10 与检索

- G10：`ok=true`，Finding 0，Repair Plan 0。
- source documents 69；database manifest documents 1392。
- missing / changed / enabled extras / unknown extras 均为 0。
- exact、hybrid、semantic 三类检索均命中本阶段新增文档，无 fallback，并返回正式 `source_uri`。
- 全库 Markdown-first 验证：80 资产、848 来源、763 正式 Markdown、320 索引、0 错误。

## 证据

- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase4-governance/VECTOR_PUBLISH_RECEIPT.json`
- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase4-governance/VECTOR_RETRIEVAL_ACCEPTANCE.json`
- `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`

<!-- PAISHU_META updated_at=2026-09-23T23:13:31+08:00 last_verified_at=2026-09-23T23:13:31+08:00 authority_scope=project source_hash=728ff291bce65e916270382fd73e38e51944d05e985d4f9ca0f66e8fd3c05f90 freshness_status=current supersedes=none superseded_by=none -->
