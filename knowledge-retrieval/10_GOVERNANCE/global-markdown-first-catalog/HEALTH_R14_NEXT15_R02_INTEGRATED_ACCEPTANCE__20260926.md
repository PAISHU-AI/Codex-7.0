# 健康 559 r14→r15：15 ID 有界来源／代表主张集成验收

- 验收时间：2026-09-26T22:55:45+08:00；知识库唯一负责人 PAISHU；CIO Primary；`mutation_authority=false`。
- 唯一有效选择：[r03 修订选择](HEALTH_R14_NEXT15_SELECTION__r03__20260926.md)真 SHA-256 `959c6398b1d95c43dd512af7bc695b20937991eecdc44c957cd834e0a42d8d5a`；前态 r14 JSON 真 SHA-256 `1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d`。旧无后缀和 r02 选择均为保留的失效证据，不进入本次有效绑定。
- 三个互斥报告及写后真 SHA：A [五 ID 审计](HEALTH_R14_NEXT15_R02_A_SOURCE_CLAIM_AUDIT__20260926.md) `b3117b38dc08c17cba3ea84490203bda76dedb1c1a58c04ece7410b8cb289d92`；B [五 ID 审计](HEALTH_R14_NEXT15_R02_B_SOURCE_CLAIM_AUDIT__20260926.md) `c16b20cbc67cf8cc411b67f1d167d72787fa4ba0081715939fdb648b729d1025`；C [五 ID 审计](HEALTH_R14_NEXT15_R02_C_SOURCE_CLAIM_AUDIT__20260926.md) `3baec3b9f86567cb245bda3408be7d37c658b66c74703ab91adf7190d3053afc`。CIO 逐节复读三份报告并复算每份 SHA，未把子 Agent 完成当作自动验收。

## 互斥性、真实字节与判定口径

15 个完整 ID 唯一，A/B/C 交集 0，与 r14 已审 191 集交集 0；新 B10 `800A59B0EF49` 对旧专项全根扫描无命中。三个报告逐项重算 15 正式 MD 与 15 登记 SOURCE 转写 SHA，CIO 再按 r14 的每条 `path` 与 `source_links[].path` 复核，30/30 当前字节匹配。历史原 PDF 多数/全部缺失，登记 SOURCE 的 SHA 只证明**当前转写**，不能证明旧 PDF 原字节或全文图表。B 组实查五旧 PDF 路径缺失；其他组按现存来源卡和可得材料分列，不将新 PDF/网页冒充旧原件。

| 组 | 完整 ID 尾码（均以 `KB-71-HEALTH-REPORT-` 起始） | 外部正文定点子主张 | 一方旧报告同版 | 权利风险已审 |
| --- | --- | ---: | ---: | ---: |
| A | `24E59CF38171`, `2A74EC676207`, `42E095FC8724`, `7769DE9099A0`, `D579DF700953` | 4/5 | 0/5 | 5/5 |
| B | `543751973D2C`, `2571A407DF4B`, `60068B7D4B26`, `C3036DE03523`, `800A59B0EF49` | 3/5 | 0/5 | 5/5 |
| C | `BA4E904E2DF2`, `C80D31C5BF53`, `D55EE03FDE74`, `FDC6D66DE752`, `24B1473EFADE` | 2/5 | 0/5 | 5/5 |

`direct_external_subclaim=true` 共 9/15，仅对报告内拆分并实际定点的历史窄事实、机构自述或法规定义；不是 9 篇全文核准。A02 的 `true` 只及**第三方托管的招商证券署名 PDF 的题名/日期身份**，没有发行者受控同版确认；A04 的政府历史统计不能代原商业报告版次；B06 的 NBIM 年报不能代兴业研报；C12/C15 的公司季报不能代第三方研报。保留 `first_party_same_version=null` 15/15、整文现时适用与负责人接受 null 15/15。15/15 权利风险已审不等于获得复制、商业复用或 Provider 许可，全部 `review/internal/hold`。

## 新风险与可受控的下一动作

- `C80D31C5BF53`：当前正式 MD 的整份 `publisher=国联证券` 与转写首页“并购优塾”不符；国联证券仅为图表来源。C 组已读试读 PDF 19 页而旧转写记 20 页，不能用同题短版直接替换。修订需精确旧 SHA、来源身份/权利、PAISHU 接受及正式版本门，本轮未改。
- `FDC6D66DE752`：转写将食品表述为肿瘤“辅助治疗”。在现时食品宣称规则下该**下游医疗表述**标 `misleading/exclude`，不代表已经临床反证该具体产品；正式原文/状态未改。应先隔离该句的内容生产使用，查产品类别、批准功能与医学证据。
- `C3036DE03523`：`publication_date:2000` 与文内 2013–2014 资料不相容，且全 OCR；“最新”无时点锚。禁止以该元数据或图表数值作现时事实，待合法原版和一方统计；未推断新日期。
- `543751973D2C`：NBIM 2018 年末实际股票 66.3% 不等于后来 70/30 战略基准；不能把当年目标写作实际配置。其余投资解释仍待核。
- 旧 B10 `E209D5109DA6` 与 Batch42 已审 `02B5484048DA` 为同一底层杭州贝壳报告的不同转写，虽字节不同不得重复计为新来源；本批已剔除。所有其他未证数值、市场规模、产品功效和金融预测继续 `insufficient/hold` 或对误导原表述 `exclude`，以各分组逐项裁定为准。

## r15 台账允许的精确增量

仅上述 15 record 允许改变，另 544 条须深度相等；`representative_claim_checked=true` 134→143（+9）；`rights_checked=true` 215→230（+15）；`first_party_version_checked=true` 15→15（+0）；已审排重 191→206；`scoped_source_audit_ids` 297→312。`current_applicability_checked`、`owner_accepted`、`original_byte_match` 不变；15 项正式状态、访问级别、`last_verified_at`、知识正文、登记 SOURCE、四索引、数据库、向量、集合、Provider、Portable、Live、Current 均不变。后继 JSON 的新增输入须绑定本选择、A/B/C 报告和本验收的真 SHA；全部旧输入报告亦须实算 SHA。任何数量、身份、权利或指纹不合则 r15 不得交付。

<!-- PAISHU_META created_at=2026-09-26T22:55:45+08:00 updated_at=2026-09-26T22:55:45+08:00 last_verified_at=2026-09-26T22:55:45+08:00 authority_scope=project source_hash=sha256:959c6398b1d95c43dd512af7bc695b20937991eecdc44c957cd834e0a42d8d5a freshness_status=blocked-review supersedes=none superseded_by=none -->
