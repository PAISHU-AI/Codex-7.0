# 健康 r12 Next15：CIO 有界审计集成验收（2026-09-26）

仅验收 15 个 `review/internal` 完整 ID 的代表主张、来源身份/时点与权利风险，`mutation_authority=false`。冻结选择 [`HEALTH_R12_NEXT15_SELECTION__20260926.md`](HEALTH_R12_NEXT15_SELECTION__20260926.md) 真 SHA-256 `b13c745c8dcf09e42b171480ece142fd80581fcfb5d1433e8e6273b4d3be6f93`；健康 r12 JSON 前态 SHA-256 `dfa2dff7e34cf97e3f714274fca249b2b48af035278ffbf1ece994a782873499`；全库 r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。A/B/C 各 5 项、完整 ID 零交集；Primary 全文验收三报告的实际读取范围、主张拆分、七值 verdict/confidence/use_policy 与限制：

| 子报告 | 最终真 SHA-256 | 目标 |
| --- | --- | ---: |
| [`A`](HEALTH_R12_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md) | `343c9e8ec8ea230df306a1207e232316e77ef52da9bc33e62011dd6db1025d68` | 5 |
| [`B`](HEALTH_R12_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md) | `930cab638173a9e5bb0628f97361d1ebca9a08f9671246f6f492fbf2fdcc569f` | 5 |
| [`C`](HEALTH_R12_NEXT15_C_SOURCE_CLAIM_AUDIT__20260926.md) | `0542ee4da3c7039324e1a2990b744831673cf83550feb80bcff3bdc1fddb9b8c` | 5 |

15 正式 MD + 15 登记 SOURCE 的现存字节与冻结简报 30/30 相符。公开网页可读不改变正式 `access_tier=internal`；SOURCE 转写不等于历史 PDF 同字节。政策后发版本只核对应历史/现时子命题，不倒填旧研究当时的依据；抽查不等于全文。三报告均无高风险 `usable`，15 整卡维持 `review/hold`。权利风险已审不是复制、转载或商业使用许可。

## 逐 ID 有界接受与未闭门

表内短 ID 均加 `KB-71-HEALTH-REPORT-` 前缀。`claim_evidence=true` 只表示外部正文定点测试原代表主张某个拆分子命题，可能支持、限制或排除原句；不表示原句整体成立。15 项第三方旧报告的一方同版身份未建立，本批 `first_party_version_checked` 均为 `null`。

| 序/报告行 | ID 后缀 | 判定与使用边界 | `claim_evidence` | 最小未闭门 |
| --- | --- | --- | --- | --- |
| A01 L7–12 | `9FA323BBF710` | “功能食品”为市场术语，不能当统一法定可声称类别；食品安全法窄边界 `qualified`，混称 `exclude`。 | true | 各产品注册/备案、标签及报告授权。 |
| A02 L14–19 | `B903DBC8496C` | 富达原站仅证2021年轻受访者目标155万/平均31岁始储蓄的发布归因 `qualified`；非全国普遍需要或建议。 | true | 原PDF问卷/样本/加权及许可。 |
| A03 L21–26 | `B1854784BD0F` | 梅花网296报纸/265杂志/477网站原方法未读 `hold`；监测样本和刊例值不得外推全国实际支出。 | null | 2017同版方法、抽样和图表。 |
| A04 L28–33 | `84618ABEEB9B` | 官方规范证药妆/医学护肤违法医疗暗示及功效评价边界；旧分类作当前路径 `exclude`。 | true | 逐产品NMPA备案、试验与法规专业复核。 |
| A05 L35–40 | `7FE37C80742C` | 珀莱雅公告窄证拟投106万/认缴53%、已签协议 `qualified`；公告日已设立/交割 `exclude`。 | true | 后续工商、出资、财报与产品功效。 |
| B06 L5–9 | `C6C1DEF14FEB` | 云南旧稿官方批准未证；2010/2012医疗旅游数原表未读 `hold`。 | null | 精确文号、版本及市场统计。 |
| B07 L11–15 | `C78D94DBB70C` | 第一财经原问卷为医疗健康消费计划36.51%，非“近99%”；原转述 `refuted/exclude`。 | true | 亿翰原版、完整题干及多层分母。 |
| B08 L17–21 | `992AD921012A` | 官方系统转述2019-09基本养老受托到账7992亿可窄 `qualified`；1179.40亿社保持仓非同池。 | true | 发布会原稿、社保重仓逐笔底表。 |
| B09 L23–27 | `ACB5DD7936E1` | 易观21.9亿为累计终端监测覆盖，非养老用户；5.2亿月活同版/去重未核。 | true | 易观同版方法及养老细分用户定义。 |
| B10 L29–33 | `BC94CAC0D642` | 重庆2010、广东2013地方规则可窄历史 `qualified`；旧征求/试行版非2026全国政策。 | true | 广东征求稿与正式修订、现行药采规则。 |
| C11 L7–11 | `907107EC645A` | 公司年报镜像窄证汤臣2017集团财务；保健品长期成长/分部表现仍非已证。 | true | 公司原托管年报、分产品后验与研报版次。 |
| C12 L13–17 | `AEC5F3709D63` | 南京新百原披露窄证2018取得Dendreon控制权；PROVENGE 40亿美元理论市场/疗效/收入 `hold`。 | true | Dendreon销量与FDA/中国监管、临床原证。 |
| C13 L19–23 | `C3E0E72FE1B8` | 基金8.32%/110.41%/Sharpe2.60无同区间净值/方法，不作可复算收益 `hold`。 | null | 2019定报、份额/费用/截止日和波动率。 |
| C14 L25–29 | `CAA05AD14D42` | 2017农业部“先打后补”试点为窄历史政策；疫苗市场数与翻倍预测 `hold`。 | true | 天风原图/模型、分病种销售与现行政策。 |
| C15 L31–35 | `B764F14ECE41` | 2017公立医院药品加成取消窄 `qualified`；IVD必然增长的商业因果 `hold`。 | true | 省级价格、企业分业务实绩及反事实。 |

本批 12 项有某拆分子命题的直接外部正文，3 项虽完成有界审阅仍缺直接主张证据。原句 `misleading/refuted` 均 `exclude`，`insufficient/disputed/not_factual` confidence 均 `not_assessed`，高风险无 `usable`。第一财经调查的一方原数反证二次报告“近99%”；珀莱雅正式公告区分签约与已设立；公司、监管、基金和疫苗证据各限自身口径。未见图像的 OCR 数字没有被授事实状态；不可读原件、搜索摘要或同题新版不算旧同版。

## r13 台账与正式边界

r13 仅能改变这 15 完整 ID，其他 544 record 深度相等；本批 `representative_claim_checked` +12、`first_party_version_checked` +0、`rights_checked` +15（风险审阅非许可），链路排重 161→176。`current_applicability_checked`、`owner_accepted` 仍不变。没有任何可自动转 `active` 或对外发布候选；正式 KB/SOURCE/四索引、status/access、数据库/向量、Provider、Portable、Live、Current 均禁写，confidential 不外送。Root 独占全库控制页与正式处置门禁。

<!-- PAISHU_META created_at=2026-09-26T21:58:04+08:00 updated_at=2026-09-26T21:58:04+08:00 last_verified_at=2026-09-26T21:58:04+08:00 authority_scope=project source_hash=sha256:dfa2dff7e34cf97e3f714274fca249b2b48af035278ffbf1ece994a782873499 freshness_status=blocked-review supersedes=none superseded_by=none -->
