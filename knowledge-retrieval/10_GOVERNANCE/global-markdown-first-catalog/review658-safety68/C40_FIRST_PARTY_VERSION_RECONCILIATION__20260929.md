# SAFETY68 C 类 40 项：原发版本与历史 PDF 指纹分开核验

- 核验日：2026-09-29（Asia/Shanghai）；唯一知识库负责人 PAISHU；`mutation_authority=false`。本件只处理 [SAFETY68 既有 C 类](SAFETY68_INTEGRATED__20260929.md) 40 个当前 `review/internal/hold` 完整知识 ID，不改变正式知识、SOURCE、索引、密级、状态或向量。
- 前态：[全库 r24](../FULL_CORPUS_DISPOSITION_LEDGER__r24__20260929.json) 真 SHA-256 `c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70`；[review 队列 r09](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json) 真 SHA-256 `0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a`；C 类集合 40/40 唯一。Root 从当前路径实算 40/40 MD 和 40/40 登记 SOURCE 关联 SHA，与 r24/r09 一致；`KB-71-HEALTH-REPORT-66ECDED413C7` 有本机停读标记，本轮不读其正文、不外搜题名。
- 两个互斥的 20 项只读分区按 SAFETY68 C 类表的完整 ID 升序分配。搜索只使用可公开核对的题名/机构元数据，不上传本地 SOURCE 正文。首轮检索 13 项后，又对原列 `not_searched` 中 7 个有公开发布方的题名补检；最终 **20 项已做有界一方搜索、20 项未检索**。后者因专有/不明身份或本机停读保留 `not_searched`；“未找到”只指本次有界检索，不证明原发不存在。

## 三个一方 PDF：书目相符，不等于旧原件字节相同

| 完整 knowledge_id | 当前一方证据和实际页数 | 历史登记 PDF SHA-256 | 当前官网字节核查与使用边界 |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | 贝恩[2023-02-15 发布页](https://www.bain.cn/news_info.php?id=1591)及[官网 PDF](https://www.bain.cn/pdfs/202302160633191577.pdf)，PDF 经在线原文读取显示 **27 物理页**，与本地文件名题名/年份/页数相符。 | `202593fdb7b8f5d040b57840a5dc1e67b43687f6fc9ff727002aef0ba1e91e96` | 该官网 PDF 的本机字节流读取超时，**未计算其 SHA**。另一个[贝恩官网 PDF 变体](https://www.bain.cn/pdfs/202302151248597540.pdf)本机流式实算 `fb5edc22409defc4d51e2ea1a259a9eafd4f6554c0a6c40deaa34a0c9ab6ded4`，与历史指纹不同；该变体的物理页数本轮未打开核实，不冒充上一个 URL 的哈希。 |
| `KB-71-HEALTH-REPORT-9615906D404C` | [IMF 原发 PDF](https://www.imf.org/-/media/files/publications/selected-issues-papers/2025/english/sipea2025052.pdf)实见题名、2025/052 编号及 **16 物理页**。 | `9615906d404c9d5388cef46baf0bd07c8e2df66dd9c31986c8c69a259dbe4fac` | 当前原发 PDF 本机流式真 SHA `4d0c37bac374d90ab58f1385b3ab9bf0712e63dd9fb1ef0a2c355d5486fa0b3c`，**字节不相同**；不能据此断言旧转写同版或报告正文适用。 |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | [毕马威原发 PDF](https://assets.kpmg.com/content/dam/kpmg/cn/pdf/zh/2020/05/rehabilitation-medicine.pdf)实见题名、©2020 和 **48 物理页**。 | `ce2463e3f8cd8a21d7de43094e633f4294c47402c38021f977cabd004a4fcaef` | 当前原发 PDF 本机流式真 SHA `d08cddccc412905f9f89062106f8f7f59c9068bbd65a0dd597c2f0dad1e001bb`，**字节不相同**；PDF 首页明示版权所有、不得转载，不能据一方可访问推定外发或再用许可。 |

两个不同 SHA 只能证明当前官网文件与历史登记文件**不是同一字节流**，不能单凭此判断正文版本、图表或统计口径必然不同；更不能把当前官网文件覆盖、改名或替代已登记 SOURCE。贝恩第一个 URL 未得到当前字节指纹，也不推定相同或不同。三份旧 PDF 均仍是历史缺失；这轮只得到一方书目/版本线索，没有取得整文隐私、插页清除、再用权或现时适用性放行。

## 其余 37 项的有界检索状态

下列七项有**相关一方入口**，但不是旧同版原件：

| 完整 knowledge_id | 入口与不能证明的部分 |
| --- | --- |
| `KB-71-HEALTH-REPORT-31D96E6583DC` | [富达 2021 年发布页](https://www.fidelity.com.cn/retirement-zone/retirement-survey/2021-ant-fortune-china-retirement-readiness/)可读，所链 PDF 打开失败；页数、旧版关系未核。 |
| `KB-71-HEALTH-REPORT-00D0D3324467` | [美世 2021 年全球指数公告](https://www.mercer.com/ko-kr/about/newsroom/2021-global-pension-index/)是相关报告族，不是本地所记中文中国报告 72 页原件。 |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | 中信银行[2024 年年度报告入口](https://www.citicbank.com/about/investor/financialaffairs/report/2024/202504/P020250429687188601614.pdf)仅为发布线索；本轮未取得本地所记 102 页独立报告，Root 再开该 URL 失败。 |
| `KB-71-HEALTH-REPORT-785E2BC61F42` | 艾瑞[官方目录](https://report.iresearch.cn/report/202210/4083.shtml)提供题名/页数线索，报告 PDF 未成功打开；Root 再开目录也失败，不称已核物理页。 |
| `KB-71-HEALTH-REPORT-1E2CE583D6AC` | [CBNData 原发页](https://www.cbndata.com/report/2446/detail)可读，2020-10-23 同题，在线阅读器显示 **28 页**，本地历史题名写 **30 页**；这是版本/载体差异信号，不是旧 PDF 同版核验。页面限制未经许可转载或商用。 |
| `KB-71-HEALTH-REPORT-5BEC464980E2` | 艾媒[官方文章](https://www.iimedia.cn/c400/70684.html)及[报告中心](https://report.iimedia.cn/repo153-0/39048.html)列同题 2019–2020 报告、目录 **50 页**，完整 PDF 未打开；目录数字不是已核 PDF 物理页，报告中心限制复制与转载。 |
| `KB-71-HEALTH-REPORT-5C5A35E6B798` | 合作方[康宝莱发布新闻](https://www.herbalife.cn/content/index/2030)说明中国保健协会牵头/发布同题报告；协会原发 PDF 与本地所记 **58 页**未核，合作方新闻不等于协会原件。 |

以下十项 `unavailable_in_bounded_search`：`KB-71-HEALTH-REPORT-70EA714B9AA2`（NIFD 原发未定位），`KB-71-HEALTH-REPORT-A5AD6E2C30DB`（北京 ESG 官网 PDF 链接当前 404），`KB-71-HEALTH-REPORT-ADBBCB99A91B`（艾瑞原发同版未取得），`KB-71-HEALTH-REPORT-AFBEAE1117F4`（清华/腾讯原发同版未取得），`KB-71-HEALTH-REPORT-B0208DF235FF`（[清华五道口栏目](https://ciprc.pbcsf.tsinghua.edu.cn/pff50/ltcg/_yljrydzx_.htm)存在、指定期数未定位），`KB-71-HEALTH-REPORT-C382882D26FF`（[清华五道口原发条目](https://ciprc.pbcsf.tsinghua.edu.cn/pff50/info/1029/1987.htm)可读，附件受验证码阻断），`KB-71-HEALTH-REPORT-24E59CF38171`（[微播易官网报告入口](https://www.weiboyi.com/report)未见所指题名），`KB-71-HEALTH-REPORT-C66862EA3405`（头豹官网未得所指原发），`KB-71-HEALTH-REPORT-C78D94DBB70C`（亿翰/亿励盛原发未得，外站存在 2023 编制／2024 发表命名差异），`KB-71-HEALTH-REPORT-EF34AD2FBB82`（[蝉妈妈报告入口](https://www.chanmama.com/school/reportDown/99.html)仅显示 JS 页面壳，未证所指题名）。`unavailable` 不是 `refuted`；外站镜像不采为原发。

以下 20 项 `not_searched`，不把未搜索写成未找到：

- 前 20 分区其余 10 项：`KB-71-HEALTH-REPORT-04E31FC3D018`、`KB-71-HEALTH-REPORT-0C4725DEA3F4`、`KB-71-HEALTH-REPORT-476E33C299B4`、`KB-71-HEALTH-REPORT-6111ACC30972`、`KB-71-HEALTH-REPORT-66ECDED413C7`、`KB-71-HEALTH-REPORT-710BFAFB3D1B`、`KB-71-HEALTH-REPORT-74B77D7B546B`、`KB-71-HEALTH-REPORT-750383BC195C`、`KB-71-HEALTH-REPORT-83D024A7FA19`、`KB-71-HEALTH-REPORT-85B2ECAF9975`。
- 后 20 分区其余 10 项：`KB-71-HEALTH-REPORT-A5F526D85C1B`、`KB-71-HEALTH-REPORT-B2CA7032B723`、`KB-71-HEALTH-REPORT-BAA5A42AD693`、`KB-71-HEALTH-REPORT-C5EBCE44D24C`、`KB-71-HEALTH-REPORT-D478AD002ADC`、`KB-71-HEALTH-REPORT-D639DB33C8F6`、`KB-71-HEALTH-REPORT-DAB948D48A35`、`KB-71-HEALTH-REPORT-DD396731A7FD`、`KB-71-HEALTH-REPORT-F1A60040E897`、`KB-71-HEALTH-REPORT-FB564BB8307A`。

### 未检索 20 项的本地元数据分流（不等于同版核验）

2026-09-29 再按完整 ID 对上述 20 项做**索引和当前正式 MD frontmatter 的只读分类**，与已搜索的 20 项交集为零；20/20 当前 MD 真 SHA 与 r24/r09 相符。20/20 登记 SOURCE 路径存在，SOURCE_INDEX 的登记指纹与 r09 一致；本次**未读取或重算 SOURCE 正文字节**，不把索引对账说成新的原件核验。没有新增第一方同版证据，也没有重搜已处理项。

- **12 项具名券商研报**：`KB-71-HEALTH-REPORT-04E31FC3D018`、`KB-71-HEALTH-REPORT-0C4725DEA3F4`、`KB-71-HEALTH-REPORT-476E33C299B4`、`KB-71-HEALTH-REPORT-6111ACC30972`、`KB-71-HEALTH-REPORT-710BFAFB3D1B`、`KB-71-HEALTH-REPORT-750383BC195C`、`KB-71-HEALTH-REPORT-83D024A7FA19`、`KB-71-HEALTH-REPORT-85B2ECAF9975`、`KB-71-HEALTH-REPORT-A5F526D85C1B`、`KB-71-HEALTH-REPORT-BAA5A42AD693`、`KB-71-HEALTH-REPORT-DAB948D48A35`、`KB-71-HEALTH-REPORT-DD396731A7FD`。机构与题名是书目线索；公开发行、官方同版及再用许可均未证。本轮不外搜专有题名。`476E…` 已有国信专项但未得同版 PDF；`DAB948…` 的本地同底层关系不是同版；`DD396…` 已有东北证券官网入口但无可读同版原页，均不重复计新发现。
- **2 项具名商业机构**：`KB-71-HEALTH-REPORT-B2CA7032B723`、`KB-71-HEALTH-REPORT-C5EBCE44D24C`。主体只是元数据候选，公开发行和官方入口未证；先确认权利边界，不能据机构名推断可外搜或复用。
- **5 项原发者不明**：`KB-71-HEALTH-REPORT-74B77D7B546B`、`KB-71-HEALTH-REPORT-D478AD002ADC`、`KB-71-HEALTH-REPORT-D639DB33C8F6`、`KB-71-HEALTH-REPORT-F1A60040E897`、`KB-71-HEALTH-REPORT-FB564BB8307A`。题材、投资额或被研究品牌不能确定发行者；没有可确认的第一方同版入口。
- **1 项本机停读**：`KB-71-HEALTH-REPORT-66ECDED413C7`，`prior_local_only_stop=true`；不读 SOURCE 正文、不外搜私题，须先限定本机隐私与权利审查范围。

四组 12＋2＋5＋1 精确覆盖这 20 项。全部仍为 `review/internal/hold`，历史 PDF 缺失、当前第三方插页风险、权利和适用性均未解除。今后仅对已确认公开的发行方目录做有界元数据核查；无新原发或权利证据时不再将本分区反复当成待搜索队列。

## 两份可取得原发 PDF 的有限正文对应性追加

在不改登记 SOURCE 的前提下，本机只读提取上述 IMF、毕马威两份当前官网 PDF 的页面文本，分别从 r09 的同 ID 登记转写取正文行。预筛的规范化单行长度为 65–230 字符、不同字符至少 14 个；跳过含 `@`、手机号形态或连续七位以上数字的行，避免把联系方式或未核数字当作文本证据。其余用 NFKC、小写、去空白/标点后的**独特九字符片段**做页内定位：片段在原发 PDF 至多两个页面出现，单行至少 25 个可用片段且最佳页面覆盖率不低于 0.7 才计为“文本定位”。这是一种可复核的抽取信号，**不是**整页视觉/OCR、数字、图表或权利审核；页眉版权重复片段不计为独特命中。下载文件只留在临时目录，不登记成新 SOURCE。

| 完整 knowledge_id | 本机有限对照结果 | 可用结论／不得推出 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-9615906D404C` | 官网 **16** 页；登记转写 **1330** 行。在排除联系形态并满足独特片段门的 **248** 个候选行中，**243** 行可定位到原发 PDF 页面，分布于 PDF 前／中／后各三分区 **47／93／103** 行；局部抽核 SOURCE 第 **154、566、1249** 行分别对应 PDF 约第 **2、8、14** 物理页。 | 支持“本地转写与当前 IMF 原发报告有广泛文本对应”，强于仅题名/页数相符；但当前官网 PDF SHA 与旧登记 PDF SHA 不同，旧文件的字节同版、全部图表/数值、第三方插页、再用权及今天的适用性**仍未证**。 |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | 官网 **48** 页；登记转写 **2285** 行。重复版权和碎片 OCR 过滤后只有 **6** 行满足独特片段候选门，其中 **2** 行定位到官网 PDF 第 **13** 物理页。 | 可确认极窄局部文本对应，**不足以判断整份转写与当前毕马威 PDF 逐页一致**；不能把本项并入 IMF 的高覆盖结果。官网 PDF 另有“不得转载”明示。 |

贝恩两个官网 PDF URL 本机读取曾超时或未完成，本批没有足够完整字节可作同样的正文比对，维持 `not_run`。即便 IMF 局部文本对应性很高，也只改本治理证据，不刷新该正式知识 `last_verified_at`、`source_date` 或 `review` 状态；若要提高可用范围，须逐命题核原发页、旧转写 OCR、插页和授权用途。

## 处置与权限

40 项仍为 `review/internal/hold`，正式知识 `last_verified_at` 不刷新；历史 PDF 缺失与当前官方资料可得分别记录。此次没有 SOURCE、正式 MD、四索引、数据库、向量、集合、Provider、Portable、Live 或 Current 写入，没有原发 PDF 下载入库或外发本地材料。只有在逐项核旧转写与原发全文、具体版权/内部使用边界、隐私/插页和当前适用性之后，才能制定精确的知识修订或激活计划；不以标题、页数和出版机构三项相符替代这些门。

<!-- PAISHU_META created_at=2026-09-29T21:33:42+08:00 updated_at=2026-09-29T21:56:48+08:00 last_verified_at=2026-09-29T21:56:48+08:00 authority_scope=project-knowledge-governance source_hash=sha256:c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70 freshness_status=partial supersedes=none superseded_by=none -->
