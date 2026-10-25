# PAISHU 知识库全库核验激活收口报告（2026-09-22）

## 总体状态

```text
本地知识治理        [██████████] 100%
剩余知识处置        [██████████] 720/720
正式激活投影        [██████████] 43/43 哈希一致
向量服务当前可用性  [██████████] health ok
全任务闭环          [██████████] complete
```

## 本地权威状态

| 项目 | 结果 |
| --- | ---: |
| 知识资产 | 80 |
| 来源记录 | 848 |
| 正式 Markdown 知识文档 | 763 |
| 治理索引 | 320 |
| 校验错误 | 0 |
| active/current | 43 |
| keep_review | 720 |
| 在线核验处置完成 | 720/720 |

全局目录摘要指纹：`sha256:a46ef94d3a2742eeb60c844cecdc5c9bcb738d48d6fa24c9943a3f9c6f9136ff`。

## 720 份剩余知识处置

| 依据 | 数量 | 决策 |
| --- | ---: | --- |
| P1 官方权威线索人工处置 | 16 | keep_review |
| P2 第一方来源线索人工处置 | 13 | keep_review |
| P3 研究机构线索 | 31 | keep_review；线索不是原件或逐主张证据 |
| P4 混合/二手线索 | 68 | keep_review |
| 无联网线索 | 592 | keep_review |
| 合计 | 720 | 720/720 已形成保守处置 |

该处置不等于文档失效。它表示证据不足以更新 `last_verified_at` 或进入 active/current。

## 原件恢复

健康行业报告资产本轮恢复并登记 5 个出版者原件来源记录：FAO 2 份、WCRF/AICR 1 份、中国太保/中国社科院 1 份、IBM 1 份。所有文件均保留原文件名或出版者下载标识并计算真实 SHA-256；没有覆盖历史来源指纹。

## 向量投影

| 字段 | 值 |
| --- | --- |
| collection | `paishu-global-v4-siliconflow-qwen3-text06b` |
| owner | `PAISHU` |
| access_tier | `internal` |
| manifest 文档数 | 43 |
| 本地投影 Markdown 数 | 43 |
| 规范文档与投影哈希错误 | 0 |
| 额外投影文件 | 0 |

本地投影可重建且完整；向量服务已恢复在线，远端启用集合与 43 份本地正式投影精确一致。

## 故障修复与远端验收

- 根因是 PostgreSQL 数据目录残留失效 `postmaster.pid`，其中 PID 已被非 PostgreSQL 系统进程复用。
- 删除该单个失效锁文件后，现有 PostgreSQL 17 与知识服务使用原数据正常恢复；没有重装、初始化、数据库恢复或集合重建。
- 修复后发现 85 份旧 `10_GOVERNANCE/vector-publish/` 文档仍启用；经用户追加授权后全部设为 disabled，记录与修订历史保留。
- 当前 `paishu-kb health` 与直接 `/health` 均为 `ok`；服务仅监听 `127.0.0.1:8765`。
- 目标集合 enabled=43、matched=43、missing=0、extra=0、hash mismatch=0、metadata mismatch=0。
- exact、hybrid、semantic 检索均通过；semantic 无降级，检索结果不再出现旧投影。
- 新备份 `paishu_knowledge-20260922-233150.dump` 已通过 `pg_restore --list` 验证。

## 最终边界

本任务已完成，不存在待执行的安装、重摄取、集合重建或删除动作。720 份 `keep_review` 文档仍不进入向量；未来只有完成来源、适用性、权利与 Owner 复核后，才能形成新的 active/current 发布版本。

<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->
