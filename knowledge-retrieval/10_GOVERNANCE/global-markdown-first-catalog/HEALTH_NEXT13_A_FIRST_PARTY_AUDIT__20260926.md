# HEALTH_NEXT13 A 组五 ID 第一方来源与主张审计

- 审计日期：2026-09-26（Asia/Shanghai）；`paishu-cio-agent`；`verifying-information-sources` `audit/high`；`mutation_authority=false`。
- 冻结简报 `HEALTH_NEXT18_SELECTION__20260926.md` 真 SHA-256：`5605f315653ebcb366268389c111bfe24205565c070002758ebf70df2f159bf0`。本轮只处理其 01–05 的五个完整 ID；r08 前态 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 五卡正式状态均为 `review/internal`、`last_verified_at=null`。本审计只评代表主张及必要邻段；`use_policy` 是证据限制，不能替代负责人接受、改状态或向量发布。医学、金融、投资高影响命题均不标 `usable`。

## 文件与版次复算

下表正式 MD 路径均相对 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/`；SOURCE 转写均在同资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/` 下。5/5 正式 MD 与 6/6 已登记 SOURCE 均以当前字节实算 SHA-256，对冻结简报与资产 `SOURCE_INDEX.md` 通过。

| 完整 `knowledge_id` | 正式 MD 文件及实算 SHA-256 | SOURCE ID、对象与实算 SHA-256 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-0BE5052A9B5F` | `2017世界粮食安全和营养状况-1-1-0be5052a9b5f-af7668461092__20260917.md` — `3c560e0aa271f41233ed1f672eb8d99f96460c193e036a24cff0a1004956c4db` | `SRC-20260917-001-0014` `2017世界粮食安全和营养状况-1-1-0be5052a9b5f.md` — `a918b0b8371d0adacc325d1c3c3a2fd781272d18156c47cd92a46c257ee0ef22`；旧 PDF 派生 OCR 转写。 |
| `KB-71-HEALTH-REPORT-DF9B7602C349` | `2017年欧洲及中亚粮食安全和营养状况-英文版-df9b7602c349-ffe723660793__20260917.md` — `b07601fca8c176f3845528f4e5e9399209f8cbd1eebc861923cd8256a94f093e` | `SRC-20260917-001-0019` `2017年欧洲及中亚粮食安全和营养状况-英文版-df9b7602c349.md` — `b54840efdb2afa88ef7457db4f6a69919e7a82e9b1a6dae2e52a3e4ab4416306`；另 `SRC-20260922-003` `SRC-20260922-003/a-i8194e.pdf` — `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836`，新登记 FAO 80 页 PDF。 |
| `KB-71-HEALTH-REPORT-9D3B6694B6EF` | `天风证券-大健康-风口正劲-营养保健品行业迎风起势-9d3b6694b6ef-58c3ea14fe5d__20260917.md` — `08b19154483b376bf305f102708659ec204d0bc47db17770603ca80eacfd635d` | `SRC-20260917-001-0346` `天风证券-大健康-风口正劲-营养保健品行业迎风起势-9d3b6694b6ef.md` — `bb1d4a77a243132e8cbbd6bc3b74158eb3de7cd9420031ad0f143482cd801a0e`；证券研报派生 OCR。 |
| `KB-71-HEALTH-REPORT-A5AD6E2C30DB` | `医疗保健行业ESG管理策略研究报告-北京ESG研究院-2025-3-33页-a5ad6e2c30db-4e854de23c82__20260917.md` — `d1e668dca10e59343187229cfc6712aded5aa99e259567a735d04846a1b0ab4e` | `SRC-20260917-001-0272` `医疗保健行业ESG管理策略研究报告-北京ESG研究院-2025-3-33页-a5ad6e2c30db.md` — `189aadc388fb4884bdab8e264dee89d9ec7a09ac1d623c0427cc054fe5e28c25`；研究报告派生转写。 |
| `KB-71-HEALTH-REPORT-C7D8376A4953` | `西王食品-收购运动营养领导品牌lovate-向健康食品龙头坚实迈进-公司深度-c7d8376a4953-082ae50d2349__20260917.md` — `664540da7dc6045bd3fea51b34e98737b884c1085d10e678a22b83163debe43b` | `SRC-20260917-001-0472` `西王食品-收购运动营养领导品牌lovate-向健康食品龙头坚实迈进-公司深度-c7d8376a4953.md` — `d1fe35b1bd5895e617798c11dac73929c6dea9fad26ee7f5b7278e226b63e082`；证券研报派生转写。 |

版次约束：0BE 正式 MD L39–43 自述已删除旧 PDF SHA `0be5052a9b5f31813811fa34c19dbab4cca83d3156c23f74b47d8f01e9bf916e`、145 页转写；FAO 2017 同题全报告 [页面所链 PDF](https://www.fao.org/3/a-I7695e.pdf) 本轮读取超时，`curl` 返回 HTML 而非 PDF，未取得字节/页对照，先前同题 132 页线索不得冒旧同字节。DF9 旧转写内嵌 PDF SHA `df9b7602c349fadc5791d1cc20221d10dbe58442bbb6698bacc74ed17d365927`，与新增 FAO PDF `76a4e511...9836` 不同；后者本地 `pdfinfo` 及捆绑 `pypdf` 均读 80 页，作为**独立新证据**，不回填旧页码/版次。

## 一方 E 记录与实际读取范围

| E | 直接材料和读取范围 | 证据能力与缺口 |
| --- | --- | --- |
| E1 | FAO [SOFI 2017 原发交互页](https://www.fao.org/interactive/state-of-food-security-nutrition/2017/en/) 本轮实际读 L61–98，特别 L73–84、L96：2016 全球五岁以下发育迟缓 `154.8 million / 22.9%`，叙述约 `155 million`；来源注为 UNICEF/WHO/World Bank JME 2017 版。WHO [JME 最新估计页](https://www.who.int/teams/nutrition-and-food-safety/monitoring-nutritional-status-and-food-safety-and-events/joint-child-malnutrition-estimates/latest-estimates) 实读 L84–110。 | FAO 只证 **2016 年历史估计**。WHO 页面 L87–95 的 `150.2 million/23.2%` 是 **JME 2025 版对 2024 年**的估计；L106–109 有 2026 版数据表入口，但本轮未打开表格，不得称已核 2026 版数值，更不能称 2026 年儿童人数。不同版估计可能修订历史序列，不能直接把两个值当同版时间比较。 |
| E2 | FAO 新登记本地 `a-i8194e.pdf` 实读 PDF 第 12 页（印刷页 4），本地 `pypdf` 提取原文段与脚注：欧洲中亚国家营养问题分四类；三重负担类兼有残余营养不足、微量营养素缺乏和超重/肥胖增长。FAO [2017 区域新闻原页](https://www.fao.org/newsroom/detail/New-FAO-report-reveals-food-insecurity-nutrition-problems-in-Europe-and-Central-Asia/en) 与 [2026-06-30 新区域报告新闻](https://www.fao.org/europe/news/detail/europe-and-central-asia-region-makes-progress-on-hunger--but-healthy-diets-remain-out-of-reach-for-nearly-60-million-people/en) 分别实际读新闻正文与新版 L26–40。 | 2017 PDF 支持旧报告的**分类/趋势框架**，不能直接证明 2026 各国分类或患病率。FAO 2026 新闻使用 2025 版区域报告的 2022/2024 指标，口径与旧 PDF 不同，不能拼成单一连续曲线。FAO 原发 `https://www.fao.org/3/a-i8194e.pdf` 本轮在线请求 403，但本地已登记 PDF 真实可读，登记来源为官方恢复。 |
| E3 | Euromonitor [China Consumer Health 报告入口](https://www.euromonitor.com/consumer-health-in-china/report) 与 [Dietary Supplements 入口](https://www.euromonitor.com/dietary-supplements-in-china/report) 本轮实际打开均为 403，未读到 2002、2017 历史销售表、定义、单位、汇率或“全球第二”比较范围。天风券商转写正式 MD L120–150、L213–217，SOURCE L95–103、L213–217 可读。 | 只能证明本地转写**声称**引用 Euromonitor；天风原发 PDF 与 Euromonitor 原始表本轮均未获取。`Consumer Health`、保健品、保健食品、膳食补充剂不自动同口径；搜索摘要不是原数据。 |
| E4 | 北京 ESG 研究院 [署名 PDF 公开 URL](https://www.bjesg.com/upload/1/cms/content/editor/1743499725091.pdf) 本轮 `web.open` 因约 13 MB 大小限制未返回正文，两个域名的直接 `curl` 均返回 404，故**未读在线 PDF 本文**。本地转写 MD L309–318、SOURCE L279–284 载“超过 60 家”“29 家”筛选口径；SOURCE L113–116 版权声明。MSCI [ESG Ratings 原页](https://www.msci.com/data-and-analytics/sustainability-solutions/esg-ratings) 实读 L188–199 仅说明行业相对评级方法；MSCI [APAC ESG 2024 PDF](https://www.msci.com/documents/10199/2593c2fa-9eac-7065-937a-9ea341a457ab) 实读 PDF 页 26–27 对中国 IMI 样本的描述（`n=758`）。 | 研究院原发 PDF 的搜索可见性不等于本轮正文可读；MSCI 两个一方材料没有给 2024Q4 **A 股医疗保健 60+**的公司清单和报告的前 5%/29 家抽样算法。`MSCI China IMI n=758` 不是待核 A 股医疗保健子样本，不能倒推 60+。 |
| E5 | 西王食品 [2016 重组/发行预案（公司披露平台）](https://static.cninfo.com.cn/finalpage/2016-09-20/1202709778.PDF) 实读 PDF 页 22–24、L630–685：Kerr 100% 基础交易价 `7.30 亿美元≈48.75378 亿元`，首期 80% 价 `5.84 亿美元≈39.003024 亿元`，西王/春华经合资平台参与；此时仍为拟议/审批阶段。[2016 年报公司原发披露](https://static.cninfo.com.cn/finalpage/2017-04-06/1203252524.PDF) 实读 PDF 页 35–36、L1761–1778：2016-10-17 股东大会通过，2016-10-31 首期 80% 完成交割，调整后首期应付款 `519,228,700 美元`。正式 MD L150–184、SOURCE L131–143 可读。 | 支持 2016 历史交易**结构、拟议价与后来首期交割**；不支持券商目标市值、未来增长、2026 持股比例/并表/业绩，亦不把 100%基础价、80%首期价和调整后实付款混为同一金额。`lovate` 是本地标题/OCR 误写，上市公司文件用 `Iovate` 和控股目标 `Kerr Investment Holdings Corp.`。 |

## 逐 C 判定

| ID / C | 短命题与正式 MD 定位 | E 对照、时点、判断 | `verdict / confidence / use_policy` |
| --- | --- | --- | --- |
| `0BE5052A9B5F` C1 | MD L245–247：2016 全球五岁以下儿童约 1.55 亿发育迟缓、占 22.9%。 | E1 FAO 表为 `154.8m/22.9%`，正文取整 155m；时间、人口和估计版均对齐。旧 PDF 145 页未恢复，但窄数字有 FAO 页面一方证明。 | `supported / high / qualified`：只用“SOFI/JME 2017 版的 2016 历史估计”。 |
| 同 ID C2 | 把 1.55 亿写作 2026 现状，或用 WHO 页面 2024 的 150.2m 替换为“2026 版结果”。 | E1 两种时点/版本不同；JME 2026 数据入口本轮未读。 | `misleading / high / exclude`：不得作现时人数或无口径说明的增减比较。 |
| `DF9B7602C349` C1 | MD L500–516：2017 报告将欧洲中亚国家分营养问题四类，三重负担类同时有营养不足/微量营养素缺乏及肥胖上升。 | E2 新登记 FAO PDF 第 12 页同段直接支持，但旧 PDF SHA 不符；可以只归因新登记 2017 同题官方版本。 | `supported / medium / qualified`：历史报告的分类框架，非 2026 各国实况。 |
| 同 ID C2 | 2017 原句足以代表 2026 欧洲中亚普遍营养状况。 | E2 2026 FAO 新闻已有新年度/不同指标，旧分类无当前个国清单和统一口径。 | `insufficient / not_assessed / hold`：需新版区域报告的国家/年份表。 |
| `9D3B6694B6EF` C1 | MD L131–135：Euromonitor 所谓中国保健品市场 2002 年 442 亿、2017 年 2376 亿、全球第二。 | E3 底层 Euromonitor 历史表和天风原发版都未读到；单位/产品/币种/排名比较母集未知。券商转写只是归因线索。 | `insufficient / not_assessed / hold`：不得当已核历史市场规模。 |
| 同 ID C2 | “未来增长空间巨大”或 2017 的 2376 亿等于现在市场规模。 | MD L135–145 是券商投资展望；E3 无后验事实或现期可比口径。 | `misleading / high / exclude`：投资意见/旧年度值不得改写为现时事实。 |
| `A5AD6E2C30DB` C1 | MD L313–318：截至 2024Q4，60+ A 股医疗保健企业进入 MSCI ESG 评级，29 家按子行业前 5%/评级门槛入样。 | E4 研究院本地转写给出主张，但本轮不能读取其在线原件，且无 2024Q4 MSCI A 股医疗名单和可复算筛选表。MSCI IMI 样本不是本命题分母。 | `insufficient / not_assessed / hold`：60+、29、前 5% 和评级组合不可独立采信。 |
| 同 ID C2 | MSCI ESG 评级意味着样本公司医疗效果、安全或投资回报更优。 | E4 MSCI 明定评级衡量行业相关可持续风险，非医疗疗效/股票收益保证。 | `misleading / high / exclude`：不得用评级替代临床、监管或财务证据。 |
| `C7D8376A4953` C1 | MD L167–170：“48 亿联合收购 Iovate，将于明日复牌”。 | E5 2016 预案的 48.75 亿是 Kerr **100% 基础估价**，首期 80% 基础价约 39.00 亿；“明日复牌”只是券商当日事件。2016 年报随后证首期 80% 已交割，调整后美元实付款另计。 | `partial / high / qualified`：安全表述必须分基础估价、首期价、交割时点与主体；原句不能直接作实际付款或 2026 持股陈述。 |
| 同 ID C2 | MD L171–177 的“未来五年复合增速 15%+、目标市值 157 亿、买入”已实现或适合当下投资。 | E5 原始交易披露不支持券商预测与当前价值；缺后续同口径实际财务与估值。 | `insufficient / not_assessed / hold`：只标历史券商意见，不作投资建议。 |

## 权利、敏感与下一动作

- 五项均为 `internal/review`。FAO 页面/PDF、WHO JME、MSCI 资料、上市公司公告及券商研报各有原权利；本地持有或网页公开不自动赋予全文、图表、评级清单、商业再发布许可。北京 ESG 报告本地转写的版权声明 L113–116 明示未经授权不得转载或摘编；本审计仅定位主张，不复制其长文/图表。Euromonitor 数据为商业数据，未取得原始授权与表格。
- 0BE/DF9 为人口统计和公共健康风险，非个人医疗建议；9D 保健品市场与 A5 ESG 涉投资/评价高影响，C7 涉上市交易与投资意见。读取范围未见个人病历或个体身份数据，仍须保持 `internal`，不得由本审计放开访问。
- 下一步：0BE 若需历史 PDF 页码先拿真实旧版或对 FAO 同题版建独立映射；若要当前全球儿童指标，打开 JME 2026 正式数据表并锁版次。DF9 若需 2026 区域现状，查 FAO 新版表、年份和国家范围。9D 索取 Euromonitor 2002/2017 原表及天风原 PDF，核分类/汇率/排名。A5 恢复北京 ESG 原发 PDF 和 2024Q4 MSCI 可复算名单、许可。C7 按需求核 2017 以后年报/股权变化及 Iovate 经营实绩。

本报告只新增治理证据；正式 KB、已登记 SOURCE、四索引、r08、状态、访问级别、数据库、向量、Provider、Portable、Live、Current 均未写入。审计 A 组五卡不等于整库闭环。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:5605f315653ebcb366268389c111bfe24205565c070002758ebf70df2f159bf0 freshness_status=current supersedes=none superseded_by=none -->
