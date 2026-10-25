# 五份独立政策卡正式入库预检（未执行）

- 预检时间：2026-09-26 13:28（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 性质：`candidate_preflight`；`mutation_authority=false`；`formal_landing=false`。本记录不分配正式编号、不登记 SOURCE、不激活知识、不授权向量或 Provider。
- 上游：[独立主题分流](HEALTH_POLICY_FIVE_SPLIT_ROUTING_DECISION__20260926.md)、[五份候选及实算 SHA](health-policy-five-independent-prepublication/README.md)、[第五卡补证](HEALTH_POLICY_DRUG_SHARE_TARGET_PRIMARY_RECOVERY__20260926.md)。旧五份整篇报告保持各自 `review` ID；已失效的同 ID、22 目标切换计划不能复用。

## 语义身份与空位

当前全局目录有 763 个当前 ID，其中 `KB-81-` 两个，均为电商合规主题。对目录标题和标签的定点检索没有找到与下表**相同窄范围**的正式政策卡；“未命中”不是全文语义穷尽。下表的五个 ID 和资产路径仅是**拟用候选**：本机当前 `catalog.json` 不含这些完整 ID，五个目录均不存在；它们既未登记，也不构成不可复用的已分配号位。

| 候选主题 | 拟用稳定 ID（未分配） | 拟用资产目录名 | 关联旧报告，仅供纠错关系 |
| --- | --- | --- | --- |
| Portland 市私人实体在公共场所使用人脸识别的条例范围与例外 | `KB-81-PORTLAND-FRT-PUBLIC-PLACE-EXCEPTIONS` | `portland-facial-recognition-ordinance` | `KB-71-HEALTH-REPORT-074FD6402746` |
| 国家基本药物目录 2026 版通知的版次与施行日 | `KB-81-CN-ESSENTIAL-MEDICINES-2026-EFFECTIVE` | `cn-essential-medicines-directory-2026` | `KB-71-HEALTH-REPORT-775C81CD57D6` |
| 上海十二五“9073”养老格局的地方历史范围 | `KB-81-SH-9073-12TH-PLAN-HISTORICAL` | `shanghai-9073-12th-plan` | `KB-71-HEALTH-REPORT-DCB9B5017419` |
| 食品工业十二五营养保健食品的 2015 年产值目标 | `KB-81-CN-FOOD-12TH-PLAN-OUTPUT-TARGET` | `cn-food-industry-12th-plan-output` | `KB-71-HEALTH-REPORT-F396C4ADFBDA` |
| 2017 年前四批试点城市公立医院药占比总体目标 | `KB-81-CN-PUBLIC-HOSPITAL-DRUG-SHARE-2017-TARGET` | `cn-public-hospital-drug-share-2017` | `KB-71-HEALTH-REPORT-F493DE88FB31` |

五个拟用目录的共同父目录为 `knowledge-retrieval/80-政策风险权利与敏感边界/81-政策法规与平台规则/`。语义类目为 `81`；`jd_entry` 仍为 `null`。现有 81 类两个正式 ID 的全局语义映射也未给 `jd_entry`，历史 91 项 Phase 0 台账不是现时号位注册表；不得凭搜索无命中自动占用 `81.01`—`81.05`。

## 来源与可发布边界

每卡必须在**自己的** `00_知识源文件_SOURCE/` 新建有界网页 URL 引用或原件批次，保留原文件名，并对实际落盘字节计算 SHA-256；当前独立候选包没有登记 SOURCE 文件或 `source_id`。不可把旧证券/项目报告的转写 SOURCE 当成新政府网页，也不可把候选正文自引为来源。五卡只计划 `review/pending_review/internal`、`owner=PAISHU`、`last_verified_at=null`；正式卡若不能完成来源身份和逐句定位，应继续停在候选。

特别复核点：基药卡草稿称“中国政府网可读”，而早期[来源权利记录](HEALTH_POLICY_FIVE_SOURCE_RIGHTS_SCOPE__20260926.md)记该站直读 403、只读取地方政府转载；正式 SOURCE 须锁定**本次实际读取**的页面和身份，不混称中央原发。药占比卡以 2017 年中国政府网可读工作任务为目标口径来源；旧候选所指国家医保局 2019 答复不能冒充已读新来源，31% 实绩和现行规则继续排除。五卡均只保留自行写的短事实，不复制官方页面或旧商业报告全文；网页可见不等于全文再版、公开发布或 Provider 外送许可。

## 本机前态与事务能力缺口

以下是真实字节的预检前态，供后续重新冻结时复核，**不是长期有效的执行授权**：

| 目标/依据 | SHA-256 |
| --- | --- |
| 根 `.paishu-knowledge-root.json` | `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413` |
| 全局 `catalog.json` | `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f` |
| 全局 `KNOWLEDGE_INDEX.md` | `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf` |
| 全局 `SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` |
| 全局 `VERSION_INDEX.md` | `acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53` |
| 全局 `TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` |
| r08 当前处置台账 JSON | `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` |

当前全局目录生成器 `scripts/build_markdown_first_global_catalog.py` 只接受一个**尚不存在**的输出目录，不能直接原子更新现有全局目录；原 `refresh_health_policy_five_ledger.py` 绑定旧五 ID 的同题修订，不适用于这五个新 ID。后继事务需要先做可测试的**新 ID 增量目录/台账方案**，同时更新每个新资产四索引和全局 `ASSET_INDEX`、四索引、`REVIEW_QUEUE`、`catalog.json`。根 marker 的现有元数据 glob 已覆盖新 `10_知识文档_KB/**/*.md`；没有证据表明新卡需要改 marker。不能先落五卡再留下旧全局目录和 r08 不对账。

若最终决定每卡独立注册一个 SOURCE 与一个 `review` 当前 MD，且其余内容不变，**条件性预期**是：资产 80→85、当前 ID 763→768、review 658→663、active 93 不变、deprecated 12 不变、SOURCE 853→858、正式 MD 782→787、资产索引 320→340、活动向量 80 不变。这些不是已经发生的计数。

下一门：逐卡固定权利/敏感级别和真实 SOURCE 字节与页/条定位；正式分配五个稳定 ID、JD 条目及 source_id；开发并测试新 ID 的全局目录/台账原子事务与失败恢复；随后重新计算**完整创建/修改目标**的即时前态及可恢复备份，取得与目标和环境绑定的授权及平台许可，再执行整组验收。当前没有正式写入、删除、外送或激活。

<!-- PAISHU_META created_at=2026-09-26T13:28:04+08:00 updated_at=2026-09-26T13:28:04+08:00 last_verified_at=2026-09-26T13:28:04+08:00 authority_scope=project-governance-candidate source_hash=sha256:c0b5e2a07fb88c81569d08d0e87689685796f6115b0a7e36f663086e93185c0b freshness_status=intake-candidate supersedes=none superseded_by=none -->
