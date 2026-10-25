# `review_other` 99 · B：AI 内容工坊工具／平台登记卡来源与现时性审计

- 业务日：2026-09-27（Asia/Shanghai）；知识库负责人 PAISHU；只读核查后仅新建本治理证据，`mutation_authority=false`。唯一 ID `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0`。冻结选择 `OTHER99_R08_THREE_LINEAGE_SELECTION__20260927.md` 真 SHA-256 `00dfd3103248f1ab3500a40402368d2b3d3b0adaae7230bd3d44de946d59304e`；前态 `FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`，均实际重算一致。报告写前目标路径为空。
- 正式知识 [tool-platform-register-e2f788eaefe0__20260917.md](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/tool-platform-register-e2f788eaefe0__20260917.md) 当前真 SHA-256 `594c481801e553942332879064b22c0eb1225811bef7353a2016240e24d5a3d1`；主 SOURCE [evidence-register.yml](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml) 当前真 SHA-256 `61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020`，两者与选择相同。该主 SOURCE 是证据状态登记，不是课件 PPTX/PDF 原件。正式卡头第 3–22 行仍为 `review/internal`、`last_verified_at=null`、`review_due_at=2026-09-17`；内嵌旧卡第 37 行 `status: active` 与外层权威状态冲突，不能用内嵌值自动激活。
- 本资产本地四索引依次 KNOWLEDGE / SOURCE / VERSION / TAG 的本轮真 SHA-256 为 `4af57fccd631ab3410292d7871158d4fd730c47ef0632174a48831e541bab64b` / `e331b0940bce7521d5af34cb017614d4f7a78c9663a16a45d72f34434e6ab0cf` / `21d19680cf6cc3dd5781d5d5e188caa5673f7d61485c1178ae7d10e3e4735d5c` / `3b8aa6a4cf2f48522182f21d03db947604a974383e438fc461b4204ac1ea4edf`，均与选择相同。KNOWLEDGE_INDEX 第 7 行亦为 `review/pending_review`。同课程另外 5 张待复核卡共享课件与证据登记，不因卡数重复计独立一方版次。

## 原课件谱系与前态漂移

1. 登记 SOURCE [current-source-manifest.yml](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml) 真 SHA-256 `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0`，第 3–25 行写明 2026-07-29 捕获时的权威顺序与桌面绝对路径。登记 PPTX `177,743,321` 字节 / SHA `a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`；本轮对**同一路径实存字节**重新计算是 `177,743,259` 字节 / SHA `785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`，少 62 字节。PPTX `unzip -t` 无压缩错误，包内实数 **227** 个 `ppt/slides/slideN.xml` 与 **171** 个 `ppt/notesSlides/notesSlideN.xml`；未逐张比对历史原文件，因此**不能判断**这 62 字节究竟是元数据还是页面内容差异，也不重申“23 张有讲师备注文本”已在当前版独立复核。
2. 同 manifest 第 17–22 行登记的 PDF `13,769,248` 字节 / SHA `a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`，本轮实算**字节数及 SHA 均不变**。`pdfinfo` 实测 **227 页**、未加密、WPS 演示/Quartz 生成，文件 CreationDate 为 2026-07-29 20:00:58 CST。PDF 第 102、166、174–175 页可抽取到课件工具名，与结构化 JSON 的 ACE-104/168/176/177 对应。**PDF 未变不能证明今日发生字节漂移的 PPTX 仍是 PDF 的同一内容版**；manifest 的“same-version”是 7 月 29 日断言，不是今天的重新验收。
3. 登记结构化 [course-material-current-20260729.json](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-current-20260729.json) 真 SHA-256 `254b95bdbb84a0db4de6e898d5df717927f35c82148e4aa0ffee3a1806e8dc7b`，实读 `schema_version=paishu/ai-content-workshop-source-v2`、`generated_at=2026-07-29T20:14:00+08:00`、`item_count=227`、前版 229 项，移除旧 ACE-006/007。JSON `source_files` 仍嵌入旧 PPTX SHA/字节；manifest 第 7 行又称“2026-07-08 normalized source JSON”，与 `normalized_sources.current` 第 24 行 2026-07-29 文件名及 JSON `generated_at` 不一致，属于需精准校正的文字谱系冲突，不可静默改任何登记源。

## 主张与现时一方证据

| 子主张及本地定位 | 本轮一方实读范围 | 判定／使用边界 |
| --- | --- | --- |
| “工具是课程流程的可替换实现”，正式 MD 第 39–83 行；JSON `ACE-065`(PDF 63)、`ACE-070`(68)、`ACE-104`(102)、`ACE-168`(166)、`ACE-176/177`(174/175) 实列相关工具与操作示例。 | 课程自身只证明当时教学写了这些流程，不证明 2026-09 产品账号、权限、价格或效果。证据登记第 49–54 行把 ACE-CLAIM-006 明列 `needs-refresh`。 | 作为**历史课程设计**可保留内部；对现时平台能力和可执行性为 `partial/hold`。正式 MD 第 85–90 行的“不自动登录、上传、发布、招聘、付费”继续适用。 |
| `巨量算数` 被说成“免费·官方／搜索热度”，JSON `ACE-104`、正式 MD 第 50 行。 | [巨量引擎官方历史页面](https://www.oceanengine.com/insight/juliang-suanshu-yidongduan) 实读第 20–43 行，仅证其公开过算数指数/榜单与关键词热度趋势。现时登录页、权限、指标定义、是否仍以此品牌提供、费用均未实测。 | 旧官方能力 `supported` 于其发布时点；“当前免费且可按课程路径访问” `insufficient/hold`，不能把平台指数当实际搜索量或成交保证。 |
| `Seedance 2.0` 列文生视频；JSON `ACE-176`给 6–8 元/条、表现评价。 | [字节 Seed 官方 2.0 发布正文](https://seed.bytedance.com/en/blog/seedance-2-0-official-launch) 第 11–33 行证 2026-02-12 版本与多模态视频生成；[Seed 2.5 官方发布](https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5) 第 11–31 行证 **2026-07-31** 已有新版，时间晚于 7/29 课件。 | 2.0 的存在与部分能力狭义 `supported`；2.0 不再是“最新版”，课件成本/质量排名与今日准入 `hold`，不得把 2.5 官方介绍推成 PAISHU 账号已可用。 |
| `可灵（标准版）` 列文生视频、4–6 元/条及效果；正式 MD 第 59 行。 | [快手科技发行人 2025 年业绩公告](https://ir.kuaishou.com/news-releases/news-release-details/kuaishou-technology-announces-fourth-quarter-and-full-year-2025) 第 84–90 行证 2026-02 已推出可灵 3.0 系列、覆盖文/图/音/视频流程。 | 可灵系列及文生视频窄能力 `supported`；“标准版”具体型号、课程单价、效果优劣与本账号权限 `null/hold`，不把发行人营销评价当独立同提示词测评。 |
| `HappyHorse` 被课件称最高真实度、3–6 元/条及最优性价比；JSON `ACE-176`、正式 MD 第 60 行。 | [阿里云 Model Studio 官方 2026-09-24 能力表](https://www.alibabacloud.com/help/en/model-studio/video-generate-edit-model) 第 14–29、57–85 行实际列 HappyHorse 1.0/1.1 文生、图生与视频编辑；[官方计价页](https://www.alibabacloud.com/help/en/model-studio/happyhorse-1-0-video-edit) 第 14–21、38–55 行明确**指定编辑模型/API 按输出秒、分地区/分辨率的 USD 价格**，而非无条件“每条人民币价”。 | 官方模型身份及窄能力 `supported`；课件的笼统价格、体验权限、最真实/最优排名无相同型号、时长、分辨率、平台与对照试验，`insufficient/hold`。搜索中多个自称官网域名不能代替阿里官方授权或引导付款。 |
| `Claude/豆包/飞书` 用于原话、截图、脚本；正式 MD 第 47–49 行、JSON `ACE-065/070`。 | [Anthropic 2026 隐私更新](https://privacy.claude.com/en/articles/10301952-updates-to-our-privacy-policy) 第 30–48 行明确消费者 Free/Pro/Max 与 Team/Enterprise/Developer Platform 适用协议不同；仅此不核实特定 PAISHU 账号配置。 | 文本/文件上传是否可用、保留期、训练选项、转交第三方及协作文档分享设置，必须按**当次账号/租户与协议**核。不得把课程的“原话复制到飞书、发给 Claude/豆包”视为客户授权或隐私准出。 |
| `DSO114`、`抖音生意经`、`image2`、`banana` 等名称与课件操作；正式 MD 第 51–57 行、JSON `ACE-104/168`。 | 本轮未取得能同时锁定**具体服务主体、当前入口、型号、收费、条款**的一方正文；`Image 2` 与系统 GPT-Image 链的同一性不由课程外部描述证明。 | `identity/current_capability/rights = null/hold`。名称相似网站或截图不授登录、付费、上传权限；PAISHU 静态图内控链仍须独立按运行时规则验收。 |

上表外的淘宝/京东/抖音/小红书、投诉平台和招聘渠道，正式 MD 第 53–55、61、65–71 行只是角色分类，未核每个平台今日评论抓取权限、数据使用条款、API、KOC/KOL 授权、BOSS 招聘准入；均保留 `hold`。本轮不进行任何登录、爬取、上传、发布、生成、付费或第三方账号试用。

## 权利、隐私与明确缺口

- 登记来源 [evidence-register.yml](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml) 第 3–10 行自定义 `owner-asserted` 不等于第三方验证；第 37–54 行将平台算法、阈值、工具/价格列为 `needs-refresh`，而非可对外保证。其 2026-07-15 “owner_confirmed_external_use_at”不能为第三方产品、评论、图片、讲师与客户数据授予分发许可，也不能覆盖正式 MD 的 `review/internal`。
- 课程 JSON 的差评/追评、竞品视频截图、客户案例、产品白底图、人物形象和投诉线索可能带个人信息、客户秘密或第三方版权。对外教学或供应商上传前，须按每项来源逐个核授权、去标识、用途、留存/训练/分享条款、平台爬取及内容复制政策；不因是公开评论就默认可批量采集或训练。字节 Seed 官方页第 95 行亦提示真实人物肖像作生成参考需身份验证或事先授权；这是明确风险边界，不是对本课程全部图片逐张已审。
- 本次只核到官方页面的**产品存在与限定能力**，没有实际账号/地区的收费表与服务条款全量对账、相同提示词的跨工具评测、可发布图权或课程对外再授权。桌面 PPTX 的 62 字节漂移、旧 manifest 日期措辞冲突及内嵌 `active`／外层 `review` 冲突均需另立精准目标/前态计划；不能借本报告刷新正式卡 `last_verified_at`、激活、放入向量或覆盖原始 SOURCE。

## 机器可读结论

`true` 仅指本轮实读若干官方**窄能力**和审过权利/隐私风险，不等于此卡全文通过；`first_party_same_version=null` 指今日未能证明漂移 PPTX 与旧 manifest/PDF 为同一字节或内容版本。

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | 定位 |
| --- | --- | --- | --- | --- |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0` | true | null | true | 本报告“原课件谱系”“主张与现时一方证据”“权利、隐私”；正式 MD 7–22、37、47–60、85–92 行；evidence-register 3–10、49–54 行；manifest 3–25 行；PDF 102/166/174–175 页；官方各页定位如上。 |

<!-- PAISHU_META created_at=2026-09-27T02:07:00+08:00 updated_at=2026-09-27T02:07:00+08:00 last_verified_at=2026-09-27T02:07:00+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=blocked-review supersedes=none superseded_by=none -->
