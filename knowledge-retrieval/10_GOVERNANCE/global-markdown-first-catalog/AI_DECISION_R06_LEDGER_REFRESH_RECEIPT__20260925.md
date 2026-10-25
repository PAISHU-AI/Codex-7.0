# Batch 34｜全库处置导航 r06 精确续接收据

- 执行时间：2026-09-25 20:28（Asia/Shanghai）；负责人 PAISHU；依据 [r06 冻结计划](AI_DECISION_R06_LEDGER_REFRESH_PLAN__20260925.md)和 [Batch33 日期修正收据](AI_DECISION_SOURCE_DATE_V11_RECEIPT__20260925.md)。
- 脚本/测试修改前在仓库外 `/private/tmp/paishu-kb-batch32-uyLiAqew/` 建精确双文件备份，2/2 SHA 与计划前态一致；新 r06 两目标事前不存在。执行无回退，未覆盖 r05 或更早台账。

| 验收项 | 结果 |
| --- | --- |
| 冻结变更集 | 仅 `KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4` 的当前 MD 路径/SHA 改变；额外允许且实核唯一来源日期行 `null→2025-10-30`。r05 digest 为 `sha256:40870b78195f535446010f7961206198490ad273f7794e8daed03438306ad30a`，r05 JSON 真 SHA 仍 `14361893a76bc66ff35e1c02376dff067b2efd978b37e7e82db0e629a37a4c4e`。 |
| r06 产物 | [`r06` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json) 真 SHA `15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629`，规范 digest `sha256:8b3163bbbd29d44aac693f34fd4156e421a2bec959ae3ecc74f21c059284a450`；[`r06` 说明](FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.md) 真 SHA `ebb7c08646ee3d737b73b58af37b7e0ceb4c5935ef9386ff56531c3fd1fcb5cf`。 |
| 刷新器门 | 仅在上述 r05 digest + 精确单 ID 下接受全局 SOURCE_INDEX 作为第四个变化输入，并核其真 SHA；其它历史路径仍按原三输入门运行。先 dry-run、再独占新路径 apply、随后 `--verify-existing` 逐字复算，三次均 `ok=true`、`changed_ids` 仅该 ID、`rejected_records=0`、`fallback_count=0`。 |
| 聚焦测试 | 36/36 通过，含 r02/r03/r04/r05 历史 Markdown 字节兼容、r06 目标/日期/源指纹拒绝门、源索引非计划漂移拒绝。 |
| 不变式 | 763 个唯一当前 ID、93 active / 658 review / 12 deprecated、853 登记 SOURCE、80 份 internal 发布、13 份 confidential 本地保留；r06 不激活知识、不写向量、不修改正式 KB、源文件或访问级别。 |

后续批次以 **r06** 为最新派生导航，同时仍须核资产与全局四索引、目录、真字节；不能把 r06 的生成日期当作知识的 `last_verified_at`。本批脚本/测试最终 SHA 分别以执行完成后再次重算为准，不能仅凭通过测试推定未来运行态无漂移。

<!-- PAISHU_META created_at=2026-09-25T20:29:00+08:00 updated_at=2026-09-25T20:29:00+08:00 last_verified_at=2026-09-25T20:29:00+08:00 authority_scope=project-governance-receipt source_hash=sha256:15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629 freshness_status=current supersedes=none superseded_by=none -->
