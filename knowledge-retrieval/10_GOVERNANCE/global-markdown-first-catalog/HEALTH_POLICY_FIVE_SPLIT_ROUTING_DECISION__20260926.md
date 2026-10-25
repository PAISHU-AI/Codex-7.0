# 五条政策纠偏：独立主题分流决定

- 业务日：2026-09-26（Asia/Shanghai）；知识库唯一负责人：PAISHU；本决定限于候选语义路由，`mutation_authority=false`、`retrieval_eligibility=false`。
- 输入：[语义身份门禁](HEALTH_POLICY_FIVE_SEMANTIC_IDENTITY_GATE__20260926.md)真实 SHA-256 `18f470e3ee483385ec8fe0a6abbc49a191b10f2b04110ab76a8f7fcf9f9e7ca5`；[原候选包清单](health-policy-five-prepublication/README.md)真实 SHA-256 `ece6fc286c5230b7665af4ee66a732cdfa12d1e5fbc325311069690aca642dc2`；r08 JSON 真实 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 选定的下一路径：**五条局部纠偏各自成为新的政策事实卡候选；五份旧行业/项目报告保持原 `knowledge_id` 与 `review`，两者以来源/纠错关系相连，不做版本替代。** 这不是正式新 ID 分配或入库批准。

## 候选主题与证据

所有五项的候选语义家为 `81-政策法规与平台规则`，但本表只选类目，不占用任何 Johnny.Decimal 条目编号；具体 `81.xx` 与稳定 `knowledge_id` 必须在正式落盘的精确目标计划中查重、登记且一次分配不复用。当前资产目录 `81` 中仅查到电商合规参考的两份正式知识；全局 `KNOWLEDGE_INDEX.md` 的题名扫描未找到下列五项的同题当前卡。该阴性仅限题名/ID 索引，不等于正文全库语义查重已完成。

| 候选键（非 knowledge_id） | 独立卡的严格主题与时间范围 | 旧报告关联 ID | 一方读取状态（2026-09-26） | 使用/权利边界 |
| --- | --- | --- | --- | --- |
| `CAND-81-PORTLAND-FRT-EXCEPTIONS` | Portland 市法典第 34.10 章的私人实体、公共场所与例外；区分 2020 公告和本轮可读现行条文 | `KB-71-HEALTH-REPORT-074FD6402746` | [§34.10.030](https://www.portland.gov/code/34/10/030)、[§34.10.040](https://www.portland.gov/code/34/10/040) 正文可读；条文页未明示本次文字更新日期 | 只作辖区/对象限定的事实卡，不作个案法律意见；网页全文再版或 Provider 权利未核。 |
| `CAND-81-CN-ESSENTIAL-MEDICINES-VERSIONS` | 中国国家基本药物目录的历史版次与 2026 版施行日，不含目录全量药品或个人用药建议 | `KB-71-HEALTH-REPORT-775C81CD57D6` | [中国政府网刊载的 2026 通知](https://www.gov.cn/zhengce/zhengceku/202607/content_7074868.htm)已由可读政府页面核标题、发文机关、2026-06-23 成文及 2026-09-01 施行；附件品种未逐项读 | 历史版次与现行版次分开；不能让旧投资报告的品种/收益判断借此生效；外送权利未核。 |
| `CAND-81-SH-9073-HISTORICAL-SCOPE` | 上海市“十二五”规划里的本市 9073 养老格局，明确为上海地方历史范围 | `KB-71-HEALTH-REPORT-DCB9B5017419` | [上海市政府原规划页](https://www.shanghai.gov.cn/shssewzxgh/20200820/0001-22403_597381.html)正文可读，页示 2012-03-28；本轮未穷尽全国及其他地方政策 | 不能把上海范围扩成全国统一目标，亦不证明旧项目 2026 年可行；转载/外送权利未核。 |
| `CAND-81-CN-FOOD-12TH-OUTPUT-TARGET` | 食品工业“十二五”规划中营养与保健食品 2015 年产值目标的历史性质 | `KB-71-HEALTH-REPORT-F396C4ADFBDA` | [工信部规划 PDF](https://www.miit.gov.cn/cms_files/filemanager/oldfile/miit/n1146290/n1146402/n7039597/c7062937/part/7062938.pdf)正文可读；“营养与保健食品制造业—发展目标”处为 2015 年目标，不是后验实绩 | 不能转写为 2026 市场规模或旧证券报告增长结论；PDF 原文复制/外送权利未核。 |
| `CAND-81-CN-PUBLIC-HOSPITAL-DRUG-SHARE-2017` | 2017 年试点城市公立医院药占比区域总体目标、实绩与单院阈值的区别 | `KB-71-HEALTH-REPORT-F493DE88FB31` | 原候选指向[国家医保局 2019 答复](https://www.nhsa.gov.cn/art/2019/12/3/art_26_2100.html)；本轮网页工具只见页头、直连超时，未重读关键正文 | 本轮维持 `source_read_gap/hold`；不能声称 2019 答复全文重新核过，更不能推断 2026 各院考核规则。 |

## 落盘前的具体门

1. 对五个严格主题各做一次正文级去重，确认没有现有当前知识已覆盖；查重结果与新 `81.xx`/`knowledge_id` 的首次分配必须登记，不能从旧 `KB-71-*` 自动改号。
2. 按新资产的物理三层，分别登记可复核的原始网页快照或合格有界 URL 来源卡及其真实字节 SHA；旧候选号 `SRC-20260926-001-0001` 至 `-0005` 尚未登记，**不作为新资产的既得来源编号**。来源页的阅读日期、成文/发布日期、施行日期和历史目标年分别填；访问失败则保留 `null`/`hold`。
3. 五份新 KB 卡只提炼各自严格主题，标 `fact/judgment/action` 类型、适用法域/时间、来源定位、冲突与禁用措辞；保持 `review` 和 `last_verified_at=null`，不得借新卡改变五份旧报告的状态或有效性。
4. 冻结新资产及全局目录、四索引、根 marker 和后继台账的精确目标/前态；完成来源再用权利和敏感级别检查、可恢复备份、相应 A1 与平台权限后才可正式写入。任何派生向量或 Provider 写入另按 A2 门处理；`review` 卡不进入默认检索。

当前仅选定语义分流，并未创建正式新知识、分配 JD/knowledge_id、登记 SOURCE、改索引、改旧报告、更新数据库或向量。旧 22 目标同 ID 替代计划保持历史候选，不能与这条新路线并行执行。

<!-- PAISHU_META created_at=2026-09-26T13:13:15+08:00 updated_at=2026-09-26T13:13:15+08:00 last_verified_at=2026-09-26T13:13:15+08:00 authority_scope=project-governance-decision source_hash=sha256:18f470e3ee483385ec8fe0a6abbc49a191b10f2b04110ab76a8f7fcf9f9e7ca5 freshness_status=current supersedes=HEALTH_POLICY_FIVE_ID_EXACT_LOCAL_TRANSACTION__20260926.md#execution-route superseded_by=none -->
