# PAISHU 658 项待复核知识：互斥批量处置覆盖验收

- 验收日：2026-09-29（Asia/Shanghai）。唯一知识库负责人：PAISHU。本件是治理证据导航，不是 658 份知识的现时有效性批准、版权许可或向量发布回执；`mutation_authority=false`。
- 冻结输入：[全库 r22 台账](FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json) SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；[逐 ID 队列 r07](REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json) SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`。r07 当前记录 658 条、完整 `knowledge_id` 去重后仍为 658；按 ID 升序逐行加换行的 UTF-8 SHA-256 为 `544f7b2b2cd593c269fb3beb24e228596528e8d1798d5e503ef23e9f59f490e9`。
- 分类仅以 r07 的完整 ID、`disposition`、`local_next_action`、`prior_local_only_stop` 与 `current_third_party_insert_flagged` 作互斥选择；证明的是**逐 ID 有明确审查/停读入口**，不证明每个来源命题已全文核验。SOURCE 字节、正式知识、四索引和活动向量的权威状态仍以现行资产与 r22 为准。

## 658 项无重漏证据导航

| 互斥集合 | ID 数 | 已验收的有界证据 | 处置深度与不能推出的结论 |
| --- | ---: | --- | --- |
| 健康 PDF 版次不符／非 PDF 历史来源 | 26 | [HEALTH26](review658-source-currentness/HEALTH26_FIRST_PARTY_SOURCE_CHECK__20260929.md)，SHA `ccd6e690b04f7f6fa15446585dcb9d8fdb37c37b57c95f1125bb75b3d7657220` | 第一方现时来源与历史原件分开；整文均 hold。 |
| 其他类知识 | 99 | [OTHER72 安全子集](review658-other-currentness/OTHER72_CURRENTNESS_INTEGRATED__20260929.md)，SHA `de7cb6c9f8ab09fcb83e6e3e226158574a90440ace4a0788e54bb9dda6703641`；其余 27 项由 r07 本地停读／混合媒体标记锁定 | 72 项有界审查、27 项安全排除；均不等于整文有效。 |
| 健康缺 PDF：先前书目复用 | 48 | [HEALTH48](review658-health48-currentness/HEALTH48_CURRENTNESS_INTEGRATED__20260929.md)，SHA `461fe6dc400384fc19008bd111ceaa73a8fea1f1d01b99c5079f6ff8f4075457` | 27 安全实审、21 风险停读；6 条狭义历史命题仅为 review 候选。 |
| 剩余健康缺 PDF：本地／插页停读 | 65 | [风险 65 元数据清单](review658-health485-currentness/HEALTH485_SAFETY65_METADATA_HOLD__20260929.md)，SHA `2c12731fbf4eb4569def1a2b82c2bb6c5f951fca2a07925acf26d75b09d57966` | `prior_local_only_stop` 27、第三方插页 40、交集 2；仅本机元数据／真指纹，不读风险正文。 |
| 剩余健康缺 PDF：特殊来源 | 7 | [特殊 7 来源身份](review658-health485-currentness/HEALTH485_SPECIAL7_IDENTITY_AND_RIGHTS__20260929.md)，SHA `3002721c5725e4ddd4f136807fd093370ccc9bbddefcc09bf2f94a19ef175b80` | 6 项身份／可读性未决，1 项已有第一方 PDF 的有限 review 摘要；整文均 hold。 |
| 剩余健康缺 PDF：旧报告正文组 | 166 | [第一波集成](review658-health485-currentness/HEALTH485_WAVE1_INTEGRATED__20260929.md)，SHA `aeca1a81e334554e2e79a03d2b6cf10974493f4e299cb6586b1860e328d1f92f`；以[严格去敏修复补件](review658-health485-currentness/HEALTH166_PATTERN_GATE_REPAIR__20260929.md) SHA `961264327fd21c7e2c6b323873b8cff87153ed8e027e3f4448d18cb1722eb4a4` 为最终接受口径 | 110 复用既有风险定位；新 56 严格筛查为 23 命中、33 未命中。首轮宽模式不算整文实审；仅 1 条狭义历史发布身份可作限定证据。 |
| 剩余健康缺 PDF：已有有限短卡 | 247 | [LIMITED247 集成](review658-health485-currentness/limited247/LIMITED247_INTEGRATED__20260929.md)，SHA `db8106482aaba7f8e4da9e2d9dccbf9202a72acdea66257869b20082353c89be` | 7 项本地停读；其余 240 项短卡边界检查。128 项仅可作内部历史来源定位，119 项窄义 hold；247 项整文均 hold。 |
| **合计** | **658** | **26 + 99 + 48 + 65 + 7 + 166 + 247 = 658** | **互斥处置入口覆盖 658/658；整文有效性批准并非 658/658。** |

分区依据 r07 的单一 `if/elif` 优先顺序计算：健康 PDF 不符／非 PDF → 其他类 → 已审 HEALTH48 action → 本地停读或第三方插页 → 特殊来源 action → 旧报告正文 action → 有限短卡 action。七组计数分别为 26、99、48、65、7、166、247，`UNCLASSIFIED=0`；各子报告的完整 ID 集合已与对应 r07 条件独立对照，当前没有重复选取或漏项。历史书目、短卡换版与今天的来源核查不重复算作新 ID。

## 正式知识与剩余门槛

正式状态保持 **93 active / 658 review / 12 deprecated**，共 763 个当前知识 ID；80 份 internal 活动向量没有新增、禁用或改写。本次 658/658 是**治理分流和证据入口覆盖**，不是 658 项现时知识已通过：旧 PDF 版本/图表、代表主张及资料期、商业再用权、整文隐私、当前适用范围和 PAISHU 对具体版本的接受仍须逐项具备证据。模式未命中不是隐私放行；新网页或较新报告不能自动替代缺失的历史原件；超过 `review_due_at` 只表示待复核。

因此下一动作不再是无差别重复扫描 658 项：只有新取得能改变某完整 ID 结论的原版/第一方替代证据、权利或隐私核查、明确适用性及版本接受，才从 r07 精确选该 ID 重新进入治理。源资产可保持 `review/hold`，不为追求数值闭环而强行激活、弃用或写入向量。本文及所列新报告未修改已登记 SOURCE、正式知识、四索引、访问级别、数据库、集合、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-29T11:48:08+08:00 updated_at=2026-09-29T11:48:08+08:00 last_verified_at=2026-09-29T11:48:08+08:00 authority_scope=project-knowledge-governance source_hash=sha256:a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a freshness_status=current supersedes=none superseded_by=none -->
