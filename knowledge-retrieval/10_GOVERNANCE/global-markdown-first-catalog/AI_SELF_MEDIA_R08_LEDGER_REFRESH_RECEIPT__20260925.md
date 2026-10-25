# Batch 38｜五 ID 全库处置台账 r08 刷新收据

- 执行时间：2026-09-25 23:30–23:31（Asia/Shanghai）；负责人 PAISHU；依据 [精确计划](AI_SELF_MEDIA_R08_LEDGER_REFRESH_PLAN__20260925.md)与[五 ID 修订收据](AI_SELF_MEDIA_FIVE_ID_REVIEW_REVISION_RECEIPT__20260925.md)。r07 JSON/MD 前态真 SHA、规范 digest、现时目录 JSON、脚本前态与计划一致，r08 两目标为空位；未覆盖或删除任何旧台账。
- 刷新器只为精确五 ID/r07 digest 增加硬门：每 ID 旧/新路径和真 SHA、单个 ZIP source_id 与 archive 真 SHA、两份主 `source_ref` 的已登记原 MD 值、SOURCE_INDEX 反向链接、状态/访问级别/来源日期/核验日期、目录七项输入差异及另外 758 个 current ID 全字段均通过。无通用五目标放行。聚焦测试 41/41 通过。
- `dry_run`、`apply`、`--verify-existing` 三次均返回完全相同的五 ID 变化集，拒绝/回退 0，fallback 0。新 [`r08` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`，规范 digest `sha256:f9f06dd30c4d335bc42df522e416c2fdcc7dcb0a6369d428bac7b1f92131d22a`；[说明](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md)真 SHA-256 `9c03b278ed41862f80cee635a60edff94fa8483fb4f27256db4ec429119dd999`。固定生成时间 `2026-09-25T23:30:17+08:00`，重算结果逐字节一致。
- 763 个当前 ID：93 active、658 review、12 deprecated；853 个 SOURCE 对象与现有风险标记不变。五项均保持 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`，80 份向量发布清单和 13 份 confidential 本地知识不变。本次仅新增 r08 双文件、修改刷新器并更新控制页；未写入数据库、向量、Provider、Portable、Live、Current。

r08 是现时检索/处置导航，不是逐项事实核验或对外处理权利。下一批须继续对剩余 658 份 review 作有界来源与适用性核查；其中健康报告资产 21 条 SOURCE_INDEX 占位维持 hold，不能按文件名猜填。

<!-- PAISHU_META created_at=2026-09-25T23:31:00+08:00 updated_at=2026-09-25T23:31:00+08:00 last_verified_at=2026-09-25T23:31:00+08:00 authority_scope=project-governance-receipt source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
