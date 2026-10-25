# PAISHU 向量知识服务修复与 43 份文档核验（2026-09-22）

## 修复结果

```text
PostgreSQL 17          [██████████] accepting connections
PAISHU knowledge API   [██████████] health ok
目标配置               [██████████] collection/provider/model/dimensions 一致
43份目标文档           [██████████] 43/43 存在且哈希一致
集合精确性             [██████████] enabled=43，额外=0
最终收口               [██████████] complete
```

## 故障原因与修复动作

- PostgreSQL 数据目录存在失效的 `postmaster.pid`，记录 PID 859。
- PID 859 当前属于 macOS `CoreServicesUIAgent`，不是 PostgreSQL；5432 无监听，`pg_ctl` 报告没有数据库进程。
- 精确删除该单个失效 PID 文件后，现有 Homebrew PostgreSQL 17 使用原数据目录正常启动。
- 使用现有 LaunchAgent 启动 PAISHU 知识服务；没有重装、`initdb`、数据库恢复、密码轮换、集合重建或重新摄取。
- 最近备份 `paishu_knowledge-20260921-032003.dump` 已通过 `pg_restore --list` 可读性验证。

## 服务配置

| 字段 | 实际值 |
| --- | --- |
| collection | `paishu-global-v4-siliconflow-qwen3-text06b` |
| embedding provider | `siliconflow` |
| embedding model | `Qwen/Qwen3-Embedding-0.6B` |
| dimensions | `768` |
| PostgreSQL | `17`，`127.0.0.1:5432` |
| API | `127.0.0.1:8765` |
| extensions | `vector`, `pg_trgm` |
| migrations | `001_initial.sql`, `002_dashboard_and_document_state.sql`, `003_knowledge_os_2.sql` |

## 43 份目标文档核验

| 检查 | 结果 |
| --- | ---: |
| 本地投影清单 | 43 |
| 远端目标 external_id 命中 | 43 |
| 缺失 | 0 |
| 内容哈希不一致 | 0 |
| owner/status/access/enabled 不一致 | 0 |

## 已修复的目标漂移

服务恢复后首次检查发现目标集合共有 128 份启用文档：

- 43 份为当前 `markdown-first-kq4` 正式投影，全部通过。
- 85 份为旧 `10_GOVERNANCE/vector-publish/` 派生文档，当时仍处于 enabled 状态。
- exact 检索能够命中当前 43 份；semantic 检索也能命中当前投影且无 lexical fallback。
- hybrid 与 semantic 检索当时会返回旧 85 份中的内容，证明旧投影会污染当前检索结果。

用户随后明确授权精确禁用该 85 份旧派生文档。本次通过知识服务的治理状态路径将它们设为 disabled：

- 冻结目标数量：85；目标 external_id 摘要：`sha256:190e2642f2712576c61420af3da0e391988bf9f34931025f8847c2d1edd7d139`。
- 与正式 43 份交集：0。
- 禁用成功：85；失败：0；回滚：未触发。
- 数据库审计事件：85 条 `knowledge.disabled`，actor 为 `PAISHU-authorized-vector-derived-cleanup-20260922`。
- 数据库记录和修订历史均保留；没有删除数据库、集合或文档记录。

## 最终验收

| 检查 | 结果 |
| --- | ---: |
| enabled 文档 | 43 |
| 正式目标命中 | 43/43 |
| 缺失 | 0 |
| 额外启用 | 0 |
| 内容哈希错误 | 0 |
| 元数据错误 | 0 |
| 旧前缀启用 | 0 |
| exact 检索 | PASS |
| hybrid 检索 | PASS；无旧投影结果 |
| semantic 检索 | PASS；无 fallback、无旧投影结果 |
| 连续健康检查 | PASS |
| 新备份 | `paishu_knowledge-20260922-233150.dump` |
| `pg_restore --list` | PASS |

当前不存在待执行的数据清理或重新摄取动作。

<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->
