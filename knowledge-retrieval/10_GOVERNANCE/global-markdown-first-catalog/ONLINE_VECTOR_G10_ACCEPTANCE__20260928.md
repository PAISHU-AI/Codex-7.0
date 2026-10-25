# 在线向量投影与 G10 只读验收回执

- 核验时间：2026-09-28 11:31（Asia/Shanghai）。
- 范围：`knowledge-retrieval` 当前正式发布清单与 `paishu-global-v4-siliconflow-qwen3-text06b` 的在线只读对账；不复核 658 项待复核知识的整文事实、权利或适用性。
- 操作：`paishu-kb health`；`python3 -B scripts/audit_knowledge_governance.py --service-mode required`。首个 health 调用受到本机终端代理影响返回 HTTP 502；仅对重试的两条 localhost 命令临时取消代理环境变量，未修改系统代理或服务配置。

## 实测结果

| 检查 | 结果 |
|---|---|
| 服务健康 | `status=ok`；唯一活动文本集合为 `paishu-global-v4-siliconflow-qwen3-text06b`；Provider `siliconflow`，模型 `Qwen/Qwen3-Embedding-0.6B`，维度 768。 |
| 正式投影 | 发布清单 80；服务 enabled 80；另有历史 disabled 1323。 |
| 在线 G10 | `ok=true`、`audit_mode=read_only`、`finding_count=0`、`mutations=0`；854/854 元数据完整。 |
| 投影差异 | `missing_documents=0`、`changed_documents=0`、`enabled_extras=0`、`unknown_extras=0`；1323 个 `disabled_extras` 不属于当前正式发布清单。 |
| 在线对账状态 | `synced_with_disabled_extras`；G10 `evidence_digest=sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。 |

## 结论和边界

本次补齐了 [2026-09-28 覆盖对账](REVIEW658_COVERAGE_RECONCILIATION__20260928.md) 中 `--service-mode off` 留下的在线投影 `not_checked`，仅对**现有 80 份**当前发布投影给出在线一致性验收。它不使 658 项 `review` 自动通过来源真实性、版权、隐私、整文当前适用性或 PAISHU 的具体版本接受；不授权新增、禁用、删除或改写向量文档。未改正式 KB、SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-28T11:31:57+08:00 updated_at=2026-09-28T11:31:57+08:00 last_verified_at=2026-09-28T11:31:57+08:00 authority_scope=project-governance-evidence source_hash=sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f freshness_status=current supersedes=none superseded_by=none -->
