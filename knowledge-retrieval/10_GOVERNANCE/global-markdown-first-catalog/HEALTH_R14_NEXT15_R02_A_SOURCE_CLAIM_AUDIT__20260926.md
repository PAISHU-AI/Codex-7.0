# 健康 559 r14→r15 A 组：五项来源与代表主张有界核验

核验时间：2026-09-26（Asia/Shanghai）。Owner：PAISHU；执行：CIO A 组；`mutation_authority=false`。**唯一有效选择**为 `HEALTH_R14_NEXT15_SELECTION__r03__20260926.md`，实算 SHA-256 `959c6398b1d95c43dd512af7bc695b20937991eecdc44c957cd834e0a42d8d5a`；r02 与更早选择均为历史失效稿。本报告绑定 r14 JSON `HEALTH_559_EVIDENCE_COVERAGE__r14__20260926.json`，实算 SHA-256 `1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d`。仅覆盖 A01–A05 五个完整 knowledge_id；未改正式知识或登记 SOURCE。

## 核验方法与共通限制

- 逐项读取正式 MD 的来源卡、转写正文与代表原句；对当前磁盘上的正式 MD、登记 `SRC-*` 转写文件重新计算 SHA-256，五组均与 r14 `records[].sha256`、`source_links[].sha256` 相同。下表给出完整相对路径、编号和指纹，供机器复核。
- 所有五项历史原 PDF 均在正式 MD 来源卡中记为已删除；当下登记的 SOURCE 是**转写 MD**，不是原 PDF。历史 PDF 卡片上的指纹来自历史记录，本轮没有原始字节可重算；不能据此认定 PDF 当前存在、同版、页数、图表或 OCR 正确。原转写记载的页数仅为历史转换记录，不是本轮 PDF 实测。外部在线 PDF 若仅在网页阅读器读取，不报告未下载文件的 SHA。
- 仅以实际读取的一方正文或发行者自述作为定点证据。机构对自己发表的文章、报告或定义可证明“该机构如此陈述”，不自动证明营销效果、产品功效、投资回报。高影响医学、金融、法律命题均不标 `usable`。下述 `supported` 只限明确的窄命题，`qualified` 保留时间/归因/专业复核条件；`insufficient` 的 `confidence=not_assessed`、`use_policy=hold`。
- 五项当前均为 `review/internal`，`last_verified_at=null`；未做全文当前适用性核验，未取得外部重发、商业复用、投流/销售使用的授权，也未取得 PAISHU 正式接受。代表主张抽核不是全文激活依据。

| 项 | 完整 knowledge_id | 正式 MD（`knowledge-retrieval/` 下相对路径；实算 SHA-256） | 登记 SOURCE（仓库根相对路径；实算 SHA-256） |
| --- | --- | --- | --- |
| A01 | `KB-71-HEALTH-REPORT-24E59CF38171` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/功能性新消费食饮增长方法论-微播易-2021-7-140页-1-24e59cf38171-028e750aaa96__20260917.md` / `38548bcedbbfe29bc2db31a3dede3dd9c5976034aff8b10ca8cabda8ec71ad4d` | `SRC-20260917-001-0207`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/功能性新消费食饮增长方法论-微播易-2021-7-140页-1-24e59cf38171.md` / `d14abd80388fbf8035c3bfa3fdd1a57b4b516f060d159664d0f2b0c69797f032` |
| A02 | `KB-71-HEALTH-REPORT-2A74EC676207` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/行业-化妆品行业深度-功效护肤掀热潮-18页-2a74ec676207-4270839dea26__20260917.md` / `0acc6c4436d359e4c0dac20d7fd5d50de0414d139bc28b91153415302e57e2f9` | `SRC-20260917-001-0445`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/行业-化妆品行业深度-功效护肤掀热潮-18页-2a74ec676207.md` / `4f78d4db7021f5ff7b87089f29b9bb67f0bed0e30d017bbae3ad83baff6e0299` |
| A03 | `KB-71-HEALTH-REPORT-42E095FC8724` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2017保健品行业薪酬调查报告-42e095fc8724-756750cc75aa__20260917.md` / `bd92ea8ec7e9e993751b3781b347ec327a00fe9d011bdda4c72bd7b37f430386` | `SRC-20260917-001-0015`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2017保健品行业薪酬调查报告-42e095fc8724.md` / `a19f7870cb74ac4a4dd6a1e85e9e6c8030a4313da6cad7e160757c7ec37bd424` |
| A04 | `KB-71-HEALTH-REPORT-7769DE9099A0` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国医药保健行业市场研究2012-7769de9099a0-786943e69c16__20260917.md` / `c954dc28d24c60a17191382ca068a077d615b4b9aa50012e9eadc8fdc5929d3d` | `SRC-20260917-001-0110`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国医药保健行业市场研究2012-7769de9099a0.md` / `2775876c284b782f08fc89957a231c781cedc8b6a39cebed3ef04b8976750f0e` |
| A05 | `KB-71-HEALTH-REPORT-D579DF700953` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/大健康-风口正劲-营养保健品行业迎风起势-1-d579df700953-13404c6ba85f__20260917.md` / `e8bbb12deee7cc04e9f5e0ae1a4f8c3e349d5956903ae249f3a22c529cc1ffcb` | `SRC-20260917-001-0343`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/大健康-风口正劲-营养保健品行业迎风起势-1-d579df700953.md` / `a2501566c26be13ef9f90cecbd4e2d32936242792248469003a1ea22c7f04195` |

## 逐项主张与证据

### A01：微播易 2021 功能性食饮营销方法论

- **C-A01-1（历史归因事实）**：转写第 3 页附近目录（正式 MD 147–156 行）及第 47 页附近 `SICAS` 段落（1603–1652 行）显示其内容是食饮社媒营销框架。微播易署名的[企业文章](https://www.digitaling.com/articles/533742.html)实际正文 187–190 行明确称该方法论讨论市场、画像、触媒、媒介与品牌效果，并提出 SICAS 逻辑；作者档案 264–267 行标为“微播易”。`verdict=supported; confidence=medium; use_policy=qualified`，只支持**2021 年微播易提出过该营销框架**，不证明营销方案现在有效、转化率或食品功能效果。
- **C-A01-2（消费行为泛化）**：转写 775–782 行称“超过四成”用户直播/视频电商购买频率增加、“超五成”会复购，并据此推断投放迁移。企业文章未给这两项样本、分母和问卷原始表；第三方流传 PDF 的 139/140/141 页标示也互异。本轮未取回微播易发行的同版 PDF，未复核图表。`verdict=insufficient; confidence=not_assessed; use_policy=hold`；不能当 2026 消费或平台预算事实。
- **版次与权利**：作者文章可确证方法论存在及机构自述，**不能确证当前登记 141 页转写与外部 140 页/139 页下载物同版**。数英正文 221–228 行存在转载/授权限制的页面提示；源文件卡又将商业重发、外部分发权标为未核。保留 `review`，公开引用或商业复用须单独获权利依据。

### A02：招商证券 2019 功效护肤报告

- **C-A02-1（报告身份/时点）**：正式 MD 119–145 行为“2019 年 11 月 25 日／化妆品行业深度（二）”。实际打开[招商证券署名的外部分发 PDF](https://pdf.dfcfw.com/pdf/H301_AP201911261371156819_1.pdf)，在线阅读器标示 18 页；封面第 1 页同题、同日期、作者及招商证券邮箱，正文目录相应。`verdict=supported; confidence=medium; use_policy=qualified`，限“这个可读分发本是一份 2019 年署名招商证券的 18 页研究报告”。因 PDF 不在发行者受控域，且历史原 PDF 已缺失，**未确认原件字节一致、亦未实测下载物 SHA**；不能把 18 页与登记转写自动认定同版。
- **C-A02-2（产品功效/投资延伸）**：转写 697–704 行把成分与“显著”功效、销量并叙，在线分发本第 1 页也为 2019 分析师判断。报告没有提供逐产品的当前注册/备案功效评价证据，本轮亦未核临床结果或当前企业基本面。`verdict=insufficient; confidence=not_assessed; use_policy=hold`，不得转为产品治疗/功效保证或 2026 投资建议。
- **反证/现行边界**：实际读取[市场监管总局《化妆品监督管理条例》](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_9f8b70e79a2242df96c6c290a0ac425b.html)第 6 条与第 22 条，明确注册/备案人负责功效宣称且应有科学依据；这不是对 2019 报告整体“反证”，但阻止直接把报告中的原料层营销判断当产品级功效。原报告再用权利未核，保持 `review`。

### A03：2017 保健品行业薪酬调查

- **C-A03-1（数字/口径）**：转写第 6 页（正式 MD 253–270 行）写“薪酬口径：年度总现金”，后续图表 OCR 中数字与栏位错位；第 4 页样本企业规模图（203–220 行）同样缺完整图例。未取得 2017 同版报告或可验证的样本、岗位、地域、分位数原表。`verdict=insufficient; confidence=not_assessed; use_policy=hold`；不可从该转写抽一个薪资数当全国或现时工资基准。
- **身份和权利**：转写封面 125–129 行见 `XINCHOU.CN`、薪酬网数据部与“非经授权，严禁抄袭转载”。实际读取的[薪酬网产品/方法说明](https://www.xinchou.org/SalaryReport) 108–132 行把其报告定位为样本参考、承认自发回应偏差，并区分月度经常性薪资；这可核机构的**当前方法口径限制**，不能倒推 2017 这份报告的作者、样本、数字或再用许可。`first_party_same_version=not_established`；明确版权限制和本地源卡 `commercial_republication_rights=unverified`，仅内部保留审阅。

### A04：2012 中国医药保健市场研究

- **C-A04-1（2011 年医院数）**：转写第 8 页（正式 MD 393–400 行）称 2011 年底医院约 22,000 家，图 8 标 21,979。实际读取国家统计局[《中国统计年鉴 2012》“医疗卫生机构”表](https://www.stats.gov.cn/sj/ndsj/2012/html/V2101C.HTM)第 30 行，2011 年全国医院 `21979`，2010 年 `20918`。`verdict=supported; confidence=high; use_policy=qualified`，仅作**2011 年中国医院统计口径**使用，不能表述为 2026 现值或“医药保健品市场规模”。
- **C-A04-2（2011 医保覆盖）**：转写第 15 页（正式 MD 680–682 行）称三项基本医保覆盖超过人口 95%。实际读取中国政府网[2012-09-17 卫生部部长发布会记录](https://www.gov.cn/zxft/ft232/content_2226517.htm)第 15 行，同样写 2011 年参保超过 13 亿、覆盖率 95% 以上。`verdict=supported; confidence=high; use_policy=qualified`，限该历史时点、三项制度合并口径，不证明任何现行参保率。
- **身份/权利**：转写封面 123–127 行见 `Emerging Markets Direct`、英文 `Pharmaceuticals & Health Care 2H 2012`；发行方同版全文、许可条款及历史 PDF 均未取得。两个**底层政府统计**可定点核实，不等于原商业报告 35 页所有图文已核或具再发行权。保持 `review`。

### A05：天风证券 2018 营养保健品研究

- **C-A05-1（食品/药品边界）**：转写第 6 页（正式 MD 326–332 行）称保健食品面向特定人群，非治疗疾病。实际读取市场监管总局[“什么是保健食品？”](https://www.samr.gov.cn/tssps/kpxc/bjsp/art/2023/art_83ce7fb52658485a95ac6ee8d944b45b.html)第 2 行及[保健食品广告审查规则](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_4ca076ac0eeb4a9e9204e0cee26e359b.html)第 36–38 行，均支持**保健食品不能宣称治疗疾病或代替药物**。`verdict=supported; confidence=high; use_policy=qualified`，限法规/定义层面的原则；具体产品可宣称功能须查现时注册/备案与广告审查，非由本报告决定。
- **C-A05-2（市场/预测）**：转写封面 126–135 行署“2018 年 05 月 03 日”，引 Euromonitor 的“2017 年 2376 亿元、全球第二”，后接行业机会与评级。实际可读的[2018 年媒体研报摘录](https://news.sina.com.cn/o/2018-05-06/doc-ifyuwqfa7266800.shtml)第 130–132 行确证天风证券曾被如此引用，但为二次概述，**未读取 Euromonitor 2017 数据定义、原表与发行者同版全文**。`verdict=insufficient; confidence=not_assessed; use_policy=hold`；2018 证券评级/未来增长预测不能冒作 2026 事实或投资意见。
- **版次和权利**：现存转写第 1 页 OCR 混排严重；媒体同题不等于原 PDF 字节或版次。历史原 PDF 缺失，未从天风受控来源取得该报告；外部分发、商业二次利用授权未核。保持 `review/internal`。

## 综合处置与下一门禁

本轮有四个**窄范围代表主张**获得可实际阅读的一方正文支持：A01 的机构自述、A04 的两个 2011 官方统计、A05 的保健食品法规边界；A02 另核实在线分发本的报告身份/18 页信息。没有任何一项取得“历史原 PDF 真实字节＝现外部 PDF”“发行者同版完整 PDF”“商业再用许可”“全文 2026 适用性”“Owner 接受”五门齐全结果。A03 OCR 数表、A01 消费者比例、A02 产品功效、A05 Euromonitor 市场数均保持 `insufficient/hold`。本报告不推荐激活、向量发布、外部分发、删除或替代正式原文；可由 CIO 把上述**局部证据**以相同限定语并入 r15 审计台账，正式状态继续 `review`。

### r15 机器汇总（`true` 仅代表完成该项局部检查，不代表全文通过或获得许可）

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | identity / claim / rights 定位（本报告行） |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-24E59CF38171` | `true`（微播易自述 SICAS） | `null` | `true`（转载限制和授权未核） | A01 段 24–26 行 |
| `KB-71-HEALTH-REPORT-2A74EC676207` | `true`（仅报告身份/日期，不含产品功效） | `null` | `true`（再用权未核） | A02 段 30–32 行 |
| `KB-71-HEALTH-REPORT-42E095FC8724` | `null`（现行机构方法不核 2017 数表） | `null` | `true`（原转写载明禁止擅自转载） | A03 段 36–37 行 |
| `KB-71-HEALTH-REPORT-7769DE9099A0` | `true`（2011 年官方统计两项） | `null` | `true`（商业报告再发行权未核） | A04 段 41–43 行 |
| `KB-71-HEALTH-REPORT-D579DF700953` | `true`（仅保健食品法规边界） | `null` | `true`（证券研报再用权未核） | A05 段 47–49 行 |

<!-- PAISHU_META created_at=2026-09-26T22:48:49+08:00 updated_at=2026-09-26T22:53:00+08:00 last_verified_at=2026-09-26T22:53:00+08:00 authority_scope=project source_hash=sha256:1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d freshness_status=blocked-review supersedes=none superseded_by=none -->
