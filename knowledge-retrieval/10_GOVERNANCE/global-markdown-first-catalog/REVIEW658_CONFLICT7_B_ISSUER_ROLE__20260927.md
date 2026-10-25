# REVIEW658 conflict7：西王食品 2017 三季点评发行角色冲突核验

- 核验日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；唯一完整 ID `KB-71-HEALTH-REPORT-D8046FD8FB2C`。冻结选择 `REVIEW658_CONFLICT7_NEXT3_SELECTION__20260927.md` 的当前实算 SHA-256 为 `81900a722bd8e65d269a7b0e71580c37ecf774dd0a785de3049de967616b66b8`；目标报告写前为空。本文件 `mutation_authority=false`，不是正式知识元数据变更。
- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-食用油收入微增-保健品有待发力-三季度点评-d8046fd8fb2c-e484e386fc45__20260917.md`，现时实算 SHA-256 `9b73ae53d5e578dc741c876bd5d957f14bbb04f6ff779ecef74bd1c388bc3dae`。
- 登记 SOURCE `SRC-20260917-001-0465`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-食用油收入微增-保健品有待发力-三季度点评-d8046fd8fb2c.md`，现时实算 SHA-256 `d8b76aa556ef15bd55c27e0d4149ceaf2ff40bb6e0447469f4c5620bf88153ea`。历史原载体登记为 PDF，已按历史处置删除；本轮只可验证转写 Markdown 字节。转写登记 4 页/1 OCR，不等于旧 PDF 原页已重开。

## 身份、期次与版权的本地证据

SOURCE 自动元数据第 15–20 行将 `publisher/source_institution` 写为“阿里健康”、`co_publishers` 写“中信证券”、`source_platform` 写“中信证券官网”，但这只是既有自动候选，并无同版官方 URL。转写第 1 页标题及第 109 行日期表明对象是**西王食品（000639）2017 年三季报点评，2017-10-20**。同页提及阿里健康的是渠道合作语境，不能由此推为报告发行者或共同作者。转写后段的研究部署名及法律说明明确“本研究报告由中信证券股份有限公司或其附属机构制作”（SOURCE 第 349 行附近），并写明未经中信证券事先书面授权不得复制、发送或销售（第 390 行附近）。因此，“阿里健康=发行者”的自动归因与现存来源正文冲突，**中信证券为发行候选**；但旧 PDF 缺失，尚不能据转写直接发布正式修正或宣称原版同字节。

按完整 ID 搜索既有专项审计路径，未找到该 ID 已通过一方同版发行验收。西王其他知识须按时间/券商分别定位：2017 Q3 同公司其他证券点评可能同事件但不同发行版；2018 H1 的国海 `3A7768B6C1DE`、国泰君安 `98DE39C13885`，以及后续 2018 Q3 的 `099F...`/预告 `4804...` 均不是本卡的 2017-10-20 同版。不得拿股票公告或其他券商文件填本报告的原版页数、法律权利或预测数据。

## 外部第一方书目核验

仅用公开公司/报告题名和日期做只读检索，实际打开 [中信证券官网](https://www.citics.com/)：页面可读并列“研究业务/研究报告”入口；继续打开 [官网研究报告入口](https://www.citics.com/newsite/business/research_sales/research/research_yjbg/) 时，此读取界面返回 **0 行可读正文**。本轮没有找到并实读**本题 2017-10-20 同版研究报告**的一方发行页或 PDF；搜索结果中的股票公告、第三方转载、近题报告均不计入同版。官网入口只支持中信证券机构身份和研究业务存在，不证明该具体报告的发行日、版本、实际 PDF 页数或转载许可。

| knowledge_id | md_sha256 | source_id / source_md_sha256 | 历史PDF/现存SOURCE | 元数据冲突与本地候选 | 官方URL/访问状态 | first_party_same_version | rights_license | 结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KB-71-HEALTH-REPORT-D8046FD8FB2C | `9b73ae53d5e578dc741c876bd5d957f14bbb04f6ff779ecef74bd1c388bc3dae` | `SRC-20260917-001-0465` / `d8b76aa556ef15bd55c27e0d4149ceaf2ff40bb6e0447469f4c5620bf88153ea` | PDF已删；仅4页转写MD可核 | 自动“阿里健康”是被提及渠道方；转写署名/免责为中信证券；2017-10-20为转写日期候选 | [中信证券官网](https://www.citics.com/)可读；[研报入口](https://www.citics.com/newsite/business/research_sales/research/research_yjbg/)无可读正文；精确原页未得 | null | null | `hold`；建议将发行角色冲突纳入精确修订计划，先取同版/权利，不授 usable |

待补证据：中信证券官方可读同题原页或有权取得的原始 PDF（可验证版本/页数/字节）、发行/作者与渠道合作语境的对应、转写插页/图表完整性、版权及使用目的许可、2017 投资预测与现时适用性。未见这些证据之前，维持正式 `review/internal`，`last_verified_at` 不刷新；绝不将阿里健康作为研报作者或发行人写回正式 KB。金融高影响信息不得作为当前投资建议。

<!-- PAISHU_META updated_at=2026-09-27T07:56:00+08:00 last_verified_at=2026-09-27T07:56:00+08:00 authority_scope=project source_hash=sha256:81900a722bd8e65d269a7b0e71580c37ecf774dd0a785de3049de967616b66b8 freshness_status=current supersedes=none superseded_by=none -->
