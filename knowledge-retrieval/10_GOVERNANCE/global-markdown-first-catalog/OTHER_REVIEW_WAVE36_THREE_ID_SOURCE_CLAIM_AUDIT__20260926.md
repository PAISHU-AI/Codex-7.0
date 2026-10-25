# `review_other` Wave36 三 ID：来源、主张、时效与权利审计

- 核验日：2026-09-26（Asia/Shanghai）；执行：`paishu-cio-agent`，模式 `audit`；知识库唯一负责人 PAISHU；`mutation_authority=false`。
- 冻结依据：[三 ID 简报](OTHER_REVIEW_WAVE36_COORDINATION_BRIEF__20260926.md)真 SHA-256 `46cf921af94ba06bf2322074474400df2bb854c875a65676093f91185873c831`、[52 项排重映射](OTHER_REVIEW_WAVE36_EXCLUSION_MAPPING__20260926.json)真 SHA-256 `8ccacf1290fb7db9453bc40966e05dbf37652d9b7ebd371de718a950232bb2f4`、r08 JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。三 ID 均仍是 `review/pending_review/internal`，正式 `last_verified_at=null`；报告中的主张用途不改变这一状态。
- 本报告实际读取三份当前正式 MD、七份登记 SOURCE、对应局部与全局来源索引、有关本地现行规则、下列明确给出的官方网页/PDF，另只读四个现存 ZIP 的指定成员。未读到的原书、外部权利链、其余 ZIP 和真实业务观测明确保留缺口。既有 FAQ 单句法规审查、第二大脑相邻四 ID 审计和 ZK 方法七 ID 审计作为前证据使用，不冒称本 ID 已通过。

## 1. 当前对象、来源与真实指纹

下列路径均相对 `knowledge-retrieval/`。三份正式 MD 实算 SHA 与冻结简报、r08、全局 KNOWLEDGE_INDEX 的对应路径一致；七个 `asset_path#source_id` 登记对象实算 SHA 与资产及全局 SOURCE_INDEX 一致。裸 `SRC-...` 跨资产不能合并。

| 号 | 完整正式 ID、路径与真 SHA-256 | 实际读取范围 |
| --- | --- | --- |
| W36-1 | `KB-53-ECOMMERCE-OPERATIONS-FAQ`；`50-方法论与交付层/53-服务FAQ与学员支持/ecommerce-operations-faq/10_知识文档_KB/电商经营FAQ__20260917.md`；`8764b0c6fb7ea8b3c5810ada63731f02961ae0a5fe1c715a0e0d3c0bbdd8a57a` | 全文 L1–251；重点 Q1、Q11、Q15、Q19–Q23、Q25–Q30；外层 `source_date=2026-07-29`、`updated_at=2026-09-20`，但 `last_verified_at=null`。 |
| W36-2 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-TERMINOLOGY-0BD3C39BDE57`；`70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/terminology-0bd3c39bde57__20260917.md`；`c06cea97b2d412877a84bca2fce0109b22c038e7682e18eb15c5f912312358eb` | 全文 L1–88；逐看 BASB-T-001–012 L54–69；外层 `source_date=null`。 |
| W36-3 | `KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264`；`80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809/10_知识文档_KB/dedup-and-relationships-b8e674fef264__20260917.md`；`8b0e8b2449b20fa6bd6a8034b84621d6955d6a1e3ae1e1f4add22a57af828398` | 全文 L1–103；D01–D14、方法合并 L53–83、旧 `GPT-Image-2` L81；外层 `source_date=null`。 |

| 号 | 已登记 SOURCE：资产内路径 / 实算 SHA-256 | 身份与读取边界 |
| --- | --- | --- |
| S1 | W36-1 `SRC-20260917-001-01`：`00_知识源文件_SOURCE/SRC-20260917-001/source-register.md` / `f0c2ad04dcf556e40b0793205727fe279656b161acbfc0b17181388dd4329c72` | 实读全部 7 行；只列四个旧内部资产路径和 2026-07-29“无真实产品、允许案例替代”的用户指令。不是 44 个问答的逐条原文、经营数据、监管原文或平台许可。 |
| S2 | W36-2 `SRC-20260917-001-01`：`00_知识源文件_SOURCE/SRC-20260917-001/public-source-index.md` / `b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300` | 实读全部 41 行；公开来源网址索引与旧摘述，不是作者网页、原书或转载原件。 |
| S3 | W36-2 `SRC-20260917-001-02`：`00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` / `728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` | 实读全部 66 行；自述无原书全文、长引及书页级内容，七个外链 `source_hash=unknown`，内部 PAISHU 综合非原书逐章摘录。 |
| S4 | W36-3 `SRC-20260917-001-0001`：`00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` / `26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` | 3813 行派生登记；本轮解析全部 JSON 记录，重点 `facts.cross_archive_duplicate_markdown_groups=14` 和四目标 ZIP 的 archive hash。它不是原 ZIP。 |
| S5 | W36-3 `SRC-20260917-001-0002`：`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` / `83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` | PAISHU 二次方法索引；核四 ZIP 相关行与风险/归属，不能替代 ZIP 成员或作者许可。 |
| S6 | W36-3 `SRC-20260917-001-0003`：`00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` / `a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` | 全部 68 行；报告汇总 88 项解析、14 组跨归档 Markdown 重复和 88 个 LICENSE 文本，属历史解析结果。 |
| S7 | W36-3 `SRC-20260917-001-0004`：`00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` / `59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` | 解析全部 88 条映射；“merge/keep/hold”是当时 PAISHU 的方法去向建议，不是当下安装、激活、外部发布或版权许可。 |

## 2. 实际打开的第一方材料与可证范围

- E-F1：[国家市场监管总局《网络购买商品七日无理由退货暂行办法》](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_26ca8fe29e184edd899fa0a7a060d935.html)，本轮实读页面 L0–22、L33–66、L112–125；第六条列法定不适用商品，第七条列购买时确认后可不适用的商品，第八/九条区分完好。页面显示 2020-11-03 刊载与 2017-03-15 施行；未按具体 SKU/平台合同判案。
- E-F2：[市场监管总局/国家网信办《直播电商监督管理办法》正式 PDF](https://www.samr.gov.cn/cms_files/filemanager/1647978232/attach/20261/c7ac0df71be943fc9fd99d68aa7fa6d5.pdf)，本轮实读 PDF 第 1、10–13 页相应文本：第 117 号令 2025-12-18 公布、2026-02-01 施行；第 25–30 条涉及信息公示、实际经营者/营销人员核验、选品营销审查和直播前审核。另实读[官方发布说明](https://www.samr.gov.cn/tssps/zcwj/art/2026/art_82af45f972e84d45a7d4e0d248b5ce7a.html) L0–11。该法规是当前可读一方文字，不能替代具体直播间、商品、地区及平台规则适用性判断。
- E-T1：[Forte Labs《Building a Second Brain》概览](https://fortelabs.com/blog/basboverview/) L81–90、L118–125、L275–286；[PARA 一方文章](https://fortelabs.com/blog/para/) L68–110；[渐进式总结一方文章](https://fortelabs.com/blog/progressive-summarization-a-practical-technique-for-designing-discoverable-notes/) L169–200。它们可核 CODE 四个英文词、PARA 四类、机会式逐层压缩、resonance 线索与 Intermediate Packets 的公开作者用语；不证明本术语表十二条全部来自书籍、中文译名唯一、PAISHU 的 SOURCE/向量治理是 Forte 原版，或取得原书复制权。PARA 网页当前显示 2026-04-15 更新；这里与 2026-07-29 内部清单日期分开。
- E-Z1：只读现存 `/Users/hinchamtsang/Downloads/Claude Skills/精选Skills/设计师skills包/` 中四个 ZIP。`ai-storyboard.zip` 真 SHA `97d6748feca7dc156058f5f32f984a65127e0a17ed07ca5ce1ae790f5da53eab`、`storyboard-creation.zip` `65c575e46d377856a327fc5088e7ab1fc79eb0d4a42980c68faa26bb3400286d`、`critique.zip` `2da1ba63ce17a808a58f828091d781e5a20a742cab5dd5777109044540bb5b6c`、`impeccable.zip` `3309237ec634d8e582d06cc1f1e438f07f3f7ac75ecb99a981cd60f81909c789`；四者各与 S4 对应登记 SHA 相同。仅读取 `.md` 成员真字节计算哈希和四份 LICENSE；未执行 ZIP 内脚本。四份 LICENSE 内容真 SHA 均为 `4498ce6f91126283bb677ae443e964fda358a73baeb475fbdc55814d0b1dbf09`，文本自称 `PAISHU Proprietary License v1.0`；这个归档内自述不是第三方内容的独立权利证明。

## 3. 三 ID 代表主张、判定与用途

`supported` 只判明确限定的句子，`qualified` 只用于内部审阅并保留归因/条件；`insufficient/hold` 不把缺证写成反证；`misleading/exclude` 排除原有误导性现时读法，不改变正式 MD。高风险规则不标 `usable`。

| C | 窄命题与正式 MD 定位 | 证据 E 与蕴含边界 | 判定 / confidence / use_policy |
| --- | --- | --- | --- |
| F-1 | W36-1 Q1/Q19/Q34/Q44（L42–44、L126–128、L190–200、L232–234）把无真实商品时的案例限定为教学假设，不能伪造经营结果。 | S1 L7 仅记录用户允许案例替代；MD 本身反复要求【未观测】。支持“内部教学规则”，不证明已经有真实产品、销量或客户授权。 | `supported / high / qualified`，只作为 PAISHU 内部自限规则。 |
| F-2 | W36-1 全文 44 问是否均由唯一已登记 SOURCE 逐条支持，且旧内层 `status: active` 可代表当前状态。 | S1 全 7 行只有路径与用户指令，缺对应 44 问原文、监管/平台引用及业务观察；MD 外层 L7–20 为 `review/pending_review/last_verified_at=null`。 | 来源充分性 `insufficient / not_assessed / hold`；内层旧 active 当现时许可的读法 `misleading / high / exclude`。 |
| F-3 | W36-1 Q11/Q15（L90–92、L108–114）：成交额、净销售额、毛利等应分口径；“到期可复购客户数”是给本 FAQ 的自定义分母。 | S1 没有指标字典、统计口径或真实订单；MD 只给方法定义。分口径的内部建议成立，不能把这一复购率分母称通用行业标准、也不能计算真实店铺值。 | `partial / medium / hold`，逐业务确定观察期、去重、退款及分母后再用。 |
| F-4 | W36-1 Q22（L138–140）：中国网络购买商品七日无理由存在法定及购买确认的例外。 | E-F1 第 6–9、20 条支持这一窄事实；既有 `CURRENT_CLAIM_53` 已做同一代表句初筛，本轮为继承和复读，非首次发现。 | `supported / medium / qualified`；具体商品、确认流程、完好标准和平台合同仍须当次专业核。 |
| F-5 | W36-1 Q23（L142–144）：直播场景还有主体信息、身份核验、选品/用语与事前审核义务。 | E-F2 第 25–30 条及官方发布说明支持。此为中国境内直播电商相关主体的监管要求，不能向所有商家角色等量套用或证明某直播间已合规。 | `supported / medium / qualified`；真实执行先核主体角色、商品、最新平台规则。 |
| F-6 | W36-1 Q25–Q30（L150–174）的平台角色、微信小店能力与跨平台导流边界均是今日已核官方平台事实。 | S1 不含各平台官方文档；本轮未逐个平台打开条款、能力或账号权限。部分句子是内部经营模型/审慎自限，不能整组作为现时平台权限声明。 | `insufficient / not_assessed / hold`，按具体平台/账号/品类补一方资料。 |
| T-1 | W36-2 BASB-T-002/003（L57–58）的 CODE 与 PARA 英文四项归于 Forte。 | E-T1 BASB 概览 L83 和 PARA L72–110 直接支持术语骨架；本地中文解释及“行动关系”是概括，未读书籍全文。 | `supported / high / qualified`，仅按公开文章窄归因。 |
| T-2 | W36-2 BASB-T-008（L63）说渐进式总结“按复用次数逐层提炼”。 | E-T1 渐进式文章 L169–200 明确机会式、小步、在工作中复访时再压缩；它不把“复用次数”定义成固定层级阈值。 | `partial / medium / qualified`，改述为“在需要重访时逐层提炼”，不把次数算法冒称作者规则。 |
| T-3 | W36-2 BASB-T-009/010（L64–65）将 Intermediate Packets、resonance 作为术语，并加 PAISHU 的来源/状态/问题关联条件。 | E-T1 BASB 概览 L118–125、L275–286 支持作者公开用语；“必须有来源、边界和状态”及当前/未来问题是 PAISHU 使用约束，不是作者逐字定义。 | `partial / medium / qualified`，作者术语与本地治理注释分别署明。 |
| T-4 | W36-2 BASB-T-011/012（L66–67）中的 SOURCE 资产/派生投影及 `paishu-global-v2` 是 Forte 原版和本机当前检索集合。 | S2/S3 只指作者方法资料；本地 `.paishu-knowledge-root.json` 本轮 L32–35 登记 `paishu-global-v4-siliconflow-qwen3-text06b`，且项目现行三层合同另有规范。T-011/012 是 PAISHU 治理术语，v2 是历史例子。 | 将 v2/作者归因作当前事实 `misleading / high / exclude`；可限定引用“PAISHU 自定义来源与投影分层”但需新版本复核。 |
| T-5 | W36-2 十二术语全部有原书页码、统一中文译名及公开再版权。 | S3 L7–11、L62–65 明说无原书全文、页级证据；外部文章只覆盖部分术语。 | `insufficient / not_assessed / hold`，缺原书版次/页码、译名责任和许可。 |
| Z-1 | W36-3 D01–D14（L53–68）是跨四个当前 ZIP 的 14 组非 AppleDouble Markdown 成员同字节重复。 | E-Z1 四 ZIP 与 S4 archive SHA 一致；本轮读每个 `.md` 成员计算 SHA，排除 `__MACOSX/._*` AppleDouble 后恰有 14 组跨归档相同成员。D01–D14 的 16 位摘要前缀各唯一对应真 SHA，见下表。字节相同不证明整 ZIP 相同或作者相同。 | `supported / high / qualified`，仅作这四个已检 ZIP、这些成员的重复关系。 |
| Z-2 | W36-3 L72–83 中分镜、语言质量、电商渲染、PM 等 `merge/delta/hold` 即当前已批准的知识或 Skill 合并方案。 | S7 88 条为 2026-08-09 派生映射；仅部分成员字节相同，方法核合并是治理判断，未核当前全部对应资产、路由、版本和许可。 | `partial / medium / hold`，保留历史候选关系，不执行合并/安装。 |
| Z-3 | W36-3 L81 中 `GPT-Image-2` 可当现行图像运行时身份与执行入口。 | 当前项目 `docs/governance/gpt-image-skill-system.md` 列 `gpt-image-*` 垂直技能及 `gpt-image-visual-engine`；旧名称只可作历史词。 | 现时读法 `misleading / high / exclude`；原句的“不能覆盖图像治理”方向可保留。 |
| Z-4 | 四 ZIP 内同一 PAISHU LICENSE 与 88 ZIP 登记，即可证明所有外部内容作者与 PAISHU 再版/商业分发权。 | E-Z1 仅证明 LICENSE 文本在归档内和四 ZIP 字节；Batch49 的 88 ZIP 指纹审计也明确缺逐包上游作者/授权链。 | `insufficient / not_assessed / hold`，不得据此复制、安装、打包或公开分发第三方正文。 |

### D01–D14 真字节复算

摘要前缀来自正式 MD；完整 SHA 为本轮从四 ZIP 中跨归档同字节的 `.md` 成员复算。D01–D04、D06–D08、D10–D11、D13–D14 属 `ai-storyboard.zip` 与 `storyboard-creation.zip`；D05、D09、D12 属 `critique.zip` 与 `impeccable.zip`。没有把同样以 `.md` 结尾的 AppleDouble 资源叉当正文计入第 15 组。

| 组 | 完整 SHA-256 | 组 | 完整 SHA-256 |
| --- | --- | --- | --- |
| D01 | `08eba9e83e405e0c8d98af9884ff9414e9458021e56033f36ca41abf516ffb60` | D08 | `bc0993d3a7b6f619afc7ccceeaf0cd616da7d86fd3f4a70d7a89ee16a6a1366c` |
| D02 | `21e8d445b6a8025dd27d52943f203e3b291114196d3cee72d71a478c02571fee` | D09 | `c047724521f6f73e2eecacf62e77498848370a8e4a0b32c900bd87ae9f1134ea` |
| D03 | `2f165bc340b5e3740e5a9b236a393a7014a8825f5421e329be5d0ccf82152a59` | D10 | `c06060f5fbe7463e881d6ccfac04e7a0c85db97a46a252b44d6178f3c6ca3ebf` |
| D04 | `75ee72648b1191f50daf8bd484f891738cadf0d017c03a723aeddc578eff8b19` | D11 | `c493df4615a167b07fa7f4d72fc2d865afcef1d9bbf356ec353ca261270eb21a` |
| D05 | `7653f0a2f60f6d0471581f4b84c24df5408e70f8e2b727a6cdf3872dcf42676f` | D12 | `cac02b735eee694170eb442c342dd8e38bdb3a9cb8b9acf9fe8ba4b131bdd460` |
| D06 | `76f6672ab80e32083254cc0ef694246f8f616b225ee5e28aa5bbf702c4e2c303` | D13 | `dda0752731e204aed2c707211deeccafb6b3815b5fd801ab5b43590736cb6b54` |
| D07 | `ad5807301cae284674ed217530be6e984661ec2ff7dc0c6712d08939a16196be` | D14 | `fe283def177a721efa7849a5aa51f06eb62e592465bd8089e6d6793c2f44d58a` |

## 4. 权利、敏感性、未核范围与下一动作

| ID | 权利与敏感级别 | 本轮结论与下一安全动作 |
| --- | --- | --- |
| W36-1 | 正式 `internal`；文本没有真实订单、客户联系资料或具体商品原值。S1 的用户“案例替代”许可是教学范围，不能转成第三方平台规则或真实业务处理权限。监管网页公开可读不等于法规全文再版许可。 | 具体平台、商品、账号、地区、观察窗口和指标字典未全核；整份 FAQ `hold`。优先补 Q11/Q15 指标口径、Q25–Q30 平台一方能力与授权、各问的原 SOURCE/适用期；将内层旧 `active` 作为版本修订候选，不直接改正式文件。 |
| W36-2 | 正式 `internal`；Forte Labs 一方公开文章支持若干原作者用语，但 S2/S3 是内部索引/清单，原书和完整授权不存在于登记 SOURCE。中文译名、PAISHU 自定义治理项须独立署明。 | CODE/PARA 等窄术语可内部 `qualified`；整张术语表 `hold`。修订候选区分作者概念与 PAISHU 适配、替换旧 v2 例子、对需公开的书籍内容补版次/页码/权利，不凭相邻四 ID 的审计激活本 ID。 |
| W36-3 | 正式 `internal`；D01–D14 只证四 ZIP 特定成员字节重复。ZIP 的统一自称 LICENSE、`author` 元数据和现有 SOURCE 登记均不独立证明上游第三方权属。未在本报告披露 ZIP 正文或私密数据。 | 14 组重复可本地 `qualified`；方法合并、现在适用与再版权 `hold`。若需用合并方案，先给每个方法核精确当前 Owner/资产关系、上游作者与许可、D 组来源 ID、版本及差异；旧图像名称另做修订候选。 |

## 5. 写后结构与在线只读验收

- `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0：80 资产、853 登记 SOURCE、782 正式 MD、320 索引、`errors=[]`。既有 review 提示仍有第三方插页 74、镜像水印 8、来源访问级别差异 1；这些不是本批发现已消失的证明。
- `python3 -B scripts/validate_knowledge_skill_closed_loop.py` 退出码 0、`errors=[]`。两项验证只证明结构与本地流程合同，不证明三份 review 内容可用。
- `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0，`audit_mode=read_only`、Finding 0、mutation 0；活动投影 `source_documents=80`、`changed_documents=0`、`missing_documents=0`、`enabled_extras=0`，状态 `synced_with_disabled_extras`，库内另有 1323 份 disabled extras。此在线对账证明现有活动 80 份无本批漂移，不授予三份 review 新增投影。
- 冻结简报、52 项排重映射、r08、全局 SOURCE_INDEX、KNOWLEDGE_INDEX、根 marker 写后真 SHA 分别仍为 `46cf921af94ba06bf2322074474400df2bb854c875a65676093f91185873c831`、`8ccacf1290fb7db9453bc40966e05dbf37652d9b7ebd371de718a950232bb2f4`、`3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`、`b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf`、`fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`。

本批只新增本治理报告。三份正式 MD、七份已登记 SOURCE、资产/全局四索引、根 marker、r08、状态、访问级别、数据库、向量、Provider、Portable、Live、Current 均未更改。三 ID 保留 `review/pending_review/internal/last_verified_at=null`，不得因局部 `supported` 自动激活、检索、外送或发布。其余 52 个既有专项 ID、前一 18 个及健康 559 个 review 的内容也未被本批验收。

<!-- PAISHU_META created_at=2026-09-26T14:35:44+08:00 updated_at=2026-09-26T14:36:48+08:00 last_verified_at=2026-09-26T14:36:48+08:00 authority_scope=project-governance-evidence source_hash=sha256:46cf921af94ba06bf2322074474400df2bb854c875a65676093f91185873c831 freshness_status=current supersedes=none superseded_by=none -->
