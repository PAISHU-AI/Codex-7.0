# DATE_NUMERIC110 集成验收：日期与数字的有限历史证据，不是整文激活

- 日期：2026-09-29（Asia/Shanghai）；唯一知识库负责人：PAISHU；`mutation_authority=false`。本文件只新增本地治理证据，不改变正式 Markdown、SOURCE、索引、状态、密级、向量、数据库或运行镜像。
- 冻结输入：r22 ledger SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 queue SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；accepted limited247 integrated SHA-256 `db8106482aaba7f8e4da9e2d9dccbf9202a72acdea66257869b20082353c89be`。启动时只读控制页 SHA-256 `aab8256c2cdc1cd1a6e05f9178aba8c7fd5ccbb75d80aa520ddc904c69107c66` 是状态检查点，不授予写控制页权限。
- 精确范围：limited247 主因 `ambiguous_time_hold` 100个 + `numeric_unverified_hold` 10个，共110个完整 knowledge_id；升序逐ID加换行 SHA-256 `d33664ca79477a4f990d0de50c350ee545a87ee6e2614ecfdcbeeed32574a979`。其余137个 limited247 和已审前238、HEALTH48不在本次范围。

## 分区证据与修复

| 证据文件 | 独占集合 | 本次能支持的窄义结论 | 整文结论 |
| --- | ---: | --- | --- |
| [PART0](DATE_NUMERIC110_PART0__20260929.md)，SHA-256 `c620cfb0ae494dd60590028dc3df363e1188f2bf3048052e2e0f1304d6ae5b00` | 偶数索引55：资料期52、数字3 | 5项第一方独立历史事实可定位；50项主张/期间待证。其中原写48项 `not_run`，已由下述补件纠正。 | 55/55 `review/hold` |
| [PART1](DATE_NUMERIC110_PART1__20260929.md)，SHA-256 `8f8202e741c8b4d3d108ab9fb226a3478475c7df3d13ef3f644cdc5b481d6ce7` | 奇数索引55：资料期48、数字7 | 1项发行人未审计历史数字独立吻合；3项第一方只部分支持题旨/措辞；51项不足。其中48项 `NR` 同样由补件逐项处置。 | 55/55 `review/hold` |
| [Primary 首验修复补件](DATE_NUMERIC110_PRIMARY_SEARCH_COMPLETION__20260929.md)，SHA-256 `a087411f4f5bb5827d5e781998ffc8a8a3bc9f479529e51f703c006d2a2772ee` | 原 `not_run/NR` 96个，完整ID digest `59889f1c8b8bde34f117aac3cd6934440529ffbed31044e4f97808bf66aab9b1` | 58个按28个可识别发行方/报告族查询组做有界一方入口检索；38个因原发身份不可靠而明确 `identity_insufficient/not_run`。不把未检索称 `not_found`。 | 96/96仍hold |

Primary 独立读取两子报告并逐行重算：55+55=110个不同完整ID，合集 digest 与冻结选择一致；110份现行MD与110份登记SOURCE真SHA均与r07同ID字段相符，110个报告 SOURCE 行位均在现存转写文件边界内，报告同行含正确MD/SOURCE哈希与SOURCE ID，零遗漏/漂移。各分区 SOURCE 定位附近的狭义联系模式均未命中，但**不**据此作整文隐私放行。抽核国家统计局2018公报、健合2017港交所发行人公告及罗兰贝格官方 PDF 的真实页面/页数/时点；以下结论只引用短事实，不拷贝联系人或原文长段。

## 日期、数字和同版关系的实际结果

- 第一方独立历史事实6项（PART0的5项 + PART1的1项）只覆盖各自已登记短卡的一条窄命题。例如[国家统计局2018公报](https://www.stats.gov.cn/xxgk/sjfb/tjgb2020/201902/t20190228_1768642.html)在2019-02-28发布，表1的分母是2018年末总人口139538万人；[健合2017中期公告](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/0822/ltn20170822852_c.pdf)的分母是截至2017-06-30六个月的发行人合并财务，30物理页、未审计，收入为人民币3,551,415千元。**官方网页/公告与登记旧券商或行业PDF不是同一原件**，不能拿其发布日填旧PDF `source_date`，也不能把当年数字当2026现时事实。
- PART1的3项 `partial` 仅说明第一方公开材料对应部分主题；其余101项的短命题仍未获足够第一方底表、明确资料期或同版来源。另一个新增[罗兰贝格2017-05-15发布页](https://www.rolandberger.com/zh/Insights/Publications/%E5%8D%83%E4%BA%BF%E4%BF%9D%E5%81%A5%E5%93%81%E5%B8%82%E5%9C%BA%EF%BC%8C%E8%9B%8B%E7%B3%95%E8%B0%81%E6%9D%A5%E5%88%86%E4%BA%AB%EF%BC%9F.html)附[20页官方PDF](https://www.rolandberger.com/publications/publication_pdf/the_winning_strategy_for_china_nutrition_industry_in_the_13th_five_year_period_a.pdf?v=712824)：能确认同题公开发行及当时研究/预测时间框架，却未逐项证明 PART0-28 短卡所述美国市场规模、品类结构和旧PDF字节同版，仍 `hold`。长城证券官方周报搜索索引出现 PART0-41 同题，但打开超时，只留 `search_hit_access_failed` 线索。
- 对96个首验未检索项，补件只完成“可检索身份/安全边界/有界入口”层。58个可查询项中，1个同题官方 PDF 实际打开而旧字节同版未证，1个官方索引命中但打开失败，56个在本次指定官方域/报告族查询下未定位可打开精确原版；38个原发身份不足未外搜。不得把这些数解释为110项一方同版全部核验、报告不存在或正式知识可激活。
- 旧 PDF 历史缺失与当前第一方材料可得独立登记；SOURCE的真实 SHA 是现存 Markdown 转写字节，不证明旧PDF同版。`publication_date`/封面年份/网页归档路径/数据覆盖期/政策签发日各有不同含义。本轮不改任一正式 `source_date`、`last_verified_at`、`review_due_at` 或生效期。

## 处置与最小下一动作

| 层级 | 数量 | 当前可用性 | 尚缺 |
| --- | ---: | --- | --- |
| 一条历史事实获独立一方支持 | 6 | 仅本地、带资料期和原发行人/机构归因的有限事实；整文仍hold | 旧原件/同版、再使用权、完整隐私、当前适用与Owner接受 |
| 一方材料只部分关联 | 3 | 只能写“相关背景”，不能复述旧短卡完整主张 | 原报告同版与主张逐项对齐 |
| 短命题不足或身份/入口未定 | 101 | 仅保留已登记SOURCE定位；不可作为现时事实或对外数字 | 资料期/分母/原图、可信原发身份、一方原版与权利门 |
| 正式整文 `review/internal/hold` | **110** | `activation_ready=false`；`exclude=0`（证据不足不等于已证伪） | PAISHU对具体版本的正式复核及独立平台权限；本证据不自行发起发布 |

本批的“完成”仅指110个ID的有界分流、局部可追溯证据和首验问题修复；**不是全库治理闭环，也不是这110份整文时效性已通过**。不删除/覆盖登记 SOURCE，不向外送 confidential 或个人信息，不修改四大治理索引、Provider/集合、Portable/Live/Current。

<!-- PAISHU_META created_at=2026-09-29 updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a freshness_status=partial supersedes=none superseded_by=none -->
