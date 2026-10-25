# 初始 43 项 internal 知识历史授权—发布证据审计（2026-09-29）

- Owner：PAISHU；执行角色：CCO 证据审计；`mutation_authority=false`。
- 任务范围：只核 `M43` 的 43 个完整 `knowledge_id`；不读 confidential/review 正文，不执行 Provider/数据库/向量写入。
- 结论：43/43 本地激活名单可定位，43/43 位于当前 80 项清单，43/43 在 r22 为 `active/internal`；9 月 21 日最终 43 项投影有逐 ID MD SHA，9 月 22 日有目标 43/43 后验一致性。新增 DBH 只读证据还核得本地数据库 43/43 逐 ID 修订与内部审计事件。**本地内部事件不等于 SiliconFlow 独立接收回执、逐 ID 冻结计划摘要或第三方作品许可。**

## 前态、集合与证据等级

- B0（r22）SHA-256：`1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；C80 SHA-256：`178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；M43 SHA-256：`f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4`。
- M43 43 个 ID 升序、每行 LF 的集合 SHA-256：`16c0f13a7201215708e109477b469f6bab9e69daf7b7da0d69b613611d4bc253`。43 个唯一 ID，全部位于当前 C80；M43 与 C80 对应 43 项的 MD SHA 一致，B0 的对应 43 项 SHA、状态和访问级别也一致。
- M43 清单自报 `provider_called=false`、`vector_changed=false`。L0—L10 是**本地治理激活回执**；V21—V43 是阶段汇总；H43 是服务恢复后的后验结果。不得将三者合并成每项写入交易日志。
- 原项目文件层未定位 43 项逐 ID 的冻结向量计划 digest、用户原话的独立签收文件、SiliconFlow 请求/响应交易 ID 或 Provider 独立回执；下文 DBH 补足本地数据库的逐 ID 首次及后续 revision SHA、时间和内部事件，但不能填充上述外部与批准缺口。用户对话中有早期 21 项向量写入与重建授权，但其原话不是此目录内可独立 SHA 校验的文件；A1 04:56 的范围授权发生在 36 项之后，不得追认先前阶段。
- `M43` 的 SHA 是 9 月 21 日最终 43 项投影版本指纹，**不是每项更早首次写入时版本的证明**；`H43` 可以证明 9 月 22 日 43/43 目标后验匹配，不能倒推当时批准或权利。

## 证据定位与实测 SHA-256

| 键 | 项目相对路径 | 实测 SHA-256 | 能证明的窄事实 |
| --- | --- | --- | --- |
| B0 | `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` | `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688` | 现行 763 项状态和 MD 指纹基线；非历史批准。 |
| C80 | `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` | `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` | 现行 80 项清单；非首次发布记录。 |
| M43 | `knowledge-retrieval/10_GOVERNANCE/vector-publish-markdown-first-kq4-manifest.json` | `f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4` | 2026-09-21 最终 43 项投影文件和逐 ID SHA；本身 provider_called=false、vector_changed=false。 |
| A1 | `docs/knowledge/evidence/knowledge-full-corpus-execution-authorization-receipt__20260921.md` | `181249f0904bd83fb3e11c7bca27c8936119dd74824859086fbd3891861d804a` | 2026-09-21 04:56 范围级后续执行授权；不追认此前 36 项首次发布，也非逐 ID 内容许可。 |
| Q0 | `docs/knowledge/evidence/knowledge-kq4-activation-and-vector-boundary__20260920.md` | `aec37924ba4d51957bc9d5615230b1aca253f485c69eff34b72d4ad6a9b04c65` | 21 项本地激活后明确尚无向量写入；批准前边界。 |
| L0 | `docs/knowledge/evidence/knowledge-kq4-activation-machine-receipt__20260920.json` | `2185f948d7931d69b04e165d86c9c9b40ddf1b968a3c0402dd5e6c2cde4eb1b7` | 21 项本地激活名单，provider_called=false、vector_action=false。 |
| L1 | `docs/knowledge/evidence/knowledge-kq3-market-method-activation__20260921.json` | `5901d4045ba87b27006aec6c38cb5923574fd6a5a6fbc64910fdff280764b7b8` | 1 项本地激活名单，非向量回执。 |
| L2 | `docs/knowledge/evidence/knowledge-kq3-intentional-template-activation__20260921.json` | `11a980d4b691a1d665c4dc6d670977d5410d0e35dc7f74c21de5beed3260748e` | 2 项本地激活名单，非向量回执。 |
| L3 | `docs/knowledge/evidence/knowledge-kq2-operational-consent-activation__20260921.json` | `5a2d1cbe085355050a0d6f95a6a87d010ccab3e6a599e1bc028614510d3b9fa2` | 4 项本地激活名单，非向量回执。 |
| L4 | `docs/knowledge/evidence/knowledge-kq2-identifier-false-positive-activation__20260921.json` | `64c00e70d4364f2d919963f6a2634874136aedf6a21679d7e5d102c51a61325d` | 1 项本地激活名单，非向量回执。 |
| L5 | `docs/knowledge/evidence/knowledge-kq2-reviewed-template-control-activation__20260921.json` | `f0a9f5819c212385d7bc79ddfe1e6794926bdc11503b8faac496c1c0b06e2b14` | 4 项本地激活名单，非向量回执。 |
| L6 | `docs/knowledge/evidence/knowledge-paishu-personal-ip-internal-activation__20260921.json` | `0c3a16c1865e8ee48bb9d5fcecd9975a64cc0f44b653d86c8f44b430a9d9871c` | 3 项本地激活名单，非向量回执。 |
| L7 | `docs/knowledge/evidence/knowledge-ecommerce-platform-matrix-web-activation__20260921.json` | `ac85e91f5a3ae4f6a2360392cb2ea9f28794ed1133124710c0db1f015bba1013` | 2 项本地激活名单，非向量回执。 |
| L8 | `docs/knowledge/evidence/knowledge-second-brain-core-concepts-web-activation__20260921.json` | `9c11f620bd4e5be880f10e0bfb224761f0cf87064aa3eba2a03ab97a05e11a04` | 1 项本地激活名单，非向量回执。 |
| L9 | `docs/knowledge/evidence/knowledge-waic-2026-trend-map-activation__20260921.json` | `eaa9176456e4ae21968a3e7242b18dac302223d9b0b6dc64d021499735d8a622` | 1 项本地激活名单，非向量回执。 |
| L10 | `docs/knowledge/evidence/knowledge-online-verified-governance-wave__20260921.json` | `a4d84c1a7ed6c4a3de29e62b20f4618dc9a964f32b6bc203d334f75e5e16184d` | 3 项本地激活名单，非向量回执。 |
| V21 | `docs/knowledge/evidence/knowledge-markdown-first-vector-publish-closeout__20260921.md` | `2994f7b62428d7f02cb369c744b1538b38e2f0eb651e12b92bfcaceeabdc4128` | 21/21 启用的阶段汇总；无逐 ID 提交日志。 |
| V22 | `docs/knowledge/evidence/knowledge-kq3-market-method-vector-closeout__20260921.md` | `7a8a9c6d90c5c3d262b582ee1e4b0789bf876052f5c93be3c4d48e9b7a76061c` | 22/22 启用的阶段汇总；无逐 ID 提交日志。 |
| V24 | `docs/knowledge/evidence/knowledge-kq3-intentional-templates-vector-closeout__20260921.md` | `4fa3885654eb50f277dad8836d007441a394da569aa48d16e76acafd3dc4fc4c` | 24/24 启用的阶段汇总；无逐 ID 提交日志。 |
| V28 | `docs/knowledge/evidence/knowledge-kq2-operational-consent-vector-closeout__20260921.md` | `37df238762b3fc3f30492f694c433e610b858ff8521a17d2896be30c82af9580` | 28/28 启用的阶段汇总；无逐 ID 提交日志。 |
| V33 | `docs/knowledge/evidence/knowledge-markdown-first-vector-33-closeout__20260921.md` | `cf2650d7d9af814618fdedfa692d62ec5f727de1cfc78fa01b9a3f61972b54a7` | 33/33 启用的阶段汇总；无逐 ID 提交日志。 |
| V36 | `docs/knowledge/evidence/knowledge-paishu-personal-ip-vector-closeout__20260921.md` | `9e9034d7386966e1ac94b415f184903a7b431a252529f3f026bddf0447aed032` | 36/36 启用的阶段汇总；无逐 ID 提交日志。 |
| V43 | `docs/knowledge/evidence/knowledge-online-verification-activation-closeout__20260921.md` | `a06569f4d7c9a6e5c539f92db07844c5957a2daa088df067ac635e8319b6fd92` | 43 项投影发布汇总，content_changed=7、metadata_refreshed=36；无逐 ID 交易行。 |
| H43 | `docs/knowledge/evidence/vector-service-repair-audit__20260922.md` | `dd7ee4a33c9fc94a981a8dfb31acb64f209c0caf72c2c8b6ef2e064e520bd820` | 43/43 目标后验哈希、元数据和启用匹配；后验汇总而非最初写入回执。 |

## 逐 ID 历史链条（43/43）

列义：`本地` 指向上表 L 回执；`最终MD` 是 M43 逐 ID SHA（非更早首次写入时 SHA）；`批准` 为可定位程度；`计划` 是**逐 ID 冻结计划 digest**；`写入` 列仅列原项目文件阶段汇总 V，现已由下文 DBH 独立补足本地逐 ID revision/event，不是 SiliconFlow 接收记录；`配置` 为 V 阶段集合及 H43 后验 Provider/模型配置，非逐 ID 外部调用记录；`启用` 为 V/H43 汇总后验。每个证据键均由上表路径与真实 SHA 解析。`partial` 与 `missing` 仍指批准/外部回执等未补缺口，不得被下游自动补为通过。

| # | 完整 knowledge_id | 本地 | 最终MD SHA-256（M43） | 批准 | 计划 | 写入 | 配置 | 启用 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3` | L6 | `sha256:3318b2179cd9d2e8f298df49b393905a27c0abd7426f4838771c42aad972d218` | partial 对话原话 | missing | partial V36 汇总 | partial V36+H43 | partial V36+H43 |
| 2 | `KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD` | L6 | `sha256:a5c5a5c1054cbdde372afb571cd36416afac3820c2eebce7550c994f7ff6c7a4` | partial 对话原话 | missing | partial V36 汇总 | partial V36+H43 | partial V36+H43 |
| 3 | `KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F` | L6 | `sha256:bf4fa09586568c95f153e8d080f1e390b63b0b257f4fe2e92491d1e920dc3bb5` | partial 对话原话 | missing | partial V36 汇总 | partial V36+H43 | partial V36+H43 |
| 4 | `KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E` | L5 | `sha256:753f14d9321fc0006ef048ddf22b182aeb0a3cc8945250ae81ec2ac0e2cf8008` | partial 对话原话 | missing | partial V33 汇总 | partial V33+H43 | partial V33+H43 |
| 5 | `KB-21-SHU-COPYWRITING-METHOD-METHOD-MAP-130245364084` | L0 | `sha256:9cce5c096c806c2bc5634e0328d473aa746e6249eaa501add9ce84e99b616258` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 6 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-00-SYSTEM-MAP-AND-CANONICAL-VOCABULARY-776A22063036` | L0 | `sha256:f1232ba4fdd1d1a9b35e0f2d38e321d89aff3a159bb4bd0abced39a7640f2289` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 7 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-01-NESTED-LIFECYCLE-MODEL-D39D8DEF5A0B` | L0 | `sha256:6424c2cfe9df5d7aa181f60947ea35d766138faeeab1995f3323c802ab6c523a` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 8 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-02-DEMAND-AND-CATEGORY-LIFECYCLE-27F71DB1C42C` | L0 | `sha256:7a96c6f1065d099233127d7954a26459b3f2e3ca0b1fe78638ef048caaf7f861` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 9 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D` | L0 | `sha256:251c8db009542a5c7d451c8b3dc927d5ad1b5eee8dfe9c79ee420048f0263b2b` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 10 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A` | L3 | `sha256:9d65634080fbd9e268c1aed1387f427c41dfd3e5237508b66daadf8bd8c326e5` | partial 对话原话 | missing | partial V28 汇总 | partial V28+H43 | partial V28+H43 |
| 11 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0` | L5 | `sha256:95dd82538739fe0837c6a1bec786e6a390093f34fb2dd3aa43c279c1ef5f0cb2` | partial 对话原话 | missing | partial V33 汇总 | partial V33+H43 | partial V33+H43 |
| 12 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-06-INNOVATION-ITERATION-ELIMINATION-41206929446E` | L0 | `sha256:2eff06ca3e6c0db58f4c5ff30cf525faec5c4507c894a8e5929170a607f3f3d8` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 13 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-07-INDUSTRIAL-CONVERGENCE-39C8DF8D9BE7` | L0 | `sha256:79b8f90f6f38c4b5c575ada1e383e25f332c6d8cc07f7bbcf22925934a47790e` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 14 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-08-PORTFOLIO-AND-RESOURCE-ALLOCATION-C0A01DF5DBE2` | L0 | `sha256:9526f5bba93b7e73b05e31ebdc4af6a4584c205dfee7fef8a8ac8cf2df3d010a` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 15 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF` | L0 | `sha256:7cd0fbb80a08932c1e4e3aeeff1fdb95ce4ba9c8ed3b59cbf2b3dc92974962bd` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 16 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17` | L0 | `sha256:02d2ad0fff62d9a60f56b56cd59ea766e3c86ffa7d0a66e04abb975b6b4ef290` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 17 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-00-FOUR-LAYER-TWELVE-LOOP-B2539B0CF40F` | L3 | `sha256:40063e08c5d578762532e52a6d9ae2b9950a09fe9c5395689e312b8987ff428e` | partial 对话原话 | missing | partial V28 汇总 | partial V28+H43 | partial V28+H43 |
| 18 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-01-MARKET-AND-PRODUCT-METHODS-2CFA903DE693` | L1 | `sha256:cce5d7aa02d783b22bb7ba748313c60f8c2985b557ce55ce6f7ca078329d3d02` | partial 对话原话 | missing | partial V22 汇总 | partial V22+H43 | partial V22+H43 |
| 19 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-02-GROWTH-CONVERSION-METHODS-290CFF1165B9` | L0 | `sha256:e35230b49c183bf5ddfa24dd014cbff9fbba23b61806db7dca52e3d6f741202d` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 20 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-03-DELIVERY-PROFIT-METHODS-D5813F196677` | L3 | `sha256:f5fe0c1b75b2cb4094468bcf5001999a78195f9c4864a1960f0d5794da3479fe` | partial 对话原话 | missing | partial V28 汇总 | partial V28+H43 | partial V28+H43 |
| 21 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-04-EXPERIMENT-REVIEW-SYSTEM-F7E88724E83D` | L2 | `sha256:6c3ba8045d6b0f74d5aadcf1e6833661e3060ba04cc90ac6bfab188d18b3727b` | partial 对话原话 | missing | partial V24 汇总 | partial V24+H43 | partial V24+H43 |
| 22 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-05-OPERATOR-CADENCE-4C5F1782CDB0` | L0 | `sha256:e372528d496b665acdbf130768442d11b55bcb9c45c527c97cf40f2ecca8ed78` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 23 | `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-06-LIFECYCLE-AND-PORTFOLIO-METHOD-0BBF2CC81654` | L0 | `sha256:f01fc1ae9b797de6a014cb436323f3bc1f52bff5841f5f41862ff1f0c68f777e` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 24 | `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1` | L5 | `sha256:f9b36590c790be3222ce8d37b771368ea1a41de6a8c70fa61359fd6e368e266b` | partial 对话原话 | missing | partial V33 汇总 | partial V33+H43 | partial V33+H43 |
| 25 | `KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C` | L0 | `sha256:a337d4fa7bdede28c46a4aa4744eeac34b6f2409f721c37eb81aacb48291a729` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 26 | `KB-51-ECOMMERCE-OPERATIONS-PLAYBOOK-ECOMMERCE-OPERATIONS-PLAYBOOK-3464DE448012` | L5 | `sha256:4b00320902ead08895552dd7b703227029e7921a97e081deb35d4f62883c1ae1` | partial 对话原话 | missing | partial V33 汇总 | partial V33+H43 | partial V33+H43 |
| 27 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4` | L0 | `sha256:bf3fcb976220ad2f58325b4f1126de5d6f9510d59f3dd6bf52dc28002f10e3bc` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 28 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-01-GROWTH-CONVERSION-PATTERNS-6064A5FC6517` | L0 | `sha256:60383bb1bbbde860ecc7617d256d4c4c1b16f03ca5ee65ca29a21c1989ba94d2` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 29 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746` | L4 | `sha256:3534bd884322b72d77afa0b192a9c8bdfe3cef1d0d5dddb69cb1a33bd90883c4` | partial 对话原话 | missing | partial V33 汇总 | partial V33+H43 | partial V33+H43 |
| 30 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-03-PROFIT-REPURCHASE-PATTERNS-38968C2D44EF` | L3 | `sha256:c157f43df5f28b95ce327da2ce194d08a582d2ac25bcbb062f63282205de4b33` | partial 对话原话 | missing | partial V28 汇总 | partial V28+H43 | partial V28+H43 |
| 31 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-04-FAILURE-POSTMORTEM-TEMPLATE-9EB67BEBC38D` | L2 | `sha256:8ddb8f6df3e5bc1f7554c65a973994e7539f1ab5e318ea04f012cd3d56880c90` | partial 对话原话 | missing | partial V24 汇总 | partial V24+H43 | partial V24+H43 |
| 32 | `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-05-LIFECYCLE-CONVERGENCE-PATTERNS-71CECC244593` | L0 | `sha256:63d9ad55d96f3882c2d815cf5924d7ec70cd1b02000ed04d948167999cdc2214` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 33 | `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-ORIGINAL-STYLE-CORRECTED-PROMPT-38A6733423D7` | L0 | `sha256:375e752bac6c08eb40d164e1405d3f1fd4bc629985e3774d2fe08bd947d0f2c9` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 34 | `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-TECHNICAL-JUDGMENT-RULES-44E102393CBB` | L0 | `sha256:dd73da4f87624cd979c789375d00f3464d0731039f8f548173820abac7dcac0d` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 35 | `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-ANALYSIS-PROMPT-44935BB9D274` | L0 | `sha256:e6994189e26cb19ea55118f214e73231cce0eae2577d303fa7f6b35011a6c6ca` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 36 | `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-SYSTEM-PROMPT-92D7FD35D2C4` | L0 | `sha256:b94cec180408d7188a5653457a093d3fc13a6599e60577eab387ac75a64842b8` | partial 对话原话 | missing | partial V21 汇总 | partial V21+H43 | partial V21+H43 |
| 37 | `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120` | L7 | `sha256:10fc8f6bf53e2fbb903dfea70edc4c90d8ac84a444398accb560392f3ee008a3` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 38 | `KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1` | L10 | `sha256:1958e7fbf2202958c180e38953e3f8adee453a4449a9f234e8ba3071d7bc2cf7` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 39 | `KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED` | L7 | `sha256:47fa74337ce67271a845667a0f1dffffed0d92608737b7ccc02a0c77cc558401` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 40 | `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67` | L9 | `sha256:8b160b3c8b8dc7fc114fc979c8f73640d187c9c596e1e3d91dc0dde3a88e97b0` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 41 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-01-CORE-CONCEPTS-1BCCFF0BF261` | L8 | `sha256:77081550020a3f5c3c9ead3c917f4b4290299b853b849ecb9c4411e2dd8abd3d` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 42 | `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE` | L10 | `sha256:70ca8dcf8cc594a3831cb9310033e611c509071c099962b8da3a8562a0c3e47c` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |
| 43 | `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091` | L10 | `sha256:595ee0130282a0e6c6a07a6911c3eaf6e3ed4891b577f43e57ffe3b20c036227` | partial A1 范围 | missing | partial V43 汇总 | partial V43+H43 | partial V43+H43 |

## DBH 补充：本地逐 ID 历史修订与内部事件

[Root 只读 DBH 证据](../../../../docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md) 实算 SHA-256 `62339e74c0fb9c07b94fafbb345a8e77de96af3849aac36efcc93058b861fb61`。它使用 PostgreSQL `SET TRANSACTION READ ONLY` 后 `ROLLBACK`，只取限定 80 项的元数据，不取正文、embedding 或凭据。主审按完整 ID 将本表 43 行与 DBH 对齐：**43/43** 均有 `document.ingested` 及匹配的 revision；合计 **85** 条内部 revision/event（22 项一版、21 项三版），逐行记录修订 SHA 和时间。由此，“本地逐 ID 写入日志缺失”的旧文件层判断已被新证据纠正；前表的 V 是历史阶段报告，DBH 是逐 ID 内部事件，两者证据用途不同。DBH 的 `r1`/`r2` 早期 SHA 不能自动认作现存旧 MD 原件指纹；最终 `r*` 才与当前清单逐 ID 匹配。它仍不是 SiliconFlow 接收回执、独立签署批准或第三方许可。

## 审计判定与最小后续动作

1. **已支持**：M43 的 43 个完整 ID、最终投影 SHA、目标集合名称；L 与 V 建立阶段顺序，H43 给出 2026-09-22 后验，DBH 给出 43/43 本地逐 ID 修订 SHA、时间和内部审计事件。当前 C80 与 B0 一致只支持 2026-09-29 的现行状态。
2. **部分支持**：历史执行授权在对话与 A1 范围材料中可见，但项目内没有绑定 43 条 ID＋各当时 SHA＋计划 digest 的独立逐项签收；本地 DB 事件能证明服务内部记录，不能证明 SiliconFlow 独立接收或当时外部请求正文。
3. **证据不足**：每项外部 Provider 请求/响应及接收回执、签署冻结计划与作品级版权/向量化权利链。DBH 的逐 ID revision 已补足，不再报告为缺；`internal` 状态和用户操作授权不等于底层第三方作品许可。
4. **最小补证**：若需外部处理级审计，寻找独立 Provider 接收/请求证据，并与 DBH 的 external_id、事件时间、revision SHA、原用户批准原话及当时冻结计划逐 ID 对齐；如外部系统未保留则明确标不可得，不能伪造。任何现时重发、停用、改权限或接入第三方须另经精确计划及平台权限门。

本报告仅创建治理证据；不改变正式知识、SOURCE、四索引、状态、访问级别、向量、数据库、Provider、Portable、Live 或 Current。

<!-- PAISHU_META updated_at=2026-09-29T15:10:25+08:00 last_verified_at=2026-09-29T15:10:25+08:00 authority_scope=project source_hash=sha256:f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4 freshness_status=current supersedes=none superseded_by=none -->
