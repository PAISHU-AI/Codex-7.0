# A1 计划｜五份工作流的全库处置台账 r08 派生刷新

- 冻结时间：2026-09-25 23:28（Asia/Shanghai）；负责人 PAISHU；依据 [Batch38 修订收据](AI_SELF_MEDIA_FIVE_ID_REVIEW_REVISION_RECEIPT__20260925.md)。只新增 `FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json/.md`，修改专用刷新脚本中精确五 ID 的限制门，并更新全库控制页；r07、正式知识、SOURCE、四索引、目录、数据库、向量、Provider、Portable、Live、Current 均只读。
- 绑定旧 r07 JSON 真 SHA `0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207`、MD 真 SHA `b14fe210d70992bd9fac7fe796f25b10482888c3b13019ec13ee00131bef3465`、规范 digest `sha256:e330ad8a83e9dc233b1c0c55d32c03f75284da97f0ab527b99225a95dad61143`。现时目录 JSON 真 SHA `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`，刷新脚本前态 SHA `e0e87ae6926536193e478b684b9941bc3c347a51e43ea7a5bfe2ee0bd9f6af86`。r08 两目标目前 ABSENT；若跨业务日或任何前态漂移，须重冻计划。

精确允许的当前 ID：`KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A`、`KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5`、`KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872`、`KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F`、`KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45`。仅允许五条记录的 `current_document_path`、`current_document_sha256`、`source_ids` 变化，以及信息搜集/爆款拆解两条 `source_ref` 由已登记图片修正为已登记原 MD。其余 758 条 current 逐字段、全部 853 来源对象、13 confidential 本地保留、80 向量发布清单均须一致；状态 93 active / 658 review / 12 deprecated 与风险分类不变。

刷新脚本必须增加且仅增加 `BATCH38_FIVE_TARGETS`、r07 digest、五组旧/新路径和真 SHA、五 ZIP 真 SHA、两主来源映射的严格 gate；不得放开通用目标数或旧批次。先 dry-run，核验精确变化，再 apply 创建 r08 双文件并运行 `--verify-existing`；G10 0 Finding、Markdown-first 0 error、来源字节和控制页引用验收后才完成。失败时不覆盖 r07；已经创建的 r08 如有问题只能按精确文件级回退并保留外部证据，不能扩大写集。

<!-- PAISHU_META created_at=2026-09-25T23:28:00+08:00 updated_at=2026-09-25T23:28:00+08:00 last_verified_at=2026-09-25T23:28:00+08:00 authority_scope=project-governance-plan source_hash=sha256:0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207 freshness_status=current supersedes=none superseded_by=none -->
