# 现行 internal 作品许可证据复核：互斥分区 0（16 ID）

- 核验日期：2026-09-29（Asia/Shanghai）；知识负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 范围为六个资产内下表**精确 16 个完整 knowledge_id**，集合规范化 SHA-256（升序、逐行 LF、末尾 LF）`a912bd27c444dc1aff2bda12081ad6135ffd8c3d312786d19585370358d76103`。这是作品/组件许可证据批查，不是版权清权、法律意见、整文现时性批准或向量处理追认。
- 冻结全库 r22 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 80 项发布清单 `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；上游 [80 项权利集成审计](../active80-rights/ACTIVE80_RIGHTS_INTEGRATED__20260929.md) SHA-256 `0e7bd92afcf3463bf4c827666ac2e87259bbe757137f503cf086f1d30f53dc9b`。本报告只细化组件级新证据，保留原审计的未清权结论。
- 只联网搜索去敏标题、机构和已公开的 SEC 文件 URL；没有发送本地 MD/PDF/ZIP/WebP、课程正文或 confidential 数据。未申请许可，未外部发布，未修改正式 KB、SOURCE、四索引、status、access tier、数据库、向量、Provider、Portable、Live 或 Current。

## 字节前态与作品组件

16/16 当前正式 MD 实际 SHA 等于 r22，且 `canonical_document`、SHA、`status=active`、`access_tier=internal` 与发布清单逐 ID 精确相等。六个资产的 `SOURCE_INDEX.md` 共 52 个 `(资产, source_id)` 登记项；逐项按索引相对路径读取实物并重新计算 SHA-256，**52/52 一致，0 缺失、0 不一致**。这里的 SOURCE 指纹证明登记实物的身份，不证明作者、许可或被引用上游仍可得。索引中的资产级 `proposed_asset_level_mapping` 也不自动证明每一篇使用了全部组件的具体表达。

| 组件组 | 资产、逐字节 SOURCE 登记 | 作品/权利主体线索与性质 | 许可证据判读 |
| --- | --- | --- | --- |
| W1 | `shu-copywriting-method`：1/1 SOURCE；`SOURCE_INDEX` SHA `c57ada3d04cf6a568c084e277f2c6d50aa3bf4dec3f8c6dc707fb3e0a99e427d`；原 `舒老师文案方法论.MD` SHA `52253423858e74ce9548cc659bcb3110e07c91e01301a7e0e8b1688f9d63eeed` | 原件页首写“编撰：PAISHU”，正文将方法、引语与案例归于“叫我舒老师”；编撰与被整理表达须拆开。 | 原件没有对该第三方表达的四用途许可证；用去敏标题/称谓进行一轮公开检索，未定位与这份原件精确匹配的第一方许可文本。第三方网页与资源聚合页不算权利授权。 |
| W2 | `ai-monetization-minimum-loop`：30/30 SOURCE；索引 SHA `83de738982d3fffef60f82d16d974ac1a3c473e35e3134d6b6fff693d090ca45`；原 PDF `...-24` SHA `a493d8867f66f6836732314f428f0044d54ed839cb069fb5e4b7e9fac74898bb`、原 ZIP `...-25` SHA `93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28`；23 WebP、抽取文字、manifest 等分件另有登记。 | 本地 manifest 记 `source_owner: user-provided`，ZIP 是分享讲稿加 23 张图，PDF 为比较源；“用户提供”和图文内容一致不证明 PDF/图像/讲稿的逐件作者及处理权。 | ZIP 成员清单未见 LICENSE/授权文件，登记讲稿和 PDF 抽取页亦未检出许可条款；去敏题名的一轮网页检索未定位精确权利人许可。PDF、ZIP 与 23 图不得当作 30 项独立已清权作品，也不得把抽取物当新许可。 |
| W3 | `business-format-strategy-workbench`：12/12 SOURCE；索引 SHA `d5960c66a6bfa414069e5b46eed5556e17377e304eb8b2f0f125145b4128e596`；`public-cases.json` `...-0001` SHA `bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6`。 | 本地方法、合成案例、治理文件与 12 个公司 SEC EDGAR 公开申报源是不同组件；`public-cases.json` 的 `allowed_use` 是事实使用范围字段，不是第三方版权许可证。 | **新增有限支持**：SEC 自己说明 EDGAR 公开申报内容可访问/复用、其站点信息可复制/进一步分发；只约束 SEC 托管的申报文本组件，需引注并避开 SEC 徽章、logo、artwork/商标边界。不覆盖本地整篇方法、公司非申报素材、个人数据、SiliconFlow 服务条款或事实适用性。 |
| W4 | `ai-content-engineering-course`：6/6 登记 SOURCE（结构化文字/清单/模块 C/说明），索引 SHA `e331b0940bce7521d5af34cb017614d4f7a78c9663a16a45d72f34434e6ab0cf`；旧 `current-source-manifest.yml` 登记 SHA `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0`。 | 原 227 页 PPTX/PDF 是**SOURCE 区外的桌面上游**，六个登记 SOURCE 是文字投影/来源说明；模块 C 文件 `...-0005` SHA `55a0f25f20cf2ef35ebe3fef4a56bf25a5968cbd25af77615872b5fa1c112931` 标为 PAISHU 批准扩写，明确非原课件抽取。 | 模块 C 局部有 PAISHU 自作和内部教学使用声明，未覆盖原课件其他表达、图片、字体/模板，也未明示外部再分发或第三方 Provider 处理范围。课程整体仍需权利人/贡献/课件组件矩阵。另有下文**上游指纹漂移**，须在新来源版本审计中解决。 |
| W5 | `ecommerce-six-blades`：2/2 SOURCE；索引 SHA `abac5cadd77a2967987e685011f9ab97d7d512009f796eae553e61489b16c716`；登记 `LICENSE` `...-0001` SHA `5a3b9ec53543e3e2f7c3bb4606eb7b573e8dd0b4ce56bc46e785a532d2a0a06c`。 | LICENSE 是 PAISHU 对其自作执行材料的权利声明，并明说第三方法律、平台规则与链接来源各依其条款。另一个登记来源是电商工作流正文。 | 对 PAISHU 自作组件可记录内部权利主张；声明要求内部使用、修改与分发另有 PAISHU 授权，且不代签第三方权利。它不是整篇中所有第三方组件或 SiliconFlow 专门处理许可。 |
| W6 | `dahhealth-business-format-ai-capability-map-20260809`：1/1 登记 SOURCE `claim-ledger.jsonl` SHA `f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7`；索引 SHA `32da2d1f1d0094e4fd3ec73f5f948957724068825a2b725debd5c8d57186d627`。 | `DHB-MAP-*` 是用户报告范围/编辑框架；`DHB-INV-001/002` 又指向 SOURCE 区外三份既有大健康 HTML 方案。 | 三个旧绝对路径目前均 `No such file or directory`；本轮未查到与其绑定的许可或作品/作者链。登记 claim-ledger 完整与其指向的上游当前不可得是两件事；不能推断历史文件从未存在、侵权或正式 MD 已变。 |

### W4：桌面上游 PPTX 的精确漂移（独立 Finding）

旧、仍有正确 SHA 的登记 `current-source-manifest.yml` 位于 `knowledge-retrieval/50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml`，实测 `sha256:2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0`。其中的上游 PPTX 路径 `/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工坊课程内容/AI内容工坊课程内容.pptx` 声明为 177,743,321 字节、`sha256:a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`；2026-09-29 读取该**桌面实物**为 177,743,259 字节、`sha256:785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`。桌面同版 PDF 路径 `/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工坊课程内容/AI内容工坊课程内容.pdf` 为 13,769,248 字节、`sha256:a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`，与旧 manifest 对该 PDF 的声明一致。

PPTX `docProps/core.xml` 当前只显示生成工具 `PptxGenJS`、最后修改者 `PAISHU` 与 2026-07-31 元数据；这不是作者/底层素材权属证明。桌面 PPTX/PDF 不是本资产已登记 SOURCE 区内实物；**不能**由上游 PPTX 差异倒推出六个已登记 SOURCE、上述六个当前 MD 或 80 项向量字节发生漂移，更不能倒推出版权违规。下一步只读比较新旧课件版本和结构，再以新的 source_id/批次收录获准的真实新版本，不能覆盖旧 SOURCE、旧清单或静默刷新 `last_verified_at`。

### W6：登记台账引用的三份上游 HTML 当前不可得

登记 `claim-ledger.jsonl` 真实 SHA `f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7`，其中第 4 行 `DHB-INV-001`、第 5 行 `DHB-INV-002` 分别列出以下三个 SOURCE 区外的上游绝对路径；本轮对每个精确路径只读检查均为不存在：

- `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/大健康产业与业态方案合集/大健康业态方案/大健康业态打造方案.html`（DHB-INV-001）。
- `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/大健康产业与业态方案合集/大健康产业专属方案_终版/健康养老与康养产业数据资产化专属方案_终版.html`（DHB-INV-002）。
- `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/大健康产业与业态方案合集/大健康产业专属方案_终版/健康食品与保健品产业数据资产化专属方案_终版.html`（DHB-INV-002）。

`claim-ledger.jsonl` 的登记身份与这三个被引用文件当前可得性是不同检查；不存在只说明本次无法回读上游字节，不能推定历史从未存在、当时来源不成立、版权违规或现行 MD 字节漂移。

### W3：SEC 第一方公开复用条款的精确边界

- [SEC Webmaster FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions)，页内 `General Questions` 的 “Is content on sec.gov free? Do I need permission to reuse EDGAR content?”（网页标 2021-05-19，页面最近审校 2024-08-23；本轮读取 2026-09-29）：SEC 说明政府创作内容与 EDGAR public filing content 可以免费访问及复用，并提示少量例外如站点图库图片。
- [SEC Privacy Information](https://www.sec.gov/about/privacy-information)，`Website Dissemination` 段（网页标 2017-05-12，页面最近审校 2023-11-29；本轮读取 2026-09-29）：SEC 允许复制/进一步分发其网站信息而无需 SEC 许可，建议适当引用 SEC；SEC seal、logo、artwork 与注册商标另有限制。该站点声明**不是**所有外链、公司品牌素材、隐私或第三方服务协议的统包许可。
- 本地 `public-cases.json` 列 12 个 `sec.gov/Archives/edgar/...` 案例 URL。网页工具直接读到其中 8 个申报 HTML 正文（Walmart、Costco、Starbucks、Amazon、Airbnb、Uber、Marriott、Teladoc）；其余 4 个初次正文打开返回工具内部错误，后续 SEC 官方索引/目录或搜索页可定位相应 Yum China、JD、Disney、CVS 文件，**不能说这 4 篇正文在本轮已读**。此处有限许可判读只针对这些确在 SEC 官方归档路径的申报内容；每个具体引用/图片仍需按其载体核对，不能把本地混合方法整篇升为 `explicit_license_scope`。

## 逐 ID 核验与四用途判读

表内 SHA 是本轮重算的**现行 MD 字节**，均与 r22/manifest 一致；`Wn` 连接上方 SOURCE 组。四用途依组件判读：`内部检索` 为现状已用、权利许可须按实际片段；`SiliconFlow 处理` 有历史 PAISHU 操作授权和现行投影，但底层作品/服务用途不能由它自动清权；`改编` 与`外部分发`除 SEC 申报组件的有限公开复用外仍未有覆盖整篇的明确范围。未知不等于侵权，也不自动停用现有向量。

| 完整 knowledge_id | W | MD SHA-256 | 当前证据分类 / 未清许可边界 |
| --- | --- | --- | --- |
| `KB-21-SHU-COPYWRITING-METHOD-METHOD-MAP-130245364084` | W1 | `9cce5c096c806c2bc5634e0328d473aa746e6249eaa501add9ce84e99b616258` | `third_party_permission_unknown`；PAISHU 编撰与舒老师表达分开；四用途未见匹配许可。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-00-METHODOLOGY-MAP-B8A61F79E146` | W2 | `24d4523f5df15c8ae2bf7c7de1a47346fdf656549c378a0a2b53b51a486ba5b9` | `mixed_unknown`；PDF/ZIP/23 图逐件权属及四用途未证。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266` | W2 | `0377080cce014caeb317e918c47d1c555a3378090a7a14478d829a604adf7f7b` | `mixed_unknown`；同一作品组，不重复计为独立许可。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-03-TOOLS-RESOURCE-CARD-SERVICE-SHEET-64B6B3186F22` | W2 | `5f009198a86344bc769a1eb180251b3565e008a5ab8e563828fdd0cc0b2722ea` | `mixed_unknown`；同一作品组。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349` | W2 | `e6f87779826b13f49ce9953ec41954cd14614e5450482996604e43d783e3d731` | `mixed_unknown`；同一作品组。 |
| `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68` | W3 | `159f163aff7e507b75cff47b34b18c4207a7936c7ab843ff149232ee483d564c` | `mixed_unknown`；SEC 申报组件复用有限支持，整篇方法与其他组件仍未清权。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597` | W4 | `c3a5d59d8c9dc1191dcb8be93cd4a676f248d5cebd0d4172417029f8bbd24bb6` | `mixed_unknown`；课件原作/素材与六份文字投影分开。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A` | W4 | `26836bdc890a5f124b0c34d32644fea774d770329b81ed4a94cb748b99b1ce3d` | `mixed_unknown`；同一课程作品组。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54` | W4 | `567754eaef4d8c9046cb13c4ae2da342a753f112f59b44cfa73f8d6dabf387a7` | `mixed_unknown`；同一课程作品组。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-GLOSSARY-D8389F43D982` | W4 | `68075c2459f8c5d1ea1535088708cbd45c52eb4beeafd7e8f83b5b5452598cc2` | `mixed_unknown`；同一课程作品组。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2` | W4 | `b91b224f8db8b934d4deed40027d4e1dbc425b3227e27e4f96d144208731ee6c` | `mixed_unknown`；同一课程作品组。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0` | W4 | `9d18d4e5d906f0b3cb2e235a113391749c2c2a10945d9f71f5b98a8079555176` | 局部 `owner_asserted_only`：模块 C 自作/内部教学声明；整篇所连课件与 Provider/对外范围未全清。 |
| `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6` | W5 | `2a00046454dd47541bccb6644854a12133c40793cb2bd50b1f83d98c6d8aa2ec` | `owner_asserted_only`；PAISHU LICENSE 限自作材料，第三方及具体外送未全清。 |
| `KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA` | W5 | `41232a00e0a41affd93c9bebdc910e1777d49894cb2b74f65ec8c1cb62b2f479` | `owner_asserted_only`；同一作品组。 |
| `KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1` | W5 | `ea10c7e8f46e32b70d6fe03c804ed5b94c2ca3ec05dd0a643acb8dd759a703b6` | `owner_asserted_only`；同一作品组。 |
| `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9` | W6 | `94fb12c5744c43c8a482f04c270c9567c16cd4f44c1f42d1a9a2b5d8c312f891` | `mixed_unknown`；外部上游 3 路当前缺失，作者/许可及四用途未证。 |

## 最小补证与安全处置

1. W1：锁定《舒老师文案方法论.MD》中的独立 PAISHU 创作段与第三方原表达、引语和案例的页/段，取得权利主体或其授权代理针对内部检索、外部 Provider 处理、改编、对外使用的书面范围；不能用网上同名课程或 PAISHU 编撰署名替代。
2. W2：取得 PDF、ZIP 讲稿、23 图的作者/素材来源清单和逐件许可；若无法补齐，评估另起原创概念卡与无第三方原图/原文的改版候选。不得覆盖已登记原件。
3. W3：把 12 个 SEC URL、实际摘录/图片与对应 MD 段落逐件对齐；SEC 官网复用条款作为**申报文本组件**证据保留。若使用公司 logo/图库/非 SEC 源或向 Provider 传原文，另查该实际组件、隐私和 Provider 处理条款；不把 SEC 可复用推广成整篇清权。
4. W4：对桌面 PPTX 新旧版本作只读结构/内容差异及权利贡献核对，确认修改人与素材来源；如后续将新 PPTX 登记，使用新的来源编号/批次及实测 SHA，不覆盖旧 `current-source-manifest.yml`。模块 C 只在自作与内部教学的已声明范围内判读。
5. W5：把 PAISHU 的书面自作/内部授权与第三方链接、平台素材分开；若拟新外发、改编或转授权，取得针对精确作品和用途的许可。
6. W6：找回或提供 `DHB-INV-001/002` 精确指向的三份上游 HTML 的原件或可验证新批次，再核真正作者、第三方报告/图表、内部/Provider/改编/外发范围；原路径缺失只记 `upstream_unavailable_now`，不伪造 SHA。

本轮所有许可未知保留 `hold_for_new_external_reuse`，并不等于侵权或自动禁用既有 16 份内部向量。任何正式知识修订、权限或状态改变、向量重发/停用、Provider 变更均需另有精确目标、现时前态、权利与独立授权/平台权限；本报告不给予执行权。

<!-- PAISHU_META created_at=2026-09-29T15:26:04+08:00 updated_at=2026-09-29T15:27:56+08:00 last_verified_at=2026-09-29T15:27:56+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
