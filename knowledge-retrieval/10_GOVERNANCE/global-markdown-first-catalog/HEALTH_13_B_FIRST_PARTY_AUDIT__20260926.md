# 健康报告 13 项有界核验：B 组四份一方来源与版本审计

- 审计时间：2026-09-26（Asia/Shanghai）。
- Owner：PAISHU；执行模式：CIO / Knowledge Base Architect / source verification，`mutation_authority=false`。
- 范围：仅 `KB-71-HEALTH-REPORT-146A899D6EF0`、`KB-71-HEALTH-REPORT-3C2A588834BC`、`KB-71-HEALTH-REPORT-387F064CE5DE`、`KB-71-HEALTH-REPORT-4798E4272FF3`。这是代表性来源/版本/使用边界审计，不是报告全文逐句核验。
- 前态：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；四项均为 `review/internal/pending_review`。下表所列当前 MD 的实算 SHA 与 r08 的 `current_document_sha256` 逐项一致；登记 SOURCE 实算 SHA 与本地、全局 SOURCE_INDEX 一致。
- 未触碰正式知识 MD、登记 SOURCE、四大索引、r08、marker、向量、数据库、Provider、Portable、Live、Current。网上下载的临时核验件未登记为 SOURCE，也不替代原件。

| ID 后缀 | 当前正式 MD 实算 SHA-256 | 登记 SOURCE 转写实算 SHA-256 | 原件现状 |
|---|---|---|---|
| `146A899D6EF0` | `6c926479c9992a28ca49ebc1b1ccd327aa8e003f052ae14c2453d7d1422420c4` | `SRC-20260917-001-0041`: `d993b08d6af4d4641289973d6f012b1bd679ead734c8b47267e14b9be9d19aa1` | 历史单张 JPG 在原路径未找到；转写仅 1 页，OCR 几乎不可读。 |
| `3C2A588834BC` | `a25e828d50658af37ddb5f128d39a80747f4549520fad326821efc1f77601640` | `SRC-20260917-001-0129`: `cf7fbfdb7d121dd17e293f192eafeac597c109545b225c52fbbbd2880207673d` | 历史 PDF 在原路径未找到；转写声称 54 页、53 页图片 OCR，不等于本轮实测原 PDF 页数。 |
| `387F064CE5DE` | `1db41bbcd4d7b1fb6b667b0fde99cfdbf51fdc8bd6cf21353cb242cb7cca7aac` | `SRC-20260917-001-0056`: `a8e37362867c4d68d2379a22f76cc2d855fc8eec67f43646158884f37812be34` | 历史 PDF 在原路径未找到；“25 页”为旧转写记录，本轮不能据此称实测原件。 |
| `4798E4272FF3` | `1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f` | `SRC-20260917-001-0359`: `06c4ad4d9a6da7436192a5da1cf92cbecf3d7e09f3ba1384ca0f93a07a2da499`；`SRC-20260922-005`: `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 历史用户 PDF 在原路径未找到；另有已登记太保官网恢复 PDF，实测 75 页，保留不动。 |

## 1. `146A899D6EF0`：单页 JPG 不能替代 54 页报告

- 本地对象：`10_知识文档_KB/2021中国式养老真相洞察健康个护报告-146a899d6ef0-b64f1a264d31__20260917.md`，来源为历史 `2021中国式养老真相洞察健康个护报告.jpg`。唯一可见 OCR 近乎乱码（`o0 EE` 等），没有可靠代表性正文主张；原 JPG 缺失，历史原件 SHA `146a899d...` 仅为旧记录，不是本轮重算。
- 一方身份线索：共同发布方维达官网 [添宁 TENA 活动页](https://www.vinda.com/product/p2/tianning%20tena/index.html)正文注明 2021-10-14 维达、京东消费及产业发展研究院、京东零售集团母婴采销部、AgeClub 共同发布《添彩60+，中国式养老真相洞察之健康个护报告》。共同发布方 [AgeClub 全文发布页](https://www.ageclub.net/article-detail/3158)日期为 2021-10-15，页面要求申请转载；其网页是新的、可访问的一方发布证据，不是历史 JPG 的字节替身。
- 判定：报告发布身份在上述限定范围内 `supported/high`；**本地单张 JPG 的内容与官方报告的关系 `insufficient/not_assessed`**。不能据报告同名把已损坏的 OCR、历史 JPG 或另一份 PDF 自动合并、补全文本或激活。`use_policy=hold`，仅可把发布事实作为带归因的元数据候选。
- 权利/适用性：AgeClub 页明确要求转载申请；官网可读不等于全文复制或商业再发布许可。调查是 2021 年时代样本，不能当 2026 年人群现状。若需修订，应单独登记一方网页或获授权的完整报告为新 SOURCE，保留旧 JPG 证据链及缺失状态。

## 2. `3C2A588834BC`：京东共同发布身份可证，旧 PDF 等同性未证

- 本地对象：`10_知识文档_KB/京东-2021中国式养老真相洞察健康个护报告-1-3c2a588834bc-8916a825e2fd__20260917.md`；OCR 转写有“截至 2021 年 9 月、N=5500”和局部 `N=200` 等样本标记，但原 PDF 已缺，图表/分母/题项不可按 OCR 独立确认。
- 一方证据：[维达发布记录](https://www.vinda.com/product/p2/tianning%20tena/index.html)明确京东两个业务单位是共同发布者，不宜把标题前缀“京东”简化成唯一作者。[AgeClub 同期发布页](https://www.ageclub.net/article-detail/3158)可确认报告题名与 2021-10-15 的刊载，但网页图片内容不自动证明与旧 54 页 PDF 逐页或逐字节同版。[AgeClub 筹备记录](https://www.ageclub.net/article-detail/3147)称 1.0 讨论版访问 200 多位老人、收回 5500 份数据；“筹备版”与“正式发布版”也应分开。
- 判定：共同发布身份 `supported/high`；旧 PDF 页数、具体图表比例以及与现行网页的版次对应为 `insufficient/not_assessed`。旧转写只可作为 2021 年报告候核线索，`use_policy=hold`，不作为当下老年消费或医疗健康事实。
- 权利/适用性：AgeClub 页面要求转载申请；商业再发布权未获证。维达官网公开活动说明也不授予复制完整报告的权利。新网页若入 SOURCE，必须另起 ID、保留网页快照/URL 与真实 SHA，并核定使用范围。

## 3. `387F064CE5DE`：美世 2022 旧报告与后续年份不能混并

- 本地对象：`10_知识文档_KB/2022中国企业员工养老储蓄计划市场调研报告-美世-2022-25页-387f064ce5de-06735da8835f__20260917.md`。旧转写称 2022 年 2 月发起，94 家企业参与、其中 48.9% 已建立补充养老储蓄计划；转写自身把该比率限定在**关注此类计划的受访公司**，不是中国所有企业普及率。
- 一方当前版本：[美世 2023 报告页](https://www.mercer.com.cn/insights/total-rewards/employee-benefits-optimization/mmb-private-pension-report-2023/)说明其 2023 年第二季度调查覆盖 236 家企业；[美世 2024–2025 报告页](https://www.mercer.com.cn/insights/health-and-benefits/mmb-pension-saving-report-2024/)说明当期覆盖 14 行业、618 家企业、其中 23%（140 家）已建立计划。这些是不同年度/样本口径，不能把 48.9% 与 23% 直接拼接成全国趋势，也不能把新版数字回填 2022 旧报告。
- 检索边界：本轮未取得美世官方 2022 PDF 或页面可核的原版附件；第三方聚合页有“24 页”标法，旧文件名/转写为“25 页”，不能用第三方标法裁定谁对。历史 PDF SHA `387f064c...` 未能从原件重新计算。`source_date` 不应仅凭文件名自动改为某日。
- 判定：2023 与 2024–2025 美世后续报告存在且样本不同为 `supported/high`；2022 原 PDF 的页数、版权、原件等同性为 `insufficient/not_assessed`。2022 数字只可在明确“旧转写、受访企业、2022 调查”并回看原版后作为历史事实候选；当前 `use_policy=hold`。
- 权利/适用性：美世官网页面公开不等于报告全文复制或对外商业转载许可。2024–2025 官方页面的“下载简版报告”属于新版入口，不是 2022 版替代件。

## 4. `4798E4272FF3`：已登记 75 页与同 URL 当前 75 页发生真实字节差异

- 本地双来源必须分开：`SRC-20260917-001-0359` 是历史 76 页转写 MD；原用户 PDF 不在旧路径，历史原件 SHA `4798e427...` 不能在本轮实算。`SRC-20260922-005` 是另行登记的 `00_知识源文件_SOURCE/SRC-20260922-005/jmylghh.pdf`，本轮实算 SHA `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331`，`pdfinfo` 实测 **75 页**。本地 SOURCE_INDEX、全局 SOURCE_INDEX 和正式 MD 都已关联这两个 ID，不能只审第一条。
- 一方身份：[中国太保官方发布页](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml)称 2021-10-29 与中国社科院世界社保研究中心联合发布，页面直接指向官方 [`jmylghh.pdf`](https://www.cpic.com.cn/upload/pdf/bxzx/jmylghh.pdf)。网页标识的是联合发布与产品/服务方案叙述，不单独证明其建议在 2026 年仍适用；页面亦提示保险利益以合同为准、部分内容仅供参考。
- **当前远端再取样（2026-09-26）**：`curl -L --fail` 完整 GET 返回 HTTP `200`，effective URL 仍为 `https://www.cpic.com.cn/upload/pdf/bxzx/jmylghh.pdf`，下载 `9,832,942` 字节，实算 SHA `c59b4b0ee06b57ba67e033ebc8c5a82b593d63f98b0827be9310a80c312ca129`。`pdfinfo` 实测同为 **75 页**，Title `居民养老规划与风险管理白皮书-第一章`，Creator `Adobe Illustrator CC 23.0 (Windows)`，CreationDate `2021-11-01 12:05:14 CST`，ModDate `2021-11-01 12:10:16 CST`，PDF 1.4。已登记 PDF 也是 `9,832,942` 字节、75 页、同样元数据，但两文件约 450 万字节存在差异；已登记件的 `pdfinfo` 还报告 xref 修复警告。**相同 URL、页数、文件大小及元数据均不能推断同字节或同版**；差异可能来自 PDF 流/修复/服务端替换，原因本轮未证实。第一次限时 GET 不完整，其流 SHA 未采信；以上仅为第二次完整 GET 的结果。
- 判定：2021-10-29 联合发布事实 `supported/high`；两个官方 URL 获取批次之间的内容/版本关系 `disputed` 不宜滥用，因为尚无逐页语义比较，保守记 `insufficient/not_assessed`；历史 76 页用户版与官方 75 页版关系亦 `insufficient/not_assessed`。旧版具体数据、对当下养老金/保险/医疗产品的适用性 `use_policy=hold`；仅可带日期、联合发布归因引用发布事实。
- 权利/安全：太保网页的浏览与下载不构成对全文再发布、对外商业传播或把保险方案当个人建议的授权。必须保留登记 PDF 字节不变。若要采用当前线上 PDF，另立 SOURCE 编号/批次并先核网页权利、敏感级别、逐页内容差异及真实 SHA；不可覆盖 `SRC-20260922-005`。

## 本批结论与后续边界

1. 四份的当前正式 MD、四份旧转写及太保后增 PDF 共 **5 个 SOURCE 文件**，本轮均按真实字节与索引对账；历史已删 JPG/PDF 的“原件 SHA”只作为历史记录，绝不冒称本轮重算。
2. 两个“添彩 60+”对象是可能同报告家族、不同载体；没有旧图/旧 PDF 与官方页逐页比对，不能自动去重。美世新年度报告是新样本。太保同 URL 完整 GET 与登记 PDF 指纹不等，不能静默覆盖。
3. 所有四个 ID 维持 `review/internal/pending_review`。本审计只限定可使用的**发布身份**和版本风险，不刷新 `last_verified_at`、不激活、不向量发布。若推进正式修订，先冻结精确 target/pre-hash 和新来源权利，保留旧证据与访问级别，另经 PAISHU 负责人核对适用性及既有平台门。

<!-- PAISHU_META updated_at=2026-09-26T10:24+08:00 last_verified_at=2026-09-26T10:24+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
