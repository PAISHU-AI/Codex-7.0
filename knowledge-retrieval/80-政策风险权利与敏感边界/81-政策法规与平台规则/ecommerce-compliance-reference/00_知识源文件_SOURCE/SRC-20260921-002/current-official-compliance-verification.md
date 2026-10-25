# 电商经营合规与平台规则官方来源核验

- 核验日期：2026-09-21
- 核验人：Codex evidence reviewer
- 知识库负责人：PAISHU
- 使用范围：internal
- 风险：high
- 使用策略：qualified；仅作为内部检查清单和官方入口导航，不构成法律意见

## 当前官方规范

| S ID | 规范/入口 | 官方来源 | 读取状态 | 生效或适用信息 |
|---|---|---|---|---|
| S1 | 《互联网广告管理办法》 | https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_d93a579afd45413e8576e4623fab348f.html | full_read | 国家市场监督管理总局令第72号，自2023-05-01施行。覆盖广告可识别性、真实性、审查、档案、直播广告等。 |
| S2 | 《网络交易监督管理办法》 | https://www.samr.gov.cn/wljys/gzzd/art/2023/art_09c394cce74f424a8d82dbc4811a11ec.html | full_read | 国家市场监督管理总局令第37号，自2021-05-01施行。覆盖网络交易经营者、信息公示、平台责任、交易与售后记录等。 |
| S3 | 《直播电商监督管理办法》 | https://www.samr.gov.cn/cms_files/filemanager/1647978232/attach/20261/c7ac0df71be943fc9fd99d68aa7fa6d5.pdf | full_read | 总局、网信办令第117号，自2026-02-01施行。覆盖直播电商主体、平台、直播间运营者和营销人员。 |
| S4 | 《网络交易平台规则监督管理办法》 | https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2026/art_85b474fc5a08494bb60ca6a280b98d7d.html | full_read | 总局、网信办令第116号，自2026-02-01施行。覆盖平台规则公开、公平、公示、个人信息、知识产权和消费者保护。 |
| S5 | 《中华人民共和国消费者权益保护法实施条例》 | https://app.www.gov.cn/govdata/gov/202403/19/513111/article.html | full_read | 支持真实全面信息、明码标价、承诺履行、经营者身份公示、退货与售后检查项。 |
| S6 | 《明码标价和禁止价格欺诈规定》 | https://www.moj.gov.cn/pub/sfbgw/flfggz/flfggzbmgz/202305/t20230511_478601.html | snippet_only | 官方索引文本支持明码标价、禁止虚假或误导性价格手段；直接读取本次失败。 |

平台入口证据另见同资产既有 `official-source-register.md`，以及电商平台矩阵资产的 `SRC-20260921-003` 修正核验记录。平台页面只作为当次复核入口，不能代替具体账号、类目、地区和活动规则。

## 主张判定

| C ID | 主张 | 判定 | 置信度 | 使用策略 |
|---|---|---|---|---|
| C1 | 电商经营应检查主体、商品资质、广告、价格、直播、交易、售后、履约、隐私、知识产权和平台规则。 | supported | high | qualified；内部检查清单，不是法律结论。 |
| C2 | 平台规则具有时间、主体、账号、类目、地区与活动条件，应在使用时读取官方最新规则。 | supported | high | qualified |
| C3 | 清单中的【待补充】字段是每次真实业务执行时填写的检查记录。 | not_factual | not_assessed | not_applicable；保留为 intentional placeholders。 |
| C4 | 只要通过本清单即可保证合规或免除专业复核。 | refuted | high | exclude |

## 使用边界

- 高风险行业、法律争议、行政处罚、医疗健康、金融和具体广告审查仍需专业人员复核。
- 法规和平台规则可能更新；每次执行必须记录 `checked_at`、官方 URL、适用主体、类目、地区和版本。
- 本记录不授予任何图片、音乐、字体、商标、案例、个人信息或第三方资料的使用权。
