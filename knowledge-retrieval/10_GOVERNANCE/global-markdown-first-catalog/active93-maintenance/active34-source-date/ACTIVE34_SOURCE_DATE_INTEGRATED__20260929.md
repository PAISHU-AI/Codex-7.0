# 现行 34 项 source_date 空值的来源身份批量核验 · 集成验收

## 结论与边界

截至 2026-09-29（Asia/Shanghai），按现行 r22 的完整 `knowledge_id` 与正式 MD 前言精确筛出 `status=active`、`source_date=null` 的 **34 项**：internal **23**、confidential **11**。两分区逐 ID 并集与目标集合完全一致，无重漏。按完整 ID 升序、每行一个 ID 且末尾 LF 的集合 SHA-256 为 `0fad27d7795225a01ae482fc816fbda956e2115f0813b838432a54226d4fd4ef`。

本批 **`explicit_source_date_candidate=0`、`retain_null=34`**。含年份、月份、接收时间、会话创建时间或核验时间的证据，均不能替代同版原件明示的完整成文/出版日。此处的 retain_null 只表示本批可读证据不足以安全回填，不断言原件其他位置永远无日期，更不表示 34 份知识的现实适用性已重新批准。

| 分区 | 完整 ID | 逐 ID 报告 | 本机真实 SHA-256 | 日期结论 |
| --- | ---: | --- | --- | --- |
| internal（本机原件必要局部核验） | 23 | [INTERNAL23](ACTIVE34_INTERNAL23__20260929.md) | `3ce9ac5a1a5123422f8bebb8417ef1d16937530d57414ed5a3b2edae5846243d` | 0 候选／23 保留 null |
| confidential（仅本机登记页和 ZIP 顶层元数据） | 11 | [CONFIDENTIAL11](ACTIVE34_CONFIDENTIAL11__20260929.md) | `8147752c7adc0ac3a719a9075084534b5bf9d14d8ba8f1f3b78caacf6d8a471e` | 0 候选／11 保留 null |

冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；本次写前总控页 SHA-256 `82bf2ed38368703254e949e74ba9a20ec865ab521bfadf569dd1dc70758cd1cb`；先前 93 项维护结构审计 SHA-256 `93f973bd0961a36144884f10f9d26691bdc8f11c7965319861dc0f052991616f`。本报告不是对这些前态作反向更新。

## 对账和日期判读

- internal 23/23 当前 MD 真 SHA 与 r22 一致，前言 `source_ids` 同序一致；78 次知识→来源引用对应 54 个去重登记路径，实算 SOURCE SHA 与资产局部及全局 SOURCE_INDEX、internal 级别一致。
- confidential 11/11 当前 MD 真 SHA 与 r22 一致；15 次登记来源引用的真 SHA、局部/全局 SOURCE_INDEX 与 confidential 级别一致。confidential 子报告的 11 个 ID 集合 SHA-256 为 `74aaf167bbb843ae81c8544c770e984d2ab7b82768d962972016269605a9f8dd`。没有向网络发送、复制或阅读机密消息正文与附件。
- 两组分区中的 SOURCE 引用共 93 次；这些数目是来源登记对账，不是对 93 项全库 active 的第二次结构审计，也不是整文当前有效性检查。
- WAIC 第三方整理 PDF 第 1 物理页与 FDE 研究报告 PDF 第 82 物理页分别明示 2026 年 7 月，只到月份；不能编造某一日。其他可见完整日期主要是接收、生成、采集、评测、复核、会话事件或被引资料的日期；跨组件来源没有单一、可绑定本知识版本的原件日期。
- confidential 登记 SOURCE 为本资产的引用页；其指向的原始导出 ZIP 位于 `knowledge-retrieval/00_INBOX/ai-export-20260727/source/original-export.zip`，**不在这些资产的 `00_知识源文件_SOURCE` 中**。其顶层会话 `created_at/updated_at` 不是被提炼知识的成文/出版日。引用页与 ZIP 顶层可定位不等于原消息、附件同版、权利、隐私或知识库原件归档已闭环；不能借本批宣布全库 SOURCE 层完全合规。

## 写后验收

- Markdown-first 验证器返回 `ok=true`、80 资产、853 SOURCE、1148 正式 MD 版本、320 索引、`errors=[]`。既存 58 项第三方插页标记与 1 项 review 来源权限差异依旧存在，不因本批消失。
- 知识 Skill 闭环验证 `ok=true/errors=[]`；Knowledge Base Architect 的 20 项单元测试全部通过。这些是结构/流程测试，不是原件日期、语义或在线检索质量的自动证明。
- 本批没有变更正式知识或向量，因此在线 G10、exact/hybrid/semantic 检索均 `not_run` 于本 operational Primary；由 Root 按需要做独立只读验收，不在本报告预称通过。

## 处置与下一动作

34 项的正式 `source_date` 继续为 null；`status=active`、access tier、`last_verified_at`、正式 MD、SOURCE 和四索引均保持原值。本批仅新增三份治理证据，不修改数据库、80 项向量、集合、Provider、Portable、Live 或 Current，也不作删除或外部发布。 `mutation_authority=false`。

若未来为某个 ID 回填日期，应取得其**同版原件**明确日期和页面/段落定位；多源知识须先由负责人 PAISHU 判定日期代表哪份原件与何种适用范围，再冻结该 ID 的现时前态、权利/敏感级别、正式 MD 与四索引影响，另行制定受约束的版本及投影计划。没有新证据时不为填空而重跑本批或刷新有效性。

<!-- PAISHU_META created_at=2026-09-29T14:32:22+08:00 updated_at=2026-09-29T14:32:45+08:00 last_verified_at=2026-09-29T14:32:45+08:00 authority_scope=project-knowledge-governance source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
