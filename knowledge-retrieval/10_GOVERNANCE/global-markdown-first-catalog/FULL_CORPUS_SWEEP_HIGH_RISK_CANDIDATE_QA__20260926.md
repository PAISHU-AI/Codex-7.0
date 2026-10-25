# 658 review 全量 sweep：高风险正式处置候选窄 QA（2026-09-26）

## 结论与证据边界

本报告为独立只读 QA，不是 658 项事实审核、正式处置计划或授权。输入 `FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；r07 JSON `d789d1fa2aa273ebd34faddaa1c202c4d2791f475454fe71025baf13d0a03b55` 只作前态；`FORMAT_TEMPORAL_FULL_REVIEW__r02__20260926.json` 实算 `ddedcb7b070c55f1dc950ee88d31a2e8f89067a5ec4416a929c974cedd211e65` 只证明 658 外层格式/时效分流。r08 为 763 当前 ID：658 review、其中健康 PDF mismatch 8、访问冲突 1、第三方资料社群插页标记 74、review_other 中 public 1。**格式通过、时间语义初筛、转写相似或新 PDF 同题都不构成新的代表主张审核或版权许可。**

本轮只读 r08/r07/r02、`catalog.json`、专项审计和下表对象的路径／当前哈希及必要外层元数据；对 25 份 confidential 未读正文，不外送私密数据，不写 A/B 分区、最终 sweep、正式知识、SOURCE、索引、状态、向量或 Provider。未额外联网；下列一方 URL 均来自已存在的专项实读记录，不将其冒称为本轮重新打开。表内路径可用 r08 `current_document_path` 与 catalog 中同 asset 的 `source_id→relative_path` 精确重建；哈希是**本轮逐文件再算**，不是照抄 r08。

## 1. 先处理的真实权限候选：签到表 1 ID

| 完整 ID 与当前真 SHA-256 | 登记 SOURCE 真 SHA-256 | QA 判定 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-78828578DD37`；MD `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | `SRC-20260917-001-0118`，SOURCE MD `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1` | SOURCE frontmatter L13–15、L40–42 明示 `access_tier: restricted`、`phone_pattern_detected`、`vector_eligibility: blocked_sensitive_source`；正式 MD 外层 L7–23 却是 `review/pending_review/internal` 且 `internal` 标签。r08 `source_access_mismatch=true`。不读名单正文或号码。 |

此项是**收紧访问元数据**的候选，而非内容激活、分享或删除。既有 [`ACCESS_TIER_MISMATCH_PLAN_R02.md`](phase7-health-source-reconciliation/ACCESS_TIER_MISMATCH_PLAN_R02.md) 冻结单 ID 六写目标及 A2 精确授权边界，状态 `waiting_exact_authorization`；本轮对其前置再算发现 6 项中至少 3 项已漂移：资产 SOURCE_INDEX 当前 `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`（计划 `fc01d5df...`）、全局 SOURCE_INDEX 当前 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`（计划 `4bbb5cf9...`）、全局 catalog 当前 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`（计划 `aeabf65a...`）。正式 MD/SOURCE 字节仍匹配计划；资产/全局 TAG_INDEX 本轮分别为 `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` / `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。因此旧 R02 **不可执行**。下一步由知识 Owner 重冻六目标及零变更哨兵、核源敏感与访问权限政策，并取得明确目标/环境/A2 与平台权限后才可作本地 restricted 一致化；保持 SOURCE 字节、正文和 80 条活动向量不变。未获上述条件时 `hold`，严禁将签到表送默认 internal 检索。

## 2. `review_health_pdf_mismatch` 八 ID：有一方恢复，不等于旧版可替换

以下 MD 均为 `review/pending_review/internal`。旧 SOURCE MD 与后增登记 PDF 同时列出；本表每一哈希均为 64 位真值，SOURCE ID 和路径由 catalog 可复核。已登记 5 个 PDF 的首页身份、页数和不同旧指纹详见 [`FIVE_PDF_PILOT.md`](phase7-health-source-reconciliation/FIVE_PDF_PILOT.md)，不能从标题相似就改正式主来源。

| 完整知识 ID／当前 MD SHA-256 | 登记 SOURCE ID：当前 SHA-256 | 现有一方/权利证据与处置 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-4798E4272FF3`／`1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f` | `SRC-20260917-001-0359`: `06c4ad4d9a6da7436192a5da1cf92cbecf3d7e09f3ba1384ca0f93a07a2da499`；`SRC-20260922-005` PDF: `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 太保／社科院白皮书家族；[B 组审计](HEALTH_13_B_FIRST_PARTY_AUDIT__20260926.md) 已读太保[官方发布页](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml) 与[PDF](https://www.cpic.com.cn/upload/pdf/bxzx/jmylghh.pdf)；联合发布事实可窄用。登记 PDF 与同 URL 后取 75 页 PDF **真字节不同**，旧用户 76 页版又缺，三版关系和外部分发许可未证；`hold`。另属 74 插页组。 |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4`／`ef439b85eb60e213c2aa878a7670cac3d47b2a25b789ca735dd9992b1ae42072` | `SRC-20260917-001-0358`: `2045166ec315e19dbd1d5cbd4e690a0b19c9e487fff7a165015d9166d0b50758`；`SRC-20260922-005` PDF: `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 同太保白皮书家族；与上一卡转写逐行相同，但两 ID 是否合并／保留需要 Owner 裁定，社群插页及 PDF 版本、保单宣传与版权均 `hold`。不能自动去重或删卡。 |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF`／`55cc65cdeceb98940a6fabe0f15b391c14677fbb9e80b62fd7680859fa31020f` | `SRC-20260917-001-0360`: `8651cbf2cb6782e5bb2398b63639a814da2c4ba4e254dffc33fe05d15caf3195`；`SRC-20260922-005` PDF: `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 同家族第三份，与前两份规范化文本相似度约 .9988（试点证据），非同字节或同授权；逐页/图表/版权/去重决策 `hold`。 |
| `KB-71-HEALTH-REPORT-55300EC7432F`／`5e377aec53c3be898e476efe443f2c7fb92c0caf11fed4cdb2e6117be597d1dd` | `SRC-20260917-001-0236`: `b8a0e45443817f84105cdac58d93fe50a7795f5215e1f74b5529ea0214bf6ffc`；`SRC-20260922-006` PDF: `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5` | IBM 商业价值研究院 23 页新登记 PDF 封面身份已核；旧转写原 PDF 指纹不同，未见代表医疗/产业主张与新 PDF 图表逐页对照或版权许可，`hold`。 |
| `KB-71-HEALTH-REPORT-74E0B9706D57`／`302a4979759737679badc921b9c58a0fa525aaa5e39402f5908c740d6eaaf0f4` | `SRC-20260917-001-0237`: `6e058a86b40295acee810a9f2d1717fb1cbd0fde15fa1fd9aec03cdb3c80ede5`；`SRC-20260922-006` PDF: `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5` | IBM 同家族第二卡，转写与上一卡逐行相同；原 PDF 及两知识 ID 的正式去重关系未裁定，`hold`。 |
| `KB-71-HEALTH-REPORT-52E9AECF754E`／`dc5077ea51ec54673082ceaa1697f5e0d3ddf4b8e19fb4b34201f52c57de0360` | `SRC-20260917-001-0020`: `96c801c9aa5155a4e8425d56f94f9de4e6c64995c6cb2ff108ddb83e44718c1d`；`SRC-20260922-002` PDF: `635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd` | [C 组一方审计](HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md) 已读 FAO [2017 非洲报告](https://www.fao.org/3/i7967e/i7967e.pdf)历史特定三地粮食不安全估计；仅 `qualified`，新官方 PDF 非旧 PDF 同字节，FAO 非商业署名／翻译／商业再用条款须单核。全文/现况 `hold`。 |
| `KB-71-HEALTH-REPORT-DF9B7602C349`／`b07601fca8c176f3845528f4e5e9399209f8cbd1eebc861923cd8256a94f093e` | `SRC-20260917-001-0019`: `b54840efdb2afa88ef7457db4f6a69919e7a82e9b1a6dae2e52a3e4ab4416306`；`SRC-20260922-003` PDF: `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836` | [A 组一方审计](HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md) 已读 FAO [2017 欧洲中亚报告](https://www.fao.org/3/i8194e/i8194e.pdf)历史四类营养负担框架；仅 `qualified`，旧版同字节未证，2026 各国指标须新版表；许可/翻译和传播边界待定。 |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4`／`8bf195a1305ad5681dc6dbf7e217a467ee92dec96672d2e55320b70560793bda` | `SRC-20260917-001-0434`: `908995000932e44affd32966afd5eddd1a720f1cb4fbca32986316d158b46adc`；`SRC-20260922-004` PDF: `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa` | [A 组一方审计](HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md) 已读 WCRF/AICR [2018 第三次专家摘要](https://www.wcrf.org/wp-content/uploads/2021/02/Summary-of-Third-Expert-Report-2018.pdf)：仅序言所述群体风险观点 `qualified`，个人保证式癌症风险主张已 `exclude`。旧版页码未映射；医学适用性和图表/长文再用许可未得。 |

上述 8 中只有**窄历史主张的引用资格**被既有审计支持，不是整卡可 `active`。若将这些对象转成正式整改包，下一段必须先由知识 Owner 逐 ID 冻结旧 MD 与全部 SOURCE SHA、历史／新版本映射（页数、图、日期和权利）、代表主张与现行适用性，确定重复 ID 的保留/合并策略；未经许可不得删除旧证据、覆盖新 PDF 或传播完整图表。后续写入的新 MD 版本与四索引/目录有独立预哈希、A2 和平台权限门；当前尚无可直接执行的整批 mutation。

## 3. 第三方插页 74：可分流、不可批量“去广告即激活”

[`THIRD_PARTY_INSERT_GATE.md`](phase7-health-source-reconciliation/THIRD_PARTY_INSERT_GATE.md) 把当前 74 个标记拆为 72 个旧 PDF 缺失派生转写 + 上表太保 `4798E4272FF3`／`D2FCDB5630B4` 两个 PDF 指纹 mismatch。72 又分成 15 个“去页后与一份无广告转写同规范化文本”、7 个“只有广告转写间同文”、50 个“无同文候选”；这些是**字符串/页标记分流**，不是 74 份已完成来源/权利审核。新下载站水印门为 8 个，和 74 交集仅 1，不宜直接相加；正则也不覆盖纯图片/错字插页。

可执行候选最多是“从某一发行方 PDF 和对应权限出发，建立排除广告页的**新版本**，旧 SOURCE 字节及历史指纹保留，再做页码、OCR、图表、作者和许可对照”。这需要每个被选完整 ID、正式 MD/SOURCE/一方 PDF 的当前真 SHA、目标新版本路径和四索引前置、Owner 逐页确认、源权利与敏感检查、备份/可恢复性证据、A2 与平台权限；现有 74 组总体计数不满足这些条件，批量删第 2 页或自动提升 `active` 均应 `hold`。本 QA 未宣称逐一复算 74 个 MD/SOURCE；下表和上节列名对象才是本次真哈希核对对象。

## 4. 唯一 `review_other/public` 与权利已审未得许可的恢复件

| 完整 ID／当前 MD 真 SHA-256 | SOURCE 真 SHA-256 | 为什么不能直接正式处置 |
| --- | --- | --- |
| `KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A`／`229cdb099da7fe154f9256c9741df1521ca6b1e5d4d13001ddb593456959b1b7` | `SRC-20260917-001-01`／`742b3047319ce654002fefa72aec4bb8771a6c6ed1823a6b7efdac7dc2824748` | 正式外层为 `review/pending_review/public`、`last_verified_at=null`、`source_date=null`；SOURCE 元数据标记 `personal_knowledge_asset / sensitive-review`。`public` 是现有访问标签，不是内容脱敏、来源授权或外部发布批准。未作正文逐项敏感判断；应由记忆/信息 Owner 本地闭门复核、必要时重冻降权范围，不外送 Provider。 |
| `KB-71-HEALTH-REPORT-146A899D6EF0`／`6c926479c9992a28ca49ebc1b1ccd327aa8e003f052ae14c2453d7d1422420c4` | `SRC-20260917-001-0041`／`d993b08d6af4d4641289973d6f012b1bd679ead734c8b47267e14b9be9d19aa1` | [B 组一方审计](HEALTH_13_B_FIRST_PARTY_AUDIT__20260926.md) 已读维达／AgeClub 发布页，只确认 2021 联合发布；旧单张 JPG OCR 几乎不可读且原件缺，AgeClub 页面明确需申请转载。网页不能自动补成历史 JPG 正文；获得转载许可、原图／原报告和敏感范围前 `hold`。 |

上述 public 卡的潜在访问降级是**另一权限动作**，不可顺手和签到表同事务；Owner 需先判需不需要从 public 降至 internal/restricted，以及对项目其他地方的消费影响。AgeClub、太保、IBM、FAO、WCRF 的“官网能读”“一方发布确有其事”只证发布/窄主张，不是长段复刻、图表再用、翻译、商业分发或对外知识服务许可。若许可未得，仅保留内部短摘要与来源链接，不制作对外恢复版。

## 5. 下一处置顺序（proposal-only）

1. 知识 Owner 优先重冻签到表单 ID 纠偏计划：本轮已证至少三前置漂移，先重算六目标/哨兵和审批绑定；目标为本地 `restricted` 一致化、保持正文和发布清单不变。
2. 对 8 个 PDF mismatch 按 3/2/1/1/1 家族逐组核页、版权与代表主张；先做无写候选图和 Owner 选择，再冻结明确目标与保真/备份/prehash。不得把新 PDF 当旧版同字节；不自动去重、激活、删卡或发布。
3. 74 插页仅作为风险队列，选定单 ID 后按新版本/原件权限逐项推进；唯一 public 记忆卡先本地密级审查。未取到原件许可/个人数据处理依据、Owner 决议、可恢复性和 A2/平台权限者继续 `hold`。

本 QA 的 `candidate` 只意味着“值得生成精确正式处置包”，**没有一项当前具备直接执行正式 mutation 的完备条件**。不更改 r08 或任何知识状态，也不把现有 658 格式扫描、历史调查估计和时间语义分流计作新的事实复核。
