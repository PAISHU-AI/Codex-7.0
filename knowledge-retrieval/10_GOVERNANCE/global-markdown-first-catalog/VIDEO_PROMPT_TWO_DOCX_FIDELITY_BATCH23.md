# Batch 23｜两份视频提示词 DOCX 与正式知识保真核查

- 核查日期：2026-09-25（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 唯一范围：`60-AI能力层/61-提示词资产/aigc-video-prompt-templates` 的短剧/漫剧 ID `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73` 与电商 ID `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A`。本报告只是本地来源与结构证据，不进行当下模型规格、API、平台规则或授权的事实确认。
- 结论：**两份当前 Markdown 的核心文字均可在各自已登记 DOCX 定位；但电商 ID 的正式外层 `source_ref` 误指短剧 DOCX，与电商正文内的旧来源文件名及原件 SHA 相冲突。可提出保持 `review` 的本地血缘纠偏；两份文档中的模型能力、参数、平台适配、效果数值与使用权仍待第一方现时核验，不能因 DOCX 存在而激活。**

## 前态、登记来源与实算指纹

本报告路径执行前不存在。路径均相对 `knowledge-retrieval/`；三个 SOURCE 文件均真实存在、保持原名，实际 SHA-256 与本资产 `SOURCE_INDEX.md` 一致。

| 对象 | 来源 ID / 位置 | 实算 SHA-256 |
| --- | --- | --- |
| 短剧/漫剧原 DOCX | `SRC-20260917-001-01`；`60-AI能力层/61-提示词资产/aigc-video-prompt-templates/00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx` | `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda` |
| 电商原 DOCX | `SRC-20260917-001-02`；同批次 `ecommerce-ai-video-prompt-template.docx` | `512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0` |
| 旧转换验收 JSON | `SRC-20260917-001-03`；同批次 `validation-summary.json` | `9c1341ad8ef999b10922fe84780cd030606a524f3afa813ac902b6516322540e`；派生质量记录，不是模型/权利的一手证明，报告不复制其中的私人本机路径。 |
| 短剧当前正式 MD | `60-AI能力层/61-提示词资产/aigc-video-prompt-templates/10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260917.md` | `fe308cb67355984ce382562f23873350a3a968120e157fb6ed1cf6791c0d22af` |
| 电商当前正式 MD | 同级 `10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260917.md` | `ebe13cc5d7c22b624d2b026e4e5096439e947ecb8d62301c8b574505f0158fd2` |

本资产四索引前态 SHA-256：`KNOWLEDGE_INDEX.md` `bc565bb7ce76e7ea64617a5ebde67d122893b07b9a08b4511ef0416ebee4a965`；`SOURCE_INDEX.md` `0382b8b07662532a08c8e9559030dd8ff59c42a0317fa30c7ec9e7715834a0c3`；`VERSION_INDEX.md` `a6a0da3c251c6206d1222cce0b5bbb4b12a3331db1a9e8cc82bb7cb32d1e09bd`；`TAG_INDEX.md` `79f1d572b30d77a9370f7229a3edb2ce87b945ed1086efe684360d9fb25d085c`。两 ID 在 `KNOWLEDGE_INDEX` 均为 `v1.0/review/pending_review/internal`、`last_verified_at=null`，各自只有一条 `is_current=true` 版本行；复核日 2026-09-17 已过只说明待复核。

## DOCX 结构与正文保真

使用 bundled `documents/read_review` 的只读 OOXML/`python-docx` 路线；`P#` 表示 DOCX 段落位置，`T#` 表示表格位置。两 DOCX 的 ZIP 自检通过；均无 `word/media/` 图像，虽含 `comments.xml` 部件但实际评论条目数为 0，正文无跟踪插入、删除或评论锚点。旧 `validation-summary.json` 所记 76/70 段是**非空段**，与实测一致，而不是包括空段的总数。

| 项目 | 短剧/漫剧 DOCX | 电商 DOCX |
| --- | --- | --- |
| 标题与日期 | `P2–P7` 明示短剧/漫剧/精品剧、适配模型列表及“更新日期：2026-07-27” | `P2–P7` 明示电商 AI 视频、同类模型列表及“更新日期：2026-07-27” |
| 结构 | 82 总段/76 非空段、32 表/78 表格行/192 单元格；九个主体章，从模型适配、剧本/角色/分镜到视频生成、场景实例、避坑、API 参数 | 76 总段/70 非空段、31 表/103 表格行/236 单元格；七个主体章，从模型适配、通用/分品类电商模板到词典、实例、避坑、API 参数 |
| 明显区别 | `P20–P41` 的剧本改编、角色锚定、分镜和漫剧风格；对应 `T9–T22` 等 | `P23–P48` 的商品图驱动、美妆/服饰/3C/家居/食品等品类词典与示例；对应 `T10–T26` 等 |
| 正式 MD 对应 | 对其自身 Core knowledge，长度不少于 8 字的非空段文本标准化命中 **72/72**，表格单元文本 **120/120** | 对其自身 Core knowledge，非空段 **64/64**、表格单元 **138/138** |

“标准化命中”只移除空白与 Markdown `<br>` 排版差异，逐条查原 DOCX 段落/单元格文字是否在对应 MD 的 `Core knowledge` 内；不足 8 字的短标签未纳入该数，且这个机械覆盖率**不证明**语义主张真实、模型规格当前有效、页面版式一致、作者权利或商业授权。两模板共享 Seedance 公式/能力表述，但主题、提示词模板、场景例子明显不同，不能将短剧文件替代电商文件作直接证据。

视觉边界：bundled 渲染器对电商 DOCX 产出 8 页，实际只抽看 PDF 页面 1、4、8；中文字体在该运行时缺字，画面无法承担中文逐字验收，其余 5 页未人工视觉检查。短剧 DOCX 在 bundled LibreOffice 的直接 PDF 和 ODT 回退两路均报 `source file could not be loaded`；即使临时复制成 ASCII 文件名、字节指纹相同仍失败。其 OOXML 可由 `python-docx` 解析且 ZIP 自检通过，但**短剧页数及视觉覆盖均未核出**。未使用用户安装的 LibreOffice，亦未编辑/重导出原 DOCX。

## 身份、来源指针与权利风险

- 短剧正式 wrapper `source_ref` 指 `SRC-20260917-001-01` 的短剧 DOCX，内嵌旧知识头 `source_ref`/`source_sha256` 也对应此文件；主来源身份一致。
- 电商正式 wrapper `source_ref` 却指 `SRC-20260917-001-01` 短剧 DOCX；其内嵌旧知识头明示 `source/ecommerce-ai-video-prompt-template.docx` 和真实指纹 `512e084f...`，正文 64/64 段与 138/138 单元格由电商 DOCX 对应。外层三 `source_ids` 虽含电商原件，但**单值主来源指针不对**，会误导按外层定位的检索/审计。`SOURCE_INDEX` 对两 ID 均列三份资产级来源关系，不等于每一 DOCX 都直接支持两篇正文。
- 两份 DOCX `P7` 的 2026-07-27 是文内明示的模板更新日期，可作为来源日期候选；现两份 wrapper 均 `source_date:null`。后续若更新应明确字段含义并先复核，不能把旧 `last_reviewed:2026-07-30` 或本次检查自动当作 `last_verified_at`。
- 文中参考列表混合火山引擎/字节跳动域名和第三方博客/媒体（短剧 12 个 URL、 电商 9 个 URL）；本批只确认这些链接文本存在，**未联网核页面版本、发布日期、API 合同或作者授权**。内嵌旧知识的 `allowed_use` 是整理时的自述字段，不是源作者或平台的许可凭证。源文件带有示例角色/商品与参考音视频用法，实际人物肖像、原著改编、音乐、商品图、商标及客户素材必须按具体项目另核权利。
- 本批对 DOCX 文本做了有界敏感值扫描：未检出实值手机、邮箱或典型 token；电商文档仅提到取得 `API Key` 的操作，不含可用密钥。该阴性扫描不能证明未来填入的客户素材安全，也不授权把 DOCX 或客户资产外送模型。

## 现时适用性仍为 hold

两份原件虽明确写出模型/版本与参数，仍只是 2026-07-27 的模板主张。例如短剧 `P7/P10`、`T1/T3/T31–T32`，电商 `P7/P10`、`T1/T3/T30–T31` 声称 Seedance 2.5/即梦 3.0 Pro 的可用性、30 秒、4K、50 份素材、语言、提示词上限、API model ID/请求字段等；短剧还写“90% 创作者”与固定 Seed“提升 60%”一类未附实测数据的数字。这些都不能由 DOCX 自证为当前平台能力或 PAISHU 实测规律。若要用于当下执行，须逐项查发布方**现行**产品/API 文档、地域/账户可用性、参数约束和变更日期；效果百分比需可复核数据，否则从事实/规律口径撤回或标为未经证实。此任务未做该联网核验，不会擅自变更正文或激活。

## 可安全本地纠偏与停手边界（本批不执行）

1. 电商 ID 可在单独 A1 计划中，以本报告冻结的电商正式 MD SHA、三 SOURCE SHA、资产四索引 SHA 为前态，创建同稳定 ID 的 `review/pending_review/internal` 新 Markdown 版本：将主 `source_ref` 精确改为 `00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx`，保留三 `source_ids`、核心模板正文、`last_verified_at:null` 和访问级别；明确 `SRC-...-01` 是同资产短剧材料，非电商正文主证。原 v1.0 不覆盖、不改 SOURCE。`source_date` 候选应由 PAISHU 按文内日期含义复核后再定，不能借指针修复自动提升有效性。
2. 若执行版本切换，资产 `KNOWLEDGE_INDEX`/`VERSION_INDEX`/`TAG_INDEX` 与全局对应目录须同事务更新，根 marker 精确排除旧 v1.0；资产/全局 `SOURCE_INDEX` 仅在真实关联改变时才动，本批三 ID 关系无需改。执行前还需复算全局 `KNOWLEDGE_INDEX` `94c22044a481d0852333bd747db35b7b39360828c9c9a678c4a6f1c13d4ce3a8`、`VERSION_INDEX` `9797f710be2c86cfd3500d85cb8891d1eaccca4348104b36b517699a63ac7810`、`catalog.json` `817d1497b608acadacba8d07e46573fbd10d9bcecb3a15e117e2cd0b1291946d`、根 marker `67ae71840fdbfcda5d8593953df6c5c02c3e010415affda5046736ccf6d81062`，并取得外部备份、做 763-ID 目录/ledger 续接及 G10 验收；任何漂移重做计划，不按本报告旧哈希盲写。
3. 短剧 ID 目前主来源无同类错指，但视觉页数未取得，且模型/效果/权利主张待核；不因文字映射完整而改成 active。两 ID 均不得自动向量发布、外传 DOCX、修改数据库/Provider、或改变 access tier。若取不到真实授权与现时平台证据，维持 `review/hold` 是可审计的处置，不是“已失效”。

## 工程验收边界

已运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`，80 资产、853 来源、768 正式 MD、320 索引、0 错误；既有四 marker/水印/来源密级风险 74/8/1 均未因本批变化。另运行 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`：在线只读 `ok=true`、0 Finding、80/80 活动投影对账、0 mutation。通过只证明结构/活动投影未漂移，不能代替 Word 视觉页级核验、来源作者权利或模型现时适用性确认。本批唯一持久写面为本报告。

<!-- PAISHU_META created_at=2026-09-25T17:07:51+08:00 updated_at=2026-09-25T17:10:03+08:00 last_verified_at=2026-09-25T17:10:03+08:00 authority_scope=project-governance-evidence source_hash=sha256:8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda freshness_status=current supersedes=none superseded_by=none -->
