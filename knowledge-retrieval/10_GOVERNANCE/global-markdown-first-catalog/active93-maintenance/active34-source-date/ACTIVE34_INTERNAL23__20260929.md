# 现行 23 项 internal 知识：原件日期身份核验

- 审计日：2026-09-29（Asia/Shanghai）；负责人：PAISHU；模式：本机只读源证据审查与本报告新增，`mutation_authority=false`。
- 冻结 r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256：`1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`。选择 `status=active`、`access_tier=internal` 且当前正式 MD 前言 `source_date: null` 的完整 ID，共 23 项。
- 判定：`explicit_source_date_candidate=0`；`retain_null=23`。本轮只判断原件明示日期是否可填，不重审整文有效性、权利、现时适用性或 `last_verified_at`。
- 本机逐项实算：当前 MD **23/23** 与 r22 SHA 一致；source_ids 与前言同序；**78** 次来源引用、**54** 个去重登记路径，真实 SOURCE SHA 与资产局部/全局 SOURCE_INDEX、internal 密级一致，失配 0。来源文件未改、未外送。

## 日期判读边界

这里的 `source_date` 指可绑定该知识版本的原件自身明确成文或出版日期。`SRC-20260917...` 批次号、文件名、登记日、接收/采集/解析/评测/核验时间、网页发布日期、被引用材料日期、内容覆盖期、Markdown `generated_at` 与 `updated_at` 均不能代填。一个来源包有多个组件/日期而无单一原件日期时保留 null。PDF 只写到月份也不填造具体日。

| 代码 | 有界观察与保持 null 的原因 |
| --- | --- |
| N | 标题、首面/文档元数据和日期命中上下文没有可绑定同版知识的完整成文/出版日；表单空白日期不是日期。 |
| A | 只有接收、采集、解析、审核、登记、评测、生成或维护时间；这是流程日，不是被整理原件日期。 |
| C | 多来源摘录或组件有不同历史/版本日期，无法归为本知识文档的单一原件日期。 |
| E | 外部被引用书籍/网页有其发布日期，但并非本地原件自身的成文日。 |
| M | 本机已登记 PDF 封面/末页仅明确 2026 年 7 月，无日；正文事件或参考文献日期不能充当报告日。 |

## 逐 ID 决策

表中 `Sxx` 是下节精确的 `资产路径#来源编号`、相对路径和实算 SHA。每一项均为 `retain_null`；MD 真 SHA 见冻结 r22 同 ID 记录，本次重新计算一致。

| # | 完整 knowledge_id | 登记来源证据键 | 判定 | 日期风险代码 |
| ---: | --- | --- | --- | --- |
| 1 | `KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6` | `S01` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 2 | `KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF` | `S02`、`S03`、`S04` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 3 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1` | `S05` | `retain_null` | A：仅 received_at 与更新戳 |
| 4 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448` | `S05` | `retain_null` | A：仅 received_at 与更新戳 |
| 5 | `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68` | `S06`、`S07`、`S08`、`S09`、`S10`、`S11`、`S12`、`S13`、`S14`、`S15`、`S16`、`S17` | `retain_null` | A/C：评测或资料登记日与多源内容日期混杂 |
| 6 | `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9` | `S18`、`S19`、`S20`、`S21`、`S22`、`S23`、`S24`、`S25`、`S26` | `retain_null` | C：多源摘录；整理生成日非原件日期 |
| 7 | `KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | `S18`、`S19`、`S20`、`S21`、`S22`、`S23`、`S24`、`S25`、`S26` | `retain_null` | C：多源摘录；整理生成日非原件日期 |
| 8 | `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597` | `S27`、`S28`、`S29`、`S30`、`S31`、`S32` | `retain_null` | A/C：采集/审核日；课件原件日期未明 |
| 9 | `KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54` | `S27`、`S28`、`S29`、`S30`、`S31`、`S32` | `retain_null` | A/C：采集/审核日；课件原件日期未明 |
| 10 | `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C` | `S33`、`S34` | `retain_null` | A：登记/课件版本线索非明示成文日 |
| 11 | `KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0` | `S35` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 12 | `KB-65-AIGC-VISUAL-PRODUCTION-WORKFLOW-F5E64927E56A` | `S36` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 13 | `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6` | `S37`、`S38` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 14 | `KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA` | `S37`、`S38` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 15 | `KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1` | `S37`、`S38` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 16 | `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9` | `S39` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 17 | `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276` | `S40`、`S41` | `retain_null` | M：PDF 明示到 2026-07 月，无日；事件/引文日期非报告日 |
| 18 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847` | `S42`、`S43` | `retain_null` | E：外部书籍发布日期非本知识原件日 |
| 19 | `KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E` | `S44` | `retain_null` | N：标题/封面/日期上下文未见同版完整成文日 |
| 20 | `KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071` | `S45`、`S46`、`S47`、`S48` | `retain_null` | A：包接收/解析日非成员原始日期 |
| 21 | `KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491` | `S45`、`S46`、`S47`、`S48` | `retain_null` | A：包接收/解析日非成员原始日期 |
| 22 | `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611` | `S49`、`S50` | `retain_null` | M：PDF 明示到 2026-07 月，无日；事件/引文日期非报告日 |
| 23 | `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` | `S51`、`S52`、`S53`、`S54` | `retain_null` | A：包接收/解析日非成员原始日期 |

## 来源键与真实指纹

路径由 `knowledge-retrieval/<asset_path>/<relative_path>` 精确拼接；下表列出完整资产路径、注册来源编号、原文件相对路径和本机重新计算的全长 SHA-256。54 个去重源逐一与局部、全局 SOURCE_INDEX 核对。

| 键 | 资产路径 | source_id | 原文件相对路径 | 真实 SHA-256 |
| --- | --- | --- | --- | --- |
| S01 | `20-资产层/21-内容表达资产/acquisition-copy-script-complete` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/获客文案脚本拆解完整方法论.md` | `sha256:ab1090146b0a963c21c086733e48f74ddfa719061732c0db56865fe4d55170c5` |
| S02 | `20-资产层/25-模板与组件/client-materials-intake` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_修订完善版.docx` | `sha256:ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf` |
| S03 | `20-资产层/25-模板与组件/client-materials-intake` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_修订完善版.md` | `sha256:43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192` |
| S04 | `20-资产层/25-模板与组件/client-materials-intake` | `SRC-20260917-001-03` | `00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_原始版.docx` | `sha256:5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7` |
| S05 | `50-方法论与交付层/51-方法论与已验证规律/business-format-and-value-chain-boundary` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/user-definition-2026-08-05.md` | `sha256:c07978cb4186526bce69738b771e0e402cd7cd80c6df1a405334c8a9cf6400ad` |
| S06 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/cases/public-cases.json` | `sha256:bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6` |
| S07 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/cases/synthetic-boundary-cases.json` | `sha256:f455e1e2eb5113e91fcb27d125d08f49d26a510125d7b5dfe04c5ad9a718c4b6` |
| S08 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/closure-matrix-20260806.md` | `sha256:8c7576042d715082baeb97db2acbc82d4018f5f7637ea3f4f8a70c7bc795044f` |
| S09 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/closure-plan-20260806.json` | `sha256:56494dfdb0bbef2ed02fce2a83ce794e8f0764fec234e81515ea32d71b009034` |
| S10 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0005` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/direct-request.json` | `sha256:68e10a020ec10520b77de5480f6f75378f867c30a2e01cbf42f6374aab4173c8` |
| S11 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0006` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/evaluation-manifest.json` | `sha256:098a2ea06c8f8f67fa84f1a8af13b8782f2fb487e44553938be1dcbecebd29a7` |
| S12 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0007` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/evaluation-result.json` | `sha256:128e114b90a762511454f7d200a1a1abd41c70ac5d33d5ecbd75e91457e6fcef` |
| S13 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0008` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/evaluation-rubric.json` | `sha256:11d180c9b0071bbf56b5330e6153f3058b2425dfab249d2b07191f662823eb0c` |
| S14 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0009` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/external-apply-plan-20260806.json` | `sha256:a3a85911afebcea9fd681d34a9a1f3c3dd66fddb4b1c533db6d90c9c01372835` |
| S15 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0010` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/governance/source-to-skill-map.json` | `sha256:0e02776261bc0a0408f4456d7b2e99abee0bb7b8504c0c1e7c20f4abec4b8784` |
| S16 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0011` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/source/source-registry.json` | `sha256:7fb8f22c6cb67ddda563a05ccee153cec59d9533cc46f3142d68e4b4bff2898f` |
| S17 | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `SRC-20260917-001-0012` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/validation.md` | `sha256:3d7f9495fd9af729cc1604ceab61dd7862527d3a95c0e99e997d46217accc891` |
| S18 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-summary.md` | `sha256:5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98` |
| S19 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/global.jsonl` | `sha256:68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967` |
| S20 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-03` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/paragraph-evidence-manifest.yml` | `sha256:f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58` |
| S21 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-04` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/paragraphs.jsonl` | `sha256:886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7` |
| S22 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-05` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/philosophy.jsonl` | `sha256:7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad` |
| S23 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-06` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/rejected-spans-summary.yml` | `sha256:7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5` |
| S24 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-07` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/strategy.jsonl` | `sha256:821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22` |
| S25 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-08` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/supplement.jsonl` | `sha256:6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d` |
| S26 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-09` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` |
| S27 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml` | `sha256:61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020` |
| S28 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-current-20260729.json` | `sha256:254b95bdbb84a0db4de6e898d5df717927f35c82148e4aa0ffee3a1806e8dc7b` |
| S29 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-text.json` | `sha256:536bc931c3cd53ab63488be9fc337e35dfe98349247db241738876c904b40cf2` |
| S30 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml` | `sha256:2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` |
| S31 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0005` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/module-c-owner-authored-20260729.md` | `sha256:55a0f25f20cf2ef35ebe3fef4a56bf25a5968cbd25af77615872b5fa1c112931` |
| S32 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `SRC-20260917-001-0006` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/source-note.md` | `sha256:9a9742a670c438bc3ea8fa23ea186f87036603a332536c86494a0e8016d69f57` |
| S33 | `50-方法论与交付层/52-课程与交付资料/personal-operating-growth-course` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:7425228b4a9b92a084862c09688257077135cc7a841a00ca5179b22624748549` |
| S34 | `50-方法论与交付层/52-课程与交付资料/personal-operating-growth-course` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/从能力到增长系统-整合课件全文-v1.0.md` | `sha256:67e46ebffdd776af33afc2b3f3a983149ffc62670a789bbe1988156dee5f0ca2` |
| S35 | `60-AI能力层/65-AI工作流与智能体协作/aigc-visual-production` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/troubleshooting.md` | `sha256:12b4880721d168667c5faaee5d472c39a6a226e9537b1729942296cb07d486cf` |
| S36 | `60-AI能力层/65-AI工作流与智能体协作/aigc-visual-production` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/workflow.md` | `sha256:146c9cd5f2d2cae61f54508994b7d0a8cae18f0357da6fa1514e008334b9dba9` |
| S37 | `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/kb/LICENSE` | `sha256:5a3b9ec53543e3e2f7c3bb4606eb7b573e8dd0b4ce56bc46e785a532d2a0a06c` |
| S38 | `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/source/电商内容组合拳.md` | `sha256:d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b` |
| S39 | `70-外部知识与研究/71-行业与市场研究/dahhealth-business-format-ai-capability-map-20260809` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/claim-ledger.jsonl` | `sha256:f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7` |
| S40 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` | `sha256:7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025` |
| S41 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/source-note.md` | `sha256:0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` |
| S42 | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/public-source-index.md` | `sha256:b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300` |
| S43 | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` |
| S44 | `70-外部知识与研究/72-专题研究与百科/wittgenstein-writing-application` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/维特根斯坦的哲学智慧与创作应用.md` | `sha256:29b7f7a83341cf3f23730d6dcb473cca58c45e9acc041daa2f96aab06337f71a` |
| S45 | `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `sha256:26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` |
| S46 | `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `sha256:83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` |
| S47 | `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `sha256:a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` |
| S48 | `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `sha256:59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` |
| S49 | `70-外部知识与研究/74-技术与产业趋势/fde-industry-observation-practice-2026` | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/derived/FDE模式行业观察与实践_逐页文本提取.txt` | `sha256:db4cd86f1a897bb9c83cbcbf5a6a17e7c5517b3ffdddab1ad7c910a9e2273938` |
| S50 | `70-外部知识与研究/74-技术与产业趋势/fde-industry-observation-practice-2026` | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/original/FDE模式行业观察与实践.pdf` | `sha256:ee912b6b0fa7a4555587a712bf84838c85c869d7c2d4833fc4f9c8c7b97866bc` |
| S51 | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `sha256:26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` |
| S52 | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `sha256:83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` |
| S53 | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `sha256:a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` |
| S54 | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `sha256:59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` |

## 人工定位过的关键日期线索

- `business-format-and-value-chain-boundary` 的登记原件 `user-definition-2026-08-05.md` 第 3 行 `received_at`、第 23 行 PAISHU_META 更新戳是接收/维护时间，不是用户定义原文明示的成文日；对应两项保持 null。
- `business-format-strategy-workbench` 的 `validation.md` 第 3 行 2026-08-05 是验证时间；各 JSON 的案例日期、计划/评测时间不是工作台方法论的单一原件日期。
- `ai-content-engineering-course` 的 `current-source-manifest.yml` 第 3 行 `captured_at` 是采集日，模块 C 来源说明第 3 行 `last_reviewed` 是复核日；登记的是不同课件、结构化抽取和补入材料，不能借这些日期给两份课程知识填原件日期。
- `building-second-brain-methodology` 的 `source-manifest.yml` 第 4 行 `created_at` 是汇编日，所引出版社/作者页面发布日期属于被引用对象，不是本地方法论原件日期。
- `zk-skills-methods-20260809` 与 `zk-skills-intake-20260809` 的 `source-inventory.json` 第 3 行 `generated_at` 是包清点生成时点；三个知识 ID 均保持 null。
- WAIC 登记 PDF 第 1 物理页明示“2026 年 7 月”，为月级报告线索；FDE 登记 PDF 第 82 物理页明示“2026年7月”，也仅月级。两者均缺可无歧义填写的 YYYY-MM-DD 日，不能用大会时间、参考文献日期或文件名填补。WAIC PDF 为第三方整理，FDE 原件为研究报告；本批未判断权利/对外引用许可。
- 客户素材两份 DOCX 首面及全篇文本的日期槽位是待填写表单，不能当成来源日；其 Markdown 副本也未明示出版日。PAISHU 商学方法论的 `source-manifest.yml` 第 1 行 `generated_at` 是整理日，段落中的年份属于案例/引文时段。

## 使用限制与下一步

- 23 项全部维持现有 `active/internal` 与 `source_date=null`；未刷新 `last_verified_at`，未据此增删、替换或更新任何正式知识。未证明当前事实、权利、隐私或适用性。
- 如需改变某 ID 的 `source_date`，须取得该 ID 对应同版原件可定位的完整日期，以及多源文件如何确定单一源日期的负责人决策；以精确前态另订正式 MD/四索引和向量影响计划。本报告不授权写入。
- 本批只新增此治理证据；不触及正式 KB/SOURCE/四索引、status、access tier、数据库、向量、集合、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-29T14:32:22+08:00 updated_at=2026-09-29T14:32:22+08:00 last_verified_at=2026-09-29T14:32:22+08:00 authority_scope=project-knowledge-governance source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
