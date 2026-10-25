# 75 项现行 internal 知识现时性差异筛查 · Part2（23 项）

- 负责人：PAISHU；执行 Owner：CQO；核验日：2026-09-29（Asia/Shanghai）；`mutation_authority=false`。
- 治理证据元数据：`created_at=2026-09-29T16:08:10+08:00`；`updated_at=2026-09-29T16:08:10+08:00`；`last_verified_at=2026-09-29T16:08:10+08:00`（仅本报告证据核对，非正式知识字段）；`source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`authority_scope=project_governance_evidence`；`freshness_status=current`；`supersedes=none`；`superseded_by=none`。
- 范围：r22 `active_internal_published` 80 项减 NEXT5 表内精确 5 项，按资产路径排序后第 52–74 项；本分区 23 个完整 ID，排序逐行 LF 集合 SHA-256 `bda8a476f5660ffcebbd736d5f6c8468e2aff9a02aeb61775b7b5d3f194dbe0c`。互斥于 Part0/Part1 和 NEXT5。
- 冻结输入：r22 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；向量 manifest SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。23/23 正式 MD 真实 SHA 与 r22 相同；23/23 本资产 KNOWLEDGE_INDEX 单行定位，49/49 SOURCE 关联、24 个跨资产去重来源文件真 SHA 与 SOURCE_INDEX 相符，0 漂移。
- 本轮是**命题类型与下游使用边界的增量分流**，不是 23 篇整文重新核准。未引入新的可读第一方网页/新版报告；既有官方交叉验证不重算为新证据，不刷新任何正式 `last_verified_at`。静态方法均记 `not_independently_reverified`。

## 逐 ID 差异清单

| 完整 knowledge_id | 正式 MD 真 SHA-256（同 r22） | source_id；source_date / last_verified_at / review_due_at | 代表命题性质与本轮使用门 |
| --- | --- | --- | --- |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-ORIGINAL-STYLE-CORRECTED-PROMPT-38A6733423D7` | `sha256:375e752bac6c08eb40d164e1405d3f1fd4bc629985e3774d2fe08bd947d0f2c9` | `SRC-20260917-001-01`；2026-07-17 / 2026-09-20 / 2026-12-20 | 静态技术判断：架构顺序/接口信息损耗为方法与理论边界；模型产品能力另核；`not_independently_reverified`，无新增现时一方证据 |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-TECHNICAL-JUDGMENT-RULES-44E102393CBB` | `sha256:dd73da4f87624cd979c789375d00f3464d0731039f8f548173820abac7dcac0d` | `SRC-20260917-001-01`；2026-07-17 / 2026-09-20 / 2026-12-20 | 静态技术判断：概率分解、训练目标等技术判断；具体论文和模型版本另核；`not_independently_reverified`，无新增现时一方证据 |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-ANALYSIS-PROMPT-44935BB9D274` | `sha256:e6994189e26cb19ea55118f214e73231cce0eae2577d303fa7f6b35011a6c6ca` | `SRC-20260917-001-01`；2026-07-17 / 2026-09-20 / 2026-12-20 | 静态提示词：要求区分理论与工程优势；无当期产品能力结论；`not_independently_reverified`，无新增现时一方证据 |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-SYSTEM-PROMPT-92D7FD35D2C4` | `sha256:b94cec180408d7188a5653457a093d3fc13a6599e60577eab387ac75a64842b8` | `SRC-20260917-001-01`；2026-07-17 / 2026-09-20 / 2026-12-20 | 静态提示词：系统判断约束；部署前需匹配当前模型/工具；`not_independently_reverified`，无新增现时一方证据 |
| `KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0` | `sha256:df5b9005fc4161e1c059e22f7ea0f1c948d025b4a4b614117d4b0ec5fc042675` | `SRC-20260917-001-01`；null / 2026-09-23 / 2027-03-23 | 静态工作流：常见视觉失败定位；具体模型行为需当次测试；`not_independently_reverified`，无新增现时一方证据 |
| `KB-65-AIGC-VISUAL-PRODUCTION-WORKFLOW-F5E64927E56A` | `sha256:98908d3b68a32e81e1defb8f3c56293ac30e1cf82a23d6f6abfb1e97a15a9c3a` | `SRC-20260917-001-02`；null / 2026-09-23 / 2027-03-23 | 静态工作流：AIGC视觉流程；具体工具界面/政策需当次核；`not_independently_reverified`，无新增现时一方证据 |
| `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6` | `sha256:2a00046454dd47541bccb6644854a12133c40793cb2bd50b1f83d98c6d8aa2ec` | `SRC-20260917-001-0001, SRC-20260917-001-0002`；null / 2026-09-23 / 2027-03-23 | 内部契约：六阶段流程是内生规范，非现时外部平台能力；`not_independently_reverified`，无新增现时一方证据 |
| `KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA` | `sha256:41232a00e0a41affd93c9bebdc910e1777d49894cb2b74f65ec8c1cb62b2f479` | `SRC-20260917-001-0001, SRC-20260917-001-0002`；null / 2026-09-23 / 2027-03-23 | 内部契约：pipeline envelope 是内生接口，需按运行版本测试；`not_independently_reverified`，无新增现时一方证据 |
| `KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1` | `sha256:ea10c7e8f46e32b70d6fe03c804ed5b94c2ca3ec05dd0a643acb8dd759a703b6` | `SRC-20260917-001-0001, SRC-20260917-001-0002`；null / 2026-09-23 / 2027-03-23 | 内部治理边界：来源权威顺序是控制规则，非外部事实；`not_independently_reverified`，无新增现时一方证据 |
| `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9` | `sha256:94fb12c5744c43c8a482f04c270c9567c16cd4f44c1f42d1a9a2b5d8c312f891` | `SRC-20260917-001-01`；null / 2026-09-23 / 2027-03-23 | 能力分类：健康AI脑图明确非已部署/疗效声明；医疗应用不得由分类推断；`not_independently_reverified`，无新增现时一方证据 |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E` | `sha256:a4f1894fff0221fef0cb062112eb38e3482c29522261d38ba7b5978872ec9174` | `SRC-20260917-001-01`；2026-07-29 / 2026-09-23 / 2027-03-23 | 条件动态：平台原生履约、外链、数据隔离为建议；具体规则需当次官方条款；`qualified_hold_platform_rules`，无新增现时一方证据 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67` | `sha256:8b160b3c8b8dc7fc114fc979c8f73640d187c9c596e1e3d91dc0dde3a88e97b0` | `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260921-002`；2026-09-21 / 2026-09-21 / 2026-12-21 | 时点历史：T01-T10限WAIC演讲/议题快照；不得推为2026-09-29已实现产业事实；`qualified_snapshot_only`，无新增现时一方证据 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276` | `sha256:38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c` | `SRC-20260917-001-01, SRC-20260917-001-02`；null / 2026-09-24 / 2027-03-24 | 静态核验SOP：趋势引用前七步核验程序；并未自动核验任何新趋势；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373` | `sha256:f1bf21c184267420f6936fcc1907661805011fcd6ee465cc48ad47f74acdebd3` | `SRC-20260917-001-01, SRC-20260917-001-02`；2026-07-29 / 2026-09-23 / 2027-03-23 | 静态方法：第二大脑总图及PAISHU适配；外部概念权利另处理；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-01-CORE-CONCEPTS-1BCCFF0BF261` | `sha256:77081550020a3f5c3c9ead3c917f4b4290299b853b849ecb9c4411e2dd8abd3d` | `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260921-002`；2026-09-21 / 2026-09-21 / 2027-09-21 | 静态概念：CODE/PARA官方概念已有9/21来源；此轮无更新或适用性增量；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847` | `sha256:ff9ec996edd697828b8d8018aa35de2fd072c26683d62215d53cbb4b29dfbcb7` | `SRC-20260917-001-01, SRC-20260917-001-02`；null / 2026-09-23 / 2027-03-23 | 静态SOP：CODE流程为方法；不证明实际效率收益；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E` | `sha256:39f39267a660ced5a7753544c172d89bb87e3f7af78c025ceed658484fb2cbc9` | `SRC-20260917-001-01`；null / 2026-09-23 / 2027-03-23 | 静态应用框架：哲学转写写作方法，不是现实哲学研究新结论；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D` | `sha256:875f0c25875cc31e5be820b8646051b4d83bbc822e67b11c856f4915219e9b17` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`；2026-08-09 / 2026-09-23 / 2027-03-23 | 静态工具边界：仅保留安全方法核；工具可用性/权限必须当次核；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071` | `sha256:7057f7d20bb9624cb8a0135a4cded52db7235108c0dd3dd1d867a53a776926f4` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`；null / 2026-09-23 / 2027-03-23 | 静态Agent方法：角色/Skill工作流方法，当前Host规则优先；`not_independently_reverified`，无新增现时一方证据 |
| `KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491` | `sha256:2a586a0554c326f1ab0c8b5ff27d35a0347b69922aa7310a0d250ce7d6d54ca1` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`；null / 2026-09-23 / 2027-03-23 | 静态安全边界：外部来源不形成执行授权；实际风险需绑定包版本；`not_independently_reverified`，无新增现时一方证据 |
| `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611` | `sha256:2b18d7e66097ded23d53ad3895b5daa00de9de3face61a5c8a63bace70cd48be` | `SRC-20260917-001-01, SRC-20260917-001-02`；null / 2026-09-23 / 2027-03-23 | 时点报告：FDE报告第64–79页岗位薪资是历史线索，不支持当前招聘市场；`qualified_snapshot_only`，无新增现时一方证据 |
| `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` | `sha256:7690ed708b849af504d16bdded914b0ad4175dd5359646b9ac774de1b1d5160d` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`；null / 2026-09-23 / 2027-03-23 | 快照权利矩阵：88包许可证字段属于8/9固定包快照；新许可/外发须逐包重读原文；`qualified_snapshot_only`，无新增现时一方证据 |
| `KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2` | `sha256:ce7b6e8ce714ea73b83ee423c2e57be527c000e3c4712219ce3434aab4f29144` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`；2026-08-09 / 2026-09-23 / 2027-03-23 | 快照风险矩阵：88包风险/处置是8/9固定包快照，不继承后续版本；`qualified_snapshot_only`，无新增现时一方证据 |

## 需要现时一方材料的窄门，而非整文状态变化

1. `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E`：正文“一、共享与隔离”和“三、冲突矩阵”是 PAISHU 的受控经营建议。登记 `SRC-20260917-001-01` 是 2026-07-29 官方入口表，只能证明当次入口及范围，不能证明 2026-09-29 某平台对特定账号、类目、地区、外链/数据连接的许可。下一门是**目标平台、具体规则正文、版本/生效日、账号类目与操作**的绑定核验；缺少这些时具体跨平台操作 `hold`。该 ID 未在 NEXT5 表的五篇中，本次仅补它的使用差异。

2. `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67`：T01–T10 的历史依据是已登记 `SRC-20260921-002` 的 WAIC 230 页汇总稿页级核验；该证据页明说汇总稿并非各演讲者逐字签发文本，T08 医疗 AI 为 `partial/hold`，T10 是 PAISHU 综合判断。故十条可**归因于 2026 大会议题/演讲快照**，不能从 `active` 标签推广成截至今日的产品规模、临床效果或市场确定事实。公开引用时回到特定演讲官方正文与相应市场/临床原始资料。未发现新的相反一方资料，故不是“已反证”。

3. `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611`：第 8 节已把原 PDF 第 64–79 页的岗位/薪资/雇主资料限定为“2026 年前后”的二手时间窗，并要求回原始岗位。方法层可内部参考；若回答“现在有多少 FDE 岗位/薪资多少”，必须重新读取具体雇主招聘页、地区与采集日；当前无这样的新资料，`hold` 当前市场数字。

4. `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` 与 `KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2`：正文表格针对 ZK-001…088 的固定 2026-08-09 包集合，SOURCE_INDEX 指向该次 `source-inventory.json` 等四个来源，不是所有后来同名 Skill 或插件的实时许可证/风险库。新包、新版本、公开分发/安装/商业化，必须逐精确字节读取新包 LICENSE 与发布条件并重新安全审查；原快照不能迁移授权。此处只作时点误用隔离，不变更既有权利分类。

## 处置与未做事项

- 本分区 18 项为静态/内生方法或工作流，不作独立现时事实复核；5 项有明确条件性动态误用门（平台 1、WAIC 1、FDE 1、ZK 权利/风险 2）。**新增外部第一方证据 0、正式状态变化 0、可据此新增发布许可 0**。以上差异为新报告中的使用路由提示，不是新发现的事实冲突。

- 未改变正式 KB、已登记 SOURCE、四索引、状态、密级、数据库/向量或任何运行态。无搜索摘要冒充原文；未外送本地知识正文。

<!-- PAISHU_META updated_at=2026-09-29T16:08:10+08:00 last_verified_at=2026-09-29T16:08:10+08:00 authority_scope=project_governance_evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
