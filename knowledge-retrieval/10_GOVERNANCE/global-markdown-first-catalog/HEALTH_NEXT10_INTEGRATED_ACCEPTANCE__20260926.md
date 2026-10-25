# 健康 review Next10：CIO 三组来源与主张审计集成验收

- 集成时点：2026-09-26T15:34:20+08:00（Asia/Shanghai）；operational Primary：CIO；知识库唯一 Owner：PAISHU；`mutation_authority=false`。
- 精确边界：[冻结选择](HEALTH_NEXT_WAVE_SELECTION__20260926.md)真 SHA-256 `d87ef62d969423398e247ccac3c5273b8ba84f65dddc23ad2e7245c7e33b2151` 的 10 个完整 `review/internal` ID，按 4/3/3 互斥。此验收只接受有界证据，不是正式知识重写、状态激活、权利许可或向量发布。
- 输入前态维持：r08 JSON `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；健康 559 r02 `210b217c13067c68311469b7343f7c9ea1644c308d66995a297d1b8cceb6d9e4`；全局 `catalog.json` `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`；知识根 marker `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`；本资产 SOURCE_INDEX `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`。这些是当前实算值，不代替各报告的内容结论。

## 子报告核收

| 组 | 唯一写入报告及实算 SHA-256 | Primary 独立字节/排他复核 | 接受边界 |
| --- | --- | --- | --- |
| A 01–04 | [A 组来源主张审计](HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md) `49516ccf2bd218786359ae97a3a1a2e558fbe7606aab0446b3fb09b824f49663` | 4/4 当前正式 MD、4/4 登记 SOURCE 真 SHA 与 r02、冻结简报及资产索引一致；四个完整 ID 无跨组重复。 | 年报镜像可支持发行者当年写过的窄事实，不是股转原站同版；NIFD 镜像加基金一方年报不能证明跨基金投资规律；南方基金一方资料未给乱码调查表数值。 |
| B 05–07 | [B 组来源主张审计](HEALTH_NEXT10_B_SOURCE_CLAIM_AUDIT__20260926.md) `ff2f97c9b765a12fa3197c4f50c1eb2b452a60e8c12f75b9dccdbd75a9673d85` | 3/3 MD、3/3 SOURCE 真 SHA 一致，完整 ID 只属于 B。 | CAFF50 一方页面确认报告存在，不证 65.77 原表；国办、财政部及辽宁人社资料支持窄年缴费上限；参保人数按各年口径，40% 替代率与收益预测未获支持。 |
| C 08–10 | [C 组来源主张审计](HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md) `c21d77d40b7b117d399cb08083079b56a75951ba3c2806eebbbc3be5088d7852` | 3/3 MD、4/4 SOURCE 真 SHA 一致，完整 ID 只属于 C。 | 糖尿病行业旧预测的实现值和错栏保持 hold；FAO 新登记 PDF 可证 2017 三地历史报告估计，但不等于旧 PDF 同字节；平安署名第三方 PDF 只证当时投资情景，不能证增长已实现。 |

Primary 逐项查看三报告中的完整 ID、当前 MD/SOURCE 指纹、主张行、实际读到的 URL/页段、原发或镜像身份、`verdict/confidence/use_policy`、敏感/版权与未核范围，并独立复算 10/10 当前正式 MD 与 11/11 登记 SOURCE 字节。三个子报告第一轮均可接受，无需等价重试；验收并不重审每份长报告全文。Root 提供的辽宁人社页面经 B 组实际读取，并由 Primary 再打开官方正文，只作 2026-06 年缴费上限窄证据。

## 10 个完整 ID 的集成使用结论

| 完整 ID | 可采的窄结论 | 仍须 hold / exclude 的边界 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-A6154BDDC0B6` | 公司署名 2017 年报镜像确载“未来计划不构成实质承诺”，仅 `supported/qualified` 历史归因。 | 无 2026 公司运营、医院或医保资质的原发核查；现时外推 `insufficient/hold`。镜像与已删旧 PDF 字节不符。 |
| `KB-71-HEALTH-REPORT-4725EB855D62` | 公司署名 2016 年报镜像给营收 206,498,649.93 元、上年 84,534,443.20 元；复算同比约 144.28%，仅 `supported/qualified` 当年披露。 | “行业领先”、当前高增长、投资收益 `insufficient/hold`；镜像非已核股转原站或旧 PDF 同版。 |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | NIFD 署名镜像中“参考组合收益较可预期”是作者 2024 观点，仅 `partial/qualified` 归因。 | NBIM/ATP 一方资料不证明跨基金可预测性、收益保证或中国适用；投资结论 `hold`。NIFD 原发版未取得。 |
| `KB-71-HEALTH-REPORT-CB6F45307E9B` | 南方基金一方可持续发展 PDF 与联合发布方页面仅支持 2024 同题报告曾发布：`supported/qualified`。 | “理财经理认为未缴费原因”表的题项/数值是 `/gid` 乱码；一方已读页未给该表，所有比例与排序 `insufficient/hold`。 |
| `KB-71-HEALTH-REPORT-C382882D26FF` | CAFF50 一方目录/发布会支持 2023 同题报告与发布事件：`supported/qualified`。 | 一方 PDF 附件需验证码，未读样本表与图；65.77 分及 12019 份问卷的原表/抽样口径 `insufficient/hold`，不得泛称全国平均。 |
| `KB-71-HEALTH-REPORT-BC1E549C72C9` | 国办 2022 原文与辽宁省人社厅 2026 问答支持个人养老金年缴费上限 12000 元：`supported/qualified`。 | 2022 封面与 2023 正文日期冲突；缴费上限不证明税务个案、投资收益或“储蓄转投资”已实现，相关主张 `hold`。 |
| `KB-71-HEALTH-REPORT-D4C60696979D` | 国家统计局原页支持约 10.3 亿为 2021 年末基本养老参保历史近似数：`supported/qualified`。 | 2022 与 2025 数值口径不同，不能把 10.3 亿写成 2026 当前；“替代率 40% 左右”缺分子/分母与群体，`insufficient/hold`；2030 万亿及荐股仍是预测/意见。 |
| `KB-71-HEALTH-REPORT-8E68544DD724` | 2015 左右证券转写中的 2020 年市场数是预测语气，仅 `partial/qualified` 归因。 | 封面 OCR 错栏、2014 基线 168/183 亿冲突；2020 实绩和 2026 市场/临床用途均未核，金额事实 `hold`。 |
| `KB-71-HEALTH-REPORT-52E9AECF754E` | 新登记 FAO 官方 PDF 文件页 7、53–54 支持其报告对东北尼日利亚、南苏丹、索马里截至 2017 年 6 月严重粮食不安全约 1580 万人的历史估计：`supported/qualified`。 | 不能改作全非洲、2026 当前或单一因果精确人数；新 PDF 真 SHA 与旧历史 PDF 声明 SHA 不同，不冒称旧字节恢复。 |
| `KB-71-HEALTH-REPORT-F30AAE4B1B90` | 平安证券署名的第三方托管 PDF 支持其在 2019 年提出“十倍空间”投资情景，可作 `qualified` 历史归因。 | 未核发行方原发 PDF、Euromonitor 原表、2026 可比实绩与收益；已增长十倍/必有并购回报一律 `hold`，确定性保证句 `exclude`。 |

## 权利、版本与后继

- 10 卡仍为 `review/pending_review/internal`、`last_verified_at=null`。公司年报、研究报告、论坛调查和 PDF 镜像的公开可读性不等于全文转载、商业再利用或 Provider/向量处理许可；一方网页也不替代版权裁定。FAO 新登记 PDF 的非商业署名条件须按原文执行，翻译、改编与商业复用另需许可。
- 三组均区分实际官方或发行者材料、第三方镜像、来源候选与已删除历史 PDF。CB6 调查表乱码、C382 一方 PDF 验证码、8E OCR 错栏与数字口径、F30 投资乘数底表是明确 blocker；不因“找到同题”就刷新来源、时间、权利或整文适用。
- 下一安全动作：依据各子报告逐 ID 补原发版次或原始样本/指标，只在具体图表、数字或版权争议需要时有界寻旧原件；任何正式 KB、SOURCE、四索引、权限、状态或向量变化另由 Root 冻结前态和授权。此集成报告没有执行这些动作。

本报告仅验收三份治理证据及其 10 ID 互斥覆盖。未修改正式 KB、已登记 SOURCE、四索引、r08、r02、全局目录、根 marker、数据库、向量、Provider、Portable、Live 或 Current。

## 写后只读验证

- Markdown-first：`ok=true`，80 资产、853 SOURCE、782 正式 MD、320 索引，`errors=[]`；既有第三方插入和来源权限失配风险没有因本批证据写入而消失。
- 知识 Skill 闭环：`ok=true`、`errors=[]`，仅验证结构与规则链。
- 在线 G10：`audit_mode=read_only`、`ok=true`、0 Finding、0 mutation，活动源/数据库 80/80，`changed_documents=missing_documents=enabled_extras=0`。这些通过项不等于 10 张 review 卡已获事实、权利或现时适用验收。

<!-- PAISHU_META created_at=2026-09-26T15:34:20+08:00 updated_at=2026-09-26T15:36:00+08:00 last_verified_at=2026-09-26T15:36:00+08:00 authority_scope=project-governance-evidence source_hash=sha256:d87ef62d969423398e247ccac3c5273b8ba84f65dddc23ad2e7245c7e33b2151 freshness_status=current supersedes=none superseded_by=none -->
