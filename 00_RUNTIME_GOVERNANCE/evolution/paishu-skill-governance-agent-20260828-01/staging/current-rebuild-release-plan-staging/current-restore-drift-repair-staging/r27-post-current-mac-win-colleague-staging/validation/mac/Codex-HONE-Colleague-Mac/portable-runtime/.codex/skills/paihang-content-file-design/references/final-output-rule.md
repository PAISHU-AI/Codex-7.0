# <UserName> 最终文件输出规则

## Read When

在生成、重做、转换、导出、交付正式或准正式用户可见文件前读取。适用于 HTML、Web Deck（网页版翻页 PPTX）、PDF、DOCX / Word、PPTX / PPT、XLSX / Excel、Markdown、长图、海报、图文卡片、报告、方案、手册、讲义、公众号排版文件和其他内容型交付物。

## Status

唯一正式文件输出规则。旧的 HTML 设计源规则、PDF / Word 默认排版规则、PPTX 创作钩子、跨格式视觉方法论和历史交付记忆中的格式规则，已经全部吸收到本规则。旧规则文件不再作为可读取规范入口保留；历史证据只能用于追溯，不能用于执行。

当前视觉与内容排版细则由 `references/ui-content-layout-practical-standard.md` 替代 / 校正；`references/design-spec.md` 只保留为 v4.0 索引与冲突裁决层。若旧 v3.0 细节、旧模板或旧记忆与新手册冲突，视觉 / 排版质量阈值以新手册为准；载体选择、设计源、跨格式合同、PDF/PPTX/GPT-Image-2 路径和硬失败仍以本规则为准。

若旧规则、旧记忆、旧模板或某个工具链与本规则冲突，以本规则为准；冲突内容必须从当前执行路径移除。

## Owner Boundary

- 唯一规则 Owner：`paihang-content-file-design`。
- Office、PPT、PDF、HTML、DOCX、XLSX、图片或转换工具只是载体实现层。
- `ppt-master`、`gpt-image-2-ppt-expert`、`paihang-ppt-skill`、`html-to-editable-pptx`、Chrome headless print、Word / DOCX 渲染工具和其他 exporter 都不能成为第二套文件输出标准。
- 旧项目级 PPTX hook、旧 PDF / Word 样式文件、旧跨格式视觉方法论已经并入本规则并从规范入口删除。

## Core Principle

输出文件格式由用户需要决定，这里的“格式”明确指 HTML、Web Deck、PDF、Word / DOCX、PPTX / PPT、XLSX / Excel 等文件格式组合，而不是默认只输出一个文件，也不是默认固定四件套。`Web Deck` 是独立交付物类型，中文名为“网页版翻页 PPTX”：它以可直接在浏览器演示和分享的横向翻页 HTML 为成品，和普通 HTML 网页阅读/设计源、原生可编辑 PPTX 并列，不互相替代。**用户已锁定 PPTX/PPT 的例外组合：凡交付 PPTX/PPT，必须同时交付对应 `web_deck` Web Deck；不得只交付 `.pptx`。**

本地可编辑 HTML（包括普通 HTML 设计源和 Web Deck）必须嵌入 `<UserName>_HTML_EDIT_MODE_V1` 完整顶部功能工具栏模块。该兼容标记现在代表完整 HTML 工具栏能力，而不是旧的三按钮文字编辑小组件。所有生成的 `local_editable` HTML 默认在顶部内置工具栏按钮：`文字编辑`、`替换素材`、`导出海报`、`导出 Word`、`导出 MD`、`下载 PDF`、`保存新版 HTML`；右上角保留 `编辑模式` 开关，开启后点击任意可编辑文字即可直接修改。工具栏、按钮、状态提示、文件选择器等编辑功能本身不能被编辑，也不能进入任一导出文件。导出 HTML 必须保留或内联图片、视频等源素材；海报必须输出 PNG；PDF 必须输出 PDF；Word 必须输出可被 Word 打开的 DOCX；MD 只提取正式正文结构。PDF 与海报优先使用完整 HTML 视觉快照；若当前浏览器不支持完整快照，必须自动启用 Canvas 兼容兜底，并保证文字自动换行、自动缩小字号、限制在容器内，超长时用省略号处理，不能出框、重叠或遮挡。模块不上传内容、不依赖登录或远程服务，参考实现为 [html-edit-mode-module.html](html-edit-mode-module.html)。唯一例外是冻结为 `wechat_publish_no_script` 的微信公众号直接发布 HTML：它必须无 `script`、无编辑控件，并以真实文本与内联样式交付；此例外不得用于 Web Deck 或本地可编辑设计源。

### Kimi-First Provider Route For HTML / Web Deck / PPTX / PDF

生成正式或准正式 HTML、Web Deck、PPTX 和 PDF 时，默认自动触发 Kimi-first provider
route 的判定和 adapter preflight。只有当前任务允许 external send、prompt
envelope 已脱敏且不含禁止外发数据时，才实际调用 Kimi CLI。Kimi K3 是正式 /
准正式载体的首选第一轮生成路径，负责生成 HTML / PPTX / PDF 的 carrier
source package：内容源、页面 / 幻灯片结构、讲稿、HTML 片段、PDF 文稿、
视觉映射和 QA 指令；Codex/<UserName> 继续负责本地知识读取、事实边界、原生文件
落盘 / 重建、验证和 QA：

正式或准正式 HTML、PPTX、PDF 进入 Kimi carrier generation 时，默认使用 Kimi
model `K3-256k`，requested thinking 为 `high`。`kimi-cli-adapter` 通过
`--formal-carrier html|pptx|pdf` 识别该路径；Web Deck 通过 `html` 进入该路径，但交付 manifest 必须保留 `web_deck` carrier 语义。若用户没有显式覆盖 model 或
thinking，则自动套用上述默认值。`K3-256k` 是 <UserName> 语义模型名；adapter 必须
通过 `kimi provider list --json` 解析本机 Kimi CLI 实际模型别名（例如
`kimi-code/k3-256k`），传给 CLI 的 `--model` 使用该别名，同时在 manifest 中
保留 `selected_model=K3-256k`、`cli_model=<resolved alias>` 和
`model_resolution` 证据。当前本机 Kimi CLI 0.31.1 的 help surface
支持 `--model`、不暴露 `--thinking`，因此 thinking 默认必须写入 prompt
envelope 和 manifest；不得向不支持的 CLI 传入未知 `--thinking` 参数导致调用
失败。未来若 CLI 暴露 thinking flag，adapter 可以把同一值作为 CLI 参数传入，
但仍需保留 manifest 证据。

该规则同样适用于 sub-agent、AgentSwarm、cluster-agent 和后台代理等 worker
链路。只要这些代理链参与正式或准正式 HTML / PPTX / PDF 的 Kimi provider
carrier generation，就必须继承同一 Kimi-first route、model `K3-256k`、
requested thinking `high`、external-send 门禁和 fallback 规则；不得因为换成
子代理、集群代理或后台代理就降级模型、省略 thinking 或绕过
`kimi-cli-adapter`。

Kimi prompt envelope 可以包含完整的已批准视觉方案，而不是只给简化摘要：
排版、字体族、字号、色彩搭配、间距 / 网格、PPTX layout specification、
document visual design contract、motion / static fallback contract、<UserName>-ppt
visual rules、页面类型、标题分行、安全区、可编辑层边界和 QA 目标都可以进入
envelope。这个“完整读取”仍受外发边界约束：由 Codex 把已批准视觉方案打包进
prompt envelope，Kimi 不直接读取本地私有文件，不接收 secrets、raw private
corpus、未脱敏客户记录或其他禁止外发内容。

在 PPT / deck 视觉能力上，可把 Kimi carrier generation 视为
`guizang-ppt`-equivalent visual capability semantics：视觉效果、排版判断和
deck 方案能力对齐到同等标准。但实际执行与证据只能写为
`paihang-content-file-design` + `paihang-ppt-skill` + <UserName> visual plans + Kimi
K3 first-pass carrier generation + Codex/<UserName> local materialization and QA；
不得声称调用、使用或由 `guizang-ppt` 生成，也不得把 `guizang-ppt` 作为 owner、
provenance 或 execution evidence。

```text
本地知识库 / 用户源材料
-> Codex 本地读取、清洗、摘要和事实边界
-> paihang-content-file-design 冻结文件载体与视觉合同
-> paihang-ppt-skill / <UserName>-ppt 视觉方案冻结（PPT / deck 适用）
-> paihang-motion-visual-system 冻结动态视觉合同（如需要）
-> sub-agent / AgentSwarm / cluster-agent / background-agent 按需执行 Kimi 路径
-> kimi-cli-adapter 发送红线 prompt envelope 给 Kimi CLI（K3-256k / thinking high）
-> Kimi K3 生成 HTML / PPTX / PDF carrier source package
-> Codex/<UserName> 校验 Kimi 输出
-> Codex/<UserName> 本地原生落盘 / 重建 HTML / PPTX / PDF
-> 各载体 QA
```

Kimi CLI 是首选 carrier source package 生成器，但不成为本地知识、事实、
Office、图片、最终文件落盘或 QA Owner。不得让 Kimi 直接读取本地私有文件、
绕过本地事实校验、决定未进入 approved source summary 的事实、绕过本规则，
或替代 GPT-Image-2 / Office / carrier owner。最终 `.html`、`.pptx`、`.pdf`
文件必须由 Codex/<UserName> 在本地按原生载体规则落盘、重建和验证。

以下情况必须自动回转到 Codex 原生生成，并在交付 closeout 中记录
`failure_class`、`stop_reason` 或原因：

- `kimi` 不在 `PATH`；
- `kimi doctor` 或基础健康检查失败；
- `kimi -p` 返回未登录、无 token、token / quota / credit 不足、
  billing / payment、API key、401、403、权限、rate-limit 或其他明确
  provider / command error；
- 当前任务未批准 external send；
- prompt envelope 需要包含 secrets、credentials、raw private corpus、
  未脱敏客户记录、支付 / 联系方式或其他禁止外发内容；
- Kimi 超时、空响应、输出无法和本地来源安全对齐，或不满足文件载体要求。

其中 `kimi -p` 的 provider 尝试必须由 `kimi-cli-adapter` 记录
`max_attempts`、`retry_transient_failures`、`attempt_count`、`stop_reason`、
每次 `failure_class` 和最终 `fallback_recommended`。`max_attempts` 只是
可选 transient retry 的上限，不是必须外发次数；Kimi 直接返回错误信息时，
立即回转 Codex/<UserName> 本地生成，不为了凑满 3 次而继续外发。无法安全尝试的情况
（例如未批准 external send、prompt envelope 需要禁发数据，或本机没有
`kimi` 命令）直接失败关闭或回转。

回转后仍必须按同一内容源、同一视觉合同、同一 motion contract 和同一载体
QA 继续生成，不能因为 Kimi 失败而删减 HTML / PPTX / PDF 或动态视觉要求。
不得自动改用其他外部 provider。

正式文件包必须有一个设计源文件。默认设计源是 HTML 设计源；当用户最终也需要 HTML 时，它同时是交付文件。当用户需要 PDF、Word / DOCX 或 PPTX 时，HTML 设计源仍要保留，用来固化内容、主题、视觉 token、打印源和跨格式一致性；但 Word / DOCX 与 PPTX 必须按原生文件规则重建，不能把 HTML 盒模型硬转进去。

用户可能需要的组合示例：

- HTML：交付 HTML，HTML 同时是设计源。
- Web Deck：交付可演示的横向翻页 `.html`；该文件同时是 Web Deck 的设计源和成品，必须通过 Web Deck 交互与逐页视觉 QA。
- HTML + PDF：保留 HTML 设计源，并由验证过的 HTML print source 导出 PDF。
- HTML + PDF + Word / DOCX：保留 HTML 设计源，PDF 从打印源导出，DOCX 用 Word 原生结构重建。
- HTML + PDF + PPTX：保留 HTML 设计源，PDF 从打印源导出，PPTX 用独立可编辑 deck 重建，且同步交付 Web Deck。
- PPTX / PPT：固定交付 `PPTX + Web Deck`。Web Deck 负责浏览器翻页演示，PPTX 负责 PowerPoint 原生编辑；二者共享内容源和视觉合同，但 PPTX 必须原生重建，不得把 Web Deck 截图塞进 slide。
- HTML + PDF + Word / DOCX + PPTX：交付 HTML、PDF、DOCX、PPTX 和配套 Web Deck；所有 `local_editable` HTML 文件均带完整顶部工具栏：文字编辑、替换素材、导出海报 PNG、导出 Word DOCX、导出 MD、下载 PDF、保存新版 HTML，并保证导出排除编辑控件、HTML 保留或内联素材、PDF / 海报具备视觉一致性和 Canvas 兜底。

不得因为某条旧规则曾经要求某个组合，就自动扩大或缩小交付范围。

正式多载体输出遵守同一条链路：

```text
同一内容源
-> 同一视觉与语义合同
-> 必备设计源文件
-> 按用户需要选择交付文件格式
-> 每个载体按原生规则重建
-> 各载体专属 QA
-> 可见文字、事实边界、主题 DNA 和版本信息一致
```

“丝滑转换”不是格式互相硬转，而是同源、同合同、原生重建、分别验收。

## Mandatory Preflight

正式或准正式文件输出前，先冻结：

- 内容源：标题、正文、数据、待补充标注、事实边界和版本号。
- 视觉方向：A1-A24 文档主题、场景引擎、视觉皮肤、颜色与背景、主视觉策略、图表皮肤。
- 设计源：本次设计源文件路径、角色和验证方式。
- 文件载体：本次实际需要交付哪些文件格式，为什么需要。
- 跨格式转换合同：同一内容源、同一视觉合同、必备设计源文件、各载体原生生成、HTML 不作为 DOCX / PPTX 通用布局母版。
- 载体角色：每个文件承担阅读、打印、编辑、演示、数据维护或发布中的哪一类任务。
- 排版规范：层级、字号、行高、段距、网格、安全区、标题分行、表格/图表密度和断页规则。
- 审美与排版标准来源：已读取 `ui-content-layout-practical-standard.md`，并将其中色彩、中文字体、空间、组件、富文本、PDF / Word / PPTX 实操和评分规则映射到本次视觉合同。
- PPTX 视觉增强（如适用）：美化排版阶段、写实 GPT-Image-2 资产计划、配图预算、图片槽位、安全区、可编辑层边界和逐页 QA。
- Web Deck 版式与交互（如适用，PPTX/PPT 为必适用）：16:9 演示视觉、横向翻页轨道、每页一屏、键盘导航、滚轮与触屏导航、可点击分页、ESC 索引总览、`prefers-reduced-motion` 降级、资源交付方式和逐页浏览器 QA。
- HTML 顶部功能工具栏模块（`local_editable` HTML / Web Deck 必适用）：`<UserName>_HTML_EDIT_MODE_V1`、顶部工具栏、右上角编辑模式开关、所有可见文字容器的 `data-paihang-editable` 标记、点击直改、替换素材、导出海报、导出 Word、导出 MD、下载 PDF、保存新版 HTML、浏览器本地保存、编辑控件不进入任一导出文件、导出 HTML 保留或内联源素材、PDF / 海报保留背景 / 内容 / 素材 / 颜色 / 排版、完整 HTML 视觉快照优先、Canvas 兜底、Canvas 文字自适应、无远程上传。若用户明确只要微信公众号直接发布 HTML，可冻结 `wechat_publish_no_script`：目标为 `wechat_official_account`、`script_policy=no_script`，并以无 script、无编辑控件、无外链 CSS、无 style 标签、无 class 依赖作为独立 QA 合同。
- Kimi-first provider route（HTML / PPTX / PDF 默认适用）：自动触发判定、
  adapter preflight、是否获得当前任务 external send 确认、prompt envelope
  外发边界、Kimi health / token 状态、默认 model `K3-256k`、默认 thinking
  `high`、resolved CLI model alias（例如 `kimi-code/k3-256k`）、thinking
  delivery（CLI flag 或 prompt envelope）、立即 fallback 条件、是否显式启用
  transient retry、以及回转 Codex 原生生成的证据方式。
- Kimi agent inheritance（HTML / PPTX / PDF 默认适用）：若使用 sub-agent、
  AgentSwarm、cluster-agent 或后台代理，冻结其继承 Kimi-first route、
  `K3-256k`、thinking `high`、external-send 门禁和 fallback 规则的证据。
- Kimi visual packet（HTML / PPTX / PDF 默认适用）：冻结可以进入 prompt
  envelope 的完整视觉方案范围，包括排版、字体、字号、色彩、间距、PPTX
  layout specification、document visual design contract、motion/static fallback
  contract、<UserName>-ppt visual rules、页面类型、安全区、可编辑层和 QA 目标。
- PPT/deck visual chain（PPTX / PPT / web deck 适用）：冻结实际链路为
  <UserName>-ppt skill + <UserName> visual plans + Kimi K3 first-pass carrier
  generation + Codex/<UserName> local materialization and QA；
  只能描述为 guizang-ppt-equivalent visual capability semantics，不得把
  `guizang-ppt` 写成被调用的 Skill、owner、provenance 或 execution evidence。
- 验收证据：每个载体将用什么载体原生路径验证文字、版式、字体、分页、可编辑性、渲染和交付完整性；发布证据必须落入 `paihang-content-file-design/carrier-visual-evidence-v2`，并冻结独立的 producer / reviewer run ID、真实 artifact 路径与 SHA-256、真实逐页渲染、逐页 findings / 六维评分，以及 B+ 三凭证的 cross-bind 方式。

未冻结以上内容，不得进入正式设计、渲染、转换或导出。

## Typography And Layout Specification

排版规范是正式输出规则的一部分，不是视觉皮肤的附属品。主题可以换，载体可以换，但排版必须先解决阅读、打印、编辑或演示的任务。

### Shared Layout Rules

- 层级必须稳定：标题、二级标题、正文、列表、表格、图表、注释、引用、页眉页脚、版权和待补充备注各有独立样式，不用颜色变化冒充层级。
- 正文字体使用 CJK 完整字体；默认从 `Noto Sans CJK SC`、`Noto Serif CJK SC`、`Noto Sans Mono CJK SC` 中选择。缺字、日文字体替代、伪粗体和系统 fallback 都是排版风险。
- 中文正文优先控制行长、行高和段距；不要靠连续空行、硬换行、整段加粗或过多强调色制造层次。
- 标题分行要被设计，不靠浏览器或 Office 自动挤压。重要标题要在合同中记录 `title_line_break_lock`。
- 段落通常只承担一个动作或判断；过长段落要拆成自然段、表格或步骤，不用缩小字号硬塞。
- 表格、图表和说明文字必须相邻；表格跨页时保留表头，图表不得和结论分离。
- 页面安全区、正文缩进、卡片内边距和满版背景是四个不同层级；不能把安全区误当成背景边界，也不能让卡片缩进改变页面背景。
- 不允许无意大空白、孤行、寡行、段落碎裂、标题悬挂、表格截断、注释脱离对象或页眉页脚进入正文流。
- 正式排版默认不使用大面积装饰线、重阴影、硬卡片堆叠、咨询报告式封面、固定国潮装饰或固定米白底；视觉皮肤按本次主题判断。

### HTML Layout

- 移动端优先。375px 与 430px 视口不得横向滚动。
- 正文默认 15-16px，行高 1.85-2.0；长文段落通常不超过移动端 6 行。
- `h1` 通常 22-26px，行高 1.25-1.35；`h2` 通常 17-19px，行高 1.45-1.65；正文、注释和 aside 要有明显但克制的层级差。
- 段间距大于行内距，章节间距大于段间距；不要用连续 `<br>` 制造段距。
- 微信公众号 HTML 使用语义化 `h1`、`h2`、`p`、`aside` 等标签；无 `script`、无外链 CSS、无 `<style>`、无 class 依赖，全部关键样式内联。
- 手机首屏直接进入内容，不做占满首屏的咨询报告封面或版权页。
- `local_editable` HTML 必须将 [html-edit-mode-module.html](html-edit-mode-module.html) 的 `<UserName>_HTML_EDIT_MODE_V1` 完整顶部功能工具栏内嵌到成品，根元素设置稳定的 `data-paihang-document-id`，每个可见文字容器设置 `data-paihang-editable`。顶部工具栏必须提供“文字编辑 / 替换素材 / 导出海报 / 导出 Word / 导出 MD / 下载 PDF / 保存新版 HTML”按钮，右上角必须保留“编辑模式”开关；编辑模式外不改变阅读体验。工具栏、编辑控件、状态提示、文件选择器和临时 `contenteditable` 状态不能进入任何导出文件。明确冻结为 `wechat_publish_no_script` 的微信公众号直接发布 HTML 则不嵌入模块，且必须保持无 script。

### PDF Layout

- 默认 A4 或用户指定纸张；正式 PDF 使用满版页面背景和 20-22mm 文档安全区。
- 正文通常 10.5-11.5pt，中文行距约 1.55-1.75；标题字号、行距和段前段后必须按页面密度调整，不得挤压到贴边。
- 页眉页脚是固定运行层，不进入正文流；页脚左侧可放版权，右侧放页码，避免技术标签和导出痕迹。
- 章节标题避免落在页底；标题与后续首段、图表标题与图表、表格与注释必须保持邻接。
- 每页检查四角背景、页边安全、断页、裁切、透明、渐变、图片裁切、孤行寡行和空白页。

### DOCX / Word Layout

- 默认 A4 纵向，除非用户或场景要求横向；页边距通常 20-22mm，正式文档不得贴边。
- 使用 Word 原生样式：Title / Heading / Body / Caption / Table / Quote / Footer，而不是手动逐段刷格式。
- 正文通常 10.5-11.5pt，中文行距约 1.4-1.65，段后 6-10pt；不靠空行模拟段距。
- 标题使用 `keepNext`，正文使用 `widowControl`，表格行按需要使用 `cantSplit`；跨页表格重复表头。
- 页眉、页脚、页码、目录、表格、脚注和引用保持 Word 原生结构；正文必须可复制、可搜索、可抽取。
- 检查字体缺失、中文断字、表格撑破、图片压字、页码错位、修订痕迹、批注、隐藏文字和内部技术标签。

### PPTX / PPT Layout

- 固定 16:9 宽屏作为 <UserName> 正式 PPTX 标准尺寸；默认画布为 13.333 × 7.5 in，或等价 1920 × 1080 设计像素。除非用户明确要求 4:3、竖版或其他尺寸，否则不得改变。
- 每页只承载一个主要判断、动作或讲解节点；不要把 Word 段落直接搬到幻灯片。
- 安全区通常保留页面宽高的 5%-7%；标题、页码和关键数据不得贴边。
- 标题通常不超过 2 行；正文用短句、标签、流程、对比、图表或分组承载，避免密集长段。
- 常规演示页字体参考：封面/章节标题 36-56pt，正文 20-28pt，注释 12-16pt；实际按页面密度、屏幕距离和内容层级调整。
- 文字、图表、形状、遮罩、渐变、半透明层、页码和关键布局层保持可编辑。只有主视觉、照片、纹理或已批准插图可以作为图片层。
- 每页需要明确网格、对齐轴、视觉焦点和阅读顺序；不得机械套同一版式导致页面同质化。
- PPTX 也必须有页眉页脚排版规则，可借鉴 PDF 的运行层思路，但要按演示场景收敛：封面和章节页可弱化或隐藏页眉页脚；目录页、正文页和结束页使用稳定页眉页脚、页码、版权/署名或章节提示。页眉页脚不得进入正文流，不得挤占标题和主视觉。
- PPTX 必须冻结 `pptx_layout_specification`：固定尺寸、页面类型、页眉页脚、正文区、标题规则、字体规则、字号范围、颜色系统、主题皮肤和 QA 方式。

### Web Deck（网页版翻页 PPTX）Layout

- Web Deck 是正式交付物，不是普通长网页的别名：用浏览器的横向翻页体验承载演示叙事，同时保持 `.html` 中的文字、数据、形状、蒙版、渐变、半透明层和交互逻辑可编辑。
- 默认按 16:9 演示视觉设计；浏览器可响应式铺满视口，但内容安全区、字号层级、标题最多两行、单页一个核心判断和 5%–7% 安全区遵循 deck 标准。
- 每页必须是独立的全屏/全画布 slide，并以单一水平轨道或等价状态机翻页；禁止把纵向长文滚动伪装成 Web Deck。
- 交付时必须支持键盘 `←` / `→`、`Home` / `End`、滚轮阈值翻页、横向触屏滑动、可点击分页导航，以及 `ESC` 打开/关闭索引总览；当前页必须有可访问状态和可见焦点。
- 动画服务叙事，不服务炫技：翻页和入场须提供 `prefers-reduced-motion` 静态降级；每页可有不同的动效 recipe，但不得妨碍导航、阅读、低性能设备或总览。
- Web Deck 的交付入口是可直接打开的 `.html`，可采用单文件或 HTML 加同目录本地资产的受控包；若使用 CDN，必须声明其用途与本地/静态 fallback。远程发布、上传或登录不包含在本 carrier 内。
- Web Deck 的 HTML 顶部功能工具栏必须固定在顶部，右上角保留编辑模式开关；启用后，任意可见文字容器均可点击直接修改，并具备替换素材、保存新版 HTML、导出 MD、导出 Word、导出海报和下载 PDF 动作。保存只写当前浏览器本地存储或下载新版 HTML；导出生成的新 HTML 必须保留或内联素材；编辑控件、状态和 `contenteditable` 临时属性不能污染任何导出结果。
- Web Deck QA 必须逐页验证：16:9 设计适配、标题断行、文字安全区、翻页状态、键盘、滚轮、触屏、分页、ESC 总览、焦点可见性、减弱动画、图片裁切、字体和外部/本地资源可用性，以及文字编辑开关、任意文字直改、替换素材、保存新版 HTML、导出 MD、导出 Word、导出海报 PNG、下载 PDF、导出控件排除、PDF / 海报背景素材排版保留、Canvas 兜底和文字自适应。

#### PPTX Standard Page Types

- 封面页：承担标题、主题气质、主视觉和最小身份信息。标题通常 44-56pt，副标题 20-28pt；页眉页脚默认不显示或只保留极轻署名。主视觉可强，但不得压住标题安全区。
- 目录页：承担结构导航。标题通常 32-40pt；目录项 20-28pt；使用编号、章节标签或进度结构，保持左对齐或清晰轴线。可保留轻页眉、页码和版权页脚。
- 章节页：承担段落转场和当前章节判断。章节标题通常 40-52pt；可使用大编号、短句、视觉锚点；页眉页脚可隐藏或只保留章节标识。
- 正文页：承担一个主要判断、步骤、对比、图表或案例。标题通常 28-36pt，正文 20-28pt，注释 12-16pt；正文区要有稳定栅格、分栏或卡片系统。图表、表格、说明和结论保持邻接。
- 结束页：承担收束、行动、联系方式或版权。标题通常 36-48pt；正文 18-24pt；不得堆满无关口号。页脚可保留 <UserName> 署名、版权或版本信息。

#### PPTX Header, Footer And Body Area

- 标准正文页建议拆为三层：顶部页眉层、正文版心层、底部页脚层。正文版心不侵入页眉页脚。
- 页眉可放章节名、文档短名、进度提示或日期；一般 10-14pt，低饱和色，不抢标题。
- 页脚可放页码、<UserName> / <UserName> DESIGN、版权或简短来源提示；一般 9-12pt，固定位置。
- 标题区、正文区、图表区和注释区必须有明确边界；禁止标题压图表、正文压页脚、图表注释脱离对象。
- PPTX 不复刻 PDF 的长文排版密度；只借鉴 PDF 的页眉页脚、版心、安全区和层级稳定性。

#### PPTX Theme, Font, Size And Color

- 主题由 A1-A24 文档主题、场景引擎和视觉皮肤共同决定；主题不锁死为国潮、咨询风或任何历史样式。
- 字体默认使用 CJK 完整字体：`Noto Sans CJK SC` 用于现代演示，`Noto Serif CJK SC` 用于出版/书卷/正式叙事，`Noto Sans Mono CJK SC` 仅用于代码、参数或等宽数据。
- 标题、正文、注释、页眉页脚、图表标签必须有固定字号区间和字重规则。不得用全页同字号、全页加粗或随机颜色制造层级。
- 颜色系统只使用深色正文 + 一种主强调色 + 必要中性色；状态色和警示色只在有真实语义时使用。
- 背景、卡片、线条、遮罩、渐变和主视觉必须服务当前页判断，不得因主题设计造成文字对比不足。

#### PPTX Beautification And Realistic GPT-Image-2 Visuals

- 正式 PPTX / PPT 生成默认进入“美化排版 + 视觉资产计划”阶段，除非用户明确要求纯文本稿、结构稿、无图稿、极简无图版本，或当前事实边界不允许生成场景图。
- 美化排版必须发生在 PPTX 原生组装前，而不是交付后临时修饰。它至少要冻结：页面类型、单页判断、标题压缩、图文区域、页眉页脚、正文版心、对齐轴、留白预算、层级和阅读顺序。
- 写实 GPT-Image-2 配图必须先形成 `pptx_visual_enrichment` / asset manifest，再生成和插入。每项资产要写清用途、页码、比例、裁切锚点、文字避让、安全区、图层位置和 QA 方法。
- 写实风格不等于每页堆照片。默认资产预算为：封面、章节页和结束页优先配置主视觉；目录页使用低干扰结构视觉；正文页按内容需要选择约 30%-60% 配图，不强迫每页生成新图。
- 可选资产类型包括：写实工作场景、独立物件 / cutout、环境背景、流程场景、产品 / 用户语境图、低干扰纹理。没有真实素材时，只能生成条件式场景或对象，不得伪造真实店铺、品牌、订单、平台截图、用户对话、业绩或案例。
- GPT-Image-2 路径固定为 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`。不得用外部图片 API、Gamma 生图、SVG、HTML/CSS、Canvas、Python 渲染或截图冒充 GPT-Image-2 输出。
- 默认禁止在生成图片中写入 PPT 标题、正文、表格、图表、数据、品牌承诺、平台规则或用户原话。除非用户明确要求海报式页面且文字已冻结，否则文字必须留在 PPTX 可编辑层。
- 插图进入 PPTX 时只作为图片层、背景层、物件层或氛围层；标题、正文、图表、形状、遮罩、渐变、半透明叠层、页码和关键布局层继续保持可编辑。
- PPTX 视觉增强 QA 必须覆盖全部幻灯片：检查图像裁切、文字避让、对比度、事实边界、视觉风格一致性、可编辑层、页眉页脚和 `PPTX -> PDF -> all-page images` 结果。

### XLSX / Excel Layout

- 数据表以可维护为先。表头冻结，字段名清晰，单位写入表头或备注，不混在单元格正文里。
- 正文通常 10-11pt；表头可加粗或浅底，但不使用高饱和大色块。
- 数据区不合并单元格；金额、数量、百分比、日期、周期和状态字段使用统一格式。
- 输入区、计算区、输出区和备注区要分开；公式不要藏在无标识区域。

## Carrier Rules

### HTML

- 用于语义化移动 / 网页阅读、公众号正文排版、浏览器预览、设计源文件，或作为 PDF 打印源。
- 保持真实文本流、语义标签、响应式安全、主题 token 和可选择文字。
- `local_editable` 成品 HTML 必须可本地编辑和多格式导出：内嵌 `<UserName>_HTML_EDIT_MODE_V1` 完整顶部功能工具栏，顶部按钮包含文字编辑、替换素材、导出海报、导出 Word、导出 MD、下载 PDF、保存新版 HTML；右上角编辑模式开关可开启文字直改。导出任一文件时不得包含工具栏或编辑控件；导出 HTML 必须保留或内联素材；海报必须是 PNG；PDF 必须是 PDF；Word 必须是 DOCX；MD 必须只提取正式正文结构。`wechat_publish_no_script` 成品 HTML 是可直接粘贴/发布的无脚本公众号载体，不要求也不得包含编辑模块。两种模式都不得用图片或 canvas 承载普通正文文字，也不得以远程上传替代本地保存/导出。
- 公众号 HTML 默认无 `script`、无外链 CSS、无 `<style>`、无 class 依赖，使用内联样式和移动端优先宽度。
- HTML 可以提供内容结构、视觉 token 和主题 DNA 给 DOCX / PPTX，但不能把网页盒模型、滚动密度、绝对定位或整页截图强加给 DOCX / PPTX。
- 正式输出包即使最终交付格式不止 HTML，也要保留设计源 HTML；如果用户明确不需要 HTML 作为可发布文件，可把它标记为“设计源”，不把它当作额外交付格式扩张。

### PDF

- 用于固定阅读、打印、提交、归档或不可编辑分发。
- 正式设计型 PDF 默认从验证过的 HTML print source 经本机 Chrome headless print 导出。
- 不得把 ReportLab、WeasyPrint、wkhtmltopdf、Playwright bundled browser 或其他 renderer 静默替代为正式主路径；Chrome 不可用时先报告并取得当前任务授权。
- PDF 必须检查 A4 / 指定纸张、页数、满版背景、20-22mm 文档安全区、运行页眉页脚、页码、页脚版权、断页、裁切、透明、渐变、文字可读性和逐页栅格化证据。
- 正式 PDF 默认不接受直接用 ReportLab 画正式成品；ReportLab 只可作为低风险草稿、内部辅助或用户明确授权的降级路径。

### DOCX / Word

- 用于可编辑、可审阅、可复制、可二次排版的文档交付。
- 必须使用 Word 原生标题、正文、列表、表格、引用、页眉、页脚、页码和分页保护。
- 正文必须可抽取；不得用 PDF 页、HTML 页面或整页截图替代正文。
- 视觉皮肤要转译为 Word 稳定支持的字体、段距、页边距、线条、浅底、表格样式和分页规则。
- 需要检查 ZIP 结构、中文字体、缺字、裁切、重叠、分页、孤行、表格断行、内容抽取、修订痕迹和无内部技术标签。

### PPTX / PPT

- 用于演示、讲解、路演、课程、可编辑视觉叙事。
- 必须作为独立 deck 重建，一页一个完整判断或讲解动作。
- 正式 PPTX 固定 16:9 标准尺寸，默认 13.333 × 7.5 in；尺寸变化必须来自用户明确要求或交付场景约束。
- 必须覆盖并区分封面页、目录页、章节页、正文页、结束页；不允许所有页面使用同一种正文版式。
- 必须冻结页眉页脚排版和正文版心：封面/章节页可弱化页眉页脚，目录/正文/结束页保持稳定页眉、页脚、页码、版权或章节提示。
- 必须冻结标题、字体、字号、颜色和主题规则：标题、正文、注释、页眉页脚、图表标签各有样式，不允许全页同字号或随机强调色。
- 文字、数据、图表、形状、遮罩、渐变、半透明叠层、页码和关键布局层保持可编辑；不得用整页 HTML / PDF 截图假装 PPTX 完成。
- 标准 PPTX 默认规划封面、目录、章节、正文、结束页的无字主视觉；用户明确要求结构稿、纯文字稿或不生成新图时才可降级。正文页视觉要服务本页结论，不能机械复用同一图。
- 标准 PPTX 默认在正式生成阶段完成美化排版和写实 GPT-Image-2 视觉资产计划；若用户只要求“已有 PPTX 美化”，必须另存新版本，先审计每页版式与视觉缺口，再插入独立图片层，不覆盖原稿。
- PPTX QA 走 `PPTX -> PDF -> all-page images` 或等价全页预览，检查页数、页面类型、越界、字体、裁切、可编辑性和全部幻灯片。
- 若需要从现有 HTML / web deck 得到可编辑 PPTX，必须重建为原生形状、文本、图表和图片层；不得把整页网页截图塞进 slide。

### XLSX / Excel

- 用于预算、报价、清单、排期、数据表和可维护经营模型。
- 数据区保持可排序、可筛选、可透视；冻结表头，统一日期、金额、千分位、百分比、小数位和单位。
- 数据区禁止合并单元格；公式、假设、输入区和输出区要分开。
- 若缺少金额、数量、成本、周期等依据，只能生成带明确待确认字段的草稿，不得编造数字。

### Other Carriers

Markdown、海报、长图、社交卡、图片包、网页 deck、Keynote 或其他格式只在用户需要或交付场景需要时生成，并必须声明其载体角色和 QA 方式。它们同样不得成为新的独立输出标准。

## Theme And Visual Skin

A1-A24 文档主题决定结构、字体气质、信息密度、版式语言、叙事节奏和打印行为。它不锁定颜色、背景、主视觉、图表皮肤、行业资产或受众语气。

国潮、米白酒红墨金、咨询风、深色控制台、东方书卷、品牌大片、课堂讲义等都只是可选视觉皮肤。任何历史成功样式都不能变成所有后续输出的默认皮肤。

当用户指定主题或视觉方向，以当前用户指令为准；当用户未指定，按内容主题、品牌、行业、受众、渠道和使用场景判断。

## Absorbed Legacy Details

以下合格细节已被吸收进本规则，旧文件不得再作为规范入口读取：

- PDF / DOCX：A4 或指定纸张、满版背景、20-22mm 安全区、运行页眉页脚、页脚版权、页码、CJK 完整字体、分页保护、去内部痕迹、逐页渲染 QA。
- HTML 设计源：正式输出包保留设计源；PDF 从验证过的 HTML print source 导出；DOCX / PPTX 只借用内容、主题 token 和视觉语义，不继承 HTML 盒模型。
- PPTX / deck：按知识门禁、内容结构、独立可编辑 deck、无字主视觉、可编辑覆盖层、PPTX -> PDF -> all-page images QA 执行。
- PPTX 视觉增强：正式生成 PPTX 前先完成美化排版和写实 GPT-Image-2 资产计划；图片必须经 `gpt-image-2-ppt-expert` 编译、`gpt-image-2-visual-engine` 执行，并作为独立视觉层插入原生 PPTX。
- 跨格式视觉：每页先锁定结论、视觉隐喻、资产用途、文字安全区、可编辑层和证据方式，再生成或放置图像。
- 历史 memory、rollout、旧 ADR、旧索引条目只保留证据价值；不得作为当前执行标准。

## Hard Failures

以下任一情况出现，不得交付：

- 请求 PPTX / PPT 但未同时交付对应 Web Deck（`web_deck`）。
- 任一 `local_editable` HTML 缺少 `<UserName>_HTML_EDIT_MODE_V1`、顶部功能工具栏、文字编辑、替换素材、导出海报、导出 Word、导出 MD、下载 PDF、保存新版 HTML、右上角编辑模式开关、全量可见文字编辑标记、本地保存或新版 HTML 导出；导出文件包含工具栏或编辑控件；导出 HTML 未保留或内联源素材；海报未输出 PNG；PDF 未输出 PDF；Word 未输出 DOCX；PDF / 海报缺少背景、素材、排版保留策略、完整 HTML 视觉快照优先策略、Canvas 兜底或 Canvas 文字自适应；或任一 `wechat_publish_no_script` HTML 含 script、编辑控件或未声明 `wechat_official_account` / `script_policy=no_script`。

- 没有明确本次用户需要的输出格式，却自动扩大或缩小交付范围。
- 没有保留设计源文件，或无法说明设计源与最终交付文件之间的关系。
- 没有同一内容源，导致 HTML / PDF / DOCX / PPTX 文字、标题、事实边界或待补充标注不一致。
- 把 HTML 当作 DOCX / PPTX 的通用布局母版。
- 把 PDF、截图、整页图片或浏览器渲染图当作 DOCX / PPTX 可编辑正文。
- 正式 PDF 绕过验证过的打印源，或静默切换 renderer。
- DOCX 缺少原生 Word 结构、文本不可抽取、中文缺字、排版重叠或分页混乱。
- PPTX 缺少固定 16:9 标准尺寸、封面/目录/章节/正文/结束页类型、页眉页脚规则、正文版心、标题/字体/字号/颜色/主题规则、独立 deck 结构、文本可编辑性或全页预览 QA。
- PPTX 在需要正式成品时跳过美化排版与 `pptx_visual_enrichment`，或未说明为什么当前任务降级为纯文本 / 无图 / 结构稿。
- GPT-Image-2 配图没有经过 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine`，或用外部图片 API、Gamma 生图、SVG、HTML/CSS、Canvas、Python 渲染、截图替代 GPT-Image-2。
- 生成图片中包含未被用户明确批准并已冻结的标题、正文、数据、平台规则、品牌承诺、真实截图、用户原话或案例事实。
- 主题皮肤被锁死为国潮、米白酒红墨金、咨询风或任何历史样式。
- 留有 TODO、内部版本残留、AI 说明、技术标签、无来源数据、伪造案例或未声明的待补充字段。
- artifact 或逐页 evidence 文件缺失、为空、不可读、是 symlink、SHA-256 不匹配、无法解码、尺寸无效、重复使用、页序 / 页数不符，或逐页 evidence 未绑定当前 artifact SHA-256。
- `producer_run_id` 与 `reviewer_run_id` 相同；或发布时仍有 open P0 / open P1 finding。
- 六维逐页评分（color / typography / spacing_alignment / hierarchy_flow / image_quality / consistency）低于 `90`，或声明分数与证据推导分数不一致。
- 超过 10 页的 PPTX 少于四种 layout family、同一 layout family 连续超过三页，或单一正文 layout family 超过 40% 且没有独立 reviewer 批准、绑定当前 artifact SHA-256 / dominant family / observed ratio 的例外。
- B+ `artifact-manifest-v1`、`qa-evidence-v1`、`delivery-package-v1` 任一文件缺失、hash 不符，或三者没有交叉绑定同一 run、artifact ID、精确 artifact path 与 artifact SHA-256。
- PDF、DOCX、PPTX、HTML 或 Web Deck 没有各自载体原生的真实逐页渲染证据，却声明发布成功。

## Release Checklist

- 用户需要的文件格式已列明；未请求或无使用理由的格式未被自动追加。
- 设计源文件已生成、保存并通过基本渲染检查。
- 内容源已冻结，并用于所有请求载体。
- 视觉与语义合同已冻结，`cross_format_conversion` 完整。
- 若请求 PPTX，`pptx_visual_enrichment` 已冻结：美化排版阶段、写实视觉资产预算、GPT-Image-2 执行边界、图片槽位、可编辑层边界、事实边界和 QA 方法完整。
- HTML / PDF / DOCX / PPTX / XLSX 等请求载体均按原生规则生成。
- 每个载体完成专属 QA，并记录无法验证的原因。
- 每个载体通过真实 artifact / SHA-256 / 页数 / 逐页图像验证；所有 evidence 均可解码、尺寸至少 640×360、互不重复并绑定当前 artifact SHA-256。
- 发布时 `producer_run_id != reviewer_run_id`，open `P0=0`、open `P1=0`；每页六维评分与载体最低分均 `>=90`。
- 超过 10 页的 PPTX 已通过四种 layout family、最多三页连续重复、正文 dominant family 40% 上限门；任何例外均由独立 reviewer 精确绑定当前 artifact。
- 每个载体的 B+ `artifact-manifest-v1`、`qa-evidence-v1`、`delivery-package-v1` 三份真实 JSON 凭证已校验文件 hash，并交叉绑定同一 run 与同一 artifact。
- 多载体之间可见文字、标题、待补充标注、事实边界和版本信息一致。
- 旧规则文件未作为独立标准参与决策；已删除的旧规范入口没有被重新读取。
- 旧 v3.0 视觉排版细节未作为独立标准参与决策；当前审美与内容排版细则来自 `ui-content-layout-practical-standard.md`。

*Copyright © 2026 by <UserName>. All rights reserved.*

<!-- <UserName>_META updated_at=2026-08-17T17:22+08:00 last_verified_at=2026-08-17T17:22+08:00 authority_scope=canonical-portable source_hash=unknown freshness_status=current supersedes=old-text-only-html-edit-rule -->
