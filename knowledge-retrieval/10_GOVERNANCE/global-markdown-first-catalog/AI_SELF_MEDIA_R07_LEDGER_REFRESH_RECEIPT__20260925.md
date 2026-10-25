# Batch 37｜全库处置台账 r07 精确续接收据

- 执行时间：2026-09-25 22:40（Asia/Shanghai）；负责人 PAISHU；依据 [Batch37 精确计划](AI_SELF_MEDIA_R07_LEDGER_REFRESH_PLAN__20260925.md)和 [Batch36 v1.1 收据](AI_SELF_MEDIA_THREE_ID_REVIEW_REVISION_RECEIPT__20260925.md)。旧 r06 JSON/MD 原字节保留，未覆盖。
- 刷新器与聚焦测试执行前真 SHA 与计划一致，已在仓库外 `/private/tmp/paishu-kb-batch36-P9P7D4Cm/` 建并验证两份精确备份；r07 双目标事前不存在，回退 0 次。

| 验收项 | 结果 |
| --- | --- |
| 唯一变化集 | 只允许 `KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D`、`KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E`、`KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B` 的当前路径、真 SHA、已登记 ZIP source_ids 发生变化；其余 **760** 条完整记录不变，853 个来源对象和 80 发布 external_id 不变。 |
| r07 产物 | [`r07` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.json) 真 SHA `0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207`、规范 digest `sha256:e330ad8a83e9dc233b1c0c55d32c03f75284da97f0ab527b99225a95dad61143`；[说明](FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.md) 真 SHA `b14fe210d70992bd9fac7fe796f25b10482888c3b13019ec13ee00131bef3465`。 |
| 精确执行门 | 以固定 r06 digest `sha256:8b3163bbbd29d44aac693f34fd4156e421a2bec959ae3ecc74f21c059284a450` 执行 dry-run、独占新路径 apply、`--verify-existing`；三次均 `ok=true`、changed_ids 恰三条、rejected=0、fallback=0。刷新器对四 ZIP 重算真实 SHA 并核本地 SOURCE_INDEX 反向 ID；非目标 source_ids 变更仍拒绝。 |
| 聚焦测试 | 41/41 通过，含旧 r02–r06 及新 r07 Markdown 字节兼容、精确三目标门、ZIP source_ids 仅可追加且顺序固定、非计划 ID 集拒绝。 |
| 不变式 | 763 当前 ID、93 active / 658 review / 12 deprecated、99 `review_other`、80 internal 向量发布与 13 confidential local-only 不变。三新版仍 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`；本批只改刷新脚本、测试并新建 r07 双文件及本收据，未写正式 KB、源文件、资产/全局索引、数据库、向量、Provider、Portable、Live 或 Current。 |

后续批次以 **r07** 为最新派生导航，仍以实际四索引、目录和 SOURCE 真字节为写入前态。r07 的生成日不刷新知识的 `last_verified_at`，不证明 ZIP 作者或材料再使用权。仍未核定的医疗科普、广告和素材授权保持 hold。

<!-- PAISHU_META created_at=2026-09-25T22:42:00+08:00 updated_at=2026-09-25T22:42:00+08:00 last_verified_at=2026-09-25T22:42:00+08:00 authority_scope=project-governance-receipt source_hash=sha256:0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207 freshness_status=current supersedes=none superseded_by=none -->
