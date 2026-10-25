# 健康 r11 Next15：CIO 有界审计集成验收（2026-09-26）

仅验收 15 个 `review/internal` 完整 ID 的代表主张、来源身份/时点与权利风险，`mutation_authority=false`。冻结选择 [`HEALTH_R11_NEXT15_SELECTION__20260926.md`](HEALTH_R11_NEXT15_SELECTION__20260926.md) 真 SHA-256 `3ad6e9f2092312e078bdd3b8f16e5e85079304eea42c76a3ee0ba5caf3895776`；健康 r11 前态 JSON SHA-256 `1afd16239d8c39d1848d1dda89bc937207396003c1dba3d164f85ff73ee19a7e`；全库 r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。A/B/C 各五项、完整 ID 零交集；Primary 全文验收了三报告的真实读取范围、七值 verdict/confidence/use_policy 和主张拆分：

| 子报告 | 最终真 SHA-256 | 目标 |
| --- | --- | ---: |
| [`A`](HEALTH_R11_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md) | `7d64705724a923ee2307deb5970243bf6aa5a49426481944adf51ec88828d455` | 5 |
| [`B`](HEALTH_R11_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md) | `65657d68a65d8f614d7bf5213e2bcc18be868370059ed4f2ebc06273e9416db2` | 5 |
| [`C`](HEALTH_R11_NEXT15_C_SOURCE_CLAIM_AUDIT__20260926.md) | `e8888c92019428b3cad5f7ed94b89adf0f6c8002b0a5e5da118162d92f024e39` | 5 |

C 报告首轮回传后的同一唯一写者补强 C11：西王 2016 年报附注页 133–134 明确 Kerr 80.00% 于 2016-11-01 交割；此前 C SHA `a84c...` 已作废，集成和后续 r12 只绑定上表最终真 SHA。三报告分别列现存 MD/SOURCE 指纹、原主张位置、实际读到的一方正文或不可读状态、版次、时间/指标口径、权利与未核范围；15 正式 MD + 15 登记 SOURCE 的现存字节对冻结表 30/30 相符。公开网页不改变正式 `access_tier=internal`，旧 SOURCE 转写不等于原 PDF 原字节，后发官方材料不倒填旧研报当时可知证据。全部整卡保持 `review/hold`。

## 逐 ID 主张边界与台账承接

短 ID 均加前缀 `KB-71-HEALTH-REPORT-`。`claim_evidence=true` 仅表示实际读取的外部正文定点测试了原代表主张某拆分子命题，可以是支持、限定或排除原句；不表示整句、整文、版权或 2026 现时适用通过。15 项旧第三方报告的一方同版身份均未证，`first_party_version_checked` 本批均为 `null`。

| 序/报告行 | ID 后缀 | 有界结论与用途 | `claim_evidence` | 最小未闭门 |
| --- | --- | --- | --- | --- |
| A01 L7–12 | `84164174B77C` | 国家统计局窄证 2021 年末 65+ 为 20056 万；空间消费因果 `hold`。 | true | 清渠原版方法、消费品类/平台底表。 |
| A02 L14–19 | `507C57A57C8D` | 2018 年末 60+ 为 24949 万/17.9% 可限时引用；2050 34.1% 预测及全国居家模式结论不作现值。 | true | 预测原模型与全国服务份额。 |
| A03 L21–26 | `6BB8A839CDC5` | 北京后发官方文件窄证 2023 机构床位入住不足半数；“98%有退休金”与共有产权回报仍 `hold`，错借比率 `exclude`。 | true | 同定义退休金原表、项目权属与收益。 |
| A04 L28–33 | `8F811315F6FC` | 丽水旧三阶段为研究规划意见；政府采纳/实现未读 `hold`。 | null | 原件、丽水正式规划及验收统计。 |
| A05 L35–40 | `76E7C48E7501` | 美团足疗近60%样本/图页不可读 `hold`；全国/2026 外推 `exclude`。 | null | 美团/优亿原报告、样本/原图。 |
| B06 L5–9 | `5A17454DD1CB` | 2018 国务院互联网医疗措施/意见窄 `qualified`；2026 近2000亿是旧预测非实绩。 | true | 沙利文原模型与同口径现时数。 |
| B07 L11–15 | `48AB1826FA7C` | GNC 2017 合并营收 24.53 亿美元/净亏 1.49 亿有 SEC 一方窄 `qualified`；美国 436 亿行业值 `hold`。 | true | 券商原统计类别与市场底表。 |
| B08 L17–21 | `4EFF708F5C30` | 3213.7→4150.3 亿元所算 CAGR 约6.60%仅算术一致，底数和类别仍 `hold`。 | null | 万联同版原表、数据定义、图像。 |
| B09 L23–27 | `64363A8A4A6F` | 87.44% 基金仓位为旧券商估算、当周养老基金批复清单未读 `hold`。 | null | 估算模型、监管批复与基金定报。 |
| B10 L29–33 | `8599E1949CC7` | 淡马锡 2019 净组合值 S$313bn 与十年 TSR9% 窄 `qualified`；将两家官方确数合计8000亿美元 `exclude`。 | true | 第三方2019排名方法、GIC资产估算口径。 |
| C11 L7–11 | `76E4FAAC7A72` | 公司年报窄证 Kerr 80% 于2016-11-01交割 `qualified`；2020翻倍/协同 `hold`。 | true | Kerr分地区后验收入与预测模型。 |
| C12 L13–17 | `8E374F7C36FD` | 双箭2018集团营收/利润窄 `qualified`；旧2019Q1 +50–100%若作实绩被+196.59%反证，`exclude`。 | true | 养老分部财务与券商版次。 |
| C13 L19–23 | `7825F6227B13` | 安琪酵母2017集团财务窄 `qualified`；保健品下一增长点是券商意见，非已证分部事实。 | true | 年报分部/后续同口径及修订影响。 |
| C14 L25–29 | `5A7A1220B064` | 金达威公告窄证拟1亿美元/4.77%及后续付款，权属/收益仍待审；iHerb净利矛盾 `hold`。 | true | 后续持股凭证、iHerb一方财务。 |
| C15 L31–35 | `6E991B2E4830` | 公司原披露将养老点和用户库描述为计划/培育；50点已建、40万真实活跃用户缺底表 `hold`。 | true | 募资/运营实绩与用户定义、同意/去重。 |

共 11 项拆分子命题有直接外部正文，4 项审后仍缺足够直接主张证据；15 项权利风险均已逐项审阅，商业转载/图表许可没有取得。A/B/C 报告的 `misleading/refuted` 原命题均 `exclude`，`insufficient/disputed/not_factual` confidence 均 `not_assessed`，高风险无 `usable`。原件缺失不是通用停止门，但 OCR、转载、搜索摘要、相似或新同题文件均不获旧同版字节认证。

## r12 及正式边界

r12 只能增量修改这 15 个完整 ID，其他 544 record 深度相等；本批 `representative_claim_checked` +11、`first_party_version_checked` +0、`rights_checked` +15（风险识别非许可），链路排重 146→161。`current_applicability_checked`、`owner_accepted` 均不变。无 `active`、对外发布或现行医疗/金融决策候选；正式 KB/SOURCE/四索引、status/access、数据库/向量、Provider、Portable、Live、Current 不得写。Root 独占全库控制页，任何正式处置需另过精确权利、Owner、预哈希与权限门禁。

<!-- PAISHU_META created_at=2026-09-26T21:39:01+08:00 updated_at=2026-09-26T21:39:01+08:00 last_verified_at=2026-09-26T21:39:01+08:00 authority_scope=project source_hash=sha256:1afd16239d8c39d1848d1dda89bc937207396003c1dba3d164f85ff73ee19a7e freshness_status=blocked-review supersedes=none superseded_by=none -->
