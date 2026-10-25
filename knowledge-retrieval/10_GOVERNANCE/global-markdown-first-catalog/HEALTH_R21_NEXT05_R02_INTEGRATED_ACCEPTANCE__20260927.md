# 健康 559 r21→r22：r02 五项新审与旧专项补发现集成验收

- 业务日 2026-09-27（Asia/Shanghai）；知识库唯一负责人 PAISHU；CIO Primary；`mutation_authority=false`。唯一有效[五项修订选择 r02](HEALTH_R21_NEXT05_SELECTION__r02__20260927.md)真 SHA-256 `5b97ba00b75e82feca762d926c2315dae3f6d453557f786e236b85b7c4c0d383`；[r21 JSON 前态](HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json)真 SHA-256 `61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66`。r21 旧有界专项[54项逐ID JSON](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.json)真 SHA `cd4dcd1d5518d19e5445eed45ac1672f3cf28914a03fa59b93dd46afbd346b67`、[阅读版](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.md)真 SHA `b41e04232e4427829583720a05aa74e87d193494826879ee8e7fe6029422266e`。Root 独占全库总控，本件不改。
- r21 的旧排除集319之外，另有53个完整ID具 `scope=bounded_source_or_claim_audit`，1个仅 `bounded_source_search`。初选15项中的10项撞入前者，因此旧[15项初选](HEALTH_R21_NEXT15_SELECTION__20260927.md)及其 A/B/C 初稿/格式修复稿**不接收为 r22 输入**；它们的原字节只保留为失败审计轨迹，不能计为本轮新增。Primary 在新文件名下重新读本机五项 MD/SOURCE 和相应一方正文，独占撰写 r02 [A](HEALTH_R21_NEXT05_R02_A_SOURCE_CLAIM_AUDIT__20260927.md) `f9bead96557ffcf3093eda4ff97e945540bc7a6d7b167f266095531f605f3896`、[B](HEALTH_R21_NEXT05_R02_B_SOURCE_CLAIM_AUDIT__20260927.md) `3cb896296808584979c10c01c84fdcf41ccbfad9fd102ef83a4e029c9003557c`、[C](HEALTH_R21_NEXT05_R02_C_SOURCE_CLAIM_AUDIT__20260927.md) `d3c3d793d4baa37a5acd4ad9fb0dd854f67d569459e2efd1ff98d453a2e885cf`，固定机器解析器认1/2/2条且 ID、三判定字段与 r02 逐项匹配。这是首验失败后的实质排重/Primary修复，不以等价旧报告重贴标签。

## 真实增量、互斥和处置

五个完整 ID 与原319排除集、补发现53旧有界专项、旧同底层其他转写交集均零；前态 `representative_claim_checked`、`first_party_version_checked`、`rights_checked` 在五项均为 `null`。五份正式 MD 与五份 SOURCE **转写 Markdown** 当前真实 SHA、source_id 与 r21/r02 一致；历史原件均为 PDF 且已缺失，不重算旧 PDF 字节、也不把今日一方网页/PDF 授成旧报告同版。

| 组 | 完整 ID 尾码（前缀 `KB-71-HEALTH-REPORT-`） | 一方正文窄子主张 | 历史旧同版 | 权利风险已审 |
| --- | --- | ---: | ---: | ---: |
| A | `36FE4369C504` | 1/1 | 0/1 | 1/1 |
| B | `04E31FC3D018`, `0C140EAD54BF` | 1/2 | 0/2 | 2/2 |
| C | `21A89477CB99`, `0BC5298DBBEA` | 1/2 | 0/2 | 2/2 |

本轮 `direct_external_subclaim=true` **3/5**，只支持2019清华全球产业研究院发表双轨框架、Blackmores FY2018 当期公司财务数、国家统计局2018人口占比这三个**窄且旧时**事实；不是三篇整文正确、同版、医疗/投资现时使用或外发许可。`first_party_same_version=true` 0/5；`rights_risk_reviewed=true` 5/5仅核限制/缺口，无商业重发许可。五项继续 `review/internal/last_verified_at=null/hold`，不授 `usable`。

具体风险：A 的宽题名“清华”应精确到清华大学全球产业研究院 2019-04-19 发布《双轨拉锯》，官网全文 PDF 现404，本地转换124页 vs 文件名123页不能判旧同版；B02 国联2021年对2025年约3273亿元是历史预测、文件名42页/转换43页、底表和许可未得；B03 长江 Blackmores 转写夹第三方引流页，转换18页 vs 内印17页，ASX官网4页 FY2018公告只核公司收入/NPAT，不核份额或健康功效；C04 平安2019养老地产报告只可窄核 2018 国家统计局60+/65+人口比例，不支持2030产业规模、当下地产收益；C05 西南2018兽用疫苗55.5亿元/2022行业规模均为预测，晚于研报的兽药通知不可倒证，兽用不得转成人用疗效。所有旧原件缺失和今日候选资料可得分列。

## 旧专项排重只改派生选择基线，不改旧 record

53个旧 `bounded_source_or_claim_audit` ID 的**当前既有字段、证据、路径、正文指纹和状态均保持深度相等**。r22 `next_selection_baseline.exclude_bounded_audit_ids` 可以从319显式追加这53个旧有界专项 ID（标识“旧证据补发现，非本轮新审”）和本轮五个新 ID，合计 **377**；这只表示未来普通**全新来源/主张**候选的排重门，不把旧局部核验升级成整文有效、权利许可或 Owner 接受。唯一 `bounded_source_search` ID `08BCCBECF95A` 保持来源检索 hold、可在另立互补主张批次时处理。r22 `summary` 应分开 `newly_audited_count=5`、`reconciled_prior_scope_count=53`，不把53计入本轮新审/rights/claim增量。

r22 建立后必须独立读回：**仅 r02 五个目标 record 变化、其他554深度相等**；559/559 正式 MD、567/567 SOURCE 关联及全部 `input_reports` 的当前真 SHA；五项状态/访问级别/核心知识不变，旧10项 record 不动。Markdown-first、知识 Skill、在线只读 G10 零 Finding 完成前不称本批验收。本报告仅新增治理证据，不改正式 KB/SOURCE/四索引/status/access、数据库、向量、集合、Provider、Portable、Live、Current，不删除或外发。

<!-- PAISHU_META created_at=2026-09-27T02:51:24+08:00 updated_at=2026-09-27T02:51:39+08:00 last_verified_at=2026-09-27T02:51:39+08:00 authority_scope=project source_hash=sha256:61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66 freshness_status=blocked-review supersedes=none superseded_by=none -->
