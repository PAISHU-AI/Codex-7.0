# LOCATOR128：历史定位短卡第一方身份与权利边界集成验收

- 业务日：2026-09-29（Asia/Shanghai）；唯一知识库负责人：PAISHU；`mutation_authority=false`。本报告仅集成已有 128 份 `qualified_local_locator_only` 短卡的新旧证据，不是整文激活回执。
- 前态：控制页 `FULL_LIBRARY_CLOSURE_CONTROL__20260929.md` SHA-256 `f53ecc11298ea53ac0a38778213b3e7bcc6ba3fecf7aae61ad6d166c53eea784`；r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 `REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；limited247 集成 SHA-256 `db8106482aaba7f8e4da9e2d9dccbf9202a72acdea66257869b20082353c89be`。本批未改这些前态文件。
- 精确选取：三份 `LIMITED247_PART0/1/2__20260929.md` 中有 `qualified` 的 161 个唯一完整 ID，扣集成报告保守降为 hold 的 33 个 ID，得 128 个。按 ID 升序逐项加换行的 UTF-8 SHA-256 `61f63daecbec48d2cd3b9d4a351ff321e0cec9b73a5e3016488121b4a98b5062`。偶数/奇数下标 64+64 分区无交叉、无漏项；与上一轮 DATE_NUMERIC110 的 110 个完整 ID 交集为 0，亦不包含 limited247 的 7 个 U7、1 个联系邻域、1 个占位等其余 hold 项。
- 接受证据：[偶数 64 项](LOCATOR128_PART0__20260929.md)最终 SHA-256 `45a093b16c7fc17de8a88e2fb55f7ba6c868268ee3d3d01befaf5f5a624d75f6`；[奇数 64 项](LOCATOR128_PART1__20260929.md) SHA-256 `eaf7a18b9ab65b12fbc0e301a4e9786d05a4a99ee931e521b2fa7b03216c122c`；[Primary 对 PART0 56 项 `not_run` 的逐 ID 可查询性补件](LOCATOR128_PRIMARY_QUERYABILITY__20260929.md) SHA-256 `7d3cff73d316adfac849cae6c3cf5d5585cb637c2cfb9f87f051ff6fbce57fc6`。两分区的完整逐 ID 当前 MD、登记 SOURCE 真 SHA、SOURCE ID、旧行位及访问结果见表格，r07 同 ID 字段给出绝对可解析的相对路径与完整 64 位指纹。

## 交叉验收与真实新证据

- Primary 独立重建 128 ID 与两分区：PART0 64 行/64 唯一，PART1 64 行/64 唯一，合并 128/128；128 份当前 MD、128 份登记 SOURCE 转写的真实字节 SHA-256 均与 r07 同 ID 匹配。两报告逐 ID 来源行位与 LIMITED247 或当前 MD 的 `SRC-ID:Lx-Ly` 完全相同；PART0 首候选有 19 处 `not_recorded`，修正后最终文件 64/64 非空，旧候选 SHA 已作废。128/128 仍 `review/internal/owner=PAISHU`，未改变正式知识状态、访问级别或 `last_verified_at=null`。
- 较早的 `HEALTH_559_EVIDENCE_COVERAGE__r07__20260926.json` 在这 128 项中代表命题标记 25、一方版本标记 5；较新的 [r23 旧证据台账](../../HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json) SHA-256 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed` 在同一集合中分别为 61 和 5，至少一个 C/V/R 旧证据标记的 ID 为 101。61 是较新旧证据中的**有界代表命题标记**，并非 61 份一方原版或整文采信；5 项版本标记均不证明本地已删除旧 PDF 的字节同版。
- 本批逐 ID 的主要工作分流为 **17 项**去敏公开一方发行方/报告族新查询、**96 项**已有同 ID 有界 hold 证据或同题不可合并边界复用且不重搜、**15 项**当前可核书目信息不足而未外搜；17+96+15=128。17项新查询的访问结果：7项有可读官方页面/PDF，但证据范围从同题目录、发行方报告族到后续不同年份不等，跨 ID 可指向同一页面；2项官方候选页面打开失败；8项本次有界查询未取得可读精确原发。这些是检索/访问状态，不是 17 项报告同版验收或全网不存在证明。
- 关键可复核例子：易观官网目录对一项旧报告提供同题列表与列表日，但详情超时；[安永原发 2023 年 3 月 PDF](https://www.ey.com/content/dam/ey-unified-site/ey-com/zh-cn/insights/strategy/documents/ey-parthenon-china-pension-report-2023-zh.pdf)实见 **22 个物理页**且回顾 2022 年政策；[FAO 原发目录](https://www.fao.org/agrifood-economics/publications/detail/zh/c/1476551/)可见 2020 年、作者/出版方和 DOI，但本次未成功读取中文 PDF；[美世 2023 年页面](https://www.mercer.com.cn/insights/total-rewards/employee-benefits-optimization/mmb-private-pension-report-2023/)不能替代本地 2022 报告；[魔镜 2024 年后保健品报告合集](https://research.mktindex.com/research/notebook/article_20241210)以及[中商 2019 年同系列报告](https://wk.askci.com/book/20190906/e89d302d337f412ba9c9a75a653a8147.shtml)均不能倒推本地旧题同版。网页发布日期、报告覆盖期与当前抓取时间分开，不用 URL 日期填正式 `source_date`。

## 用途边界与验证

- 128 项的 `qualified_local_locator_only` **仅可在本机内部按登记行位查看历史材料当时如何说**；它不支持对外转载、医疗或财务建议、投资评级、现时平台/政策结论、整文隐私放行、旧 PDF 同版或 PAISHU 对具体版本的正式接受。历史原件缺失与今天找到新来源可得分别记账；不得凭题名相似、后续报告或转写 SHA 激活知识。
- 这三份本批报告及补件经机械邮箱/中国手机号形态扫描 0 命中；这只约束报告输出，**不是 SOURCE 整文隐私审查通过**。外网查询仅公开书目题名/发行方，未发送登记 SOURCE 正文或联系人；所有 confidential/U7 项均不在本批。
- Markdown-first 全库验证：80 资产、853 登记 SOURCE、1148 正式 Markdown 版本、320 索引、0 error；保留已有 58 项第三方插页风险和 1 项 SOURCE 访问级别不一致信号，不在本批修正。知识 Skill 闭环验证 `ok=true`，`knowledge-base-architect` 本地只读测试 20/20 通过。在线 G10 由 Root 在本批集成后独立执行，此处不冒称已跑。
- 128/128 当前整文仍 `review/hold`、`activation_ready=false`；没有新增、禁用或更新向量，没有修改正式 MD、已登记 SOURCE、四索引、控制页、数据库、集合、Provider、Portable、Live 或 Current。下一次动作只能由确切完整 ID、现时文件指纹、一方同版/权利/隐私/适用性及 PAISHU 接受绑定的独立计划决定，不以本批计数自动更新正式状态。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a freshness_status=partial supersedes=none superseded_by=none -->
