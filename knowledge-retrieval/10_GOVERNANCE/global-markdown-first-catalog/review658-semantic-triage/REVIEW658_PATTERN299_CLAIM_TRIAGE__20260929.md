# 299 项风险来源：历史有限命题与 hold 分流

- 负责人：PAISHU；性质为治理证据，`mutation_authority=false`。
- 完整机器清单：[REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json](REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json)。299 个完整 `knowledge_id`、现行 MD/SOURCE 路径与真实 SHA-256、候选 SOURCE 行位及 hold 原因均逐项列出。
- 冻结前态：r19 台账 SHA-256 `cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b`；r04 队列 `ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168`；格式审计 r03 `591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb`；脱敏定位 r02 `5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017`。

## 实际分流

| 互斥分区 | 有限历史命题候选 | hold | 合计 |
|---|---:|---:|---:|
| Primary：排序索引 `%3==0` | 27 | 73 | 100 |
| 子 Agent：`%3==1` | 20 | 80 | 100 |
| 子 Agent：`%3==2` | 52 | 47 | 99 |
| **全体** | **99** | **200** | **299** |

30 个 `current_third_party_insert_flagged` ID 全部只记 hold，没有读取其正文来提炼命题。其他 hold 中，45 项本轮未逐线复核；其余涉及联系人邻域、OCR、旧资料重复/水印、权利风险，或未找到可靠且独立的非敏感短命题。hold 不是判定源文件无价值，不触发删除。

99 条 `limited_claim_candidate` 均仅为登记 SOURCE 中可定位的一条历史作者陈述：保留时间范围和具体未核点，不把证券观点、市场预测、医疗描述或政策转述提升为 2026 年事实、投资/临床/法律建议。SOURCE 其他位置仍存在模式风险；选中行及至少前后两行避开了邮箱、电话、联系人与专有信息线索，但**不构成整份来源隐私放行**。原 PDF 同版、图表/OCR、第一方当前依据、外部/商业再版权利及 PAISHU 对当前知识版本的验收均未完成。因此全部维持 `review/internal`、`suggested_disposition=unknown`、`whole_document_reviewed=false`、`activation_ready=false`。

## 验收

集成验收复算了三份分区证据与四份前态指纹；299 个目标 ID 唯一，99 候选与 200 hold 零交叉且完整覆盖；30 第三方插页项全在 hold。299/299 当前 MD 和登记 SOURCE 真 SHA-256 与 r04 一致；99/99 SOURCE 行位有效，片段在现行 MD 逐字节出现，邻近至少两行无本轮联系方式/专有提示命中。Primary 从三个分区分别抽读至少两条，检查短转述没有跨出历史范围；非路径/哈希字段没有邮箱或手机样式字面值。未修改正式 KB、SOURCE、四索引、全局控制页、数据库、向量、Provider、Portable、Live 或 Current。

此证据可作为后续 **review 新版候选**的输入，不是正式激活授权。即使生成新的 review Markdown，也必须重新绑定当时的完整 ID、MD/SOURCE 指纹并保留来源与适用性限制；不应把 99/299 当作整文通过率或全库闭环率。
