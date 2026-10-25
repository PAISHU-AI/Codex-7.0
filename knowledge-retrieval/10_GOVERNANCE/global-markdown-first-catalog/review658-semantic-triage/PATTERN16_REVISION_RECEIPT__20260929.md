# 16 项遗留直贴复审与 8 项有限历史命题换版收据

- 业务日：2026-09-29；唯一知识库负责人：PAISHU。此收据只覆盖 16 个完整 knowledge_id，不把格式整理、局部命题核对或来源指纹相符称为整文复核通过。
- [逐项证据](REVIEW658_PATTERN16_FOLLOWUP__20260929.json)真 SHA-256 `7b48b49202d2168057a7d2d4d2d74cf5b835bc782c2b36f8c0437e1421ecaa7c`：从旧 PATTERN299 的 45 项未逐行组与当前格式 r07 的直接前缀取交集，得到 16 个仍需处理的完整 ID；8 条历史单命题候选，8 条因 OCR、敏感内容、法规时效或未经证实的指控继续 hold。已排除前轮处理的同组 ID，没有按标题相似度复用结论。
- [精确前态清单](../REVIEW658_PATTERN16_REVISION_PRESTATE__20260929.json)真 SHA-256 `0dc0033f11a778593317088736bd7cc0a8011e796187ac09af8b0519e34a8e45`：绑定 8 个目标的旧／新 MD、8 份登记 SOURCE、四个局部索引、全局目录与根标记的真实字节指纹。准备 dry-run、切换 dry-run 和 apply 均通过；仅 8 个当前版本及派生导航发生变化，`source_changed=false`、`vector_changed=false`。

## 实际落地与不变量

8 份当前正式 MD 改为 2026-09-29 的 v1.1 `review/internal` 卡，每卡只保留一条可定位到登记 SOURCE 行位、明确归因于旧报告的历史陈述及该条特有待核点。旧正式 MD、登记 SOURCE 原字节保留；`knowledge_id`、`source_ids`、`source_ref`、访问级别、状态、`last_verified_at=null` 不变。8/8 旧 MD 与 8/8 SOURCE 写后真 SHA 匹配清单，8/8 新卡元数据为 `review/internal`，新卡联系信息模式命中 0。E680 的同期预告与后续年报实际值明确分开：后者此前已在 HEALTH_559_EVIDENCE_COVERAGE r23 作窄核，不把它当作旧预告或旧券商 PDF 同版证据。

[现行全库 r24](../FULL_CORPUS_DISPOSITION_LEDGER__r24__20260929.json)真 SHA-256 `c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70`、规范摘要 `sha256:5dc76fbcc4f6678836aff1014c2727aab98b8a70dcc99fcad84cec3b00da704a`，`--verify-existing` 复算仅 8 个目标的当前路径／SHA 改变，另外 755/755 个稳定 ID 记录逐字段不变。[review 队列 r09](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json)真 SHA-256 `0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a`，658/658 当前 ID 与 r24 一致；[格式审计 r08](../REVIEW658_CORE_FORMAT_AUDIT__r08__20260929.json)真 SHA-256 `87f7d96ffdb23c591b9d637a23152ef9b102b866d1428311902f31525e7405c2`，直贴前缀 **235→227**、非前缀 **364→372**，59 项已知安全 hold 仍不读正文。累计有限历史命题卡 **264**，并非 264 篇有效性批准。

Markdown-first 验证：80 资产、853 SOURCE、1160 正式 MD 版本、320 索引、0 error；知识 Skill 闭环 `ok=true`；相关 54 项单元测试通过。在线 G10 为只读 `ok=true`、0 Finding、0 mutation、80 项现行 internal 投影同步，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。

## 未闭合边界

全库仍 **93 active / 658 review / 12 deprecated**；658 项 review 的整文来源同版、版权/再用权、隐私和现时适用性未因本批放行。剩余 227 条直贴仅是格式信号，其中有已知风险和未验收内容，不得批量压成只含题名的卡。当前第三方插页风险标记 58、SOURCE／KB 访问级别差异 1；不能借本批改密级、激活、外送、删源、重建集合或修改数据库、向量、Provider、Portable、Live、Current。若无新的同版原件、权利/隐私证据或具体的负责人决议，重复重跑当前指纹与形式检查不会关闭这些门。

<!-- PAISHU_META created_at=2026-09-29T21:12:48+08:00 updated_at=2026-09-29T21:12:48+08:00 last_verified_at=2026-09-29T21:12:48+08:00 authority_scope=project-knowledge-governance source_hash=sha256:c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70 freshness_status=current supersedes=none superseded_by=none -->
