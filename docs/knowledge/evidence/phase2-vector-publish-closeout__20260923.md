# PAISHU 知识库第二阶段向量发布闭环

## 最终结果

- 知识库负责人：PAISHU
- 目标集合：`paishu-global-v4-siliconflow-qwen3-text06b`
- 初始向量计划：`7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a`
- 治理修正计划：`6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e`
- Provider：SiliconFlow
- Embedding 模型：`Qwen/Qwen3-Embedding-0.6B`
- 向量维度：768
- enabled 前态：43
- 精确新增：9 份 internal
- enabled 后态：52
- confidential 投影：0
- 既有文档禁用或删除：0
- 集合、Provider、模型、维度、Schema 变更：0

## 数据保护

- 写入前数据库备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260923-003447.dump`
- 备份格式：PostgreSQL CUSTOM
- PostgreSQL / pg_dump：17.10
- `pg_restore --list`：PASS
- 备份内包含 `vector` 与 `pg_trgm` 扩展定义。
- 本次没有删除历史备份。

## 发布与修正

- 第一轮发布：9/9 成功，content changed 9，失败 0。
- 检索验收发现 3 份文档残留迁移期治理说明。
- 经 PAISHU 精确授权，只替换三份文档各三条治理说明，共 9 处。
- 核心知识内容未变化；源文件未变化。
- 三份文档以相同 external ID 写入新 revision，current revision 为 2。
- 修正后 enabled 保持 52。

## 52 份全量对账

| 检查 | 结果 |
|---|---:|
| expected enabled | 52 |
| actual enabled | 52 |
| 既有正式文档 | 43/43 |
| 第二阶段新增 | 9/9 |
| missing | 0 |
| extra | 0 |
| hash mismatch | 0 |
| metadata mismatch | 0 |
| confidential enabled | 0 |

9 份新增文档均满足：`owner=PAISHU`、`status=active`、`access_tier=internal`、`enabled=true`、`last_reviewed_at=2026-09-23`，并保留可回溯 `source_uri`。

## 检索验收

- exact：命中“电商六把刀执行规范”，无 fallback。
- hybrid：命中“AI内容工程化执行 SOP”，无 fallback。
- semantic：命中“客户素材需求清单：结构化字段”，明确走 semantic channel，无 fallback。
- 三类检索均返回正式知识 `source_uri`。
- 返回内容中的迁移期旧治理说明：0。

## 全库验收

- 资产：80
- 来源：848
- 正式 Markdown：763
- 治理索引：320
- Markdown-first 验证错误：0
- 本轮相关自动测试：11/11 PASS
- 连续服务健康检查：2/2 PASS
- 活动知识：56；其中 52 份已进入当前 internal 向量集合，4 份 confidential 保持只在本地知识层激活。

## 证据

- 本地激活收据：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/ACTIVATION_RECEIPT.json`
- 第一轮发布清单：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_PUBLISH_MANIFEST.json`
- 治理修正收据：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_GOVERNANCE_REPAIR_RECEIPT.json`
- 最终 9 份清单：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_PUBLISH_MANIFEST_R02.json`
- 最终全量对账：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_PARITY_AUDIT_R02.json`
- 最终检索验收：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/VECTOR_RETRIEVAL_ACCEPTANCE_R02.json`

<!-- PAISHU_META updated_at=2026-09-23T00:45:00+08:00 last_verified_at=2026-09-23T00:45:00+08:00 authority_scope=project source_hash=6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e freshness_status=current supersedes=none superseded_by=none -->
