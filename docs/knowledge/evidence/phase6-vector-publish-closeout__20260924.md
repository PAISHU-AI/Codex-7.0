# PAISHU 知识库第六阶段向量发布闭环

## 结果

- 知识库负责人：PAISHU。
- 授权计划：`27eead5d0fd305f1a050dea29244ed90cce8835d2fe99cdf7c36c7f9f560fffa`。
- 目标集合：`paishu-global-v4-siliconflow-qwen3-text06b`，SiliconFlow / `Qwen/Qwen3-Embedding-0.6B` / 768维。
- 精确新增并启用2份 internal：enabled 78 → 80；两个目标均为revision 1，各有3个切片。
- 阶段6本地激活的1份 confidential 保持local-only；整个集合的confidential启用数为0。
- 既有78份文档未改写、禁用或删除。集合、Provider、模型、维度、Schema、知识正文、原件、治理索引、Portable、Live与Current未改动。

## 写入前备份

- 路径：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260924-022013.dump`
- PostgreSQL CUSTOM，134744767 bytes，权限600。
- SHA-256：`1aeab87e911369a758d9ab342931f84a7fdec3dcd4797b3e7f01c8c064a5acfa`。
- `pg_restore --list`通过，包含 `vector` 与 `pg_trgm`；未删除历史备份。

## 全量对账与验收

| 检查 | 结果 |
|---|---:|
| expected / actual enabled | 80 / 80 |
| missing / extra | 0 / 0 |
| hash / metadata / new revision mismatch | 0 / 0 / 0 |
| disabled non-deprecated | 1323 |
| deprecated disabled | 6 |
| confidential enabled | 0 |
| active chunks | 25188 |

既有78份的数据库快照在写入前后具有相同SHA-256：`4eb51fe3b244f25edce148929c87eb47bfcf222a20b5a61b296f8b738c4ca1ba`。正式向量审计清单包含80个唯一external_id与knowledge_id，SHA-256为 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。

- G10：Finding 0、Repair Plan 0；source documents 80，database documents 1403，missing/changed/enabled extras/unknown extras均为0。
- exact、hybrid、semantic三路检索均以本阶段目标文档rank 1命中，无fallback，并返回正式 `source_uri`。
- 全库Markdown-first验证：80资产、848来源、763正式Markdown、320索引、0错误。

## 证据与剩余边界

- 机器发布回执：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase6-governance/VECTOR_PUBLISH_RECEIPT.json`。
- 检索验收：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase6-governance/VECTOR_RETRIEVAL_ACCEPTANCE.json`。
- 正式向量清单：`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`。
- 本地知识状态仍为93 active、658 review、12 deprecated。剩余559份健康行业报告转写文档需要单独的原件与蒸馏治理；本向量计划没有处理它们。
- 先前的自动权限审查拒绝发生在明确授权之前；其门禁记录为历史证据，本次明确授权后的执行回执为当前发布结果。

<!-- PAISHU_META updated_at=2026-09-24T02:29:37+08:00 last_verified_at=2026-09-24T02:29:37+08:00 authority_scope=project source_hash=27eead5d0fd305f1a050dea29244ed90cce8835d2fe99cdf7c36c7f9f560fffa freshness_status=current supersedes=none superseded_by=none -->
