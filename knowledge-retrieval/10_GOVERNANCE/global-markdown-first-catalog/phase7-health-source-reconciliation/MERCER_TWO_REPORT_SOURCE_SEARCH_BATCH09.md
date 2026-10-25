# 美世两份养老报告第一方寻源与历史版本对照（Batch 09）

核查日期：2026-09-25（Asia/Shanghai）。负责人：PAISHU。仅核 `KB-71-HEALTH-REPORT-00D0D3324467`、`KB-71-HEALTH-REPORT-387F064CE5DE`；`mutation_authority=false`。本文件不登记 SOURCE、不修改正式知识或索引、不触及向量/数据库/Provider。养老指数与员工储蓄计划均为**历史研究**，不能外推为当前养老金评分、收益预测或个人财务建议。

## 结论与使用边界

| 知识 ID | 狭义可支持事实 | 整份旧知识判定 / 使用边界 |
|---|---|---|
| `KB-71-HEALTH-REPORT-00D0D3324467`（2021 中国报告） | **supported / qualified：** [CFA Institute 2021-10-19 第一方新闻稿](https://www.cfainstitute.org/about/press-room/2021/global-pension-index-calls-for-pension-system-reform-to-close-gender-gap-in-retirement-income)确认当年全球指数覆盖 43 个养老金体系，中国指数为 55.1、较 2020 年改善；[美世同日第一方新闻稿](https://www.mercer.com/ko-kr/about/newsroom/2021-global-pension-index/)进一步明示中国由 D 级（47.3）升至 C 级（55.1）。这两份新闻稿均不等于中国版完整报告。[美世 2022 年新闻稿](https://www.mercer.com.cn/about/newsroom/2022-mercer-global-pension-index/)亦回列 2021 中国得分 55.1。 | **insufficient / hold：** 未取得美世/CFA 第一方中文中国版完整 PDF，无法比对旧 PDF 指纹、73 页转写与声称的 72 页原件，也不能审核全部图表、论断与转载权。仅可把上述窄事实带 2021 年份和第一方归因用于内部历史研究；正式知识仍 `review / pending_review`，不作为现时判断或投资/养老决策依据。 |
| `KB-71-HEALTH-REPORT-387F064CE5DE`（2022 员工养老储蓄调研） | **supported / qualified（仅系列存在）：** 美世第一方的 [2023 年后续同系列报告页](https://www.mercer.com.cn/insights/total-rewards/employee-benefits-optimization/mmb-private-pension-report-2023/)证实 2023 年确有员工补充养老储蓄计划调研；[2024–2025 版页面](https://www.mercer.com.cn/insights/health-and-benefits/mmb-pension-saving-report-2024/)是再后续版本。两页均不认证 2022 样本或统计。 | **insufficient / hold：** 未找到 2022 同版美世第一方完整 PDF/发布页；第三方转载及后续年份研究不能证实这份旧知识的 2022 数据、原件页数、指纹或权利。仅作内部待核历史线索，保留 `review / pending_review`，不据此给企业福利或金融建议。 |

`supported` 只适用于表内限定的第一方可核事实，**不适用于任一整份现存正式知识**。检索未果不是报告不存在的反证。

## 历史来源与字节核对

| ID / source_id | 已登记 SOURCE（实际为历史 `.md` 转写） | 历史 PDF 指纹（旧转写声明，非本次实算） | 页数/结构实证 |
|---|---|---|---|
| `00D0D3324467` / `SRC-20260917-001-0052` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2021年美世CFA协会全球养老金指数中国报告-中文-美世-CFA协会-2021-72页-00d0d3324467.md`；实算 `sha256:ec77aa5fd828dca58c978d12e0f0d5b8591b12083f65b982e1dfac5a789cd4db`，与 SOURCE_INDEX 一致 | `sha256:00d0d33244679bb2946c2cafea59efa8de8836afa1ae9f67a6664e80255531f9`；旧原文件名为 `2021年美世CFA协会全球养老金指数中国报告（中文）-美世&CFA协会-2021-72页.pdf` | **转写标到第 73 页**，但旧文件名写“72 页”；第 2 页 OCR 含 `SY 扫码加入 资料社群` 与 `添加客服`，疑为第三方插页。前者因空格不匹配 validator 的无空格串，**但后者是现行 marker，已可触发已有 74 命中门**；本报告不增加命中计数。该 ID 未列在已发布的 15 组“广告→无广告同文候选”映射中，不能由此推断未计入 74。不能凭转写推断真实官方 PDF 为 73 或 72 页。 |
| `387F064CE5DE` / `SRC-20260917-001-0056` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2022中国企业员工养老储蓄计划市场调研报告-美世-2022-25页-387f064ce5de.md`；实算 `sha256:a8e37362867c4d68d2379a22f76cc2d855fc8eec67f43646158884f37812be34`，与 SOURCE_INDEX 一致 | `sha256:387f064ce5dec8ee8617c21d5369a415bf5efa73c6756a7bfbec263164260614`；旧原文件名为 `2022中国企业员工养老储蓄计划市场调研报告-美世-2022-25页.pdf` | 转写标到第 25 页，与文件名一致；但没有原 PDF 字节，不能实证 PDF 真正页数或图表准确性。 |

两份当前正式 Markdown 的 SHA-256 依次为 `152e0b447400a416400ea885c29b5621577ff8006d8e2159d2b6d426ea745668` 和 `1db41bbcd4d7b1fb6b667b0fde99cfdbf51fdc8bd6cf21353cb242cb7cca7aac`，与 `INVENTORY_V2.json` 对齐；均为 `review / pending_review / internal`、`last_verified_at=null`。两份转写的 `source_url:null`，`publication_date` 仅来自旧文件名的年级候选；不能把网页新闻稿日期或第三方上传日当成中国版/2022 调研 PDF 的出版日期。两份旧原始 PDF 当前均缺失，历史 metadata 记录其在 2026-08-11 按既有用户授权删除，仅保留转写和旧指纹。

## 第一方寻源记录与排除项

- 2021：已读上表 CFA 官方新闻稿。历史美世 URL `https://www.mercer.com/our-thinking/global-pension-index-2021.html` 当前跳转到 [美世综合洞察页](https://www.mercer.com/insights/all-insights/)，不是可下载的旧中国报告。莫纳什大学（全球指数合作方）站点有 [2021 英文全球版 PDF](https://www.monash.edu/__data/assets/pdf_file/0011/2778041/gl-2021-global-pension-index-mercer.pdf)线索，但其语言与全球范围不同于本案中文版中国报告；临时 HTTPS 下载返回 HTTP 403，故本次未得到字节，**不报告其实际页数或 SHA-256**，更不拿它替代历史原件。
- 2022：检索美世中国官网及其当前/旧称相关路径，未取得同名 2022 调研完整 PDF。已读美世 2023 与 2024–2025 同系列页面；它们的样本、研究时段、政策背景不同，不能回填 2022 文档的来源日期或数字。公开第三方 [转载页](https://www.sgpjbg.com/baogao/70717.html)把类似题名列为“24 页”，与历史文件名“25 页”又不一致，只可用作寻源线索，不是第一方证据或权限证明。
- 2021 中国版公开第三方页面同样有“72 页”或其他页数版本；这些都未获原 PDF 字节校验，尤其不能掩盖上述转写第 2 页插页和总页数差异。

## 权利、缺口和下一安全动作

旧转写 frontmatter 仅记录用户确认的**本地知识使用授权**；`commercial_republication_rights`、`external_distribution_rights`、`data_asset_transaction_rights` 均为 `unverified`。2021 转写的基础筛查还标过邮箱模式命中；本报告不复制邮箱、二维码或联系方式，也不将其外发。2022 的基础筛查未命中模式，不等于全面隐私清白。

1. 向美世/CFA 官方渠道或 PAISHU 自有留存取得**准确同版**完整 PDF。临时核 HTTPS/PDF 类型/真实页数/实算 SHA-256，再比对旧指纹；若哈希不同，只能作为新来源候选，不能冒充历史原件。
2. 对 2021 中国版逐页核第 2 页是否第三方插入、图表和页码偏移，并对全篇每条拟使用的评分/政策/建议标页码。对 2022 调研核样本、调查时间、问卷口径、数据图表及出版日期；后续版不能替代旧版。
3. 在来源、适用性、版权/转载权和必要隐私处理完成之前，两份均保持 `review`、`last_verified_at=null`、本地历史参考；不激活、不作向量新增/改写、不改原 SOURCE/正式知识/四索引。

基线：本地及全局 `KNOWLEDGE_INDEX`、本地 `SOURCE_INDEX`、两份正式 MD、两份登记 SOURCE MD、`INVENTORY_V2.json`。本次未取得任何同版 PDF 字节，因此没有“新 PDF SHA-256”或“PDF 实际页数”；表中页数只标明**转写页标题**或**第三方线索**。

只读验收：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`、`review_third_party_inserts=74`（未增加为 75）。`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、Finding 0、`mutations=0`；80 份现行向量审计清单 `missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`。验收仅证明结构和投影未漂移，不证明两份旧报告内容完整或已激活。

<!-- PAISHU_META created_at=2026-09-25T13:00:00+08:00 updated_at=2026-09-25T13:00:00+08:00 last_verified_at=2026-09-25T13:00:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
