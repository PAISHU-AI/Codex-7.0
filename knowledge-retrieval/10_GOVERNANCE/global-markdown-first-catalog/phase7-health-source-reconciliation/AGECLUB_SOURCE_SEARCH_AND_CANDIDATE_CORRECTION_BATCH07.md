# AgeClub／维达养老报告：发布身份与同文候选纠错批次 07

核查时间：2026-09-25 09:05（Asia/Shanghai）；知识库负责人：PAISHU。范围仅为 `KB-71-HEALTH-REPORT-BE1DA37DCB0D`、`KB-71-HEALTH-REPORT-DAD86059790A`、`KB-71-HEALTH-REPORT-E84FF33F9F80` 三个当前 `review/internal` ID。基线为 `INVENTORY_V2.json` 摘要 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`、`NORMALIZED_TEXT_CANDIDATES.json` 与本地 `KNOWLEDGE_INDEX.md`；不是对报告内容或医疗主张的核验。

## 可支持的狭义事实

- [维达集团的添宁品牌页](https://www.vinda.com/product/p2/tianning%20tena/index.html)记载：维达、京东消费及产业发展研究院、京东零售集团母婴采销部与 AgeClub 于 2021-10-14 在北京共同发布《添彩60+，中国式养老真相洞察之健康个护报告》。这支持发布身份与日期，不证明库内三个历史 PDF 的字节、版本、页数或统计结论。
- [AgeClub 筹备报道](https://www.ageclub.net/article-detail/3147)明确区分 2021 年 9 月研讨时的 `1.0` 版本与预定 10 月发布的最终版；[AgeClub 的“全文发布”页面](https://www.ageclub.net/article-detail/3158)标为 2021-10-15，但本次可读取网页只返回文章框架和原公众号入口，未取得可直接校验的完整 PDF。不能把标题“全文发布”当作已经读到全文。
- 本轮在发布方站点范围未取得报告 PDF，因而**没有新的原件字节、页数或 SHA-256 可登记**；没有把转载、产品页或文章框架冒充报告原件。三份 SOURCE Markdown 所记历史 PDF SHA 分别是 `be1da37dcb0d800ad92f81dc36955732e99c890e6d22b9c80ed7585839b3d8a8`、`dad86059790a6e9bffe43df90c12bd792a933e8fb29c0258612f7a7fa9abcb69`、`e84ff33f9f8044528dd2f0fa31a0243dcb00998972ec0482b68b8c8b66bef06d`；三份旧转写均记录 55 页、其中图片 OCR 页 54，而历史 PDF 均缺失。以上只是旧登记指纹，不能用当前网页替代复算。

## 候选分流发现与修正

`NORMALIZED_TEXT_CANDIDATES.json` 的 `HEALTH-TEXT-8B8762A5F42F` 组只有上述三个当前知识 ID，三者均命中第三方插页标记。原 `THIRD_PARTY_INSERT_GATE.md` 把它们列作“广告转写 → 无广告候选 `3C2A588E88A8`”；但在该资产正式 `KNOWLEDGE_INDEX.md`、SOURCE 文件清单及全知识根中均未找到对应 `knowledge_id` 或文件。故 `3C2A588E88A8` **不能作为无广告当前知识 ID**，该三份应进入“去插页后广告转写之间同文、尚无无广告转写”组。

按现有 72 份缺失历史 PDF 且命中插页的母集，纠正后的候选分流为 **15 份有无广告同文候选、7 份仅有广告转写互为同文、50 份暂无同文候选**，总数仍为 72；全库已知插页命中仍为 74（另 2 份属于现存 PDF 版次指纹不符）。这是分类纠错，不证明三份同文 PDF 相同，也不改变原始来源、正式知识、状态、四索引或向量。

## 后续门禁

优先从发布方或获授权渠道取得最终版完整报告，保存为**新的** SOURCE 批次并实算字节指纹；再核对封面、页数、图表、调查口径与 1.0／最终版关系。医疗和护理相关判断不能仅凭旧 OCR、新闻稿或同文指纹升格为现时事实。三份知识继续 `review/pending_review`，不刷新 `last_verified_at`，不进入 internal 向量；第三方广告不从历史 SOURCE 中原地删除。

<!-- PAISHU_META updated_at=2026-09-25T09:05:36+08:00 last_verified_at=2026-09-25T09:05:36+08:00 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
