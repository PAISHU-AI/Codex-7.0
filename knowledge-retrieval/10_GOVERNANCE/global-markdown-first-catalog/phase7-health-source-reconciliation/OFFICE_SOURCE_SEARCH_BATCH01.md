# 九份历史 Office 转写的公开来源核查（第一批）

核查日期：2026-09-24（Asia/Shanghai）。负责人：PAISHU。范围：`NON_PDF_TRIAGE.json` 所列 9 份 DOC/DOCX；来源库存绑定 `INVENTORY_V2.json` 的 SHA-256 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`。本表是只读来源线索与权威性审计，不是来源重登记、事实激活或发布计划。

| 知识 ID（末段） | 当前可核线索 | 判定与下一步 |
|---|---|---|
| `06E658DF3FCD` | [新浪科技 2020-09-06 同题页面](https://tech.sina.cn/it/2020-09-06/detail-iivhvpwy5123465.d.html?cid=38717&node_id=38717&vt=4)出现与转写相同的历史引入内容；未确认原作者及全文对应。 | `candidate / hold`；不能由题名确认 Word 来源或当前养老数据。 |
| `268190A94B58` | [AgeClub 自有站 2022-05-30 页面](https://www.ageclub.net/article-detail/3313)显示同题、作者及发表日期；[澎湃号转载正文](https://www.thepaper.cn/newsDetail_forward_18335198)与本地转写多段相符。 | `strong_text_lineage / hold`；本地自动标的“工业和信息化部”是文中政策引用，不是已证实的文章作者。原 DOCX 字节及完整授权未恢复。 |
| `49C53DFFB264` | [前瞻产业研究院 2018-06-19 页面](https://f.qianzhan.com/jiankangdichan/detail/180619-dadb50ad.html)开头和多段与转写相符；[搜狐转载页](https://www.sohu.com/a/303244400_99902814)亦有同题文本。 | `strong_text_lineage / hold`；170 个项目是截至 2018 年的历史叙述，不能作当前规模。网页不等于原 DOCX。 |
| `5247ADCB112B` | 本轮精确题名检索未找到可核的原始发表页；本地文本含关于延迟退休的旧预测。 | `unlocated / hold`；预测不可转为现行制度事实，需原发表页及当期/现行制度分别核对。 |
| `C5E4690847F9` | [央广网 2019-05-11 原发新闻页](https://news.cnr.cn/dj/20190511/t20190511_524609138.shtml)与转写新闻主体多段相符；本地转写额外包含“猫眼会员课程005期”封装和末尾观点。 | `partial_text_lineage / hold`；京东到家是新闻报道所引用报告的发布方，不等于整份课程 Word 的作者/发布者。75%只可归于该历史平台口径，不能当现时市场事实。 |
| `E6BAAA9C4630` | [前瞻产业研究院 2021-05-13 作者页](https://www.qianzhan.com/analyst/detail/220/210513-c6b35cf4.html)的开头、章节与数字叙述与转写相符。 | `strong_text_lineage / hold`；本地自动标的“国家统计局”是文中定义的来源，不是该分析文章的发布机构；“2022 年突破 10 万亿”是当时预测，不能写成实现值。 |
| `F0D651D43060` | [文档平台同名条目](https://shangyejihuashu.max.book118.com/dir665/)仅证明存在同名公开流通线索。 | `title_only / hold`；商业计划内容、真实性、权利、保密边界皆未证实，禁止作为真实企业经营事实或自动向量化。 |
| `F6AFC0BF6406` | [文档合集同名条目](https://bbs.pinggu.org/thread-11508213-1-1.html)仅证明同名文件在合集出现；未核到原始发布者。 | `title_only / hold`；商业计划不能因公开流通就视为授权或真实业绩。 |
| `FDED17DE62CB` | 本轮精确题名检索未找到可核的原始发表页。 | `unlocated / hold`；需要作者、日期、原文和经营案例证据。 |

## 关键治理发现

1. 9 份中 3 份有较强网页正文血缘线索（`2681`、`49C5`、`E6BA`），1 份有部分新闻正文线索（`C5E4`），1 份仅有同题候选（`06E6`），2 份仅同名文件目录线索，2 份暂未定位。**0 份历史 DOC/DOCX 原件恢复**；网页、搜索结果和同名文件均不能证明与登记指纹相同。
2. `2681`、`E6BA`、`C5E4` 的自动发布机构归因存在“被引用主体 ≠ 整篇材料作者/发布者”风险；如后续修正正式知识，需另建精确治理计划并核对该版本索引，不以本审计笔记直接覆盖。
3. 这些转写含 2018–2022 年统计、预测及经营判断。来源页能帮助确定发表当时的文本血缘，不能单独证明这些判断在 2026 年仍适用；全部维持 `review`，不更新 `last_verified_at`，不进入现有 internal 向量清单。
4. `KB-71-HEALTH-REPORT-78828578DD37` 的访问级别冲突另见 `ACCESS_TIER_MISMATCH_PLAN.md`；本批不接触其正文或权限。

下一批应在不改原件的前提下，优先核对 3 份强血缘网页与转写的全文差异及刊载/转载权利，再决定是否形成新的正式 Markdown 修订计划。对 2 份商业计划，只做来源和权利追溯，不作公开事实材料使用。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
