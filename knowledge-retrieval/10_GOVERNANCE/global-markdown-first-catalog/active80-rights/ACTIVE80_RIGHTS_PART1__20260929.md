# ACTIVE80 权利与 Provider 处理分区审计｜Part 1

- 核验日：2026-09-29（Asia/Shanghai）；Owner 路径：CCO 分区审计；`mutation_authority=false`。
- 冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- 范围：按 manifest `canonical_document` 前三路径分量字典序，`paishu-business-methodology` 至 `zk-skills-intake-20260809` 共 **16 资产、38 份 active/internal**；完整 ID 排序后逐行 LF 串接 SHA-256 `64bb323d3327a6255b893878cfd4978b6dd519de4e39691c3a46a7a1ab15c385`。主审已纠正最初的 39 份人工加总；不增删目标。
- 本轮实算 38/38 MD SHA 与 manifest/r22 一致；47 个资产内引用 SOURCE 对（43 个不同字节流）与各局部 `SOURCE_INDEX` 哈希一致；MD `source_ids` 与 r22 一致。这里的字节一致**不证明权属、合同许可、第三方 Provider 处理许可或当前知识适用性**。未读 confidential/review 正文，未对外上传本地内容。

## 权利判定字段

- `文件权属` 采用 `explicit_self_authored`、`explicit_license_scope`、`owner_asserted_only`、`third_party_permission_unknown`、`mixed_unknown` 五种证据标签。本分区整文：`owner_asserted_only` 10、`mixed_unknown` 24、`third_party_permission_unknown` 4；没有足以将整篇判为 `explicit_self_authored` 或 `explicit_license_scope` 的独立链。模块 C 与六板斧 LICENSE 仅是**局部**自作/许可陈述。标签均非侵权判定。
- `PAISHU 外送授权`：既往用户在本对话对阶段向量写入有精确授权，现行 manifest/回执说明 80 项整体已发布；本分区不重审每项阶段计划和传送时具体字节，记作 `历史执行路径待逐ID绑定`。阶段 6 计划文本曾为 `未调用 Provider` 的计划态，不能单独当完成回执。
- `底层第三方 Provider 许可`：与 PAISHU 外送执行授权分开；除有界自作部分外，所查 SOURCE/治理页未给出逐作品向 SiliconFlow 传送及处理的授权链，记 `unknown`。`internal`、已入向量、知识库 `owner: PAISHU`、或 `LICENSE` 文件存在均不推出许可。
- `第三方改编/处理` 与 `对外再使用/分发`：分别审查；本批均未找到足以对**整篇**放行的权利范围，记 `unknown / 不得据此新增对外用途`。未知不等于已违规；本报告不追认历史 Provider 处理，也不自动停止或删除既有向量。

## 资产与证据定位

| 资产码 | 资产路径（相对知识根） | 本批 ID 数 | 整文证据分类 | 权利线索 / 缺口 |
| --- | --- | ---: | --- | --- |
| A01 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | 2 | `owner_asserted_only` | PAISHU 经营方法旧提取与段落派生件；资产治理页仍是候选态，未见完整原始作者链。 |
| A02 | `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | 6 | `mixed_unknown` | 模块 C 来源明示 PAISHU 批准扩展；同组仍连 227 页课件投影、历史 JSON，完整原课件权属链未在本组 SOURCE 证明。 |
| A03 | `50-方法论与交付层/52-课程与交付资料/ecommerce-simulation-case-library` | 1 | `owner_asserted_only` | 用户准许无真实产品时做教学推演；源是案例生成方法及项目内方法，准许生成不等于外部分发许可。 |
| A04 | `50-方法论与交付层/52-课程与交付资料/personal-operating-growth-course` | 1 | `owner_asserted_only` | 原工作区清洗后整合课件及 manifest；未见独立作者/合同或对外分发授权。 |
| A05 | `60-AI能力层/61-提示词资产/unified-multimodal-architecture-prompt` | 4 | `owner_asserted_only` | 来源声明为用户直接提供的原始 Prompt；提交者与作品权属、第三方表达关系不能等同。 |
| A06 | `60-AI能力层/65-AI工作流与智能体协作/aigc-visual-production` | 2 | `owner_asserted_only` | 来源为旧知识正文的冻结拷贝；无独立原始作者/素材许可链。 |
| A07 | `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | 3 | `mixed_unknown` | SOURCE 内 LICENSE 对 PAISHU 自作执行材料有专有许可声明，但明示第三方规则及链接各依其条款；整篇混合权利未获全范围确认。 |
| A08 | `70-外部知识与研究/71-行业与市场研究/dahhealth-business-format-ai-capability-map-20260809` | 1 | `mixed_unknown` | SOURCE 为主张台账，显式指向健康行业报告与外部方案；未注册各底层材料及其权利文件。 |
| A09 | `70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix` | 4 | `mixed_unknown` | SOURCE 是官方页面核验记录，能证明资料定位，不授予页面表达的改编、Provider 处理或再分发许可。 |
| A10 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends` | 2 | `third_party_permission_unknown` | SOURCE 含全量大会演讲汇总 PDF；报告/演讲作者及合集授权未由指纹或主办方页面证明。 |
| A11 | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology` | 3 | `mixed_unknown` | SOURCE 含 Forte Labs 概念核验及 PAISHU 摘要；事实核验不等于源作品许可。 |
| A12 | `70-外部知识与研究/72-专题研究与百科/wittgenstein-writing-application` | 1 | `third_party_permission_unknown` | SOURCE 为哲学著作讲解与引述型长文；译文、引述与改编来源链未见权利证据。 |
| A13 | `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | 3 | `mixed_unknown` | 四个 SOURCE 是 88 ZIP 的派生登记/方法映射而非原 ZIP 或授权书；旧 Batch49 只覆盖另 7 个 review ID，不外推本 3 ID。 |
| A14 | `70-外部知识与研究/74-技术与产业趋势/fde-industry-observation-practice-2026` | 1 | `third_party_permission_unknown` | SOURCE 含原始 PDF 与逐页提取；原作者/发布者及向外部处理许可未证。 |
| A15 | `80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference` | 2 | `mixed_unknown` | 官方法规与平台规则的核验记录可用于事实定位；本审计不判断所含页面表达的版权例外或 Provider 权利。 |
| A16 | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | 2 | `mixed_unknown` | 权利矩阵是内部限制提示，不是 88 ZIP 的上游授权；PAISHU-Proprietary 字样不证明第三方作品权属。 |

资产通用定位：各资产的 `README.md`、`20_治理索引_GOVERNANCE/GOVERNANCE.md`、`SOURCE_INDEX.md` 与下表对应正式 MD；14/16 资产 README 仍以迁移期“review only”或 `not_authorized` 表述当前选择（10 份含 `not_authorized`，4 份写“Status: review only”），与现行 r22/manifest 的 active 选择不一致。16/16 资产的 GOVERNANCE 仍保留候选期记录，但其中 `ecommerce-platform-matrix` 与 `ecommerce-compliance-reference` 两份 README 已明确注明该记录的历史时态。旧治理记录是历史证据，不能拿它判权利，亦不能据此改现行状态。
更窄的一方/本地线索：`ai-content-engineering-course/.../source/module-c-owner-authored-20260729.md` 明示模块 C 为 PAISHU 批准扩展且非原 227 页 PPTX；`ecommerce-six-blades/.../kb/LICENSE` 声明仅 PAISHU 自作执行材料为专有，第三方链接另循其条款；`zk-skills-methods` 的 `source-index.md` 明示只保存重述方向与结构、不是原 ZIP。`ZK_SKILLS_SEVEN_ID_SOURCE_RIGHTS_AUDIT_BATCH49__20260926.md` 明确排除同资产 06/07/09 三个 active ID，且指出原 ZIP 作者/逐包上游授权链未证及 ZK-068 版本冲突；本批只把该报告当背景风险线索，未将七个 review 项的语义结论移植为本三项结论。

## 逐 ID 审计

定位规则：`Axx` 解析到上表资产路径；正式文件路径为下表 `KB 文件` 接在该资产根后。`Sxx` 解析到末表，含完整来源 ID、相对路径与本轮实算 SHA-256。每项 `PAISHU 外送授权` 均为 `H`（历史执行路径待逐 ID 绑定），`第三方 Provider 许可` 为 `U`（未证），`第三方改编/处理` 为 `U`，`对外再用/分发` 为 `U/hold`；各字段互不替代。

| 完整 knowledge_id | 资产 | KB 文件 | 本轮实算 MD SHA-256 | 来源码 | 文件权属 | PAISHU 外送 | 第三方 Provider | 第三方改编 | 对外再用 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9` | A01 | `10_知识文档_KB/01-philosophy-operation-9e005bdb5dc9__20260917.md` | `sha256:039e2215446b650674c09a9a0c82fa70f01889d5ad0a0b3420e49635a51f4b0a` | S01,S02,S03,S04,S05,S06,S07,S08,S09 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | A01 | `10_知识文档_KB/05-application-playbook-60262f8160e2__20260917.md` | `sha256:d85e6a15010c4efeb63a801bd2ade652ec1501f50b2e2031778434e840b69736` | S01,S02,S03,S04,S05,S06,S07,S08,S09 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597` | A02 | `10_知识文档_KB/course-architecture-470a359b9597__20260917.md` | `sha256:c3a5d59d8c9dc1191dcb8be93cd4a676f248d5cebd0d4172417029f8bbd24bb6` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A` | A02 | `10_知识文档_KB/course-knowledge-e93da061578a__20260917.md` | `sha256:26836bdc890a5f124b0c34d32644fea774d770329b81ed4a94cb748b99b1ce3d` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54` | A02 | `10_知识文档_KB/execution-playbook-d60faee4bc54__20260917.md` | `sha256:567754eaef4d8c9046cb13c4ae2da342a753f112f59b44cfa73f8d6dabf387a7` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-GLOSSARY-D8389F43D982` | A02 | `10_知识文档_KB/glossary-d8389f43d982__20260917.md` | `sha256:68075c2459f8c5d1ea1535088708cbd45c52eb4beeafd7e8f83b5b5452598cc2` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2` | A02 | `10_知识文档_KB/knowledge-map-278b745875f2__20260917.md` | `sha256:b91b224f8db8b934d4deed40027d4e1dbc425b3227e27e4f96d144208731ee6c` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0` | A02 | `10_知识文档_KB/module-c-ai-knowledge-base-a20d204027d0__20260917.md` | `sha256:9d18d4e5d906f0b3cb2e235a113391749c2c2a10945d9f71f5b98a8079555176` | S10,S11,S12,S13,S14,S15 | `mixed_unknown` | H | U | U | U/hold |
| `KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696` | A03 | `10_知识文档_KB/case-library-5335061a6696__20260917.md` | `sha256:6367c9fa2a235f0fb1ed4767d0d607e2924014fd9c8800efd382a77aa2b8ffa6` | S16 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C` | A04 | `10_知识文档_KB/knowledge-map-97437483d02c__20260917.md` | `sha256:384f267b2aa0d53f0c7c67005932c192ba45ab50ebb5bb03921f8df763d3348a` | S17,S18 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-ORIGINAL-STYLE-CORRECTED-PROMPT-38A6733423D7` | A05 | `10_知识文档_KB/original-style-corrected-prompt-38a6733423d7__20260917.md` | `sha256:375e752bac6c08eb40d164e1405d3f1fd4bc629985e3774d2fe08bd947d0f2c9` | S19 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-TECHNICAL-JUDGMENT-RULES-44E102393CBB` | A05 | `10_知识文档_KB/technical-judgment-rules-44e102393cbb__20260917.md` | `sha256:dd73da4f87624cd979c789375d00f3464d0731039f8f548173820abac7dcac0d` | S19 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-ANALYSIS-PROMPT-44935BB9D274` | A05 | `10_知识文档_KB/unified-multimodal-architecture-analysis-prompt-44935bb9d274__20260917.md` | `sha256:e6994189e26cb19ea55118f214e73231cce0eae2577d303fa7f6b35011a6c6ca` | S19 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-SYSTEM-PROMPT-92D7FD35D2C4` | A05 | `10_知识文档_KB/unified-multimodal-architecture-system-prompt-92d7fd35d2c4__20260917.md` | `sha256:b94cec180408d7188a5653457a093d3fc13a6599e60577eab387ac75a64842b8` | S19 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0` | A06 | `10_知识文档_KB/troubleshooting-b8c8aaaba7b0__20260917.md` | `sha256:df5b9005fc4161e1c059e22f7ea0f1c948d025b4a4b614117d4b0ec5fc042675` | S20 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-65-AIGC-VISUAL-PRODUCTION-WORKFLOW-F5E64927E56A` | A06 | `10_知识文档_KB/workflow-f5e64927e56a__20260917.md` | `sha256:98908d3b68a32e81e1defb8f3c56293ac30e1cf82a23d6f6abfb1e97a15a9c3a` | S21 | `owner_asserted_only` | H | U | U | U/hold |
| `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6` | A07 | `10_知识文档_KB/ecommerce-six-blades-spec-40b4f9577fa6__20260917.md` | `sha256:2a00046454dd47541bccb6644854a12133c40793cb2bd50b1f83d98c6d8aa2ec` | S22,S23 | `mixed_unknown` | H | U | U | U/hold |
| `KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA` | A07 | `10_知识文档_KB/pipeline-contract-52a96378afea__20260917.md` | `sha256:41232a00e0a41affd93c9bebdc910e1777d49894cb2b74f65ec8c1cb62b2f479` | S22,S23 | `mixed_unknown` | H | U | U | U/hold |
| `KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1` | A07 | `10_知识文档_KB/source-attribution-ab50f3adfbe1__20260917.md` | `sha256:ea10c7e8f46e32b70d6fe03c804ed5b94c2ca3ec05dd0a643acb8dd759a703b6` | S22,S23 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9` | A08 | `10_知识文档_KB/大健康业态_AI能力脑图-c8342e1a1ac9__20260917.md` | `sha256:94fb12c5744c43c8a482f04c270c9567c16cd4f44c1f42d1a9a2b5d8c312f891` | S24 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120` | A09 | `10_知识文档_KB/00-platform-matrix-8c30f2dcc120__20260917.md` | `sha256:10fc8f6bf53e2fbb903dfea70edc4c90d8ac84a444398accb560392f3ee008a3` | S25,S26,S27 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1` | A09 | `10_知识文档_KB/01-weixin-shop-vs-microcommerce-ce466662d1b1__20260917.md` | `sha256:1958e7fbf2202958c180e38953e3f8adee453a4449a9f234e8ba3071d7bc2cf7` | S25,S28 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED` | A09 | `10_知识文档_KB/02-platform-role-scorecard-3cdeaab232ed__20260917.md` | `sha256:47fa74337ce67271a845667a0f1dffffed0d92608737b7ccc02a0c77cc558401` | S25,S26,S27 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E` | A09 | `10_知识文档_KB/03-cross-platform-operating-model-15bcdb3fa28e__20260917.md` | `sha256:a4f1894fff0221fef0cb062112eb38e3482c29522261d38ba7b5978872ec9174` | S25 | `mixed_unknown` | H | U | U | U/hold |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67` | A10 | `10_知识文档_KB/01-trend-map-b1bf3c531f67__20260917.md` | `sha256:8b160b3c8b8dc7fc114fc979c8f73640d187c9c596e1e3d91dc0dde3a88e97b0` | S29,S30,S31 | `third_party_permission_unknown` | H | U | U | U/hold |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276` | A10 | `10_知识文档_KB/04-verification-checklist-4e504fef7276__20260917.md` | `sha256:38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c` | S29,S30 | `third_party_permission_unknown` | H | U | U | U/hold |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373` | A11 | `10_知识文档_KB/00-methodology-map-5bcbea376373__20260917.md` | `sha256:f1bf21c184267420f6936fcc1907661805011fcd6ee465cc48ad47f74acdebd3` | S32,S33 | `mixed_unknown` | H | U | U | U/hold |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-01-CORE-CONCEPTS-1BCCFF0BF261` | A11 | `10_知识文档_KB/01-core-concepts-1bccff0bf261__20260917.md` | `sha256:77081550020a3f5c3c9ead3c917f4b4290299b853b849ecb9c4411e2dd8abd3d` | S32,S33,S34 | `mixed_unknown` | H | U | U | U/hold |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847` | A11 | `10_知识文档_KB/02-code-workflow-sop-52758f7ce847__20260917.md` | `sha256:ff9ec996edd697828b8d8018aa35de2fd072c26683d62215d53cbb4b29dfbcb7` | S32,S33 | `mixed_unknown` | H | U | U | U/hold |
| `KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E` | A12 | `10_知识文档_KB/method-map-79eda5a12f9e__20260917.md` | `sha256:39f39267a660ced5a7753544c172d89bb87e3f7af78c025ceed658484fb2cbc9` | S35 | `third_party_permission_unknown` | H | U | U | U/hold |
| `KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D` | A13 | `10_知识文档_KB/06-tools-integration-boundaries-0fa6c4b0147d__20260917.md` | `sha256:875f0c25875cc31e5be820b8646051b4d83bbc822e67b11c856f4915219e9b17` | S36,S37,S38,S39 | `mixed_unknown` | H | U | U | U/hold |
| `KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071` | A13 | `10_知识文档_KB/07-agent-workflow-meta-ca1dd022c071__20260917.md` | `sha256:7057f7d20bb9624cb8a0135a4cded52db7235108c0dd3dd1d867a53a776926f4` | S36,S37,S38,S39 | `mixed_unknown` | H | U | U | U/hold |
| `KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491` | A13 | `10_知识文档_KB/09-safety-boundaries-bf08a1c91491__20260917.md` | `sha256:2a586a0554c326f1ab0c8b5ff27d35a0347b69922aa7310a0d250ce7d6d54ca1` | S36,S37,S38,S39 | `mixed_unknown` | H | U | U | U/hold |
| `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611` | A14 | `10_知识文档_KB/FDE模式行业观察与实践_结构化研究摘要-af120c13b611__20260917.md` | `sha256:2b18d7e66097ded23d53ad3895b5daa00de9de3face61a5c8a63bace70cd48be` | S40,S41 | `third_party_permission_unknown` | H | U | U | U/hold |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE` | A15 | `10_知识文档_KB/compliance-boundary-f16f22d2ddae__20260917.md` | `sha256:70ca8dcf8cc594a3831cb9310033e611c509071c099962b8da3a8562a0c3e47c` | S42,S43 | `mixed_unknown` | H | U | U | U/hold |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091` | A15 | `10_知识文档_KB/platform-rule-entry-map-f1d496b77091__20260917.md` | `sha256:595ee0130282a0e6c6a07a6911c3eaf6e3ed4891b577f43e57ffe3b20c036227` | S42,S43 | `mixed_unknown` | H | U | U | U/hold |
| `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` | A16 | `10_知识文档_KB/license-and-rights-matrix-2eb533286b68__20260917.md` | `sha256:7690ed708b849af504d16bdded914b0ad4175dd5359646b9ac774de1b1d5160d` | S44,S45,S46,S47 | `mixed_unknown` | H | U | U | U/hold |
| `KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2` | A16 | `10_知识文档_KB/risk-and-disposition-matrix-25768aef04e2__20260917.md` | `sha256:ce7b6e8ce714ea73b83ee423c2e57be527c000e3c4712219ce3434aab4f29144` | S44,S45,S46,S47 | `mixed_unknown` | H | U | U | U/hold |

## SOURCE 去重映射与实算指纹

`Sxx` 是本报告的引用码，不是新来源 ID。47 个资产内 SOURCE 引用对经按路径/哈希去重后为 43 个字节流；`zk-skills-methods` 与 `zk-skills-intake` 的四个不同资产登记行对应相同四个 SHA，不把它们计成八个独立原件。source_id 在不同资产可重复，必须连同资产码定位。末表只列 38 个 ID 实际引用的来源；未引用登记来源不混入覆盖计数。

| 码 | 资产 | 原 source_id | 相对 SOURCE 路径 | 本轮实算 SHA-256 |
| --- | --- | --- | --- | --- |
| S01 | A01 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-summary.md` | `sha256:5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98` |
| S02 | A01 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/global.jsonl` | `sha256:68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967` |
| S03 | A01 | `SRC-20260917-001-03` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/paragraph-evidence-manifest.yml` | `sha256:f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58` |
| S04 | A01 | `SRC-20260917-001-04` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/paragraphs.jsonl` | `sha256:886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7` |
| S05 | A01 | `SRC-20260917-001-05` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/philosophy.jsonl` | `sha256:7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad` |
| S06 | A01 | `SRC-20260917-001-06` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/rejected-spans-summary.yml` | `sha256:7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5` |
| S07 | A01 | `SRC-20260917-001-07` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/strategy.jsonl` | `sha256:821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22` |
| S08 | A01 | `SRC-20260917-001-08` | `00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/supplement.jsonl` | `sha256:6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d` |
| S09 | A01 | `SRC-20260917-001-09` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` |
| S10 | A02 | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml` | `sha256:61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020` |
| S11 | A02 | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-current-20260729.json` | `sha256:254b95bdbb84a0db4de6e898d5df717927f35c82148e4aa0ffee3a1806e8dc7b` |
| S12 | A02 | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-text.json` | `sha256:536bc931c3cd53ab63488be9fc337e35dfe98349247db241738876c904b40cf2` |
| S13 | A02 | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml` | `sha256:2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` |
| S14 | A02 | `SRC-20260917-001-0005` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/module-c-owner-authored-20260729.md` | `sha256:55a0f25f20cf2ef35ebe3fef4a56bf25a5968cbd25af77615872b5fa1c112931` |
| S15 | A02 | `SRC-20260917-001-0006` | `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/source-note.md` | `sha256:9a9742a670c438bc3ea8fa23ea186f87036603a332536c86494a0e8016d69f57` |
| S16 | A03 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/scenario-method.md` | `sha256:94c63bda1e0207a1171a1ced436f45e0355cc775a2d939eb71c5a6a596fac86c` |
| S17 | A04 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:7425228b4a9b92a084862c09688257077135cc7a841a00ca5179b22624748549` |
| S18 | A04 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/从能力到增长系统-整合课件全文-v1.0.md` | `sha256:67e46ebffdd776af33afc2b3f3a983149ffc62670a789bbe1988156dee5f0ca2` |
| S19 | A05 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/original-prompt.md` | `sha256:1d096acdb31d2042c0739a53c88b1f6c9f642a2eb93dffb71240814712609782` |
| S20 | A06 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/troubleshooting.md` | `sha256:12b4880721d168667c5faaee5d472c39a6a226e9537b1729942296cb07d486cf` |
| S21 | A06 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/workflow.md` | `sha256:146c9cd5f2d2cae61f54508994b7d0a8cae18f0357da6fa1514e008334b9dba9` |
| S22 | A07 | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/kb/LICENSE` | `sha256:5a3b9ec53543e3e2f7c3bb4606eb7b573e8dd0b4ce56bc46e785a532d2a0a06c` |
| S23 | A07 | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/source/电商内容组合拳.md` | `sha256:d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b` |
| S24 | A08 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/claim-ledger.jsonl` | `sha256:f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7` |
| S25 | A09 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/official-source-register.md` | `sha256:2d2dca44311cb08b4c7f122f48e203734951c37b0cb83f1fdc3a8732545d7f5b` |
| S26 | A09 | `SRC-20260921-002` | `00_知识源文件_SOURCE/SRC-20260921-002/official-web-verification.md` | `sha256:6757eacef4a98abee0d8aa17592a6f9a883d44944afac41e6c55aa8bbc697558` |
| S27 | A09 | `SRC-20260921-003` | `00_知识源文件_SOURCE/SRC-20260921-003/official-web-verification-correction.md` | `sha256:dce6402d424c4ae12f7cae3a81d7a34235e7cb78e352642320bb1cfbe11c9aa8` |
| S28 | A09 | `SRC-20260921-004` | `00_知识源文件_SOURCE/SRC-20260921-004/weixin-shop-official-verification.md` | `sha256:d869c202ecb5a4a7a3ea1746d80b9474e65a8b1ce4e01ccacee17a22248cddaf` |
| S29 | A10 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` | `sha256:7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025` |
| S30 | A10 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/source-note.md` | `sha256:0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` |
| S31 | A10 | `SRC-20260921-002` | `00_知识源文件_SOURCE/SRC-20260921-002/waic-2026-trend-verification.md` | `sha256:a5401b8f716d4979c486ce4c463936c1f9b7d5b694dc4d716141a58edaf1713d` |
| S32 | A11 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/public-source-index.md` | `sha256:b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300` |
| S33 | A11 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `sha256:728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` |
| S34 | A11 | `SRC-20260921-002` | `00_知识源文件_SOURCE/SRC-20260921-002/forte-labs-concept-verification.md` | `sha256:6dcd5eb2ba47b603722e0b85180e4fc88fa4ec1f3b44e742d234d65758acb860` |
| S35 | A12 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/维特根斯坦的哲学智慧与创作应用.md` | `sha256:29b7f7a83341cf3f23730d6dcb473cca58c45e9acc041daa2f96aab06337f71a` |
| S36 | A13 | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `sha256:26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` |
| S37 | A13 | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `sha256:83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` |
| S38 | A13 | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `sha256:a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` |
| S39 | A13 | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `sha256:59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` |
| S40 | A14 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/derived/FDE模式行业观察与实践_逐页文本提取.txt` | `sha256:db4cd86f1a897bb9c83cbcbf5a6a17e7c5517b3ffdddab1ad7c910a9e2273938` |
| S41 | A14 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/original/FDE模式行业观察与实践.pdf` | `sha256:ee912b6b0fa7a4555587a712bf84838c85c869d7c2d4833fc4f9c8c7b97866bc` |
| S42 | A15 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/official-source-register.md` | `sha256:4fc194532de1ae848bf5df89eba8d2e310d27766bc4f4ec8a0f701907b923ad7` |
| S43 | A15 | `SRC-20260921-002` | `00_知识源文件_SOURCE/SRC-20260921-002/current-official-compliance-verification.md` | `sha256:d58a0204a39d7d826430bd096cb4d5ff7d1a77578161ff6f15a80bd98e2b3fc7` |
| S44 | A16 | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `sha256:26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` |
| S45 | A16 | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `sha256:83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` |
| S46 | A16 | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `sha256:a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` |
| S47 | A16 | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `sha256:59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` |

## 缺口与候选行动（未执行）

1. 对全量 PDF、外部作品及 88 ZIP 关联项，先找权利人/上游正式版本、被许可人、许可地域/期限、允许的摘录/改编/向第三方 Provider 处理/再分发条款；保持原 SOURCE 字节不动。优先 `A10` WAIC 原 PDF、`A14` FDE 原 PDF、`A13/A16` ZIP 派生知识、`A02` 227 页课件投影和 `A08` 健康外部方案。若未获证，只限制**新增**第三方用途并形成个别处置建议，不把未知自动改成侵权。
2. 由主审把既往阶段授权计划/完成回执与 38 个完整 ID、当时内容 SHA、目标 Provider 和提交时间逐项对齐，区分 PAISHU 对执行的批准与原权利人许可。历史阶段 6 `VECTOR_AUTHORIZATION_PLAN.md` 的计划态不能替代回执。若拟暂停、删改、重发、重新嵌入向量或改 tier/status，须另设精确目标、当前前态、备份、A1/A2 与平台门，本报告不授予。
3. 仅针对 14 个未时态化的迁移期 README，另立最小文本计划解释旧“review only”/`not_authorized` 与现行选择；先锁 SHA、与 r22 对齐，不改写 GOVERNANCE 历史候选记录，也不触碰登记 SOURCE、正式 KB、四索引或派生向量。
4. 对 `A07` 的自作范围与第三方链接、`A02` 模块 C 与原课件、`A13/A16` 的 88 ZIP 的逐包作者和版本，建立单独的权利主体/作品/使用方式矩阵；不要用一份泛化 LICENSE 对 38 项统一放行。

本批仅完成本地证据审计；无正式知识状态、访问级别、来源、索引、数据库、向量、Provider、Portable、Live、Current 写入或对外发布。`last_verified_at` 未刷新。

## 写后只读验收

- `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：exit 0，80 资产、853 SOURCE、1148 正式 MD 版本、320 索引，`errors=[]`；保留 58 个第三方插页 review 信号和 1 个 SOURCE 访问差异信号，不能当本报告新增发现或自动消解。
- `python3 -B scripts/validate_knowledge_skill_closed_loop.py`：exit 0，`errors=[]`；`knowledge-base-architect` 测试 20/20 通过。
- 本分区 38/38 MD 实算 SHA 与 r22/manifest 相等；47/47 资产内引用 SOURCE 实算 SHA 与局部来源索引相等；精确 ID 集合为上文 SHA。未运行外部 Provider、数据库或在线检索测试，本批不能声称这些行为被重新验收。

<!-- PAISHU_META updated_at=2026-09-29T14:49:35+08:00 last_verified_at=2026-09-29T14:49:35+08:00 authority_scope=project source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
