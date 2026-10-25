# SAFETY68：当前插页、旧候选与本地安全阻碍的互斥收口

- 业务日：2026-09-29（Asia/Shanghai）；唯一知识库负责人 PAISHU；`mutation_authority=false`。本报告只对当前安全风险做证据分流，不是知识内容有效性通过、去广告修订、权限纠偏或向量发布回执。
- 冻结前态：r22 ledger SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 queue SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；写前控制页 SHA-256 `edacfb510b9da61927c743368e7bf319283e159b6f3c025ea4f229a4110fd3c1`。当前 r22 `third_party_insert=true` 58项，limited247 扣已验 DATE_NUMERIC110/LOCATOR128 余9项，r22 唯一 SOURCE/KB access mismatch 1项；68个完整ID两两互斥，升序逐ID加末尾换行 SHA-256 `56eccfe8634ec663da0d97e47236414d59da22af3669454f270809b956128dfc`。
- 逐ID证据：[THIRD58 PART0](THIRD58_PART0__20260929.md) SHA-256 `cc195628b5d30bb4c20010fb29a5b68019428e66ef16a88a446f451e9381dac8`；[THIRD58 PART1](THIRD58_PART1__20260929.md) **Primary修复后** SHA-256 `55ccf895c3d9f5e3a2bb95c48821c5e2a761849d755a557d11f2c3bb22fa77d8`；[特殊10项与权限候选](SPECIAL10_SAFETY_AND_ACCESS_PLAN__20260929.md) SHA-256 `b7c10c9c58df1a95b682421faedbffe8e9575cec43b7a8420bdde2744f3b9413`。PART1初稿少列 `D2FCDB5630B4` 第二登记PDF，Primary首验发现并修补，旧初稿SHA `8122e1e03fcb310f76bb030d46b6bdd508bd127db8cc2ec6bd34d0e8cb1f3e20` 作废，不作验收依据。

## 新旧插页口径，不把旧74当今天的58

2026-09-24 [INVENTORY_V2.json](../phase7-health-source-reconciliation/INVENTORY_V2.json) SHA-256 `d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917` 所指**当时当前 MD**按验证器四个已知 marker 只读重算74个完整ID，集合 SHA-256 `5d3af6690f3a36335bea7f321305c8d115445b518e0e2e7f94056904db0057dc`。当前 r22 的58个均在旧74之内；另16个旧命中 ID 已切换到有限短卡等新当前 MD、当前 marker 不再命中，16集合SHA-256 `871d3d609b9882f8706ac312611e788d33d81ff660f6d0e17877790c509a55b4`。这只说明**现行版本的特定文字标记差异**，不是16份旧 SOURCE 或历史插页被清除、整文隐私/权利/内容已通过。当前58只计现行版本，不把旧74重新报作今天的 validator 计数。

旧74中72份历史PDF缺失、2份为现存PDF与历史指纹不符。[旧插页门](../phase7-health-source-reconciliation/THIRD_PARTY_INSERT_GATE.md)（SHA-256 `da69bdfd3984e83d763c8a53d2edd5ea968b0df591a55c160ab4e8cdd7c99108`）对**当时72份缺PDF**给出纠错后的15/7/50：15有去插页后无广告同文文本候选、7仅广告转写相互同文、50暂无同文候选；这些均非PDF字节同版或授权。把该历史分类与现时58完整ID交叉后为：

| 现时58类 | 数量 | 本轮可实施的最窄下一动作，不是激活 |
| --- | ---: | --- |
| A：旧15中仍当前命中的无广告同文候选 | **14** | 只把历史文本候选作为比对入口；逐页核发行方版本、图表、封面、版权/再使用权及敏感性，必要时另拟 `review` 新版。 |
| B：旧7中仍当前命中的仅广告转写同文 | **2** | 两对各有一个伙伴已变成新短卡，不能以伙伴短卡当干净原版；先找原发或获权原版，保持隔离。 |
| C：旧50中仍当前命中且暂无同文候选 | **40** | 先找原发/授权版与逐页范围；仅发现第2页 marker 不能推断其他页均可用。 |
| D：现存PDF与历史指纹不符 | **2** | 两份登记PDF可用作独立版本线索，先核它与旧转写的版次、页数、图表和权利；不得覆盖旧SOURCE。 |
| 合计 | **58** | 58/58仍 `review/internal/hold`，`activation_ready=false`。 |

表中 A/B/C 是旧**文本候选**与今天当前标记的交集，并非新跑的PDF同版鉴定。A有1项、B有5项、C有10项转入上述16个当前不命中；D的2项仍命中。B的旧7还包括三份 AgeClub 旧转写，其已转入有限短卡且原发最终版PDF未找到；既有 `3C2A588E88A8` 非正式知识ID，不能当无广告对照。A/B/C 的分类并不取代本次两份 PART 的局部停读门：其中2个当前58 ID因 `prior_local_only_stop=true` 只核元数据/真SHA，未重新读取页内容。

| 当前完整 knowledge_id | 类 | 历史候选对照ID末段；`—`=未有可用候选 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-00D0D3324467` | C | — |
| `KB-71-HEALTH-REPORT-04E31FC3D018` | C | — |
| `KB-71-HEALTH-REPORT-0C4725DEA3F4` | C | — |
| `KB-71-HEALTH-REPORT-1E2CE583D6AC` | C | — |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | C | — |
| `KB-71-HEALTH-REPORT-24E59CF38171` | C | — |
| `KB-71-HEALTH-REPORT-2E7E5093BCCA` | A | `2CE502F4D326` |
| `KB-71-HEALTH-REPORT-31D96E6583DC` | C | — |
| `KB-71-HEALTH-REPORT-37571EE95355` | A | `CF9B615D41A4` |
| `KB-71-HEALTH-REPORT-3F8462331A06` | A | `38D92E371CE2` |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | C | — |
| `KB-71-HEALTH-REPORT-476E33C299B4` | C | — |
| `KB-71-HEALTH-REPORT-4798E4272FF3` | D | — |
| `KB-71-HEALTH-REPORT-507C57A57C8D` | A | `6B95D90ACDB7` |
| `KB-71-HEALTH-REPORT-520A68BD3E94` | A | `A65F0618404B` |
| `KB-71-HEALTH-REPORT-559B88C99767` | A | `08BDA99F78EA` |
| `KB-71-HEALTH-REPORT-5BEC464980E2` | C | — |
| `KB-71-HEALTH-REPORT-5C5A35E6B798` | C | — |
| `KB-71-HEALTH-REPORT-5CF98CD90673` | B | `27904A908579` |
| `KB-71-HEALTH-REPORT-6111ACC30972` | C | — |
| `KB-71-HEALTH-REPORT-66ECDED413C7` | C | — |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | C | — |
| `KB-71-HEALTH-REPORT-710BFAFB3D1B` | C | — |
| `KB-71-HEALTH-REPORT-74B77D7B546B` | C | — |
| `KB-71-HEALTH-REPORT-750383BC195C` | C | — |
| `KB-71-HEALTH-REPORT-785E2BC61F42` | C | — |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | C | — |
| `KB-71-HEALTH-REPORT-85B2ECAF9975` | C | — |
| `KB-71-HEALTH-REPORT-9615906D404C` | C | — |
| `KB-71-HEALTH-REPORT-A109028A4D1A` | A | `20D23AE90249` |
| `KB-71-HEALTH-REPORT-A1EF7CAECE7A` | B | `6327A39C90BA` |
| `KB-71-HEALTH-REPORT-A5AD6E2C30DB` | C | — |
| `KB-71-HEALTH-REPORT-A5F526D85C1B` | C | — |
| `KB-71-HEALTH-REPORT-ADBBCB99A91B` | C | — |
| `KB-71-HEALTH-REPORT-AFBEAE1117F4` | C | — |
| `KB-71-HEALTH-REPORT-B0208DF235FF` | C | — |
| `KB-71-HEALTH-REPORT-B2CA7032B723` | C | — |
| `KB-71-HEALTH-REPORT-BAA5A42AD693` | C | — |
| `KB-71-HEALTH-REPORT-C382882D26FF` | C | — |
| `KB-71-HEALTH-REPORT-C5EBCE44D24C` | C | — |
| `KB-71-HEALTH-REPORT-C66862EA3405` | C | — |
| `KB-71-HEALTH-REPORT-C78D94DBB70C` | C | — |
| `KB-71-HEALTH-REPORT-C9B2498AFB14` | A | `047A28960710` |
| `KB-71-HEALTH-REPORT-CB6F45307E9B` | A | `C0D68CC0F70E` |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | C | — |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4` | D | — |
| `KB-71-HEALTH-REPORT-D478AD002ADC` | C | — |
| `KB-71-HEALTH-REPORT-D55C5B4163BB` | A | `DF7E83820EF1` |
| `KB-71-HEALTH-REPORT-D639DB33C8F6` | C | — |
| `KB-71-HEALTH-REPORT-DAB948D48A35` | C | — |
| `KB-71-HEALTH-REPORT-DD396731A7FD` | C | — |
| `KB-71-HEALTH-REPORT-DE81DA0D036A` | A | `073BC7E2B200` |
| `KB-71-HEALTH-REPORT-E2BDA68C79B2` | A | `6B95D90ACDB7` |
| `KB-71-HEALTH-REPORT-EF34AD2FBB82` | C | — |
| `KB-71-HEALTH-REPORT-F1A60040E897` | C | — |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | A | `E8D7355F4C50` |
| `KB-71-HEALTH-REPORT-FB564BB8307A` | C | — |
| `KB-71-HEALTH-REPORT-FBD789507EB0` | A | `B463CA4875A9` |

旧74中当前不命中的16个完整ID为：`KB-71-HEALTH-REPORT-074FD6402746`、`KB-71-HEALTH-REPORT-27904A908579`、`KB-71-HEALTH-REPORT-49627E504A23`、`KB-71-HEALTH-REPORT-6327A39C90BA`、`KB-71-HEALTH-REPORT-7470BA41A302`、`KB-71-HEALTH-REPORT-782D26F5AAEF`、`KB-71-HEALTH-REPORT-8CB313BB9B63`、`KB-71-HEALTH-REPORT-9D4B99965459`、`KB-71-HEALTH-REPORT-AC1743F11B55`、`KB-71-HEALTH-REPORT-ACB5DD7936E1`、`KB-71-HEALTH-REPORT-BBF49AB39853`、`KB-71-HEALTH-REPORT-BE1DA37DCB0D`、`KB-71-HEALTH-REPORT-C80D31C5BF53`、`KB-71-HEALTH-REPORT-DAD86059790A`、`KB-71-HEALTH-REPORT-E84FF33F9F80`、`KB-71-HEALTH-REPORT-F30AAE4B1B90`。它们不重新进入本次58个安全写面；其中 `27904A908579`、`7470BA41A302` 已在上面的特殊9项内仅作 U7 本机元数据停读，其余旧版广告/权利风险仍沿旧治理证据保留。

## 实际验收、未完成条件和停机边界

- Primary 独立读取两子报告并重算：偶数29+奇数29=58完整唯一ID，逐ID与r22当前标记58集合一致；58份当前 MD 与**60条登记 SOURCE 关联**的真实SHA-256逐项匹配r07，当前MD亦匹配r22。偶数分区2个 local-only 停读ID只保留元数据/哈希；其余56项仅在本机最小定位当前MD第2页的已知文字标记，不读SOURCE正文；标记页位不等于整文隐私或视觉通过。两子报告及特殊10项均未检出邮箱或中国手机号形态输出；这只约束治理报告，不是源全文隐私审查。
- 58当前标记、9特殊停读/占位、1访问冲突均保持 `review/hold`；本轮 `review→active=0`，不更改 `last_verified_at`、`source_date`、状态或access tier。旧PDF缺失与新原发资料可得分开；本批没有新外网检索，也没有把后续同题页当旧原件同版或外部权利。
- 权限冲突的旧 R02 六目标有4项现时SHA漂移，不得照旧执行。[特殊10项](SPECIAL10_SAFETY_AND_ACCESS_PLAN__20260929.md)给出现时六目标全值、SOURCE frontmatter restricted/KB internal 与只读新候选；本集成不批准执行。真正纠偏需新计划绑定现时前态、许可及平台门；SOURCE原字节不得改，目标不得进入默认internal向量。
- 以 A/B/C/D 类分配下一轮证据任务，不把58或旧74再当未分流ID重跑。能改变指定ID结论的新增一方原版/权利/隐私/适用性证据才触发正式 review 改版候选；任何正式状态、访问级别、四索引、数据库、向量、Provider、Portable、Live、Current 仍需独立精确目标和权限，当前无执行授权。无法取得原版则维持 `review/hold`，不把证据不足当作知识已证伪或复核期到期即失效。
- Markdown-first 全库、知识 Skill 测试与在线只读 G10 由 Root 在本报告写后执行独立验收；此处标 `not_run_by_primary`，不预先冒称通过。

<!-- PAISHU_META created_at=2026-09-29 updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->
