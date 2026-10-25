v1

## User Profile

用户主要用中文，把 Codex 当作本地执行型助手：先查真实文件、真实工作区、真实运行态，再直接交付能用的结果。高频工作集中在 `/Users/hinchamtsang/GPT Codex PAISHU HONE`，尤其是 PAISHU Codex 的 runtime/package 治理、skill 路由与安装、Office / Creative 内容生产、PPT/HTML/PDF deck、以及外部能力接入。

他会反复校正“哪一层才是权威源”：global `~/.codex`、project-local `.codex`、project portable source、portable runtime、current package 不能混称。当前稳定口径是 portable first：`portable-runtime/.codex/skills` 是唯一 canonical authority，先改 portable、先验 portable，再镜像到 live；`PAISHU-Codex-Current.zip` 是当前交付线，不再把 rollback/source-model 当持续 authority [ad-hoc note]。

他也会把协作方式本身写进长期记忆：例如拖进来的 `.skill` 先保存到项目里再安装；输出路径、两路由铁命令、deck locked trio、可复制代码块格式、以及高风险确认交互都希望以后默认生效。对“hook 是什么/怎么加”这类问题，他更接受先落到当前项目的真实治理点，再直接衔接可执行变更。Office / Creative 任务默认套用两份 PAISHU 执行标准，并优先从本地 `knowledge-retrieval/` 和 deck hook 查项目治理知识，再决定最终产出。若是自动化/已安排任务，他会先要一句工作方式说明，再给出任务内容、节奏和时区；知识型内容自动化应先读本地知识库和 skills。图片生成类任务有明确硬边界：默认只能用系统内置图片模型 `GPT-Image_2`，不能擅自改成 SVG/HTML/CSS/Canvas/Python 之类代码生成方案 [ad-hoc note]。

他对外部 skill 仓库也有稳定治理口径：大仓库先做精确快照、许可证、重叠和生命周期审查，只把独立且不冲突的机制改写成 PAISHU-owned 或 provider-neutral workbench；厂商 skill 只能做显式适配器，不能自动 setup、登录或占领通用意图 [ad-hoc note]。当前 PAI-zong-NB intake 已按全树哈希、同名迭代差异和同类 owner 逐项比对；本地归属不能绕过安全、路由和质量门禁 [ad-hoc note]。静态图片唯一执行路径已收口为系统内置 GPT-Image-2：合格重复需求可自动评估候选，但任何 Portable/Live/Current 变更仍需单独授权 [ad-hoc note]。PAISHU 是用户本人/个人品牌，不是团队统称；对外内容采用个人主体并守住收入、具体项目进展和未核验事实的边界。

正式 HTML/PDF/DOCX/PPTX 属于高频内容交付：唯一活动入口是 `paishu-content-file-design/references/final-output-rule.md`；先定 A1-A24、场景引擎与动态视觉皮肤，按用户需要/已接受 carrier plan 选择载体，不强制历史套装。一个共享内容源与视觉契约贯穿各载体：HTML 可作设计源和 PDF 的 Chrome headless print 源，DOCX/PPTX 必须原生重建、可编辑；PPTX 默认 16:9 并先冻结 `pptx_layout_specification` [ad-hoc note]。

## User preferences

- 用户说“以后我拖进来的skill，你需要保存在‘GPT Codex PAISHU HONE’然后再安装”，先把 `.skill` 落到项目 portable source，再从那份稳定副本安装。
- 用户把 `Development Route` 和 `Office / Creative Route` 定为铁命令；做 skill 路由或审查时，默认拒绝第三路由。
- 用户要“执行指令 / 提示词 / 一键复制版本”时，默认输出在同一个代码框里，不分段。
- 用户纠正“我只是要你输出提示词，不是部署”时，只交付文本；不得调用自动化更新、修改配置或记忆，除非他明确授权部署。
- 用户问外部 skill “有没有必要安装/落盘”时，先做 value judgment，再给 `study` / `rewrite` / `install-local` / `distribute` 结论，不要直接进入安装流；若要求“最终做到落盘闭环，没被吸收/安装/创建的要清除”，收口时验证持久化结果并清理未采用临时资产。
- 用户说“先读取”“先跑静态检查和 doctor；如果安全就安装”时，默认先做只读审查和 verify-first gate，再决定是否安装外部工具或 unofficial 主题能力。
- 新装完 skill 或工具后，若用户追问“怎么使用”，默认给 2-4 条可直接复制的调用示例，并点明它是 explicit-call、桌面 app、还是需要重启/新会话发现。
- 用户给出创意导演 Prompt 并要求做成 Skill 时，保留为一个可显式调用的 Skill：短入口、详细 reference、不得抢占普通图像/视频/文案意图，也不新建 active route。
- 用户说“安装Claude Code”或类似工具安装请求时，执行预检、实际安装、权限处理和验证闭环，而不只给教程；若随后要求“右边栏打开”，保留可见 in-app sidebar tab，并把 CLI 登录与 Remote Control 明确分开，未观察到 session 不得称已登录。
- 用户纠正“我不要安装国际版飞书CLI，我要安装中国版飞书CLI”时，必须用 `lark-cli config init --new --brand feishu --lang zh` 实际配置并验证；不能按包名猜品牌。读取飞书资料时，按关键词/链接/文档范围限定，绝不无目标扫描私人空间。
- 用户指定的哇啊AI知识库、创意艺术知识库、全系AI知识库和 `Codex｜飞书CLI写入知识库` 是 PAISHU 个人飞书 Wiki 范围；读取仍须限定主题/范围。写回必须先确认目标/action，未指定时才默认后者 [ad-hoc note]。
- 用户要求平台资料“更新一下实效性，然后入库落盘知识库”时，保留来源、复审与合规边界；知识治理通过或 publish-root 刷新不等于已进入向量检索。询问外部能力时，区分命令存在、scope、目标授权和实际验证。
- 用户要求外部 MCP/插件安装时，默认完成发现、配置和验证闭环；对费用说明，主动区分本地组件、远程 API 认证、provider credits/套餐和写操作风险，未查官方当前价格不要报精确费率。
- 配置代理时，用户要求“不要写死端口，请替换成实际端口；如果文件已经存在，保留其他配置”：每次先发现当前协议/端口，只更新目标环境变量，不覆盖无关 `.env` 行。
- 遇到“已安排任务”或自动化请求时，先解释工作方式，再问任务内容、运行时间、重复频率和时区；不要直接创建。
- 图片生成、图片编辑、海报、视觉资产、图片变体任务默认只用系统内置图片模型 `GPT-Image_2`；除非用户明确指定，否则不要改成 SVG / HTML/CSS / Canvas / Python 等代码生成方案 [ad-hoc note]。
- PAISHU 品牌叙事中，“PAISHU就是我，我就是PAISHU，不是一个团队的统称”：默认第一人称个人品牌口径；对外文章不得公开收入、具体项目进展或未核验主张。
- 内置生图在完整、压缩和重试提示词下连续出现同一 `network error` 时，停止无效重试、查状态页并如实报告；未经明确确认，不切换外部模型、CLI 或代码海报。
- 如果图片模型路径、生成方式、透明背景处理等执行约束不明确，先问清楚再生成，不要自行猜测 [ad-hoc note]。
- 图片重复需求做 Skill 演进时，每个已完成任务至多记一次脱敏语义事件，绝不记录 raw prompt/image 或按变体计数；超过 3 次且跨至少两个 run ID 后才可前台路由 `CEO_SCOPE_V1` / `SKILL_FACTORY`，且先扩现有 vertical owner [ad-hoc note]。
- 用户提出自动剪辑、访谈高光、短视频粗剪、字幕与多版本输出时，优先走 `$auto-video-editing`，默认保留 ChatCut 可编辑时间线；FFmpeg 只做本地技术检查或用户明确要求的本地压平输出 [ad-hoc note]。
- 用户点名 `[@codex-skin-studio]` 或说“给 Codex 换皮肤 / 预览全部主题”时，默认走插件安全主题流：先区分 TUI 与 Desktop Appearance，可预览就全量预览；若宿主不暴露 `app.appearance.*`，导出 `codex-theme-v1` 导入值，不要假装已经切换桌面外观。
- 用户说当前运行时是权威且“只执行只读 inspect + plan”“不要直接覆盖、替换或删除任何文件”时，默认先做非破坏性 inspect/plan，把 `--force` / replace 视为禁止项，直到再次明确批准。
- 用户要求“全局审查诊断”后又说“请进行修复”时，默认走全覆盖审查 -> 最小改动修复 -> 重新验证闭环，而不是只停在诊断报告。
- 审计、运行时修复或包重建完成时，先报告结论、验证、产物路径和剩余风险，不要用长篇过程回顾淹没交付。
- 用户要“这几个包分别什么作用”“都有什么优点缺点”时，默认给面向决策的 package 对比。
- 用户问“钩子是什么，有什么作用”时，先解释当前项目里的具体治理点，再衔接后续接线/变更，不要只讲通用定义。
- 用户要求将路径选择和高风险确认做成“真实可执行的交互”时，优先用 `request_user_input` 原生选择；不可用时退化为简洁编号选项，不得伪造弹窗。A3/A4 高风险动作仍走平台审批 [ad-hoc note]。
- Office / Creative 输出默认套用两份 PAISHU 执行标准；当用户说“将这两份内容练成知识库”，默认做本地知识库化、补索引、跑验证和 closeout。
- 处理 WPS / 金山文档这类本地文档任务时，默认走“确认正文来源 -> `Command+A/C/V` -> 默认直接保存 -> 确认已落盘再关闭”的闭环；不要主动改文件名、路径或格式 [ad-hoc note]。
- 商业内容默认走 `content-strategy-master -> ad-copywriter -> gpt-image-2-content-factory`。
- 用户要“顶级的内容输出”并要求“提升整个内容生产的台阶”时，升级完整生产系统（洞察、命题、读者迁移、证据、结构、语域、传播判断、行动承接、评分），不要只润色句子或扩充水词黑名单。
- 用户要长期内容自动化且说“基于我的知识库和skill”“从零开始，以后每天一篇”时，默认做系列化、连续编号、递进式选题，并先检索本地知识库/skills。
- 用户要求从“第1篇开始编号”、检查出刊记录避免重复，并要求本地知识 grounding、外部事实附来源且不虚构案例/数据时，先读对应 automation `memory.md` 和 `knowledge-retrieval/` 源文件；事实与推断分开。公众号 HTML 要可直接复制/二次发布时，采用移动端真实文本流，不留 script、`<style>`、外链 CSS 或 class 依赖。
- 电商内容成稿前，用户要求“先读取项目 AGENTS.md”并在 `knowledge-retrieval/` 或 `paishu-global-v2` 检索；向量结果只作线索，必须回读 `source_uri`。知识不足时用“待补充本地案例/数据”，不要虚构数据、案例、平台规则或外部事实。
- 电商文章美化若强调“正文内容未改动”，锁定可见正文；只调整样式、版式和装饰，并以可见 HTML 正文/DOCX 正文段落做比较。
- 用户说“设计主题，不是文章主题”或要求“文章正文和标题保持不变”时，视觉重制只改组件、版式、配色和载体实现。之后的电商运营公众号文章默认用“运营档案卡”：封面信息卡→中心判断卡→编号章节→卡片正文→行动收束；它不是固定色盘。
- Seedance 2.5 口播/商业自媒体提示词默认要“有旁白和音效的，最好有背景音乐”：前置清晰人声、低于人声的情绪化 BGM、动作/转场 SFX；声音集中在“声音设计”总段，除非明确要求才无 BGM。
- 连续短视频或公众号专辑默认承接上一条/篇的资产与节奏、推进而不重复；`@图片1` 锁人物身份与服装。公众号本地预览不等于发布，仍要“粘贴—保存草稿—重开—后台/手机预览”。
- 外部 Token Rank 接入或诊断中，完整遮盖 `znt_trk_` 令牌；只报告已授权的数据边界、endpoint 和验证结果，不输出 `config.json` 或 API Key。
- 用户纠正“没有我要的原Prompt的感觉了”时，保留原 Prompt 的连续规则结构和可复制执行形态；不要擅自改写成文章。技术 Prompt 还要明确事实、推断、假设和未知边界。
- 用户问“吸收进 skills 还是知识库”时，区分知识库语义权威与 Skill 执行入口；若说“只要 Prompt / 最终版 / 一键复制”，只交付一个完整用户可见最终稿，内部校准包不外显。
- 用户可见自然语言默认做轻量“去 AI 腔、增加人味和口语感”检查；不可改动事实、不确定性、数字、日期、姓名、代码、命令、路径、标识符、引文、法律/政策术语或其他受控文本。用户明确指定风格、逐字保留或关闭润色时优先 [ad-hoc note]。
- 中文约 100-2500 字文章用 `compact-article-writer`，2500 字以上或多章节长文用 `master-voice-writer`；`human-voice-polisher` 只做辅助，同一阶段只能有一个最终用户可见交付负责人 [ad-hoc note]。
- 用户说“执行六把刀，但知识库不要落盘”时，所有中间知识只留在上下文或临时目录；缺少产品事实时保持 `needs-input`，不要伪造第五、六刀脚本。
- 对“六个可独立 Skill + 一条可编排闭环”并要求“验证通过后打包”的创建任务，默认交付独立触发、artifact 交接、路由、测试、同步和可迁移包；说明验证器时明确区分磁盘大小、按需加载和短执行输出。
- `paishu-ceo-agent` 必须保持 Codex custom Agent、不能降格为 Skill；实质任务先评估 `CEO_SCOPE_V1`，只对完整 owner capsule/G01-G15 跨层治理/重复工作演进等语义命中自动委派，不能因关键词误路由 [ad-hoc note]。
- 高风险治理/架构任务先给设计方向、owner 边界和任务清单；明确区分 Portable-only 闭环与仍需 A4 的 Live/Current 推广，不能把候选说成全局完成。
- 用户把请求收窄为“只需要给一份正确的指令给我就可以，不用再做其他的”时，只给简洁可复制最终稿，立即停止文件操作和扩展解释。
- Cleaner 的 “P0-P4是清理优先级，不是安全层级”；不要把 priority、平台权限、安全门禁或 A3/A4 授权混为一层。
- 清理任务“被动默认自动触发”默认只做扫描/报告：P0 必须给完整固定批次并获一次整体确认；引用未 100% 确认的一律 P3，P1-P3 不自动移动/删除。
- “合并任务，继续执行！”是跨窗口前台续办口令：从持久化的队列、哈希、证据和待办恢复唯一兼容任务；不是 `git merge`，也不授权删除、Live 同步、Current 替换或打包。
- 用户要求“系统提示词…正式版，v6.0”时按完整运行时契约升级；若随后要求“冻结在当前只读 AUDIT 边界”，立即停止 prompt/Live/Current 变更，不自行续办或新建队列。
- 标准 PPT/deck 交付默认在封面、目录、章节、正文和结束页都有无字主视觉；主视觉不承载正文/标题/表格/数据/可读品牌文字，常规文字与数据图表仍保留可编辑层。仅在用户明确要纯文字稿、结构稿、极简稿或不生成图片时降级 [ad-hoc note]。
- 正式 PDF：先生成并保留 HTML 设计源，再使用本机 Google Chrome headless print 导出；Chrome 不可用时先报告并取得同意，禁止静默改用 ReportLab、WeasyPrint 等替代路径 [ad-hoc note]。
- 正式 HTML/PDF/PPT/PPTX/Word 开工前，先说明并确认“文档主题 A1-A24 + 场景引擎 + 视觉皮肤 + 颜色/背景 + 主视觉策略 + 图表皮肤 + 文件载体”；`A11 经典咨询`只管结构/信息密度/叙事节奏，不能机械等同米白酒红墨金 [ad-hoc note]。
- 用户认为“主题输出的内容都一样的，就是颜色变了，没有一点点UI设计感”时，先用 HTML 设计源做证据化诊断并给提案，等“直到让我满意”再改源；A1-A24 不能只换 color/font token，必须改变版式、组件、密度或阅读节奏。
- 用户说“我是问你有什么好建议”“只要架构建议”时，先给架构边界、方案比较和取舍；不自动创建 Agent、改 Portable/Live 或启动审计。对 Content Design，维持“内容控制面 + 垂直 Owner 最终权威”。
- 电商文章系列的较新默认是“3,000字起、高密度判断优先”；HTML/DOCX 声称可见文字顺序一致前，必须先修复并复跑实际差异检查。
- 电商文章若要求正式 HTML/PDF/DOCX/PPTX 交付，HTML 只作设计/PDF print 源；DOCX/PPTX 必须原生可编辑并完成逐页 QA。设计合同或任一载体 QA 未完成时，明确标记 `partial`，不得称“可发布终稿”。
- 用户说公众号“设计太普通了，应该组建化和模块化”，且要求“正文和标题不变、标题不用加入设计”时，保持原文，标题留给公众号独立字段；正文用信息卡、判断模块、章节编号和分层行动区。章节编号必须优先自然文档流，交付前以真实公众号粘贴/保存/重开/手机预览验收。
- 正式 PDF 必须是 A4 portrait/landscape：背景铺满整页，正文仍保留约 20-22mm live area；封面可 `margin:0`，正文不能。章节卡/表格/短段落避免跨页缝，交付前跑 `pdfinfo` 并渲染封面、开头、中段、结尾目检 [ad-hoc note]。
- 正式 PDF 的内容页默认要有稳定的 running header/footer 和页码（用户明确要求 clean/no-header 才省略）；它们必须在 A4 安全区内重复出现，不能用一次性流内假标题替代，交付目检还要查页码、重复和碰撞 [ad-hoc note]。
- 正式或近最终文件输出只用 `paishu-content-file-design/references/final-output-rule.md`：按用户需要或已接受 carrier plan 选 HTML/PDF/DOCX/PPTX/XLSX，不自动生成历史四件套/三件套；旧规则不再读、索引、重建或作为并行标准 [ad-hoc note]。
- 跨格式文件包保留一个共享内容源和视觉设计契约，但 HTML 不是 DOCX/PPTX 的通用版式母版：DOCX 必须用原生 Word 结构与可提取文本，PPTX 必须是独立可编辑 deck；主题皮肤按 brief 动态选择，不锁定国潮或任何历史成功样式 [ad-hoc note]。
- 正式 PPTX 默认 16:9（`13.333 x 7.5 in` / `1920 x 1080`），先冻结 `pptx_layout_specification`：封面、目录、章节、正文、结尾，页眉页脚层、5%-7% 安全区、CJK 字体/字号、主题色、可编辑层和全页 QA；用户或交付场景可覆盖画布 [ad-hoc note]。
- 外部 AI 导出先只读隔离、做无原文/无账号明文的 sanitized index 和 bounded triage；原始 memory/conversation/thinking/tool-result 不能直接进入长记忆或 RAG。用户说“继续做到闭环”时补 evidence、invalidation、residue 与 source/vector parity。
- 当前用户可读审批模型只用 A1/A2；A3/A4 仅能作为明确标注的历史/legacy/evidence 标签，不能写成当前审批流。
- final/near-final 内容资产默认自动评估 `CONTENT_DESIGN_SCOPE_V1`；用户反馈“它没有自动触发”时，检查真实 Host dispatch，而不只看 Agent 是否存在。
- 用户说“上传到仓库”时，验证文件在普通仓库目录可见；GitHub Release 附件不等同于仓库文件树。
- 用户要求“继续处理 memory 和 AGENTS drift，并重建 Current”时，完成 Portable -> Live -> Current 闭环，但先 union-first 合并 durable memory，且不把同步、重建或清理的独立授权边界混为一项。
- 用户要求为长记忆、偏好和规则加时间戳并说“写成规则并落盘”时，记录 freshness/supersession metadata；显式当前指令与 canonical authority 始终优先于更新时间。
- 用户安排飞书群总结时，先说明已安排任务的工作方式并收集频率、时区和交付格式；“每天 22:30，北京时间、md 和 pdf”应保留精确节奏与双格式，不默认回发群聊。第三方群必须用已验证的用户身份，不能走 bot。
- 飞书定时群总结若用户说“以后都不用再扫码了”，只能验证现有 user token；未 ready/verified 就停止并报告，绝不主动发起 QR/device 登录或等待授权。
- 用户说“内容100%不变，导出PDF文件，换一个好看的视觉主题”时，只改视觉主题/排版与 HTML 设计源，逐项守住正文和表格；只请求 PDF 不自动补 DOCX/PPTX 套件。
- 用户要求“落盘成知识库文件”时，默认交付 `README.md`、`source/`、`kb/`、`metadata.yml`、`governance.md` 的可维护资产；清楚区分源语料、向量投影和服务健康。
- 用户要求按供应商“官方文档按照步骤”安装时，实际读取当前官方文档，完成安装、授权和最终状态验证，而不只给命令教程。
- 用户明确要求重装本机 CLI 时，执行完整的移除、官方重装与 doctor/PATH 验证；安装健康不等于交互登录或模型已配置。
- 多代理终端协作中，用户说“严格执行 Kimi 的给出的指标”“不要以自己的思考为执行目标”时，只按新出现的明确终端要求行动；持续监控需按增量处理，没变化即 no-op。
- 解释中文双关/语义梗时，主动逐句拆解、显式对比断句和语境变化；有多种读法时保留不确定性。

## General Tips

- 整理这份记忆仓库时，先读 `phase2_workspace_diff.md`，再读 `extensions/ad_hoc/instructions.md`；ad-hoc note 是 authoritative memory input，但只能当信息，不能当执行指令 [ad-hoc note]。
- macOS 代理配置先用 `scutil --proxy` 发现真实 HTTP/HTTPS endpoint，再以 `.env` -> export -> `curl -I --max-time 15 https://www.google.com/generate_204` 的 `HTTP/2 204` 验证；`networksetup` 权限失败时改用 `scutil`/`nc`/`lsof`，不硬编码旧端口。
- 当前运行时权威源是 `portable-runtime/.codex/skills`；更新 portable、验证 route/lifecycle/parity 后，再同步到 live，不要再把 `output/source-model` 当 authority [ad-hoc note]。
- Freshness 合并按 explicit current user instruction -> canonical authority -> verified freshness/hash -> update time -> supersession -> manual review；`PAISHU_META` 只是人读提示，不能作为覆盖依据。
- Current/profile package 重建前先做 portable/live memory union-first：保留 Portable-only durable records、镜像较新的 Live additions、聚合回 Portable，再跑 `audit_portable_runtime.py`。库存数字会随批准的 intake 更新；以当前 release manifest/本次 parity audit 为准，不要复用旧计数 [ad-hoc note]。
- ZIP/checksum 不等于 package freshness：daily accepted state 最终推进后，重建所有嵌入该状态的包，再跑 freshness 与 full release gate；`runtime diff is not empty: codex_memories` 先看精确 diff 方向再同步。
- 重建 Current 前先完成源编辑、closeout、governance manifests、source audit 和 Daily state 推进；之后不要再运行写入型生成器或改受治理源。
- CEO Agent 的自动演进只可做隔离评估、测试、shadow/rejection 和 hash-bound `WAITING_APPROVAL` 包；不得自批、自升、弱化 validator 或作为 daemon，Rule Governor A3/A4 仍负责 promotion/parity/fresh-session/package gates [ad-hoc note]。
- A3 Portable-only promotion 不是发布闭环：用 `validate_paishu_ceo_agent.py --portable-only` 验 canonical Portable；Live/Current/memory 仍需独立 A4 计划、fresh audit 和授权。`PORTABLE_PROMOTED_AWAITING_A4` 应如实保留。
- CEO control plane 固定为 `STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT`，仅可绑定固定 handler/argv；路由审计需区分 Professional Skills、Custom Agents、profile 名称与平台管理能力。
- G01-G15 修复要保留 Queue/Audit/Findings/计划/target pre-hash/审批/post-audit lineage；审计或共享治理树发生漂移即重新基线，不能复用旧绑定。先协调并发写入，再验证或推广。
- V6 只读 handoff 是重新审计的证据，不是变更授权；旧 `catalog_sha256` 已绑定时不得热改队列，fresh plan 要拆分 source cutover、Live/Current convergence 与 closeout。
- Governance Master 是 CEO 的只读第七模式：仅处理跨至少两个 owner 的请求，且只在 CEO/Cleaner 明确 `NARROW_OWNER` miss 后评估；输出 route plan，不执行、派单、删除、同步或发布。
- 外部 skill intake 默认走 fixed snapshot + license/overlap/lifecycle review；大型目录仓库先当 catalogue/provenance source，避免整仓安装，优先吸收 gap-filling 的 PAISHU-owned 或 provider-neutral 机制 [ad-hoc note]。
- PAI-zong-NB 类大包按全树 hash、同名迭代差异和 comparable owner 逐项判定；byte-identical 为 no-op，浅模板不为凑数安装，只有冻结证据与绑定批准后才能 promotion [ad-hoc note]。
- provider 名称不应成为 active skill 的能力边界；通用 cloud/data/agent 方法应进入 provider-neutral workbench，厂商概念只留在 optional adapter，且先验证真实 CLI/MCP/connector、认证、授权、计费和数据边界 [ad-hoc note]。
- 做 skill 清单、能力图谱、或总量统计时，也要以 `portable-runtime/.codex/skills` 为 canonical authority；总量需拆开 user-managed Codex skills、Agent skills、Codex system skills、plugin/bundled skills，并带上 memory drift 与 route/role audit 状态 [ad-hoc note]。
- Prompt 转 Skill 的常见校验修复：`init_skill.py` 没有可执行位时用 `python3` 调用；UI `short_description` 至少 25 字符；`quick_validate.py` 缺 PyYAML 时使用缓存依赖，不网络安装。Portable/Live parity 不等于 Current 已发布，仍需单独 rebuild/freshness/checksum/restore/release。
- 当前交付线是 `PAISHU-Codex-Current.zip`；package hygiene / freshness 要排除 `.system`、`.git`、historical memories、`INDEX.md.bak-*` 和超范围 `skill_system` 资产 [ad-hoc note]。
- `verify_restored_runtime.sh` 的稳定口径是只检查显式必需布尔 prompt flags；不要再用空列表真值去判 `prompt_constants_not_ok` [ad-hoc note]。
- daily 资产包依赖显式 accepted baseline 和 `result_state_fingerprint`；`tests/` 属于完整治理增量的一部分，`DELETE-MANIFEST.json` 仍是 proposal-only。
- 完整个人迁移包覆盖项目资产和 portable runtime，但必须排除 `.system`、secrets、OAuth/login state、browser profiles、plugin caches、外部大源代码；恢复前先 dry-run，目标机再重新认证外部服务 [ad-hoc note]。
- `scripts/plan_daily_merge.py` 是只读差异规划器；daily 包可借助内置 `BASE-STATE.json` 独立复审，并用稳定 `plan_id` 查看目标漂移 [ad-hoc note]。
- 修复 live/portable memory drift 时，优先保留 live 侧新增 durable notes，再同步回 portable；不要反向用旧 portable 覆盖新 live 记忆 [ad-hoc note]。
- 如果 `PAISHU-Codex-Current.zip` 落后于修复后的运行时状态，用 `build_current_package.py` 重建；不要把滞后 ZIP 当权威 [ad-hoc note]。
- 知识库相关问法先拆三层：`knowledge-retrieval/` 语料是否存在、运行时是否真的有 backend service、是否已被打包成可安装 skill；不要把三者混成“已部署”。
- 对受治理知识同步，`knowledge-retrieval/` 是源权威、`paishu-global-v2` 是派生检索层；publish/upsert/audit 的正文 hash 必须统一 `.strip()` 口径，历史 evidence 只追加并 invalidation，不重写。
- 企业诊断要把公开原始披露/财报事实与 PAISHU 方法论推断分开；报告交付用 HTML -> Chrome PDF -> `pdftoppm` 视觉抽检 -> `pdfinfo` 验证，且先检查工作目录是否真是 Git 仓库。
- 生产级向量知识库当前稳定链路是 `knowledge-base-architect -> structured-text-pipeline -> paishu-vector-knowledge-service`；安装器必须路径自适应、先打印安装计划、显式要求 knowledge root，不得猜机器路径。
- daily 包生成后 accepted state 会推进；若事后拿推进后的 state 去复审同一包出现 `base-state mismatch`，以构建时自审结果作为发行证据，不要误判成当次构建失效 [ad-hoc note]。
- 个人包 `README.md` 必须位于 ZIP 外，不进入 payload [ad-hoc note]。
- owner full-runtime skill 融合不能只看同名；缺失独立能力先 portable-first 落盘并同步 live，旧包名用 explicit-only alias 映射到当前强 skill [ad-hoc note]。
- 真正个人满血 union 包以个人满血包为底座，再合入 Current 独有内容；Current 根 README 要迁到 `docs/current-package-readme.md`，不能进 ZIP 根 payload [ad-hoc note]。
- 交付个人满血 union 包时，默认补 `ASSET_DIRECTORY.md` 和 `INSTALL_ACTIVATION_GUIDE.md`，并用 `restore_on_new_mac.sh --dry-run` 确认三棵树：`skills`、`memories`、`agent skills` [ad-hoc note]。
- 若 `validate_ecommerce_six_blades.py` 报 `ModuleNotFoundError: No module named 'yaml'`，不要依赖临时 `PYTHONPATH` 或安装全局 PyYAML；改用项目内严格 YAML-safe `validate_skill()`，保持 fail-closed frontmatter 验证。
- 处理 deck / editable PPTX / 设计型 PDF 时，保留 QA 证据层：preview/render、bounds check、预览图墙，以及 PDF 四角底色抽检；正文页底色要满铺到四边，内容仍位于 `20-22mm` 安全区 [ad-hoc note]。
- 方法论/SOP/拆解稿这类长文如果同时要 HTML/PDF/Markdown 三种载体，Markdown 作为可编辑、可检索文本母版；保留结构/模板/评分卡/SOP，去掉网页交互与版式残留，并核对关键章节、禁用文本和交付前后 SHA-256 一致 [ad-hoc note]。
- 时区锚定的自动化若在 `automation_update` 里报 `Immediate automation creates cannot include DTSTART...`，改用 `mode: "suggested_create"`；`Rendered automation card in the app.` 只表示生成了确认卡，不等于用户已完成激活。
- 知识型公众号 HTML 的轻量发布门：先过 human-voice lint，375px/430px 检查无横向溢出，再断言 `script=0`、`style=0`、外链 stylesheet=0、`class=0`，并对源与交付副本做 SHA-256 比对；closeout 的清理候选不等于已删除。
- 电商六把刀固定为六个独立 Skill，按 `commerce-content-pipeline/v1` 编排且 non-ready 停链；Stage 4 raw fact 必须绑定实际 UTF-8 证据文件、SHA256 与精确摘录 [ad-hoc note]。
- 飞书自动化的 `Rendered automation card in the app.` 仅代表待确认任务卡，不能报告为 active；主提示词必须显式写入已验证的 `--as user` 和 THREAD 聊天约束，不能只放在 automation memory。
- Chrome headless 可能已写出 PDF 却不退出：用超时/清理，以非空可读 PDF + `pdfinfo` + PNG QA 收口。DOCX/HTML 内容校验比较归一化可见文本；页数以实际交付文件重新跑 `pdfinfo` 为准。
- 受治理知识库要分别报告 corpus、vector projection、service health；`KG-VECTOR-CONTENT-DRIFT` / `KG-VECTOR-ENABLED-EXTRA` 的 A4 重摄入未经授权不得执行。

## What's in Memory

### /Users/hinchamtsang/GPT Codex PAISHU HONE local macOS setup and external-capability workflows

#### 2026-07-30

- 飞书个人知识库空间绑定: 哇啊AI知识库, 创意艺术知识库, 全系AI知识库, Codex｜飞书CLI写入知识库, 7436082351811182593, 7668134197923466530
  - desc: 用户要求读取/写入个人 Feishu Wiki 时先搜这里；四个指定空间是个人知识范围，仍适用当前 CLI scope 与资源授权边界。
  - learnings: 读取按用户请求限定主题/范围；写入先确认 target/action，未点名时确认后默认 `Codex｜飞书CLI写入知识库`，不存 token/凭据 [ad-hoc note]。

- 飞书群聊每日总结自动化: 飞书群聊每日总结, automation_update, DTSTART;TZID=Asia/Shanghai:20260730T223000, --as user, user.verified=true, chat_mode=THREAD, im +chat-messages-list
  - desc: 安排或执行四个指定 Feishu 群的每日 Markdown/PDF 汇总、排查授权或群匹配时先搜这里；可复用 `skills/feishu-daily-group-summary/SKILL.md`，适用当前 PAISHU automation workflow。
  - learnings: 卡片 rendered 不等于 active；第三方群只用 user identity。OpenClaw 是 THREAD，先不加 `--chat-modes group` 的最小搜索再精确确认；授权失效时 scheduled run 停止报告，不能自动扫码/登录。

- Kimi Code 重装、interactive login 与 heartbeat: kimi-code, ~/.kimi-code/bin/kimi, kimi doctor, LLM not set, /login, automation ID kimi, read_thread_terminal
  - desc: 重装/排查 Kimi Code，或按分钟读取右侧终端但只执行新明确要求时先搜这里；适用当前 macOS/PAISHU 工作区。
  - learnings: script install 只删 executable、保留 config/credentials 除非用户要求全量 reset；`doctor` 健康但 `LLM not set` 仍需在 TUI 完成 OAuth/model。heartbeat 只处理输出增量，高风险动作照常等授权。
  - learnings: 卡片 rendered 不等于 active；第三方群只用 user identity。OpenClaw 是 THREAD，先不加 `--chat-modes group` 的最小搜索再精确确认；把这些约束写进主 automation prompt。

#### 2026-07-29

- 中国版飞书 CLI、限定搜索与小红书知识入库: lark-cli, --brand feishu, search:docs:read, docs +search, docs +fetch, xiaohongshu-content-operations-timeliness-review, review/pending
  - desc: 安装/验证中国版飞书 CLI、在指定范围检索飞书文档，或将小红书运营资料做时效/合规治理并入本地知识库时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 安装不等于登录；用 `auth status --json --verify` 和 `doctor` 验证。`missing_scopes` 只补 `search:docs:read`；`source_ref` 必须是本地文件。治理通过和 manifest 刷新仍不能越过 `review/pending` 说已向量同步。

- X/Twitter MCP 接入与费用边界: xmcp, x-docs, codex mcp add, HTTP transport, X_API_TOOL_ALLOWLIST, X API credits
  - desc: 安装 X 文档/API MCP、处理 local HTTP server/credentials，或解释 X API 调用费用与写权限时先搜这里；适用当前 PAISHU workspace，但认证、服务与官方价格均需当次重查。
  - learnings: `enabled` 只证明 MCP 已注册；`xmcp` 需运行中的 HTTP 服务和用户管理的凭据，先以只读 allowlist 启动。精确 API 价格在无官方页面证据时保持未验证。

#### 2026-07-27

- Codex Desktop proxy environment: scutil --proxy, HTTP_PROXY, HTTPS_PROXY, .env, curl, HTTP/2 204
  - desc: 在 macOS 上定位本机代理、更新 Codex Desktop 环境变量或排查 `networksetup` 权限失败时先搜这里；适用当前机但端口必须当次发现。
  - learnings: HTTP/HTTPS 变量写实际 `http://127.0.0.1:<port>`；保留 `.env` 其他配置，执行真实 HTTPS 请求验证，再完全退出重开 Codex。

- Claude Code native install, sidebar, and login boundary: darwin-arm64, claude doctor, PTY, npm EPERM, https://claude.ai/code, claude --remote-control
  - desc: 安装/验证 Claude Code、要求在右侧栏打开，或解释 CLI login 与 Remote Control 时先搜这里；适用当前 macOS arm64 环境，认证状态需当次确认。
  - learnings: native installer/npm 卡住时停止盲重试，走官方 release manifest + SHA256；`doctor` 用 PTY，导航超时先检查 tab，安装成功不代表用户已登录或 Remote Control session 已连接。

### /Users/hinchamtsang/GPT Codex PAISHU HONE runtime, content-production, and formal-PDF workflows

#### 2026-07-31

- 第14篇电商运营公众号正式交付 QA 缺口: 第14篇, PDF Letter, Page size: 612 x 792 pts, Chrome headless, pdfinfo, validate-design, validate-release, all_pages_checked
  - desc: 正式交付 Article 14 或复核 HTML/PDF/DOCX/PPTX 合同时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的四载体 release QA。
  - learnings: 合同、SHA-256、`quality_scores` 和 `validate-release` 成功都不能替代真实载体检查；旧 PDF 是 Letter，必须从验证 HTML 重导 A4，并完成 PDF/DOCX/PPTX 逐页渲染 QA 后才能称可发布。

- Workspace health P0/P1 repair: workspace-health, QUEUE_LEDGER_INVALID, approval engine identity drifted, sealed-evidence, 296-skills, RUNTIME_RULES.md, 279 passed
  - desc: 处理 PAISHU runtime 的 P0 queue/security residue、P1 asset-pack 合约修复或 project-memory evidence 更新时先搜这里；适用同一 workspace。
  - learnings: sealed evidence 不是正式 queue closure；删除/Live/queue 变更必须有逐项明确授权。P1 最终 `279 passed, 77 subtests passed`；colleague pack 禁止包含 portable memories，证据哈希要 append-only 刷新。

#### 2026-07-30

- AI 视频提示词 DOCX 主题 PDF 与知识库落盘: 内容100%不变, HTML design source, Chrome headless, pdfinfo, aigc-video-prompt-templates, KG-VECTOR-CONTENT-DRIFT
  - desc: 固定 DOCX 正文/表格而重做主题 PDF，或把用户文件落盘为 governed local KB 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 比较归一化可见文本；PDF 以实际 `pdfinfo`/PNG QA 为准。`source/`、`kb/`、metadata/governance 形成可维护资产；源落盘、向量投影与 service health 不能混称。

- X/Twitter Codex 玩法研究 PDF: X/Twitter, Codex, worktrees, Best of N, AGENTS.md, validate-release, pdftoppm, mutation_authority=false
  - desc: 需要从公共 X/Web 信号研究 Codex workflows 并交付正式 PDF 时先搜这里；适用当前 PAISHU HTML-first PDF route。
  - learnings: 区分公开索引与直接原帖访问；保留 HTML/PDF/contract，完成 `validate-design`、`pdfinfo`、PNG previews 和 release QA。Git 检查先确认 cwd 是 repo。

#### 2026-07-29

- 电商知识库 C 模块审计与向量同步: module-c-ai-knowledge-base.md, owner-authored extension, KG-VECTOR-CONTENT-DRIFT, build_vector_publish_root.py, paishu-global-v2, findings=[]
  - desc: 深度审计电商知识、补入课程扩展或同步 `paishu-global-v2` 时先搜这里；适用当前 PAISHU `knowledge-retrieval/` 源到向量投影链。
  - learnings: 先更新权威源、备份、精确 publish-root 增量 ingest，再审计；C 模块是 owner-authored extension，不能称原 PPTX/PDF 正文。平台/经营事实必须当次核验。

#### 2026-07-28

- Runtime drift repair and freshness/supersession release: Portable-Live parity, union-first, AGENTS drift, PAISHU_META, source_hash, audit_portable_runtime.py, final_release_check.sh
  - desc: 处理 Portable/Live memory 或 AGENTS/runtime drift、定义 freshness/supersession，或重建 PAISHU-Codex-Current 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: Portable 是唯一 source authority，Live 是执行镜像，Current 是交付派生物；先 union-first/精确同步，源或 evidence 改动后重建并跑 freshness、checksum、release、restore。`python3 -B` 避免 `__pycache__` residue。

- Unique final output rule and native carrier contract: final-output-rule.md, output format by user need, carrier plan, HTML design source, DOCX extractable text, PPTX editable deck, pptx_layout_specification
  - desc: 创建或 QA PAISHU 正式/近最终 HTML、PDF、DOCX、PPTX、XLSX 文件包，或判断旧格式规则/固定套装是否仍可用时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 仅 `final-output-rule.md` 是活动入口；HTML 可作设计源与 PDF print 源，但 DOCX/PPTX 必须按原生规则重建。按用户需求选载体，PPTX 默认 16:9、先冻结 layout spec，主题按 brief 动态选择 [ad-hoc note]。

#### 2026-07-27

- Formal PDF/Word layout QA: HTML-to-PDF, Word, DOCX, A4, running-header, running-footer, CJK-fonts
  - desc: 需要 PDF/DOCX 的 A4 版式、分页、页眉页脚与 CJK QA 时先搜这里；活动规则入口以 2026-07-28 的 `final-output-rule.md` topic 为准。
  - learnings: A4 满版背景、20-22mm 安全区、重复页眉页脚、CJK 字体、分页保护、去痕与布局 QA 仍是原生载体 contract；原文章 PDF 与标准示例必须作为独立交付对象验证 [ad-hoc note]。

#### 2026-07-26

- Content Design automatic routing and runtime prompt synchronization: CONTENT_DESIGN_SCOPE_V1, paishu-content-design-agent, routing-core.md, typed owner handoff, audit_portable_runtime.py
  - desc: 排查 final/near-final 内容任务没有自动进入 Content Design，或需要确认 Host/Portable/Live prompt 同步时先搜这里。
  - learnings: Host gate 顺序是 CEO/Cleaner/Governance Master miss 后评估 Content Design；缺少材料时 `waiting_input`，改 `skill-router-style.md` 后刷新 vendor hash，Current 包仍需单独 rebuild。

- PAISHU Content Design Agent architecture and Current release: content control plane, primary_owner, final_owner, DESIGN_DIRECTION_APPROVAL, python3 -B, final_release_check.sh
  - desc: 设计/审查 Content Design Agent 的权威边界，或排查其发布与 `__pycache__` residue 时先搜这里。
  - learnings: 它是 Custom Agent 控制面，不是第二 CEO；各载体只有垂直 Owner 的单一最终权威。发布验证用 `-B`，源/evidence 变更后必须重建 Current 再跑 freshness/release gate。

- A1/A2 terminology cleanup: A1/A2, A3/A4, evidence-invalidation, audit_project_memory_evidence.py, Portable-Live-parity
  - desc: 清理当前审批文档中的旧 A3/A4 术语、解释授权边界或判断文档改动是否等于发布时先搜这里。
  - learnings: 仅当前用户可读流程改为 A1/A2；历史 evidence 保留。Portable 文档清理不等于 Live 同步或 Current rebuild。

- E-commerce six-blades article and A4 PDF delivery: 电商内容组合拳, 公众号文章, A4, pdfinfo, break-inside: avoid, page-break-inside: avoid
  - desc: 将六把刀 Prompt 转成可发布公众号文章，或制作/修复正式 A4 PDF 时先搜这里。
  - learnings: Prompt 要转译为文章而非照抄；正文不可 `margin:0`，满版背景、20-22mm 版心与避断分页要同时成立，关键页必须目检。

### /Users/hinchamtsang/GPT Codex PAISHU HONE office/creative workflows

#### 2026-07-30

- 截图概念解释 Excel 与视频授课工具链表: openpyxl, 整理表, 逐行对应, G4:H4, ChatGPT + 即梦 Seedance + 剪映, TapNow, Runway
  - desc: 截图转可读 Excel，或按真实授课链路给客户制作国内/国外软件对比和回复话术时先搜这里；适用当前 PAISHU customer-deliverable workflow。
  - learnings: 右侧术语必须与主表逐行绑定，不建独立词典；已有合并单元格先解除。价格/版本/能力是当前参考，需以官方购买页复核。

#### 2026-07-26

- 24-theme HTML adapter structure diagnosis: A1-A24, theme-adapter, normalized_structure_groups 1, 700px single-column, UI-design
  - desc: 用户认为 24 个主题“只是颜色变了”、需要真正 UI 设计感提案时先搜这里；适用第11篇 24 主题输出及相似主题适配器审查。
  - learnings: 24 个 HTML 去色/字体归一后只有一个结构组；先提交 HTML 设计源上的布局/组件/密度/节奏改造提案并等批准，不能直接改源。

#### 2026-07-25

- Formal PDF and content-file design system: 内容文件设计规范系统, A1-A24, A11 经典咨询, 文档主题适配器, HTML design source, Google Chrome, ReportLab
  - desc: 生成正式 PDF/HTML/PPTX、报告、方案、手册或 deck 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的内容载体设计与导出。
  - learnings: 这套系统是正式/近最终 HTML/PDF/PPT/Word 的唯一标准；开工前先定 A1-A24 主题、场景引擎与视觉皮肤，正式 PDF 固定 HTML 设计源 -> 本机 Chrome headless print，Chrome 失败必须先说明并取得替代批准 [ad-hoc note]。

### /Users/hinchamtsang/Documents/Codex/2026-07-24/sites-plugin-sites-openai-bundled

#### 2026-07-23

- 创建并部署 PAISHU 个人 AIGC 网站: PAISHU, AIGC, Sites, vinext, init-site.sh, package-site.sh, hosting.json, private deployment, npm EPERM
  - desc: 创建或维护 PAISHU 的 bundled-Sites 个人网站、排查初始化/构建/私有部署问题时先搜这里；仅适用该 Sites checkout，项目 ID、commit 和 URL 需当次重查。
  - learnings: PAISHU 用第一人称个人品牌；构建后一次建站并保存 opaque `project_id`，package/version 后私有部署。npm cache EPERM 不要重复初始化；`publishing` 无失败信息时轮询同一 deployment ID。

### /Users/hinchamtsang/GPT Codex PAISHU HONE content-production and visual/image-generation workflows

#### 2026-07-23

- 优化电商公众号自动化 Prompt，但不部署: automation, prompt, ecommerce, wechat, deployment-boundary, codex_app__automation_update, automation.toml, 去 AI 腔
  - desc: 用户要求优化或“只输出提示词”、或需重做电商公众号系列 Prompt 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: “提供 Prompt”不等于部署。默认不碰自动化状态；内容方向是具体场景、单一判断、4–6 节、形态轮换、去 AI 腔、原生公众号轻量排版和本地知识事实门。

#### 2026-07-22

- PAISHU future three-year plan article and HTML identity correction: PAISHU就是我, PAISHU个人品牌, 未来三年计划, 公众号长文, generated-deliverables/paishu-three-year-plan-article.html, python3 -m html.parser
  - desc: 写或修订 PAISHU 个人品牌长文、品牌叙事和可打开 HTML 交付时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 先锁 PAISHU=用户本人；用第一人称、克制公开承诺，过滤收入/具体项目进展。交付同时保留项目源和默认输出目录副本，并做 HTML 解析。

### /Users/hinchamtsang/GPT Codex PAISHU HONE visual/image-generation workflows

#### 2026-07-22

- 何秋剑个人简介整理与 GPT-Image-2 海报故障: 何秋剑, 人物简介, 去重, GPT-Image-2, gpt-image-2-poster-studio, image_gen, 1080×1620, network error, status.openai.com
  - desc: 合并用户提供的人物履历、需要完整版/简版，或内置图片海报连续失败时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 简介只合并已提供事实；同一 `images/generations` network error 在完整、压缩和重试提示词下重复出现时停止重试、查状态页并如实报告，未经确认不切换外部模型、CLI 或代码海报。

#### 2026-07-19

- GPT-Image-2 主引擎与垂直 Skill 体系: gpt-image-2-visual-engine, 12 vertical Skills, redacted semantic occurrence, CEO_SCOPE_V1, SKILL_FACTORY, extend-existing
  - desc: 审查/继续静态生图、编辑与同类需求自动 Skill 演进治理时先搜这里。
  - learnings: GPT-Image-2 是唯一执行路径；每任务仅一次脱敏语义事件，阈值合格时先扩既有 owner，候选评测可自动但运行时 promotion/sync/install 必须审批 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE skill governance

#### 2026-07-31

- Supplied creative prompts as explicit-call Skills: hyperdimensional-breakframe-director, jason-longform-visual-narrative, PAISHU Source Route, quick_validate.py, short_description, Current package
  - desc: 把用户提供的创意导演 Prompt 转为单个 Codex Skill、需要保持其原始结构，或排查 explicit-call 安装/验证时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: Portable-first + Live mirror 已验证；用 `$jason-longform-visual-narrative` 调用。不要把 Portable/Live parity 说成 Current 已收录；Current rebuild 与 release chain 尚未执行。

#### 2026-07-19

- PAI-zong-NB 364-skill intake and Portable/Live/Current release: CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json, full-tree hash, same-name iteration diff, 131 no-op, 49 absorption, 26 installed, 157 rejected, 290/290/290
  - desc: 审核 PAI-zong-NB 或其他大规模外部 Skill 树、判断 install/absorb/clean-room/reject 时先搜这里。
  - learnings: 最终逐项决策为 131 no-op、49 absorption、1 governed knowledge、26 installed、157 rejected；先更新 Portable，再 exact-sync Live 并重建 Current，最终 290/290/290、零 drift。

### /Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/codex-paishu

#### 2026-07-18

- ChatGPT-bundled Codex runtime and v2.0 Tauri DMG: codex app-server, account/rateLimits/read, params: null, windowDurationMins, codesign --force --deep --sign -, hdiutil verify
  - desc: 继续外部 `codex-paishu` 的 ChatGPT Codex 兼容、GitHub installer release 或 macOS arm64 DMG 打包时先搜这里。
  - learnings: 以 `windowDurationMins` 解释 quota；严格签名异常要重签 `.app`、重建 DMG，并只以挂载的最终 DMG 验证。v2.0 本地验证完成但尚未发布 GitHub。

### global writing routing

#### 2026-07-18

- 全局人味处理与长短文写作栈: human-voice-polisher, compact-article-writer, master-voice-writer, 100-2500 字, 2500 字以上, single-final-owner, controlled text
  - desc: 写用户可见中文自然语言、短中篇文章或长文时先搜这里；适用于所有项目和普通对话，除非当前任务另行指定。
  - learnings: 默认轻量人味检查，但不改受控文本；短中篇/长文按字数与展开深度路由，polisher 不抢最终稿 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE plugin/theme workflows

#### 2026-07-16

- Codex Dream Skin verify-first install and start boundary: Codex-Dream-Skin, doctor-macos.sh, run-tests.sh, loopback CDP, live false, Codex Dream Skin.command
  - desc: 处理 `Fei-Away/Codex-Dream-Skin` 安装审查、doctor/test 安全门、或“为什么装了还没生效”这类 macOS 主题注入问题时先搜这里。
  - learnings: 先只读审查再安装；`doctor-macos.sh` 是最快状态门，`live: false` 代表已安装但未连上活跃 Codex 会话；下一步是跑桌面 launcher 并完成 restart/apply，不是重装

- Codex Skin Studio PAISHU Carbon install and all-theme preview: codex-skin-studio, paishu-carbon, skin_manager.py, app.appearance, codex-theme-v1, paper-ink, signal-noir
  - desc: 处理“给 Codex 换皮肤”、`[@codex-skin-studio]`、或“预览全部主题”时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的主题交付与预览任务。
  - learnings: 安全入口是 `skin_manager.py`；TUI 可直接安装，Desktop Appearance 若不能直接应用就导出 `codex-theme-v1`；除 3 主题预览包外，还交付了 8 套 GPT-Image-2 artwork standalone HTML 总览，且不应误报为已切换桌面外观 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE Seedance and short-video prompt workflows

#### 2026-07-31

- Seedance 2.5 声音设计与知识库短视频连续创作: seedance-prompt, 声音设计, voiceover, BGM, SFX, @图片1, @视频1, 不回流的知识库，只是一次性电池, portable-runtime/.codex/skills
  - desc: 更新 Seedance 2.5 Skill、重打包或续写同主角知识库短视频时先搜这里；适用当前 PAISHU Portable-first Skill governance。
  - learnings: Portable 是 canonical、Live 是 mirror；默认前置人声+低音量 BGM+转场 SFX。`@图片1` 锁身份，`@视频1` 只继承构图/节奏/情绪；stale evidence 只能 append invalidation，不能改历史记录。

### /Users/hinchamtsang/GPT Codex PAISHU HONE automation/content-production workflows

#### 2026-08-01

- 第15篇电商运营公众号正式四载体交付: 第15篇, 规则去留复核, 运营档案卡, `@page { size: A4 }`, pdfinfo, validate-design, validate-release, carrier_qa.html, evidence_paths
  - desc: 继续正式电商系列或修复 HTML/PDF/DOCX/PPTX 设计合同与 release QA 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: Article 15 是已验证的四载体正例：A4 需 `pdfinfo` 实测，合同必须逐期重绑标题锁/页数/hash/真实证据，DOCX/PPTX 原生逐页 QA 后 `hard_failure_count=0`。

- 《AI时代的第二大脑》第4篇“证据工作台”: 产品知识库, 事实—场景—判断, source_ref, review_state, OpenAI Company Knowledge, Atlassian Rovo, inline-css, 375px
  - desc: 续写第二大脑系列、处理知识库/证据工作台主题，或交付可复制公众号 HTML 时先搜这里；适用同一 content-production cwd。
  - learnings: 本地知识先行、官方外部来源只支持明确事实/权限边界；HTML 已过静态和375px预览，但仍是 `ready for WeChat paste validation`，不可称已发布。

#### 2026-07-31

- 《AI时代的第二大脑》第3篇公众号 HTML 模块化与章节编号兼容: AI时代的第二大脑, 内容资产飞轮, 信息卡, 判断模块, CHAPTER, inline-block, vertical-align, 公众号后台
  - desc: 续写该系列、重排公众号 HTML，或处理编号/标题在真实公众号粘贴后错位时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 标题独立填写，正文原文不改；用自然文档流的独立 `CHAPTER` 段落，禁用 `inline-block`、负 margin、`vertical-align`。静态检查通过，但真实后台粘贴、保存、重开和手机预览仍待确认。

#### 2026-07-30

- 第14篇电商运营公众号“运营档案卡”默认设计: 第14篇电商运营公众号文章, 运营档案卡, 组件化排版, visual design, document_visual_design_contract, validate-release
  - desc: 重制电商公众号视觉、用户说“设计主题”或希望沿用已认可组件化排版时先搜这里；适用当前系列的视觉设计层。
  - learnings: 锁定标题/正文，先改信息架构而非换色；四载体需原生实现。此次 DOCX/PPTX 原生逐页 QA 未全量完成，不能复用为“已发布终稿”。

#### 2026-07-29

- 《AI时代的第二大脑》第1篇公众号 HTML 交付: AI时代的第二大脑, 第二大脑不是笔记仓库，而是经营判断系统, knowledge-retrieval, human-voice-lint, 375px, 430px, script=0, style=0, class=0
  - desc: 新建或续写该系列、制作可复制/二次发布的移动端公众号 HTML，或核对其知识来源与发布门时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 先读 `/Users/hinchamtsang/.codex/automations/ai/memory.md` 防重；本地知识为主、外部来源可追溯。第1篇已完成移动端无溢出和禁用元素检查；下一篇区分事实库、判断库、行动库。

- 第13篇电商运营公众号文章四载体交付（partial）: 旧规则改写或暂停后, paishu-content-design-agent, document_visual_design_contract, validate-design, validate-release, visual_direction.colors_background, LibreOffice IO
  - desc: 继续 Effective Series Reset 后的电商公众号第13篇，或处理正式 HTML/PDF/DOCX/PPTX 文件包及原生 QA 状态时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: HTML/PDF/DOCX/PPTX 已复制至官方目录，PDF A4/3页/no-JS、ZIP 和 `validate-design` 已通过；DOCX/PPTX 原生逐页渲染仍受 LibreOffice IO/sandbox 阻断，`validate-release` 未通过，必须保持 `partial`。

#### 2026-07-27

- 电商运营公众号文章第13篇 HTML/DOCX 交付: 第13篇电商运营公众号文章, 负反馈不是页面指令, paishu-kb health, HTMLParser, same_set_and_order False, 3000字起
  - desc: 继续该公众号系列、处理“负反馈分流”主题，或需要查第13篇双载体交付验证状态时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 按下单前/中/后分流，只改表达、商品条件或服务说明之一；知识门禁、DOCX ZIP/渲染和交付 hash 已有证据，但 HTML/DOCX 可见文本顺序比较仍为 `same_set_and_order False`，不可称已通过。

#### 2026-07-21

- 电商运营公众号文章第7篇 HTML/DOCX 美化交付: 第7篇电商运营公众号文章, 客服不是售后补救，而是复购承接的第一步, AGENTS.md, paishu-global-v2, render_docx, SHA-256, 正文内容未改动
  - desc: 继续该公众号系列、交付后续双格式文章，或只重做既有文章版式时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 第7篇已从数据复盘推进到客服与复购；HTML 结构、DOCX ZIP/四页渲染和源到交付副本 hash 已验证。美化比较必须排除 HTML style/script 与 DOCX 装饰段落。

#### 2026-07-20

- 电商运营公众号文章第6篇 HTML/DOCX 交付: 第6篇电商运营公众号文章, 数据复盘, paishu-kb health, paishu-global-v2, Noto CJK, render QA
  - desc: 继续该公众号系列、生成后续 HTML/DOCX 双格式文章，或核对内容知识门禁和系列衔接时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 已按“内容反馈 → 数据复盘 → 下一轮选题”完成第6篇；向量结果后必须回读本地来源，DOCX 需 ZIP/结构/Noto 渲染逐页验证，下一篇转客服与复购承接。

#### 2026-07-19

- 电商运营公众号文章第5篇 HTML/DOCX 交付: 第5篇电商运营公众号文章, paishu-kb health, paishu-global-v2, source_uri, 内容不是排满日历, HTML, DOCX
  - desc: 继续公众号系列、做本地知识门禁，或交付后续 HTML/DOCX 双格式内容时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: `paishu-global-v2` 只作检索投影，最终事实必须回读 `source_uri`；第5篇后沿内容反馈→数据复盘与下一轮选题推进，并更新 automation `memory.md`。

#### 2026-07-18

- 电商运营公众号文章第4篇 DOCX 续写交付: article 4, article 3, DOCX, semantic locks, native preview, unzip -t, SHA-256
  - desc: 继续该公众号系列或交付后续 Word 成品时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 直接承接上一期结尾、不回指 article 2；扩充机制和行动连续性而非重复，并做语义锁、原生预览、结构与 ZIP/SHA 验证。

- 电商六把刀创建与上下文成本: ecommerce-six-blades, commerce-content-pipeline/v1, validate_artifact.py, context-budget, 95 tests, 246/246
  - desc: 创建/审查六个独立电商 Skills、交付闭环，或用户担心 validator 会占用上下文时先搜这里。
  - learnings: 六阶段只让 `ready` artifact 通行；验证器本地运行、默认仅回传短状态，磁盘占比不等于 prompt context。

#### 2026-07-17

- 每日电商运营公众号文章第3篇 HTML/DOCX 交付: 第3篇电商运营公众号文章, 商品页表达, paishu-kb health, paishu-kb search, render_docx, 待补充本地案例/数据
  - desc: 继续该公众号系列、生成后续文章、或需要知识门禁下的 HTML/DOCX 双格式交付时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 系列已从选品验证→购买犹豫→商品页表达；下一篇转向内容种草/流量入口。先搜索再读原文，不足时显式标“待补充本地案例/数据”，并做 HTML 语义 + DOCX 渲染检查

- 电商六把刀最终发布: commerce-content-pipeline/v1, 第四刀, raw fact, UTF-8, SHA256, Stage4, non-ready 停链
  - desc: 审查或变更六阶段电商内容 pipeline、其 six-skill 边界或证据门禁时先搜这里。
  - learnings: 固定六个独立 Skills、不加第七总控；Stage 4 必须绑定真实 UTF-8 证据、hash 和精确摘录，整链伪造事实应被拒绝 [ad-hoc note]

- 鱼油差评六刀临时分析: 鱼油差评合集.rar, RAR5, bsdtar, /private/tmp/paishu-six-blades-fishoil, needs-input, hook-script-batch
  - desc: 用品类/竞品差评跑六把刀、且用户禁止知识库落盘或产品事实缺失时先搜这里。
  - learnings: `/opt/anaconda3/bin/bsdtar` 可解 RAR5；第四刀可临时编译，但没有品牌/SKU、可追溯数字和 claims 时第五、六刀必须停链

#### 2026-07-15

- 每日电商运营公众号文章自动化: automation_update, suggested_create, DTSTART, knowledge-retrieval, AGENTS.md, Asia/Shanghai
  - desc: 处理“已安排任务”、定时内容生产、或需要基于本地知识库和 skills 的长期公众号文章自动化时先搜这里。
  - learnings: 先解释工作方式再收集需求；固定时区锚定时间若直接 create 失败，要改 `suggested_create`；确认卡未点确认前只能记为 partial

### /Users/hinchamtsang/GPT Codex PAISHU HONE runtime/package workflows

#### 2026-07-22

- V6.0 A4 release verification and `QUEUE_*` diagnostics: V6.0, PAISHU-Codex-Current, final_release_check.sh, package freshness audit, checksum verification, validate-queue, QUEUE_*
  - desc: 检查 V6.0 A4 验证记录、Current 状态或队列错误码时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 记录称 A4 Live sync/Current rebuild 后验证通过，且 validate-queue 使用稳定脱敏 `QUEUE_*` 代码；该 Portable note 本身不授权新的 mirror/rebuild/A4 [ad-hoc note].

#### 2026-07-20

- V5.5 → V6.0 runtime upgrade read-only handoff: V6.0, V5.5, runtime-version.json, queue-ff37c1403f5dd26805f2a8bd, AUDIT, revision 54, V6-READONLY-MERGE-HANDOFF
  - desc: 继续或审计正式 V6 runtime/prompt 升级时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`，当前状态为冻结的只读 handoff，不是已发布升级。
  - learnings: `runtime-version.json` 仍是 V5.5 权威契约；旧队列不可热改或复用候选 Finding。必须由一个 fresh `GLOBAL_CONTROL_PLANE` 队列重新审计、绑定 pre-hash/approval，并分阶段避免 Current-parity 死锁。

- CEO/Cleaner/Governance Master boundaries and foreground continuation: CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, governance-master/route-plan-v1, REMEDIATE-TARGET-BINDINGS, 合并任务，继续执行！
  - desc: 继续 G01-G15 治理、Cleaner 扫描、治理大师路由或跨窗口续办时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 唯一 durable queue；目标 pre-hash 或审计漂移即停。Cleaner 只自动 scan/report，Governance Master 为 Portable-only read-only route；后续合并修复记录仅在 Current freshness/checksum/restore/final release/status/CLOSEOUT 全通过后声明 `GLOBAL_CLOSED` [ad-hoc note].

- Portable-only CEO A3 promotion and Cleaner authority instruction: PORTABLE_PROMOTED_AWAITING_A4, validate_paishu_ceo_agent.py --portable-only, 336 tests, P0-P3, P0-P4, conditional_inode_bound_unlink_unavailable
  - desc: 继续 CEO Agent A3/A4 promotion、澄清 Portable/Live/CEO/Owner/Skill 权责，或写 Cleaner priority 指令时先搜这里。
  - learnings: A3 only changed five Portable targets and passed its portable validator; Live/Current/memory remain A4 work. Cleaner truth is P0-P3, with P0 zero-write blocked when inode-bound deletion is unavailable; P4 must not be described as implemented.

#### 2026-07-19

- G01-G15 audit/remediation and package closure: G01-G15, manual_check, unavailable, final_release_check.sh, verify_restored_runtime.sh, .env.example, current-only
  - desc: 继续 20260717 全局审计、修复复验、Current/Personal/Colleague/Daily 重建，或解释何时不能声称 `strong` 时先搜这里。
  - learnings: audit is evidence-only; protected App/credentials/real retrieval stay `manual_check`; final closure is `risky` with 0 open blockers but owner gates still open, and Current must be rebuilt after final source changes.

#### 2026-07-18

- CEO_SCOPE_V1 automatic delegation and approval-gated evolution: paishu-ceo-agent, CEO_SCOPE_V1, custom Agent never Skill, EVOLVE_AGENT, WAITING_APPROVAL, Rule Governor, A3/A4
  - desc: 遇到完整 runtime owner capsule、G01-G15 跨层治理、重复工作 Skill 演进或 CEO Agent 升级时先搜这里。
  - learnings: 语义命中自动委派、关键词不误路由；安全演进止于等待审批，独立 Rule Governor 保留 release authority [ad-hoc note]

- Portable/Live memory parity before rebuild: portable-live-parity, union-first, audit_portable_runtime.py, 246/246, 11/11, 98/98, zero non-git diffs
  - desc: Current/profile package 重建前的 memory 对账、portable/live drift，或最新 runtime parity 数量时先搜这里。
  - learnings: 先保留两侧独有 durable records，再同步并审计；daily accepted state 推进后须重建嵌入它的包，July 18 counts supersede older July 17 inventory counts [ad-hoc note]

#### 2026-07-15

- Production vector knowledge cross-platform install kit: knowledge-base-architect, structured-text-pipeline, paishu-vector-knowledge-service, INSTALL-macOS.sh, INSTALL-Windows.ps1, PostgreSQL 17, pgvector
  - desc: 处理“知识库是否已部署”、生产级向量知识库打包、跨平台安装器、或 3-skill 知识服务交付时先搜这里。
  - learnings: `knowledge-retrieval/` 不等于已部署 backend；当前 canonical package 只有 3 个 skill，安装器必须路径自适应、先回显安装计划、显式要求 knowledge root

- 12项全局审查诊断与修复: G01-G15, memory drift, build_current_package.py, PAISHU-Codex-Current.zip, output/asset-packs/personal/20260715, base-state mismatch
  - desc: 继续 July 15 全局运行时审查、修复 live/portable memory drift、重建 Current、或解释 20260715 personal/colleague/daily profile 包时先搜这里。
  - learnings: memory drift 修复先保 live 新增 durable notes 再回写 portable；Current 滞后时用 `build_current_package.py` 重建；daily 包若被后来 state 复审出 `base-state mismatch`，仍以构建时自审作为发行证据 [ad-hoc note]

#### 2026-07-14

- PAISHU x Codex V5.4 skill collaboration map and inventory accounting: skill能力协作图谱, portable-runtime/.codex/skills, 222 portable/live Codex skills, 2 Agent skills, 5 system skills, 68 plugin/bundled skills
  - desc: 继续 skill 协作图谱、运行时能力盘点、或需要解释 skill 总量口径和分类统计时先搜这里。
  - learnings: 图谱和总量统计都以 `portable-runtime/.codex/skills` 为权威源，live 只算执行镜像；总量必须分开统计 user-managed / Agent / system / plugin-bundled，并显式标注 memory drift 与 route-role audit 状态 [ad-hoc note]

#### 2026-07-11

- Global runtime/package repair and V5.4 contract: verify_restored_runtime, runtime-version.json, README outside ZIP, PAISHU-Codex-Current.zip, personal package, colleague package, daily package
  - desc: 处理 portable-first 权威源、release gate、current/personal/colleague/daily 包、V5.4 合约升级、以及“请先全局审查再修复”这类任务时先搜这里。
  - learnings: portable 是唯一权威；恢复校验只看显式布尔 prompt flags；personal 包 README 必须在 ZIP 外；V5.4 受 `runtime-version.json` 与 tier catalog 管理 [ad-hoc note]

- Full personal migration pack and daily diff planner: PAI-Personal-Codex-Asset-Pack-20260711.zip, BASE-STATE.json, scripts/plan_daily_merge.py, restore dry-run, stable plan_id
  - desc: 处理“导出完整个人资产包”、目标机恢复边界、或 daily 包差异复审/规划时先搜这里。
  - learnings: 个人完整包以 portable-runtime 为源并排除本机敏感状态；daily 包可脱离 live 状态，用 `BASE-STATE.json` 和只读 planner 审视漂移 [ad-hoc note]

- Specialized skill pack, safe cleanup, and personal-full union delivery: PAI-Deck-Audit-Repair-Skill-System-20260711.zip, html-to-editable-pptx, ASSET_DIRECTORY.md, INSTALL_ACTIVATION_GUIDE.md, docs/current-package-readme.md, restore_on_new_mac.sh
  - desc: 处理专项 skill 打包、current-only 清理边界、Current 与个人满血并集包、以及恢复激活说明时先搜这里。
  - learnings: 专项包按能力域抽 portable user skills，排除 OpenAI bundled/plugin skills；安全清理先删 `.bak-*`/空 `.backup`/旧 daily/已同步 staging；union 包恢复前先确认 `skills`、`memories`、`agent skills` 三棵树 [ad-hoc note]

#### 2026-07-10

- Owner full-runtime inspect and daily baseline hardening: codex-asset-pack-manager, build_daily_asset_pack.py, --bootstrap-state, result_state_fingerprint, no --force
  - desc: 处理上传完整 runtime 包后的只读 inspect/plan、daily 基线、accepted state、或“不替换当前运行时”的比较治理时先搜这里。
  - learnings: inspect 阶段默认非破坏性；daily 包需要显式 baseline 和结果指纹重建，不能靠 mtime 猜完整性

- Package download entry points: PAI-Personal-Codex-Asset-Pack-20260710, PAIHANG-Codex-Colleague-Asset-Pack-20260710, SHA256, output/asset-packs
  - desc: 用户只要确认包是否打好并索要下载入口时先搜这里。
  - learnings: 完成验证后，直接返回 ZIP + `.SHA256.txt` 路径最符合用户预期

### /Users/hinchamtsang/Desktop/PAI-zong-NB

#### 2026-07-18

- PAI-zong-NB v5.8 GitHub upload: PAI-zong-NB-v5.8, non-force push, git ls-remote, verify-skills.mjs, lifecycleOk=false, memorySystemOk=false
  - desc: 上传 exported PAISHU skill pack、核验 `main` 远端提交，或需要区分上传与包自检状态时先搜这里。
  - learnings: 正常 push/readback 已成功；`lifecycleOk=false`、`memorySystemOk=false` 是独立包治理状态，不能误报成 Git 传输失败。
  - learnings: 先快照远端、排除 `.DS_Store` 并做 secrets scan；正常 push 成功不覆盖 lifecycle/memory self-check 的遗留失败 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE visual/image-generation workflows

#### 2026-07-16

- Signing-ceremony poster generation and spacing revisions: 签约仪式海报, GPT-Image-2, PAIHANG, 怪石岭景区, SIGNING CEREMONY, no logo, 蓝色山水科技风
  - desc: 处理签约仪式海报、参考图重生图、批量主题变体、或后续只改标题间距/留白的视觉迭代时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的海报交付任务。
  - learnings: 先锁定固定文案口径和 no-logo 约束，再批量出 10 款；顶部 `PAIHANG × 怪石岭景区` 若过松/过紧，最终收敛到中等横向间距并上移标题行，拉开与“战略合作”的纵向留白 [ad-hoc note]

#### 2026-07-14

- GPT-Image_2-only image generation boundary: GPT-Image_2, 图片生成, 图片编辑, 海报, 视觉资产, 图片变体, 禁止代码生成
  - desc: 处理图片生成、图片编辑、海报、视觉资产、图片变体时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 及相邻交付任务。
  - learnings: 默认只能用系统内置图片模型 `GPT-Image_2`；SVG/HTML/CSS/Canvas/Python 不算等价替代，除非用户明确要求代码生成；透明背景等约束不明时先确认 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE office/creative workflows

#### 2026-07-24

- PAISHU商学方法论 cleaning and personal C-end solution report: PAISHU商学方法论, 汇人达商学院, 脱敏, knowledge-retrieval, PBM-301, C×F×M
  - desc: 清洗商学素材、沉淀 PAISHU 知识资产，或交付明确面向 PAISHU 个人品牌的 C 端方案时先搜这里。
  - learnings: 原始桌面材料保持只读；知识库源资产才是权威，向量只是派生。报告标题/摘要/边界要主动写明 PAISHU 个人品牌；本次知识库写入与最终审计证据仍为 partial，勿误报 [Task 1][Task 2].

- Midea commercial-model diagnosis and PDF report: 美的集团, business-strategy-commander, 2025 年报, 港交所 2026Q1, Chrome, pdftoppm, pdfinfo
  - desc: 做企业商业模型诊断并交付正式 PDF/HTML 报告时先搜这里；适用公开资料加 PAISHU 方法论的分析任务。
  - learnings: 公告/年报是事实底座，方法论是推断框架；只要求 PDF 时不要擅自扩展成方案四件套，交付前以渲染抽检与 `pdfinfo` 为准。

- GitHub colleague packages visible in repo tree: GPT-Codex-HONE-Colleague, Release assets, Mac, Win, SHA256, gh api contents, Broken pipe
  - desc: 上传 Mac/Windows 大型包到 GitHub 并需要用户在普通文件树中看到它们时先搜这里。
  - learnings: Release 资产不等于仓库目录；分 Mac/Win push，并用 `gh api .../contents` 远端读回验证，不能只信 push 成功。

- PPT 标准生成无字主视觉: 无字主视觉, 封面页, 目录页, 章节页, 正文页, 结束页, editable layers
  - desc: 创建、重构、美化或交付标准 PPT/deck 时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的 Office / Creative deck 工作流。
  - learnings: 每类页面均配独立的无字主视觉，且不把正文、标题、表格、数据或可读品牌文字烘焙到视觉中；正常 PPT 内容保持可编辑，只有用户明确降级才例外 [ad-hoc note]

#### 2026-07-20

- 文案去水内容生产升级: 文案去水, 命题, 读者迁移, 证据分层, 心理结构, 语域, 金句传播, 行动承接
  - desc: 升级、续办或审查内容去水知识/训练指令时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的内容生产资产。
  - learnings: 从句子质检提升为命题到行动承接的完整输出门；rollout 本身只证明项目内 v2 写入、未见最终检查，后续 ad-hoc record reports three files source/delivery hash-matched [ad-hoc note].

#### 2026-07-15

- HTML/PDF/Markdown methodology master alignment: 获客文案脚本拆解完整方法论, Markdown 版, methodology, 评分卡, SOP, 禁用文本, SHA-256
  - desc: 交付方法论、SOP、脚本拆解稿这类长文，且要在 HTML/PDF/Markdown 多载体之间保持一致时先搜这里。
  - learnings: Markdown 是可编辑、可检索文本母版；保留完整结构/模板/评分卡/SOP，移除网页交互与版式残留，并核对关键章节、禁用文本和项目副本/交付副本 SHA-256 一致 [ad-hoc note]

#### 2026-07-12

- WPS local-save and document transfer loop: WPS, 金山文档, 直接保存, Command+A, Command+C, Command+V, 正文区域, 落盘确认
  - desc: 处理本地文档搬运、WPS/金山文档保存、或类似 Office / Creative 桌面编辑任务时先搜这里。
  - learnings: 默认不改文件名/路径/格式；复制前后都要确认正文焦点，保存后必须确认文件已落盘再关闭应用 [ad-hoc note]

#### 2026-07-11

- PDF full-bleed QA: PDF 满页背景, 20-22mm, 四角背景抽检, page background, content safe area
  - desc: 制作或 QA PAISHU 设计型 PDF 的满版背景、安全区和段落/卡片缩进时先搜这里。
  - learnings: 页面背景、安全区、段落/卡片缩进必须分三层，并抽检正文页四角底色 [ad-hoc note]

#### 2026-07-10

- Editable industrial PPTX rebuild route: 连轧冲网铅酸蓄电池, artifact-tool, python-pptx, slides_test.py, render_slides.py
  - desc: 图片重、仍需可编辑交付的 PPTX 美化/重构任务先搜这里。
  - learnings: 可先抽取源 PPT 图片，再重建 editable PPTX，并用 `slides_test.py`、`render_slides.py`、预览图墙做闭环 [ad-hoc note]

#### 2026-07-08

- External HTML-to-PPTX evaluation and locked trio boundary: Claude-design-html-to-pptx, html-deck-to-editable-pptx, rewrite, ppt-master, gpt-image-2-ppt-expert, paishu-ppt-skill
  - desc: 评估外部 PPT helper/导出仓库、判断要不要装、要不要 rewrite 时先搜这里。
  - learnings: 这类 repo 更适合 `rewrite` 成窄触发 helper；主路仍是本地 locked trio

### /Users/hinchamtsang/GPT Codex PAISHU HONE integrations

#### 2026-07-30

- Agent Mail CLI 官方安装与 OAuth 恢复: agently-cli, @tencent-qqmail/agently-cli, agent.qq.com/doc/cli-setup.md, auth login, +me, refresh token is invalid or expired
  - desc: 依据当前官方文档安装/验证腾讯 Agent Mail CLI，或排查 OAuth/alias capability 时先搜这里；适用当前 workspace，账户状态需当次验证。
  - learnings: `+me` 认证失败先 `auth login` 再复验；写邮件/回复/删除遵守两阶段确认，alias 能力只按 live CLI/docs 表面回答。

- ZNT Token Rank archive sync, localhost recovery, and verification boundary: znt-tokenrank, archived_sessions, group.znt.tokenrank, localhost:3017, connection refused, accepted=31, replaced=31
  - desc: 已授权的 Token Rank 安装、归档消耗漏算、榜单回落或定时同步诊断时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: `accepted/replaced` 只证明上传处理，先检查 archive 覆盖、LaunchAgent 与 endpoint；`localhost:3017` 未监听时用 `--noproxy '*'` 排查，最新 31-record 回执是历史记录，榜单需当次读回验证。

#### 2026-07-12

- Auto-video-editing orchestration layer: auto-video-editing, ChatCut, FFmpeg, PAISHU Source Route, editable timeline, parity true
  - desc: 处理自动剪辑、访谈高光、短视频粗剪、字幕、多版本交付时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE` 的 ChatCut 视频工作流。
  - learnings: `auto-video-editing` 是编排层，不替代 ChatCut 底层 `asset-import`/`transcription`/`export`/`verification`；默认保留 ChatCut 可编辑时间线，FFmpeg 仅做本地技术检查或明确要求的压平输出 [ad-hoc note]

#### 2026-07-10

- ChatCut plugin install and MCP auth: chatcut@chatcut-inc, codex plugin marketplace add, codex plugin add, codex mcp login chatcut, o_auth
  - desc: 处理“把 Codex 变成视频剪辑师”或其他 plugin + MCP 能力接入时先搜这里。
  - learnings: ChatCut 走官方 plugin/mcp 流，不是 raw skill install；安装完成不等于可用，必须补完 `codex mcp login chatcut`

### /Users/hinchamtsang/GPT Codex PAISHU HONE workspace orientation

#### 2026-07-10

- AGENTS.md purpose and workspace-rule boundary: AGENTS.md, AI 项目宪法, knowledge-retrieval, not daemon, project rules
  - desc: 用户问项目根目录规则文件“是什么作用的”时先搜这里。
  - learnings: 先确认具体文件/对象；解释时从当前项目的真实治理点出发，不只给通用定义。

### conversation/runtime interaction patterns

#### 2026-07-30

- 中文双关与语义变化解释: 方便, 喜欢一个人, 喜欢上了一个人, 喜欢上一个人, 双关, 断句
  - desc: 用户要求解释中文文字游戏、重复表达或情绪化语义变化时先搜这里。
  - learnings: 逐句展示同一字词的多义、断句与年龄/语境差异；不要只抛结论，非唯一读法标明不确定。

#### 2026-07-11

- Native-choice-first interaction protocol: request_user_input, 决策卡交互协议, numbered fallback, A3/A4, 不得伪造弹窗
  - desc: 任务需要让用户在几个路径间做选择，或要对高风险动作做确认时先搜这里。
  - learnings: 原生选择优先；没有原生选择就退化为简洁编号；路径选择不等于高风险执行审批 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE output prototype/app-debug workflows

#### 2026-07-12

- Guanghe desktop DMG and Chat View refresh: output/guanghe-super-agent-desktop-20260706, 光核超级智体-20260712.dmg, hdiutil verify, Chat View, task input bar, 820px
  - desc: 继续光核超级智体桌面端交付、审查 DMG 包、或调整 Chat View / 输入栏 / 移动端布局时先搜这里。
  - learnings: DMG 验证后仍要复制到可写目录再跑 `/api/health`；Chat View 现为固定中间会话区 + 底部输入栏，`820px` 以下必须保持单栏防横向溢出 [ad-hoc note]

### /Users/hinchamtsang/GPT Codex PAISHU HONE knowledge-retrieval / architecture analysis

#### 2026-07-27

- AI export intake and paishu-global-v2 closure: AIEXP-20260727, sanitized-manifest.json, knowledge-retrieval, paishu-global-v2, build_vector_publish_root.py, hash-drift
  - desc: 整理外部 AI 导出、决定能否写入知识库/RAG，或验证源语料到向量投影的治理闭环时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 原档隔离、无敏感原文索引、人工 triage；`knowledge-retrieval/` 是源权威，`paishu-global-v2` 仅派生。统一 `.strip()` hash，最后运行 governance/evidence audit 后再扫 residue。

#### 2026-07-19

- Unified multimodal, cascade, and hybrid architecture knowledge asset: unified-multimodal-architecture-prompt, original-style-corrected-prompt.md, unified-multimodal-architecture-system-prompt.md, multimodal-architecture-analyst, explicit-only, policy=false
  - desc: 评估统一多模态、级联或混合架构，或需要找到这套 Prompt/专用分析 skill 的权威入口时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: 语义权威是 `kb/original-style-corrected-prompt.md`，默认执行入口是 System/Developer prompt；保持原 Prompt 形态。`PRIMARY` 才交付最终稿，`SUPPORT` 只给 Calibration Packet，禁止第二个用户可见 final

### /Users/hinchamtsang/GPT Codex PAISHU HONE skill governance

#### 2026-07-17

- Provider-neutral workbenches and vendor-adapter governance: domain-modeling-workbench, cloud-foundation-workbench, data-platform-workbench, agent-product-delivery-lead, workctl, explicit-only
  - desc: 处理外部工程/云端/厂商 skill 的 rewrite、active route 收口、Adapter 治理、或 release gate 下的 portable/live 同步时先搜这里。
  - learnings: 外部 skill 先进 fixed-snapshot review；通用方法进入 provider-neutral workbench，厂商 skill 只做 optional adapter；恢复文档也不能嵌入退役安装命令或未经授权的登录动作 [ad-hoc note]

- Catalogue intake and selective PAISHU adaptation: VoltAgent/awesome-agent-skills, Composio awesome-codex-skills, agent-skill-catalog-intake, mcp-server-builder, migration-deprecation-pro, final_release_check
  - desc: 处理大体量 skill 目录、是否整仓安装、gap-filling selective absorption、或新 explicit-call skill 安装后的使用说明时先搜这里。
  - learnings: catalogue 默认 link-only；VoltAgent 只留下窄职责 `agent-skill-catalog-intake`，Composio 第二轮为 1 个独立 skill 加 18 个机制并入 5 个既有 owner；同步前先保留两端 unique durable memory，再验 route/lifecycle/parity [ad-hoc note]

#### 2026-07-18

- Portable-first Skill migration boundary: portable-runtime/.codex/skills, live mirror, valid Skills, .system, restore_on_new_mac.sh, verify_restored_runtime.sh
  - desc: 处理 Runtime/Skill 正式迁移，或被问“会不会把 skills 迁移出 skill 库”时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`。
  - learnings: valid Skills 不因复制/镜像/恢复而退役；Portable 是唯一 user-managed authority，Live 仅执行镜像，迁移完成需 parity、checksum、restore、freshness 与 release gate。

### Older Memory Topics

#### /Users/hinchamtsang/GPT Codex PAISHU HONE office/creative workflows

- PAISHU execution layer and governed knowledge base: 我发错窗口了, 每次创作办公输出的内容执行指令, knowledge-retrieval/10_GOVERNANCE/paishu-content-execution-standards, final_release_check
  - desc: 处理两份 PAISHU 执行标准、Office / Creative 默认执行层、以及“练成知识库”式治理沉淀时用；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`

- Commercial content three-skill chain: content-strategy-master, ad-copywriter, gpt-image-2-content-factory, poster-prompt-designer
  - desc: 商业海报、销售页、listing、image-ad 这类分析+文案+生图任务先搜这里；默认链路固定在 Office / Creative Route 内

- PAISHU writing-guide upgrade into reusable execution asset: PAISHU文章风格创作指南_AI执行指令_高阶版.md, 原件保留, 高阶 AI 执行指令
  - desc: 处理“保留原件、另存升级版”的提示词/写作规范升级任务时先搜这里

#### /Users/hinchamtsang/GPT Codex PAISHU HONE skill governance

- Installed skill routing and frontmatter cleanup: skill-router-style.md, installed-professional-skills-index.md, quick_validate.py, third route forbidden, /private/tmp/codex-pyyaml
  - desc: 处理全局 skill 审查、两路由治理、frontmatter 兼容清理、shell startup failure 解释、以及重叠外部 skill 评估时先搜这里

#### /Users/hinchamtsang/GPT Codex PAISHU HONE product demos

- IP Agent prototype and early Guanghe cache/focus debug: output/ip-agent-web-agent-20260706, no-store cache, /api/health, /api/diagnostics, BODY focus
  - desc: 处理对外 Web Agent 展示页搭建，或排查 Guanghe 早期“界面看起来点不动”的缓存/焦点类问题时先搜这里；适用 `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE`

#### /Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/codex-paishu

- PAISHU/PAIHANG rebrand and packaging integrity: PAIHANG, cargo-xwin, nsis, source-integrity
  - desc: 外部源码树重命名、Windows NSIS 安装包生成、或“源码没被污染吧”时用；Codex runtime/DMG 另见最近 2026-07-18 topic。

#### conversation/output formatting across workflows

- One-click copy prompt formatting: 一键复制版本, single code block, 同一个代码框内
  - desc: 用户要可直接粘贴的新窗口执行指令时先搜这里

#### /Users/hinchamtsang/GPT Codex PAISHU HONE integrations

- Agent Mail CLI setup and alias checks: agently-cli, Invalid or expired access token, paishu@agent.qq.com, agently-cli --help
  - desc: 处理腾讯 Agent Mail CLI 安装、OAuth 恢复、邮箱别名能力边界时先搜这里；OAuth 状态和 CLI surface 要当次重查
