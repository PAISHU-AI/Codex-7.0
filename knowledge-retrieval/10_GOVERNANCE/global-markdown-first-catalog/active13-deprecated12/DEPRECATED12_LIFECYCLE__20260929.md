# Deprecated 12 知识生命周期只读审查

- 审查时间：2026-09-29T15:56:43+08:00（Asia/Shanghai）。执行边界：CCO / `document-records-lifecycle-governor` 的 `AUDIT`、`proposal-only`；`mutation_authority=false`。
- 冻结输入：`../FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 实算 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` 实算 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；Root 独占总控 B0 `ceda19a2f54557387d771b865b3d72397f9f6c778d5b7fc1297e84d35caa53c7`，本报告不修改总控。
- 集合：从 r22 精确筛 `disposition=deprecated` 得 **12 个完整 ID**（10 internal、2 confidential）；ID 以 `LC_ALL=C` 升序、每行 LF、末尾 LF 计算的 SHA-256 为 `bc57fa1d21e34fbfde67ac1c571871073adefc7d411144b8f50e267add0d6faf`。正式清单的 80 个 `knowledge_id` 唯一，12-ID 与其交集为 **0**。这只证明本地清单排除，不代表线上数据库实况。
- 本地核对：12 份现行 MD 实算 SHA 与 r22 相同；各资产的 `KNOWLEDGE_INDEX`、`SOURCE_INDEX`、`VERSION_INDEX`、`TAG_INDEX` 均有该 ID；所列 45 个逐 ID SOURCE 关联（含共用 SOURCE 的重复引用）均实存且实算 SHA 与本地 `SOURCE_INDEX` 相同。`VERSION_INDEX.is_current=true` 仅指版本链中的当前文件，不能抵消 `status=deprecated`。本次未读取 13 个 active/confidential 条目的正文、路径或摘要；两条 deprecated/confidential 仅核本机元数据和哈希。

## 判定边界

12 份现行 MD 均为 `status=deprecated`、`freshness_status=deprecated`，`last_verified_at=null`、`effective_until=null`，`review_due_at=2026-09-17`。阶段 3、4、5 的 `PHASE*_DISPOSITION_LEDGER.json` 与 `LOCAL_GOVERNANCE_RECEIPT.json` 分别记录 9、2、1 份弃用状态变更，且收据声明 `core_knowledge_unchanged=true`、`source_files_changed=0`、`database_changed=false`、`vector_changed=false`。这些证据支持“现行选用/检索状态已弃用”，**不支持逐条知识实质失效、法规或来源正式撤销、SOURCE 可处置或保留期限已满**。逾期复核日期也不能替代 `effective_until` 或撤销凭据。两份 MD 存在 `superseded_by` 元数据，但此字段说明替代关系意图，不等于原知识命题被证伪。

下表 `S` 号定位该资产的本地 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`；每条 SHA 均由表中 `source_id` 对应的 `relative_path` 实际字节计算，非抄录索引值。所有 internal MD 路径可由 r22 的 `current_document_path` 精确定位；两条 confidential 不在此暴露路径或内容。

| 完整知识 ID | tier；现行 MD SHA-256 | SOURCE 实算 SHA 定位 | 历史决策及证据界限；最小下一证据 |
| --- | --- | --- | --- |
| `KB-21-WRITING-SKILLS-DOC-8E029B22EDFF` | internal；`c1439e83cdced963c9413c93d77065faeda46ffa8bccb3e7a4ed4e3b7a3645c5` | S1 / `SRC-20260917-001-01` = `600d88f021510342cc15f239b46ccfd127a6bf34d10881320a4e18ca1da3de36` | 阶段 3 弃用；无 `superseded_by`、`effective_until` 或正式撤销证据。若拟认定内容失效，需 Owner 指明具体命题、现行权威来源和失效日期；否则保留历史证据。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-02-SEVEN-DAY-TEST-SOP-015A1ABF0089` | internal；`976fb55d68a5d178d1ac569da99a6e77acaea11ec12e5ef08f4b591722cf7272` | S2 / `SRC-20260917-001-01`–`30`；逐项真 SHA 见下文 | 阶段 3 弃用；`superseded_by=KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3`。该目标在 r22 为 active/internal，且在活动清单；目标 MD 的 `supersedes=null`，尚无双向链或逐命题等效核验。需 Owner 的替代范围映射；不能据此判整份 SOP 实质失效。 |
| `KB-61-EXPLICIT-IMPLICIT-LOGIC-DOC-2AC80DF6C716` | internal；`ef18c01372b0c3f5d14fbf7c1ef7b2d9b882384e4d7af6645a49a869a01e8a7a` | S3 / `SRC-20260917-001-01` = `41b8b677400c43e2cfb149b66a564bad2ed97d51fa2f49b1ca02a805de88d95a` | 阶段 3 弃用；无替代链、有效期终点或撤销凭据。需 Owner 对当前规则适用性和具体失效段落复核。 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-03-RAG-QA-525A6DA5970D` | internal；`a63c374458334020d611386ed05989cba31403c0dacc10606098a63c5e7ec907` | S4 / `01` = `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`；`02` = `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` | 阶段 5 弃用；无替代链或正式撤销。来源 01 是本地登记的会议材料 PDF，但其存在与哈希不能证明每个问答的官方性或当前适用性。若需再使用，逐问答绑定官方演讲或会议原始证据、日期与页码；本次未联网。 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-05-UPDATE-INTAKE-PROTOCOL-99BCA2C01719` | internal；`1de4ed0d8e458635856ab1b4fb38e9587c90ce32af1c08a8693b94bab56b2f83` | S4 / `01` = `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`；`02` = `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` | 阶段 3 弃用；无替代链、有效期终点或撤销凭据。需 Owner 明确现行更新流程对照及被废止的具体步骤；不能仅以流程年代判失效。 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-05-SKILL-WORKFLOW-INTEGRATION-02A8DDCFB3BD` | internal；`53a5889e13f3d9b785b8713d8decdccf5c16743af1ce25d5404c52d1b4a68669` | S5 / `01` = `b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300`；`02` = `728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` | 阶段 4 弃用；无替代链或撤销凭据。需 Owner 确认具体 Skill/工作流步骤与现行规则的冲突位置；历史建议不足以断言整份知识失效。 |
| `KB-72-FIRST-PRINCIPLES-COGNITION-DOC-B061017DB214` | internal；`a9b94367c7dbeaace4ea33d04eb489494d6c094a4667ed634a60c158d36a75a0` | S6 / `SRC-20260917-001-01` = `37651a3d846c6ff9182a9030670297ba0ee7fc93ab8ed4815c583a819247557d` | 阶段 3 弃用；无替代链、有效期终点或撤销凭据。需 Owner 给出具体观点的出处及适用性复核，不能由文件日期推断失效。 |
| `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-01-ARCHITECTURE-PRINCIPLES-CD748AE26A6E` | internal；`f4eecf2b8d6510b3c9bf24e993ba2c3dc28209c6db5c6a7b5696bebbe7efc8e4` | S7 / `SRC-20260917-001-01` = `6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9` | 阶段 3 弃用；无明示后继或撤销凭据。需知识治理 Owner 标注哪条架构原则被哪份现行规则取代，并按段核验。 |
| `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-03-METADATA-AND-GOVERNANCE-697DF84557E4` | internal；`0b7611710c24f857fb1e38cee87e7f57e6daacd4e2f5ed85164bd3da3e4e71e7` | S7 / `SRC-20260917-001-01` = `6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9` | 阶段 3 弃用；正文提到被替代内容应建立 `supersedes/superseded_by` 或 invalidation，但该 MD 元数据没有后继。需 Owner 提供现行元数据契约和逐字段替代证据。 |
| `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-04-RAG-AND-VECTOR-BOUNDARY-4F13A5EEB6B6` | internal；`dd7de431c2190eb9184680b838e5662a55da1da7854d97b770bf732d3d43fc23` | S7 / `SRC-20260917-001-01` = `6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9` | 阶段 4 弃用；无明示后继或撤销凭据。需 Owner 对照现行 RAG/向量边界，指出具体冲突及生效时间。 |

### Confidential 两项（仅本机去敏元数据）

下表不含正文、来源路径、摘要或私有附件信息。两项均为 `deprecated/confidential`、`effective_until=null`、`last_verified_at=null`，本地四索引和 SOURCE 真 SHA 一致，活动 80 清单排除。下列最小缺口由有权 Owner 在受控环境处理；本审查不扩大读取。

| 完整知识 ID | 现行 MD 真 SHA-256 | 登记 SOURCE 真 SHA-256 | 最小证据缺口 |
| --- | --- | --- | --- |
| `KB-53-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-SOP-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-AB27FDCC4965` | `70a4c072c27e81818b3cde9acd4eb127225a5c24aeeef5dea780499160fe0d68` | `SRC-20260917-001-01` = `119269ab356698a433628469e169c28e9259f36cd030439d0dad087460ccc240` | 阶段 3 弃用及单向替代元数据只证明治理选择；需受控 Owner 核替代范围、权限与是否存在正式失效/撤销依据。 |
| `KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-SKILL-ARCHITECTURE-PATTERNS-46415AC3333F` | `806b4654ad4e4278e96ed29cc6da3a860399f8e4c7850045faa1b9e8c93959b6` | `SRC-20260917-001-01` = `0457aa6fd362af43535d1e824b5177298aa2ba304d03d2ab8dd0dae88114d6aa`；`02` = `1b49106a0e2cf314675b333c11e9c8c041afb69a110f566b2655cb787fd08a4d` | 阶段 3 弃用；需受控 Owner 明确失效命题或正式替代/撤销证据。 |

## SOURCE 定位

下列路径均为 `knowledge-retrieval/` 下的资产相对路径；把各路径接上 `/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 即可用 `source_id` 找到原件 `relative_path`、登记 SHA 和访问级别。本报告不复制 SOURCE 正文。S4、S7 的 SOURCE 被多个知识 ID 共用，不按重复 ID 误算成独立原件。

| 代号 | 资产相对路径 |
| --- | --- |
| S1 | `20-资产层/21-内容表达资产/writing-skills` |
| S2 | `50-方法论与交付层/51-方法论与已验证规律/ai-monetization-minimum-loop` |
| S3 | `60-AI能力层/61-提示词资产/explicit-implicit-logic` |
| S4 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends` |
| S5 | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology` |
| S6 | `70-外部知识与研究/72-专题研究与百科/first-principles-cognition` |
| S7 | `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture` |

S2 的 30 个 `source_id` 都由现行 MD 关联；其 `source_ref` 指向 manifest，但实际登记项包含附件、原 PDF/ZIP 及来源清单。以下逐项为实算 SHA-256，与 S2 的 `SOURCE_INDEX.md` 一致；这证明文件身份，不证明每张附件与 SOP 具体段落的论证关系：

| S2 SOURCE 后缀 | 实算 SHA-256 | S2 SOURCE 后缀 | 实算 SHA-256 |
| --- | --- | --- | --- |
| 01 | `cfdd2d84d53da58958525f9cf90187ddce49dc3bb19e03feba8da022f167917c` | 16 | `833b822b92e1973e66312775dc84c000ae971bb54628193aa5a5983bb12cb988` |
| 02 | `73eddacfd501b413980bd4dedf0a3186858e5c2a39602e29b2ba736192a6254b` | 17 | `ff011644ec93ac0f2c8948ed39f20d510dbf5d33ac9ae07d390d63c4097bbaee` |
| 03 | `d4f1fd06190ff450d0d1a95e1daee38aea1629d067f22575d5572bf87dcb9229` | 18 | `1311722775903d861dee13d31abf7c73930bf0f7de9f89420c24408f36b442c2` |
| 04 | `843ca6875c0f676621ed0688f98a7babfc6dcfb8b680a68874f1f54120f5b45b` | 19 | `16741762bbfbb4e211ee69be12ca62b3fa179344592e474286dd77566b407c16` |
| 05 | `5d0658ab46919bdb399f98d839a4c9b47cec21e8b8f628b08eaddd43d13df25c` | 20 | `f1e541feaddf77a37a622d5071b930351a154253afb0920bb3f6cbd3d62da8d8` |
| 06 | `9a8e10e0e4297ac129241cfdfc9eb1f2f56dc2cb44cec859928255ec2d7f9833` | 21 | `e5922005b6e83a9feeedb226035c76188ca02251ff21c7d2157787a582b276eb` |
| 07 | `e5cdcfdd4171729a655f3069a5da87ffc9b1ceb935d787996ff14aec11f5fd93` | 22 | `a5ac45bc1f480b898f49b3c3a6570860e226a7e0c9a36d17e1aa012336ac7140` |
| 08 | `90ccb4ff06e323767d485c176925708a46ee46e0dde190d17c568d5ea23e877b` | 23 | `02cafb0adf19821cd07e12144d1fa8cf4e9d296177454375b96e809b9a1b808d` |
| 09 | `2ad11f509bbaa34750dbb3dabcefaf865d1b21dca236de66ca0b8f210f054053` | 24 | `a493d8867f66f6836732314f428f0044d54ed839cb069fb5e4b7e9fac74898bb` |
| 10 | `f68c733aff1a24736b603fb62a6cfe806c0e2a27a35d66b49a160144e08ac012` | 25 | `93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28` |
| 11 | `a0294cd504c0d480fe1352270701a47013524d519b449308c8fe82c36eee3a46` | 26 | `5adc587845d2693011778e433b572c666ece104264536d40858b1f31811528e0` |
| 12 | `bae5b08c0a3679e55a8400b0d1ef837f0da80997b7d4974de9005958a173150e` | 27 | `8202dc880329ec6062b443064056dac46c1afc909f7f0835bbb6ccd8e3c091b5` |
| 13 | `ca7bff09b86e3056c1d45477f54a1bf5d7bed3ba507fd3671381debdc6f82369` | 28 | `ca48fe9bdd29a30b192546a1fbfae959065b255189f802cf567e0922694cfb84` |
| 14 | `4f9e666f4e714d35f6be5af06bb539de383537e65b21236789b51b5d9b8f523f` | 29 | `ad26c8fb778a0bb32ae7452908623ad73f5154bb636a7c6edaef436784f50b7c` |
| 15 | `d4d08265b28e6a260f3dfec7e34c6189c49dd9c0fa5e2ac51d67777497bc9e38` | 30 | `655429d9ff0f209e7c0006be42d5803c9d8b514e698fcbbe3d257a3f1234af55` |

## 生命周期提案与剩余风险

本批 Skill 状态为 `needs-policy-review`：`execution=proposal-only`，`remote_action_performed=false`。建议将 12 份继续按当前 deprecated 状态保留为受控历史证据；如业务需要区分“仅停止选用”“具体段落被取代”“权威撤销/到期”，由相应知识 Owner 逐 ID 给出引用到具体条款/来源、适用范围、生效日期和审查收据，再决定是否提出新的元数据修订。无保留期限、legal hold 核查或处置授权，不形成 `review-delete` 候选。SOURCE、正式 MD、四索引、访问级别、向量/DB/Provider 均未修改。

<!-- PAISHU_META created_at=2026-09-29T15:56:30+08:00 updated_at=2026-09-29T15:56:43+08:00 last_verified_at=2026-09-29T15:56:43+08:00 authority_scope=project source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
