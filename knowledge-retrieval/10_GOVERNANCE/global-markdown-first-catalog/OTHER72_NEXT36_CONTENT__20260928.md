# OTHER72 Next36 CONTENT 家族逐 ID 实质审查（2026-09-28）

## 边界、方法与总判定

- 本批只审 selection 的 `content` 组 11 个完整 ID，`mutation_authority=false`。输入实算 SHA-256：`OTHER72_NEXT36_SELECTION__20260928.json` 为 `8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1`；r09 为 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 Matrix 为 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。11/11 仍是 `review`、`pending_review`、`review_other`、`internal`，未获激活。
- 本机隐私预筛覆盖 20 个本批现行/登记 Markdown 与 2 份 DOCX 的可读文本；常见邮箱、手机号、18 位身份证号和密钥标签的启发式命中均为 0。这不是私人信息或公开许可的全量证明。两个获客框架 PNG 经本机静态图像查看，仅用于辨认图中结构；其余 PNG、ZIP、XLSX 附件只做文件存在、类型和哈希核对，不解压、不运行、不外送。DOCX 用本机只读 OOXML 解析；登记的校验 JSON 含本机私有路径，本报告不复制该路径。
- 11/11 现行 MD 和全部 65 条登记 SOURCE 链接（62 个唯一路径）的实际字节 SHA-256，逐一与旧 Matrix 及各资产 SOURCE_INDEX 的登记值相符；每项 4/4 本地索引都含相应 ID。下表的 `SOURCE 集合指纹` 是对该 ID 的所有登记 SOURCE 按 `(source_id, full relative path)` 排序后，将每行 `source_id<TAB>path<TAB>实算文件 SHA-256<LF>` 拼接，再求 SHA-256；它绑定包括未展示的 PNG/ZIP/XLSX 在内的整组实际文件，完整逐文件路径与登记哈希见冻结 Matrix。哈希仅证明字节完整，不能证明语义、作者、授权、时效或附件隐私。
- 七类处置为 `add`、`supplement`、`replace`、`coexist`、`conflict`、`no_retain`、`unknown`。下述均为审查候选；`supplement` 指可兼容的补充方向，`conflict` 指同一执行目的下的相反指令，`no_retain` 只表示某类知识单元可能不宜长期保留，不意味着删 SOURCE。正式修订落地和激活均继续 hold，需有界来源/权利/Owner 证据。`source_date=null` 不得用迁移日、登记日或 DOCX 的更新日代填；复审到期亦不自动作废。

## 字节与登记 SOURCE 绑定

| 完整知识 ID | 现行 MD 实算 SHA-256 | SOURCE 数 | SOURCE 集合指纹 |
| --- | --- | ---: | --- |
| KB-21-ACQUISITION-COPY-SCRIPT-FRAMEWORK-METHODOLOGY-D866ED24FCE1 | `58c8f51bcd69eb0e67a360ca1be0edb131efaa19ffd661b1cb7e367034e305cb` | 2 | `f40e45cac990bbd1c827781f724a055de938315d10ecc84e32717bdd234dbef3` |
| KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73 | `fe308cb67355984ce382562f23873350a3a968120e157fb6ed1cf6791c0d22af` | 3 | `e906990ce87b7a011e3d6e6b9a861c54dfee58e351cdd63da7a04e4ad6344426` |
| KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A | `e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c` | 3 | `e906990ce87b7a011e3d6e6b9a861c54dfee58e351cdd63da7a04e4ad6344426` |
| KB-62-SELF-MEDIA-WRITING-STYLE-DOC-8A5925556D76 | `e41bd2fa0293e7d55239b873e99a96c3d3f770757ec1935a6adab6ba7e980a26` | 1 | `c94f80ebd8f264eb26902a99ed54f0064830598839765523ca9e72b5f5f9b3b6` |
| KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D | `51b4c6ea8cb59854f3e1dad92bfcb96097dbfba5671ff10cc102c93b43b8b791` | 5 | `c856de93898ac6da14fe0f21160dd20b5456fd5fb36d9de5812b85d236bd52ad` |
| KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E | `8bd9d5c8f1e57a269f67700cf6bf6bd63d47c5cab900035e51f65721e2b54c5a` | 10 | `1e444bc6459b991f83e200ef5e9ca206833a821c138455c5deed4a1d6a5a4b19` |
| KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B | `1239fe860b3684f83242ac7aacec7582eb0cd44511cbd35eb96c64c9517ac5d5` | 8 | `78fb34744c6f7213296040aa0ec6b0eb334447289e3052ad8a08193735879745` |
| KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5 | `0c47279c29a0ffbcbe43cc0212adacddb377bc9e5af785a720ca50026b1d21f8` | 5 | `3fddfe8f7435526abd9f844810d96b3ba576d8883c28bed49d4ed418327a08b8` |
| KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872 | `91bffae568d7fec4ff8735a23970c53e01a19123e9483863376aeaaabf5ef3b2` | 3 | `b68f45b3dabc8a051a886f517c4826fda2d91620e3d0bedb57773400b9599a49` |
| KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F | `e57dc494e5165d3f20c0e43ed61341ea246096fe031a1f147a97e4a2a62575db` | 10 | `b79830e3b5873ca9091410199e4834465bd960ed7527180ad0100b88f2cb0ac5` |
| KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45 | `b74597a56889fb5ea0eadac9b3a367d52e052835806a2a0a1f91d772efef4c6a` | 15 | `6765d5d77f3146443de69bbe404be8bd337d0731fee3a5857f43b19e1e8e7afd` |

对可直接支撑文本主张的 SOURCE 另列实算全 SHA（路径均由冻结 Matrix 的相应 SOURCE ID 唯一定位）：

| 资产 / SOURCE ID 与原文件 | 实算 SHA-256 |
| --- | --- |
| 获客框架 `SRC-20260917-001-01` / `01-source-top.png` | `8f0767f4d8067e594a976711efd0e0887502996cbe49571c176b12775ea29816` |
| 获客框架 `SRC-20260917-001-02` / `02-source-bottom.png` | `3b2db57af20a91e19994dbe1d79fb57dd47e95dac5d449f1a9d9b9371c451a40` |
| 视频模板 `SRC-20260917-001-01` / 短剧漫剧 DOCX | `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda` |
| 视频模板 `SRC-20260917-001-02` / 电商视频 DOCX | `512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0` |
| 视频模板 `SRC-20260917-001-03` / `validation-summary.json` | `9c1341ad8ef999b10922fe84780cd030606a524f3afa813ac902b6516322540e` |
| 写作风格 `SRC-20260917-001-01` / `自媒体作者写作风格完整知识库.md` | `a9fa6e79f67aa0e5d59230737f279e9de70678a509d67b748af813e558459d2b` |
| 内容分发 `SRC-20260917-001-0047` / `分发：内容分发.md` | `eb96e39c7712c9c5799cb5eba4f33b261576bbb53472c593259ea016af623f64` |
| 创意营销 `SRC-20260917-001-0051` / `创作：生成创意营销素材.md` | `7be6804a9e575484dcfe2619760b87325e07b01f6714b598d7ae66a749840778` |
| 创意营销 `SRC-20260917-001-0055` / `创作：创意营销文本素材.md` | `006099e6adf1d165cd980646f18ec2c4a6dfa45ba2ff2a0990415a8094c607a7` |
| 科普 `SRC-20260917-001-0059` / `创作：写科普内容.md` | `ddf68d4a1fc1674c926f02c2d965b01e01c7827553fff80926a2731c21898a0c` |
| 脚本 `SRC-20260917-001-0066` / `创作：剧本或脚本写作.md` | `676509b9512e3601f502c8908c43f9019c12541353213947c147a1407a2359ba` |
| 信息搜集 `SRC-20260917-001-0071` / `研究：信息搜集.md` | `073ac57fbc4002f48730a863238759f838aeacfb722cec9f944b65cb0ab60955` |
| 爆款拆解 `SRC-20260917-001-0080` / `研究：拆解爆款内容.md` | `246287e20115e9f6a41228e517c48d70568701023ee5c854dbe400d15022f71c` |
| 公众号 SOP `SRC-20260917-001-0081` / `SOP：如何利用 AI 30分钟不到打造爆款公众号文章.md` | `e79b3b3db1866fe8d5eca3738ac939259524ffa937da6261d8c4a2e5aae8090a` |

## 逐 ID 语义对照与处置候选

### KB-21-ACQUISITION-COPY-SCRIPT-FRAMEWORK-METHODOLOGY-D866ED24FCE1

- 现行 MD 第 38–47 行把获客脚本表达为 Lane 0 账号底座、Lane 1 原文、Lane 2 文案结构、Lane 3 内容策略四层，并以 `Paradox → Diagnosis → Formula → Psychology → CTA` 排序。两张登记 PNG 的本机视觉中，上图顶部确有 Lane 0、左部 Lane 1、中央 Lane 2、右部 Lane 3；下图中央有 Step 1–5 结构。因此框架拓扑有局部来源定位。截图中原文/案例细字与图像中的事实、产品或人物权利未全量核验；图片无可见原作者、生成日或版本签记。MD `source_date=null`，`last_reviewed=2026-07-15` 不等于来源认证。
- 来源是本地画布截图，不是公开方法论授权书；含获客/商业转化案例，必须保持内部。候选 `unknown`；可在确认截图作者、示例素材权利及案例事实后考虑 `supplement` 页内定位和例外。正式修订/激活 hold；最小下一证据是画布原文件或作者回执，以及逐节点与 MD 的核对记录。

### KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73

- 现行 MD 第 163–177 行讲角色一致性，且第 165 行断言“90% 创作者翻车重灾区”；短剧 DOCX 可读正文段落 P25–P29 对应同一模板和该断言，表 0 第 1 行还列 Seedance 2.5 的“30 秒直出、4K、50 个全模态素材”。这证明 MD 取自该 DOCX，不证明 90% 统计或厂商能力。DOCX 文本自标更新日 `2026-07-27`，MD `source_date=null`、`last_verified_at=null`；未找到已登记的一方厂商说明或 90% 样本方法。校验 JSON 只证明文档转写检查，不授予模型规格权威。
- 角色形象、小说改编、配音、音乐和样片可能涉及肖像、IP 与素材权利；本机 DOCX 预筛未命中常见 PII，但未核素材许可。候选 `unknown`；正式修订/激活 hold。最小下一证据：厂商各版本官方规格与生效时点、90% 数字来源或降格、角色/IP 授权及 Owner 对模板使用范围的接受。

### KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A

- 现行 v1.1 MD 第 80–86 行列 Seedance 2.5 及“30 秒单段直出、50 个全模态素材联合、局部编辑”；电商 DOCX 的表 0 第 1 行逐项含相同规格，段落 P6 自标更新日 `2026-07-27`。现行 v1.1 第 31–32 行说明 2026-09-25 只纠正主要来源指针，并未复核模型/API/效果/权利。登记 DOCX 不是厂商现行文档；`source_date=null`、`last_verified_at=null` 应保持未核。
- 商品图、商标、包装、代言肖像、广告效果及第三方模型使用条款可能限制商业复用；无真实产品证据时不能把示例效果写成已证事实。候选 `unknown`；正式修订/激活 hold。最小下一证据：相应版本官方规格页及日期、示例商品/素材授权、当期产品事实和 Owner 验收。

### KB-62-SELF-MEDIA-WRITING-STYLE-DOC-8A5925556D76

- 登记 SOURCE 第 19–25 行与现行 MD 第 54–60 行均描述具名作者的漫画科普定位；这是**源文转入 MD**，没有该作者官方作品、访谈或授权链接验证描述是否准确。更关键的是 SOURCE 第 72 行声称实现“100% 原文感觉”，第 79 行提示模型用具名作者笔名创作；现行 MD 第 102、109 行仍保留这些可执行模仿提示。`source_date=null`、`last_reviewed=2026-07-15` 不能证明七位作者的当下风格或许可。
- 对仍在世作者的姓名、笔名、独特表达、漫画角色和作品可能产生身份冒用、版权与人格/品牌混淆风险。候选 `unknown`，其中具名冒用和“100% 原文感觉”的提示单元应列 `no_retain` 候选，由 Owner 与权利审查裁决；通用叙事结构可另评估是否保留。正式修订/激活 hold；最小下一证据是逐作者原始作品定位、授权或可用边界、以及去人格化后的独立表达方案。

### KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D

- 登记 SOURCE 第 9–13 行分别给直播、音频、视频脚本提问例子，第 17–23 行解释三种脚本的用途；现行 MD 第 39–60 行扩展成“一个已审核主题 → 多渠道版本 → 证据/合规/复盘”的内部流程。来源支持三种脚本场景，未证明新流程中的渠道角色、广告/AI 标识要求或效果。SOURCE 未明示作者和日期；MD v1.1 于 2026-09-25 形成，仍 `review`。
- 附件含截图和 ZIP；仅实算哈希，未检查其中肖像、品牌、赞助商案例或再用权。候选 `unknown`；兼容的流程补充可在 Owner 确认后成为 `supplement`，当前不能把旧模板当现行平台规则。正式修订/激活 hold；最小下一证据是工作流责任人回执及各目标渠道当前的一方规则、素材权利清单。

### KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E

- 两份登记 SOURCE 的 46 行文本逐行比对，除第 1 行标题外相同：第 15–21 行是目标受众、品牌定位、产品优势和情感因素占位字段，均未给出真实产品事实。现行 MD 第 43–57 行新增“证据”“不可说内容”和事实/体验/比较主张分级；这是有价值的治理候选，**不是**旧 SOURCE 已证明的产品功效或已审核政策。`source_date=null`，v1.1 于 2026-09-25 形成；标题近似不等于可自动合并旧来源或删除登记资产。
- 原例有健康食品、美容、养生、高端奢华等商业场景；效果、医疗/食品功效、广告可识别性和素材版权均需真实来源。附件 PNG/ZIP 只核字节。候选 `supplement`（仅指兼容地补充主张证据门，须 Owner 审核），独立重复知识单元可另提 `no_retain` 候选；正式修订/激活 hold。最小下一证据是产品/服务事实包、素材授权、当前广告规则和合并后独特信息保留表。

### KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B

- SOURCE 第 13–31 行提出区分预备患者/确诊患者等受众、要求说话人资质和执业范围，并用文献或专家证言核科学性；现行 MD 第 43–49、60–69 行保留“受众/来源/资质/风险”思路且新增不作个体诊断、审稿与求助边界。SOURCE 只是创作提问模板，不是医学证据或资格证明；MD 中当前监管要求的正式来源仍标待补充。`source_date=null`、`last_verified_at=null`。
- 医疗科普风险高；案例截图只核哈希，不能确认患者故事授权、脱敏或医学准确性。候选 `supplement`（方法流程兼容，法规与医学断言仍待证），正式修订/激活 hold。最小下一证据：具体主题的指南/原研究、持证审稿人、案例授权及当期平台/监管规则。

### KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5

- SOURCE 第 9–21 行区分叙事剧本与广告脚本，列镜头、角色、音效、受众、品牌与行动；现行 MD 第 60–72 行继续区分叙事/商业写法并补事实、授权和广告边界。旧例第 29 行含按摩椅“按摩 15 分钟找回轻松”的效果说法，但没有产品试验或适用人群证据；现行 MD 不可据此证明该效果。`source_date=null`；现行 v1.1 的新增发布检查不是旧 SOURCE 的法规证明。
- 真实故事、角色、音乐、商品效果与广告素材权利未清；截图/ZIP 只核字节。候选 `supplement`（脚本结构可兼容增加证据字段），正式修订/激活 hold。最小下一证据：脚本例子的产品依据、人物/音乐/画面授权和当前渠道广告/AI 标识一方规则。

### KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872

- SOURCE 第 15 行要求找“5 篇非官方渠道”内容，第 21、33 行要求列信息来源；现行 MD 第 62–70 行改成 A/B/C 来源分级并先找一手来源。这是对旧模板的证据质量扩展，不表示 5 篇非官方资料已构成事实依据。SOURCE 无作者与源日期；`source_date=null`，v1.1 于 2026-09-25 形成。
- 品牌交易、财务与用户语言研究可能涉及第三方许可或个人数据；附图/ZIP 只核哈希，未查看敏感内容。候选 `supplement`（在保留非官方材料作为线索的同时补一手核验），正式修订/激活 hold。最小下一证据：一个真实研究主题的原始来源、采集权限、来源分级样例和 Owner 对新流程的确认。

### KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F

- SOURCE 第 9–19 行先选**单个**“爆款”并复制内容进对话，第 35 行允许改成具名作者相近风格；现行 MD 第 39、58–60 行要求 3–10 个可追溯样本、反例、小样测试，且不复刻作者独特表达。两者在样本门槛和模仿边界上属同用途的实质差异；现行办法虽更审慎，但 SOURCE 并不证明“3–10 个”是经验证阈值。`source_date=null`、现行 `last_verified_at=null`。
- 原文复制、作者风格、截图中的账号/互动数据和平台条件都可能有版权/隐私/统计口径风险；8 张 PNG 与 ZIP 仅核哈希。候选 `conflict`（旧单样本/具名风格指令与新多样本/原创要求），须由 Owner 明确取舍及保留独特方法，不能以日期或文风直接替代。正式修订/激活 hold；最小下一证据是样本授权、可见数据时间窗、实验/反例回执和版本决议。

### KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45

- SOURCE 第 1 行以“30 分钟不到打造爆款”命名，第 15–37 行用 Perplexity、Kimi 等当时工具/页面举例；现行 MD 第 39、42–50 行把“30 分钟”限制为计划时间盒，要求先建来源包、事实/权益审查，并否定必出爆款和必然涨粉。SOURCE 的体验叙述不能证明可复现的时间、流量或当期产品功能；现行改写的更谨慎边界仍需作者/流程 Owner 验收。SOURCE 没有可靠的原始发布日，`source_date=null`。
- 十余张教程截图和 ZIP 只核哈希；可能含第三方页面、账号信息、品牌/文章版权，未作公开使用许可或全量隐私审查。候选 `conflict`（旧标题的效果承诺与新明确非保证边界须裁决），保留可复用的选题—搜集—整理步骤；正式修订/激活 hold。最小下一证据是原作者时间/效果记录、当前工具功能和公众号规则、截图权限及 Owner 对非保证口径的回执。

## 验收范围与下轮最小动作

本轮完成 11/11 当前 MD 与全部登记 SOURCE 的字节复算、四索引链接、20 个 Markdown 与 2 份 DOCX 的本机启发式隐私预筛，以及每 ID 至少一处具体 SOURCE 与现行命题的语义对照或不可核原因。SOURCE 集合中的二进制附件未逐张做内容/权利/隐私审核；模型厂商规格、平台/法律现行规则、作者作品归属、具体商品/医疗效果和外部链接均未独立核验。任何局部命题可定位都不推导全篇成立。下一轮应按每 ID 的最小证据补齐后重判七类处置，再决定正式修订；本报告不改 r09、四索引或发布状态。

<!-- PAISHU_META updated_at=2026-09-28T13:52:42+08:00 last_verified_at=2026-09-28T13:52:42+08:00 authority_scope=project source_hash=sha256:8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1 freshness_status=intake-candidate supersedes=none superseded_by=none -->
