# 健康行业 Wave18：十八 ID 一方来源有界审计集成验收

- 验收时间：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU；CIO 信息治理主责。`mutation_authority=false`。
- 唯一执行绑定：[最终协同简报](HEALTH_WAVE18_COORDINATION_BRIEF__20260926.md)真实 SHA-256 `2d3f46906bd1bef9514bb9b6a7837a6aa3aea4993f0bff5fc4b20a63a90ebc1b`；r08 JSON 真实 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。初稿的 `60f2...`、`2dfd...`、`7fc4...` 绑定均作废；子任务在目标漂移时写入 0，最终只按本简报执行。
- 范围是 18 篇 `review/internal` 当前报告的**代表性主张与来源边界**，不是 18 篇全文、图表、版权和 2026 现时适用性的正式核准。

## 一、互斥交付与指纹

| 组 | 精确六个 ID 后缀 | 唯一分组报告的当前真 SHA-256 | 主责复验 |
| --- | --- | --- | --- |
| A | `016939282A96`、`17176CC5AAD6`、`18A7221A0DFF`、`0870C58C6512`、`0D59D4EF72CA`、`0FFA94E26288` | [A 组](HEALTH_WAVE18_A_FIRST_PARTY_AUDIT__20260926.md) · `27ab4212224e49b5df7cd1bddadf2495711912c464c00d7bb9f66d431204e68a` | 六个正式 MD 与六个登记转写 SHA 匹配；保密标记风险单列。 |
| B | `0C140EAD54BF`、`0C58B0738FF9`、`1E2CE583D6AC`、`141E0EA82D50`、`04E31FC3D018`、`08E6F14445FE` | [B 组](HEALTH_WAVE18_B_FIRST_PARTY_AUDIT__20260926.md) · `6aa695bea4cd9655a052202fccae1e6e6afc9cf6a95cfe7dcd004e5c3cb5c15d` | 六个正式 MD 与六个登记转写 SHA 匹配；新版/旧版页差及旧 OCR 功效语句分流。 |
| C | `00AF1CA81040`、`0245ECC43677`、`09B9C3E46366`、`09EB5E525EFB`、`1B2CDA94C4AA`、`15801DD886CE` | [C 组](HEALTH_WAVE18_C_FIRST_PARTY_AUDIT__20260926.md) · `4f5ec59b1f208eed86b418d5b35bcaf1d9d806072fd18bf80b66f7f43f46ad24` | 六个正式 MD 与六个登记转写 SHA 匹配；旧政策数字和预测不作现时事实。 |

主责逐文件复算结果：分组标题中的 ID 各为 6 个、并集 **18/18 唯一**、交集 0；**18/18 当前正式 MD** 真 SHA 同时匹配最终简报和 r08，**18/18 登记 SOURCE** 真 SHA 同时匹配本地与全局 SOURCE_INDEX 的资产限定路径/哈希；18/18 当前 frontmatter 均保持 `review/internal/last_verified_at=null`。每个目标恰关联一份已登记 SOURCE Markdown 转写，本批合计 18 份；18 个历史原 PDF 路径仍缺失，其历史 PDF SHA、转写页数不能冒称本轮从原 PDF 重算/实测。三份报告的 `PAISHU_META source_hash` 均绑定最终简报指纹；C 组的最初 `unknown` 已由其唯一写入者作单字段修正，表中只引用修正后真 SHA。

## 二、改变使用结论的风险与可用窄事实

| 风险面 | 本批有界结论 | 后续使用边界 |
| --- | --- | --- |
| 保密/访问级别不一致 | `17176CC5AAD6` 转写第 1802、2033 行出现“本报告是严格保密的”，正式元数据却为 `internal`。这是一项需 PAISHU 裁定的权利与敏感级别冲突；本批不擅改 tier。 | 暂按本地 `hold` 处理，不公开引用、不向 Provider 外送；先核合法持有、保密约定及适用范围。 |
| 旧文件与现可得一方文献不同版 | CBNData 2020 官网阅读器 28 页，旧转写 29 页/文件名 30 页；IBM 官网 2017 PDF 实测 20 页、SHA `c28bf8e4b2fe155b9d02cc5d6e0a7fb5fd658fb19d5ca4e003cebf1405bce0f8`，旧转写 21 页。Blackmores 向 ASX 提交的 FY2018 年报实测 132 页、SHA `494a431e1b0bacd493a7fcc895abd9cde569592b42e66f8a510c8016ad91c0b7`，却是公司财报而非旧券商研报。 | 新一方 PDF 可窄证自身内容，不替代任何缺失旧 PDF 或已登记转写；要修版需新 SOURCE 身份、权利与逐页对应。 |
| 历史事实、预测、目标、实绩混用 | 巴西养老金改革法律和 Blackmores FY2018 财务数可按其原范围核证；2017 医保目录数只属 2017 版，2025 版已另行实施；2018 社保补贴占当年收入约 22.35% 不证明未来养老金会否耗尽。券商农化需求、保健品市场规模、共享按摩椅收入及个人养老金参与效果均含旧预测。 | 仅带时间、机构、样本/平台/定义和“报告预测”标记引用被核窄事实；不得把预测或过期规则写成 2026 实绩/现行政策/投资结论。 |
| 医疗及版权 | 旧保健品 OCR 的“病体康复”功效表达无产品注册/医学证据，监管规则也不允许将保健食品写作治疗疾病；CBNData 页明示未经许可不得转载/商用，多份券商报告转写附复制限制。 | 旧功效表述 `exclude`；对外复制、商业再版及完整报告外送权利均未获本批许可，不以网页可访问代替授权。 |

逐 ID 的旧报告封面/日期、实读一方网址、PDF 页数和真实 SHA、一个代表主张的 `supported`/`partial`/`misleading`/`insufficient` 判定、`use_policy` 与缺口均在三份分组报告。部分 ID 只找得到第三方目录或发行方以外的政策/财报，已标识为线索或**支撑窄事实的另源**，没有冒充旧报告原件。18 项均继续 `review/pending_review/internal`，`last_verified_at` 未刷新，既不正式激活也不进入活动向量。

## 三、写入和下一门

- 本批实际新增文件仅 A/B/C 三份报告与本集成验收；**未**修改正式 KB、登记 SOURCE、四索引、根 marker、r08、访问级别、数据库、向量、集合、Provider、Portable、Live 或 Current。
- 本集成完成的是有界风险处置；18 篇全文逐句/图表、缺失原 PDF、版权/保密许可、同版身份、部分市场数字后验及 PAISHU 对当前适用性的正式核对仍未闭合。旧原件缺失不阻断格式审计，但也不能由新网页自动填补原版证据。
- 若对某 ID 进行正式更新，应另行绑定当时 MD/SOURCE/四索引/marker 真指纹、逐条改写范围、新来源编号及真实 SHA、权利和敏感级别、备份/平台权限与负责人复核；本记录不提供该执行授权。尤其 `17176CC5AAD6` 在上述保密冲突裁定前保持本地隔离使用。
- 格式和在线 G10 最终复验由 Root/Host 在收到本报告后执行；此处不预填其运行结果。

<!-- PAISHU_META created_at=2026-09-26T11:26:56+08:00 updated_at=2026-09-26T11:27:28+08:00 last_verified_at=2026-09-26T11:27:28+08:00 authority_scope=project-governance-evidence source_hash=sha256:2d3f46906bd1bef9514bb9b6a7837a6aa3aea4993f0bff5fc4b20a63a90ebc1b freshness_status=current supersedes=none superseded_by=none -->
