# 健康 559 r18→r19 r02：15 ID 来源／主张审计集成验收

- 验收业务日：2026-09-27（Asia/Shanghai）；唯一知识库负责人 PAISHU；CIO Primary；`mutation_authority=false`。前态 [r18 JSON](HEALTH_559_EVIDENCE_COVERAGE__r18__20260927.json)真 SHA-256 `fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c`；唯一有效的[修订选择 r02](HEALTH_R18_NEXT15_SELECTION__r02__20260927.md)真 SHA-256 `6429d50ceee6e0e7041f896f49cac75b6c5f4b0afd9997d226c64db156b24af5`。原初选 `HEALTH_R18_NEXT15_SELECTION__20260927.md` 因 B08 与 r18 已审 CBNData 报告同底层而失效，保留其历史原字节，不纳入 r19 `input_reports`；原选择下 A/B/C 报告均未生成。
- 子 Agent 各独占互斥组，CIO 复算哈希、逐项读机器表与代表句、检查来源/日期/权利后接受；子 Agent 完成不自动等于验收。当前报告真 SHA：[A](HEALTH_R18_NEXT15_R02_A_SOURCE_CLAIM_AUDIT__20260927.md) `b1da3f33e37f57feef0f3cc3925e9782fa7fd3a53b9726501422b0adc9e4836d`；[B（Primary 修复后）](HEALTH_R18_NEXT15_R02_B_SOURCE_CLAIM_AUDIT__20260927.md) `898f7cc0a1bad31fa64ff7d411df56fcea4dc04c8cb23c7573c9f197dbde7b38`；[C](HEALTH_R18_NEXT15_R02_C_SOURCE_CLAIM_AUDIT__20260927.md) `d89bc873773e1e3ee5039e364d6a637ae91a32bac2efc3b4184ec866c9880f67`。

## 身份排重、字节和局部判定

15 完整 ID 唯一，与 r18 已审 251 集零交集，A/B/C 各五且组间零交集。旧全知识根逐项专项和同底层报告先排；r02 改用更密 9 字窗口/封面/目录检查替换旧 B08，不能凭相似度低断言独立版次。本批 A01/CF3F047890E8、B06/769544E7ABC9、B07/CC0C7A2F3F45、B08/EA7B6E37CD32、B09/F055F1976B4B、C12/D055824F279F/D359ED56F71E 均为已选卡与未选同底层转写，不把后者当第二份独立来源。全部 15 正式 MD 与 15 登记 SOURCE 转写当前真 SHA 符 r18；历史 PDF 均缺，新可得公司/监管资料不充旧研报同版或外部再用许可。

| 组 | 完整 ID 尾码（统一前缀 `KB-71-HEALTH-REPORT-`） | 外部正文窄事实／反证 | 旧报告同版 | 权利风险已审 |
| --- | --- | ---: | ---: | ---: |
| A | `5AEA96EA691E`, `C5C53E403CF5`, `CCC4053394D6`, `BE150E9332A3`, `B6FBAA6CF3D0` | 5/5 | 0/5 | 5/5 |
| B | `02E036C96BFF`, `2591909B5278`, `A46575E911B7`, `9846A7B33EDB`, `E8C58976165B` | 3/5 | 0/5 | 5/5 |
| C | `15BFCCDEB38F`, `7768570A3B66`, `862F99365E98`, `7CBFF3191F2A`, `CEDB49BE78C1` | 3/5 | 0/5 | 5/5 |

`direct_external_subclaim=true` 总计 11/15，只表示每卡某一窄历史事实由实读一方正文支持或对旧句构成限定反证，不是 11 篇全文正确、11 个独立底层数据源、现时适用或可发布。`first_party_same_version=true` 0/15，`rights_risk_reviewed=true` 15/15 仅风险审阅，许可 0。医学、金融、法律/市场经营高影响不授 `usable`；无原表/同版/许可为 `insufficient/not_assessed/hold`。15 项正式仍 `review/internal/last_verified_at=null`。

## 优先风险及首验修复

1. `B6FBAA6CF3D0` 金达威 2018H1 原研报把公司半年报中“保健品-胶囊系列”产品收入 **2.7819 亿元/集团占比 20.91%**笼统写作“全部保健品业务约 22%”；行业/产品分类与分母错置，原句 `misleading/exclude`。`C5C53E403CF5` 内层发行方待核而 SOURCE 署财富证券；集团收入/利润可定点核，但 3.4 亿/0.63 亿保健品分部缺原表。A 组部分发行人正文由第三方平台镜像承载，作者身份、托管路径与旧券商同版不得混同。
2. `2591909B5278` 2015-06-01 封面原署 QILU SECURITIES（齐鲁证券），卡片以之后的“中泰证券”为发行者是时间错配；2015-04“备案制+注册制正式落地”不能当成 2016-07-01 才施行的部门办法。`A46575E911B7` 旧句“保健食品不得在医院和药店出售”的**药店一律禁售**部分，与主管部门 2017 重庆药店兼营监管事实及 2018-02 辽宁省主管部门“大药房选购”提示相反，`misleading/high/exclude`；医院规则未由此裁定。B 报告初稿只用 2025 消费提示反证 2018 旧句，时间证据不足；Primary 在首次验收失败后自行补实读 2017/2018 一方正文、修订 B 报告并重算上述新 SHA，旧初稿 SHA `2984b0c7c426b67e752d0482134cb46d77937084ff80759c1e215e1c6af7e2a6` 不接收入台账。
3. `9846A7B33EDB` 今日第三方同题 PDF 显示 41 个实际页、43 个内印页，历史转写卡为 46 页；不能凭副本认原件同版/重发权。`E8C58976165B` 2019Q4/12 月阿里渠道数无数据商原表，不能泛化全国销售。`02E036C96BFF` 2011 医药估值含严重 OCR 乱码，不擅改数。
4. `7768570A3B66` 慧享福/策颐 2021 年报与另两编号同一底层，七普 2020-11 人口只证官方统计、不证商业项目收益；`862F99365E98` 标题称“60页”而旧转换记录 68 页、全 OCR，发行方/图权/项目财务未知；`CEDB49BE78C1` 2009H1 医药板块 1088 亿自定义汇总没有全体发行人底表，单份年报不可补证。

r19 只能改本 15 record，其他 544 深度相等；预期 `representative_claim_checked=true` 167→178（+11）、`rights_checked=true` 275→290（+15）、`first_party_version_checked=true` 仍 15、已审 251→266、`scoped_source_audit_ids` 357→372。生成时需重新对账 559 MD、567 SOURCE 关联和所有 `input_reports` 真 SHA，随后做 Markdown-first、知识 Skill、在线只读 G10 及独立读回复验。本证据不授权正式 KB/SOURCE/四索引/status/access、数据库、向量、集合、Provider、Portable、Live、Current、删除或外部发布写入。

<!-- PAISHU_META created_at=2026-09-27T00:27:54+08:00 updated_at=2026-09-27T00:27:54+08:00 last_verified_at=2026-09-27T00:27:54+08:00 authority_scope=project source_hash=sha256:fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c freshness_status=blocked-review supersedes=none superseded_by=none -->
