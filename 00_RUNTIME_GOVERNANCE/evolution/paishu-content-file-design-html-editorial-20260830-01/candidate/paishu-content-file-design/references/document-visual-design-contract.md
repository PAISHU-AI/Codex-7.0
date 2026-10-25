# 文档视觉设计合同

## Read When

在实现或重做正式、准正式的 HTML、Web Deck、PDF、DOCX、PPTX 之前读取。该合同把视觉判断、逐页结构、载体映射和成品 QA 冻结为一个不可跳过的执行门。

## Owner Boundary

- 唯一 Skill Owner：`paishu-content-file-design`。
- 设计能力只提供视觉方向、版式系统和 QA 支持，不创建泛 UI Skill，不替代文件输出标准。
- HTML、PDF、DOCX、PPTX 工具是载体实现层，不能反向改写主题、视觉合同或 Owner 边界。

## Contract Schema

冻结包使用：

```text
paishu-content-file-design/document-visual-design-contract-v1
```

发布证据包使用：

```text
paishu-content-file-design/carrier-visual-evidence-v2
```

设计冻结包不伪造尚未产生的结果；发布证据包必须读取真实普通 artifact、现场计算 SHA-256、核对真实载体页数、读取并解码每页渲染图，并通过独立 producer / reviewer、P0/P1、六维评分、PPTX 布局重复门及 B+ 三凭证 cross-bind 后才允许通过。

在视觉方向冻结、页面合同完成、载体映射完成之前，不得开始正式设计、渲染或导出。冻结后若主题、内容结构、目标载体、页数、标题、视觉资产或安全区发生实质变化，必须重新冻结并重新验证。

## 1. Final Output Rule Authority

正式或准正式文件输出的唯一入口是：

```text
references/final-output-rule.md
```

旧的 HTML 设计源规则、PDF / Word 默认排版规则、PPTX 创作钩子、跨格式视觉方法论和历史记忆中的格式规则已经吸收到最终输出规则。旧规则文件不再作为可读取规范入口保留；历史证据只能用于追溯，不能用于执行。

当前视觉与内容排版细则由 `references/ui-content-layout-practical-standard.md` 承载，`references/design-spec.md` 只作为 v4.0 索引与冲突裁决层。合同中的排版规范必须说明本次如何采用新手册的色彩、字体、空间、组件、富文本、Office 实操、P0/P1/P2 问题分级和评分表；旧 v3.0 视觉排版细节不得作为独立标准保留。

合同中的 `cross_format_conversion` 必须证明：

- `single_authoritative_output_rule: true`：本次输出只服从最终输出规则。
- `legacy_rules_absorbed: true`：旧 HTML / PDF / DOCX / PPTX 规则的有效细节已吸收进最终规则。
- `legacy_rules_non_authoritative: true`：旧规则不再拥有独立决策权。
- `legacy_rule_files_removed: true`：旧规范文件已从当前执行路径删除，不能再被读取为规则。
- `design_source_required: true`：本次正式文件包保留设计源文件。
- `output_formats_by_user_need: true`：输出哪些交付文件格式由用户需要决定，不自动扩大为固定四件套或历史组合，也不误解为只能输出单一格式。
- `no_parallel_format_standards: true`：任何主题、模板、hook、工具链或 exporter 都不能成为第二套文件输出标准。

## 2. Visual Direction Freeze

必须冻结并记录：

- `theme`：A1-A24 文档主题。
- `scenario_engine`：场景引擎。
- `visual_skin`：视觉皮肤。
- `colors_background`：颜色与背景策略。
- `main_visual_strategy`：主视觉策略。
- `chart_skin`：图表皮肤。
- `design_source`：本次设计源文件路径、角色和验证方式。
- `carriers`：本次请求交付的 HTML / Web Deck / PDF / DOCX / PPTX 载体。
- `kimi_provider_visual_packet`：当 HTML / PPTX / PDF 走 Kimi-first carrier
  generation 时，记录 Kimi 可以通过 prompt envelope 读取并用于第一轮 carrier
  source package 的完整视觉方案范围：
  排版、字体族、字号、色彩、间距 / 网格、PPTX layout specification、本合同、
  motion/static fallback、PAISHU-ppt visual rules、页面类型、安全区、可编辑层
  和 QA 目标。
- `ppt_deck_visual_chain`：当 PPTX / PPT / Web Deck（网页版翻页 PPTX）适用时，记录实际视觉执行
  链为 PAISHU-ppt skill + PAISHU visual plans + Kimi K3 first-pass carrier
  generation + Codex/PAISHU local materialization and QA。Web Deck 是独立 carrier（`web_deck`），不是普通 HTML 或原生 PPTX 的别名。只能把能力描述为
  guizang-ppt-equivalent visual capability semantics；不得记录为 `guizang-ppt`
  被调用、成为 owner、provenance 或 execution evidence。

主题决定结构、字体气质、信息密度、版式语言、叙事节奏和打印行为；颜色只是视觉皮肤的一部分。多主题交付必须证明页面原型、版式系统、密度、视觉隐喻或叙事节奏存在结构差异，不能只换色。

## 3. Cross-Format Conversion Contract

正式或准正式 HTML / Web Deck / PDF / DOCX / PPTX 交付必须冻结 `cross_format_conversion`。丝滑转换的定义不是把一个格式粗暴转成另一个格式，而是：

```text
同一内容源
-> 同一视觉与语义合同
-> 必备设计源文件
-> 每个载体按原生规则重建
-> 可见文字、事实边界、主题 DNA 一致
-> HTML / Web Deck / PDF / DOCX / PPTX 各自通过专属 QA
```

必填字段：

- `single_authoritative_output_rule: true`：只使用 `references/final-output-rule.md` 作为唯一文件输出规则入口。
- `legacy_rules_absorbed: true`：旧 PDF / Word、HTML 设计源、PPTX hook 和跨格式视觉规则的有效要求已经吸收。
- `legacy_rules_non_authoritative: true`：旧规则只保留历史证据价值，不再作为独立标准。
- `legacy_rule_files_removed: true`：旧规范文件已从当前执行路径删除，不能再被读取为规则。
- `design_source_required: true`：正式文件包保留设计源文件；当 HTML 不是交付格式时，HTML 仍可作为设计源和生产证据存在。
- `output_formats_by_user_need: true`：本次交付文件格式按用户需要选择，不固定生成 HTML / PDF / DOCX / PPTX 全套，也不误解为只能输出单一格式。
- `no_parallel_format_standards: true`：不得保留另一套文件输出标准、主题默认或格式转换规则。
- `shared_content_source: true`：标题、正文、数据、待补充标注和事实边界来自同一内容源。
- `shared_visual_contract: true`：四种载体共享同一视觉方向、页面原型、标题锁、安全区、资产合同和 QA 目标。
- `design_source_artifact`：记录设计源路径、源文件角色、是否作为交付文件，以及基本渲染或打开检查。
- `native_carrier_generation: true`：每个载体都按自己的文件规则生成，不用低级截图或粘贴替代。
- `html_not_universal_layout_master: true`：HTML 可以是 PDF 打印源或移动阅读源，但不能反向支配 DOCX / PPTX 的原生版式。
- `pdf_from_validated_html_print_source: true`：正式 PDF 由已验证的 HTML 打印源经本机 Chrome headless print 导出，除非用户明确批准其他路径。
- `docx_native_word_structure: true`：DOCX 使用 Word 原生标题、正文、列表、表格、页眉页脚、页码和分页保护，不截图化正文。
- `pptx_independent_editable_deck: true`：PPTX 使用独立 deck 结构，一页一个完整判断，文字、数据、形状、遮罩、渐变、页码保持可编辑。
- `pptx_requires_web_deck: true`：任何 PPTX / PPT 请求的最终 carrier 集合均包含对应 `web_deck`；Web Deck 不是 PPTX 替代品，而是其必交付的浏览器演示副本。
- `web_deck_layout_specification`：当 Web Deck 被请求时，冻结 16:9 演示视觉、横向翻页轨道、每页一屏、键盘/滚轮/触屏/分页导航、ESC 索引总览、减弱动画、资源交付和逐页浏览器 QA。
- `html_edit_mode_specification`：独立内容型 `local_editable` HTML（含 Web Deck）冻结 `PAISHU_HTML_EDIT_MODE_V1` runtime revision 2、唯一右上角编辑开关、六动作工具栏、素材替换与恢复、真实 PNG/PDF/DOCX/MD 导出、保存可再次编辑的新 HTML、离线依赖内联、媒体与 Canvas 预算、失败重试和类型签名验证。普通 Web App、邮件、第三方页面和 CSP 禁脚本页面不自动注入。明确的微信公众号直接发布 HTML 可冻结为 `wechat_publish_no_script`，此时必须声明 `platform_target=wechat_official_account` 和 `script_policy=no_script`，并不得含编辑模块；Web Deck 不可使用该例外。
- `theme_skin_not_fixed_to_single_style: true`：主题不锁定为国潮、米白、咨询风或任何单一皮肤；视觉皮肤按主题、品牌、行业、受众和场景判断。
- `conversion_principle`：一句话写明本次转换原则，必须点明 HTML、DOCX、PPTX 的边界。
- `carrier_roles`：逐项说明本次 HTML / Web Deck / PDF / DOCX / PPTX 各自承担的阅读、浏览器演示、打印、编辑或讲解职责。

任一必填布尔项不是 `true`，或缺少 `conversion_principle` / `carrier_roles`，即设计门禁不通过。

### Web Deck Layout Specification

当 `carriers` 包含 `web_deck` 时，必须提供 `web_deck_layout_specification`：

- `design_aspect_ratio: "16:9"`：锁定演示视觉，不把普通响应式长页面误判为 Web Deck。
- `viewport_policy`：说明 16:9 视觉在浏览器视口中的自适应规则与内容安全区。
- `page_track_policy`：说明每页一屏的 horizontal swipe 轨道或等价状态机。
- `navigation_policy`：覆盖键盘、滚轮、横向触屏滑动和可点击分页。
- `overview_policy`：说明 ESC 如何打开/关闭索引总览并跳转页面。
- `motion_fallback_policy`：声明 `prefers-reduced-motion` 的静态降级。
- `asset_delivery_policy`：说明入口 HTML、同目录本地资源、任何 CDN 与 fallback。
- `qa_policy`：逐页检查标题锁、安全区、翻页状态、导航、资源、焦点和减弱动画。

### HTML Edit Mode Specification

所有正式 HTML 载体都必须声明 `html_edit_mode_specification` 或明确的静态/平台例外。独立内容型 `local_editable`（以及全部 Web Deck）必须提供：

- `enabled: true`：编辑模式不可作为可选增强省略。
- `module_marker: "PAISHU_HTML_EDIT_MODE_V1"`：成品 HTML 必须内嵌完整顶部功能工具栏模块。
- `runtime_revision: 2`：保留 V1 兼容标记，同时启用修正后的真实导出与单入口合同。
- `toolbar_buttons: ["替换素材","导出海报","导出 Word","导出 MD","下载 PDF","保存新版 HTML"]`：六个顶部动作缺一不可；文字编辑只由右上角唯一开关控制。
- `toggle_position: "top_right"`：右上角固定编辑模式开关。
- `editable_text_scope: "all_generated_visible_text"`：每个生成的可见文字容器带 `data-paishu-editable`，启用后点击即可编辑。
- `asset_replacement_policy`：替换素材按钮支持本地图片即时替换主图或指定素材；替换后的素材写入新版 HTML。
- `save_policy: "browser_local_storage"`：一键保存为当前浏览器的本地草稿；不上传内容。
- `export_policy: "download_new_html_with_assets"`：一键导出修改后的新版 HTML，保留原交互、再次编辑能力和图片 / 视频素材可显示性。
- `multi_export_policy`：导出 MD 只提取正式正文结构；导出 Word 生成 DOCX；导出海报生成 PNG；下载 PDF 生成 PDF；失败兜底不得改变文件类型。
- `export_exclusion_policy`：PNG、PDF、DOCX、MD 导出不得包含顶部工具栏、编辑开关、状态提示和文件选择器；保存新版 HTML 是明确例外，必须保留编辑器运行时和工具栏。
- `poster_pdf_visual_policy`：PDF 和海报尽量保留 HTML 背景、内容、素材、颜色和排版；html2canvas 仅按受支持 CSS 重建 DOM，不得宣称原生完整截图。
- `canvas_fallback_policy`：DOM 重建失败时，只对声明支持的结构化内容启用 Canvas 兜底；未知 CSS、跨域污染或超大页面可硬失败，不得伪造 PNG/PDF。
- `canvas_text_fit_policy`：Canvas 兜底文字必须自动换行、自动缩小字号、限制在容器内，超长时省略，禁止出框、重叠或遮挡。
- `document_identity_policy`：根元素提供稳定 `data-paishu-document-id`，以避免不同页面的本地草稿互相覆盖。
- `editor_chrome_exclusion_policy`：编辑控件、临时 `contenteditable` 状态不进入打印与任一导出文件。
- `offline_dependency_policy`：固定版本 vendor bytes 经过 SHA-256 与许可证验证后内联，只有这样才可声明单文件离线导出。
- `media_budget_policy`：同时绑定图片、视频、累计字节、像素面积与 Base64 膨胀预算；超限拒绝且不改变当前素材。
- `format_validation_policy`：下载前验证 PNG、PDF、DOCX 的真实签名与必需结构。
- `retry_policy`：失败显示原因与重试，禁止降级到另一文件类型。
- `editable_html_exception_policy`：保存新版 HTML 必须保留编辑器；它不是内容导出排除规则的对象。
- `qa_policy`：逐页验证顶部工具栏、右上角开关、任意文字直改、替换素材、保存、新版 HTML 下载、素材离线可见、MD、DOCX、PNG 海报、PDF、工具栏导出排除、PDF / 海报视觉一致性、Canvas 兜底和文字自适应。

模板为 `html-edit-mode-module.html`，完整单文件由 `scripts/build_html_editorial_delivery.mjs` 内联哈希验证的 vendor bytes 生成；详细边界见 `html-editable-delivery-contract.md`。模块仅在本地浏览器运行，不得以账号、上传或远程服务替代。

`wechat_publish_no_script` 只适用于明确请求的微信公众号直接发布 HTML，且必须提供：

- `html_delivery_mode: "wechat_publish_no_script"`；
- `platform_target: "wechat_official_account"`；
- `script_policy: "no_script"`；
- `qa_policy`：确认无 script、无编辑控件、无外链 CSS、无 `<style>`、无 class 依赖，且 375px / 430px 无横向滚动。

该模式不得用于 Web Deck，不可伪装成可本地编辑设计源。

## 4. Typography And Layout Specification

正式文件必须冻结排版规范，不得只冻结视觉皮肤或文件格式。

排版规范至少说明：

- `typographic_hierarchy`：标题、二级标题、正文、列表、表格、图表、注释、引用、页眉页脚和版权的层级关系。
- `font_policy`：CJK 完整字体、字号范围、字重选择和 fallback 边界。
- `line_height_policy`：正文、标题、注释、表格和图表标签的行高规则。
- `spacing_policy`：段距、章节距、表格 / 图表邻接关系和禁止用空行模拟段距。
- `grid_policy`：网格、分栏、对齐轴、页面安全区、卡片内边距和背景层级。
- `pagination_policy`：标题跟随、孤行寡行、表格跨页、图表邻接和大空白处理。
- `carrier_typography`：HTML、PDF、DOCX、PPTX 等请求载体各自的字号、行高、安全区、分页或演示密度规则。

若缺少 `typography_layout_specification`，后续 `validate-design` 应判为不完整。若排版规范与最终载体冲突，必须按载体原生规则重建，而不是强行继承其他格式。

## 5. PPTX Standard Layout Specification

当本次请求载体包含 `pptx` 时，必须冻结 `pptx_layout_specification`。PPTX 不接受“只写 16:9”或“套用 PDF 排版”的简化合同。

`pptx_layout_specification` 必须至少包含：

- `slide_size`：固定 16:9，默认 13.333 × 7.5 in，或等价 1920 × 1080 设计像素；尺寸变化必须有用户指令或交付场景约束。
- `page_types`：覆盖 `cover`、`table_of_contents`、`section_divider`、`body`、`closing` 五类页面。每类至少写清 `purpose`、`layout`、`title_rule`、`body_rule`、`header_footer_rule`、`visual_rule`。
- `header_footer_policy`：页眉页脚像 PDF 一样作为运行层管理，但按演示场景收敛；封面/章节页可弱化，目录/正文/结束页保持稳定页眉、页脚、页码、版权或章节提示。
- `body_layout_policy`：正文区、标题区、图表区、注释区和视觉区的边界，必须避免正文侵入页眉页脚。
- `title_policy`：标题字号、分行、位置和层级；正文页标题通常不超过 2 行。
- `font_policy`：PPTX 字体族、字重、fallback 和 CJK 完整性。
- `font_size_policy`：封面、目录、章节、正文、注释、页眉页脚、图表标签的字号范围。
- `color_theme_policy`：主色、强调色、中性色、背景色、状态色使用边界和对比要求。
- `theme_policy`：A1-A24 文档主题、场景引擎、视觉皮肤如何进入 PPTX，不得锁死国潮、咨询风或历史样式。

若请求 PPTX 但缺少以上任一字段，或缺少五类标准页面，`validate-design` 必须失败。

## 6. PPTX Visual Enrichment Specification

当本次请求载体包含 `pptx` 时，还必须冻结 `pptx_visual_enrichment`。它定义正式生成 PPTX 时的“美化排版 + 写实 GPT-Image-2 配图”阶段，不能等到 PPTX 导出后临时补图。

`pptx_visual_enrichment` 必须至少包含：

- `enabled_by_default: true`：正式 PPTX 默认进入视觉增强；只有用户明确要求纯文本、结构稿、无图、极简无图，或事实边界不允许配图时才可降级并记录原因。
- `beautification_stage`：在原生 PPTX 组装前完成的美化排版动作，包括页面类型、单页判断、标题压缩、图文区域、页眉页脚、正文版心、对齐轴、留白预算、层级和阅读顺序。
- `visual_asset_budget`：按 `cover`、`table_of_contents`、`section_divider`、`body`、`closing` 五类页面说明配图策略。正文页不得机械每页配图，通常按内容需要选择约 30%-60% 配图。
- `realistic_style_policy`：写实风格如何服务主题、品牌、行业、受众和场景；不得把国潮、咨询风或任何历史风格写成默认皮肤。
- `gpt_image_2_pipeline`：必须声明 `vertical_owner: gpt-image-2-ppt-expert`、`engine: gpt-image-2-visual-engine`、`execution_path: system-built-in-gpt-image-2`、`external_or_code_fallback_allowed: false`。
- `image_slot_policy`：每个图片槽位的页码、用途、比例、裁切锚点、主体方向、文字避让、安全区、图层顺序和替代方案。
- `no_text_image_policy`：默认禁止图片内标题、正文、数据、表格、图表、平台规则、品牌承诺和用户原话；只有用户明确要求海报式页面且文字已冻结时才可例外。
- `editable_layer_boundary`：标题、正文、数据、表格、图表、形状、遮罩、渐变、半透明叠层、页码和关键布局层保留为可编辑对象。
- `factual_integrity_policy`：无真实素材时只能生成条件式场景或对象，不得伪造真实店铺、品牌、订单、平台截图、用户对话、业绩、案例或平台结果。
- `qa_policy`：完成 `PPTX -> PDF -> all-page images` 后逐页检查裁切、文字避让、对比度、事实边界、风格一致性、页眉页脚、可编辑层和全部幻灯片。

若请求 PPTX 但缺少 `pptx_visual_enrichment`，或该字段绕过 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`，或允许外部 / 代码渲染替代 GPT-Image-2，`validate-design` 必须失败。

## 7. Page Archetype And Layout System

每一页或每个连续文档段必须绑定：

- `page_id`：稳定页码或段 ID。
- `archetype`：封面、目录、章节、正文、数据、步骤、案例、结尾等页型。
- `layout_system`：明确的栅格、分栏、轴线、对齐关系和视觉焦点；必须服从已冻结的排版规范。
- `title_text`：本页完整标题原文。
- `density_budget`：版心占用范围和实际占用比例。
- `whitespace_budget`：留白用途、允许的未分配留白上限和实际未分配比例。
- `title_line_break_lock`：标题的批准分行数组。
- `text_safe_zone`：文字安全区和主视觉避让区。
- `visual_metaphor`：本页结论对应的视觉隐喻。
- `assets`：视觉资产、用途、比例、落位和验证方式。
- `editable_layers`：必须保留为可编辑层的内容。
- `carrier_mappings`：同一语义块在四种载体中的实现策略。

### Density And Whitespace Budget

- 密度预算记录 `min`、`max`、`actual`，范围均为 `0..1`，且 `min <= actual <= max`。
- 留白预算记录 `intent`、`max_unassigned_ratio`、`actual_unassigned_ratio`。
- 大留白必须服务于标题安全区、视觉锚点、章节节奏、呼吸区或印刷阅读；超出冻结预算且没有明确用途属于 `accidental_blank_space`。
- 不得用空白掩盖内容不足，也不得为了填满页面而破坏 20-22mm 版心或标题层级。

### Title Line-Break Lock

- 标题先按最终载体宽度冻结分行，再实现样式。
- 禁止单字意外成行、行首标点、语义短语被拆断，或 HTML/PDF/PPTX 之间出现未批准的重新换行。
- 缩放、字体替换或导出导致分行变化时，必须修正后重新 QA。

## 8. Text Safe Zones And Editable Layers

- 文字安全区必须避开复杂主体、强对比边缘、裁切风险和页边界。
- PPTX 四周默认安全边距为画布的 5%-8%；HTML/PDF/DOCX 遵守版心和 20-22mm 文档安全区，除非冻结包明确给出其他目标。
- 标题、正文、数据、表格、图表、形状、遮罩、渐变、半透明叠层和页码必须保持可编辑；不得把它们烘焙进整页截图。
- 图片只承担场景、氛围、主体、证据或视觉锚点，不承担正常正文和数据标签。

## 9. Visual Metaphor And Asset Contract

每页先写结论，再决定视觉隐喻和资产。每项资产至少包含：

- `type`：完整场景、独立物件、原始证据、图表辅助。
- `purpose`：与本页结论的语义关系。
- `placement`：比例、主体方向、裁切锚点、文字避让和落位策略。
- `evidence_method`：文件名、生成/来源状态和逐页验证方式。

不得先堆“好看图片”再补论点；不得机械复用同一场景或物件；不得用整页截图假装可编辑输出。

## 10. Carrier Mapping

| Carrier | Required mapping | Required QA |
|---|---|---|
| HTML | 语义块、真实文本流、主题 token、页面/段落原型、可选择文字和打印样式；内嵌 `PAISHU_HTML_EDIT_MODE_V1` 完整顶部功能工具栏并标记全部可见文字容器。 | 检查全部页面/段落、标题锁、长文本、空白预算、安全区、响应与打印边界，以及顶部工具栏、右上角编辑开关、点击直改、替换素材、本地保存、新版 HTML 导出、MD、DOCX、PNG 海报、PDF、工具栏导出排除、素材离线可见、PDF / 海报视觉一致性、Canvas 兜底和文字自适应。 |
| Web Deck | 每页一屏 16:9 横向浏览器演示；与 PPTX 同源但独立原生 HTML 交互；内嵌本地完整顶部功能工具栏模块。 | 逐页检查导航、ESC、焦点、减弱动画和 HTML 工具栏模块的直改、替换素材、保存、导出 HTML / MD / DOCX / PNG / PDF。 |
| PDF | 以已验证 HTML 设计源为权威，通过本机 Chrome headless print 导出。 | 每页栅格化；逐页检查四角背景、空白页、断页、裁切、透明、渐变、图文距离和连续性。 |
| DOCX | 映射为原生标题、段落、列表、表格和分页保护；不得截图化正文。 | 正文可抽取；标题 `keepNext`、正文 `widowControl`、表格 `cantSplit`；检查孤行、段落连续性和意外空白。 |
| PPTX | 固定 16:9 标准尺寸；覆盖封面、目录、章节、正文、结束页；使用独立 deck 结构；页眉页脚、正文区、标题、字体、字号、颜色和主题规则已冻结；文字、数据、形状和视觉融合层可编辑。 | 执行 `PPTX -> PDF -> all-page images`；逐页检查全部幻灯片，不得只抽查首页。 |

## 11. Continuity Rules

以下状态全部必须为 `false`：

- `sentence_fragmentation`：句子被无意切成跨页/跨卡残片。
- `paragraph_fragmentation`：段落被无意拆散，阅读顺序或语义归属不清。
- `page_continuity_failure`：标题、正文、图表、注释或步骤在相邻页失去连续关系。
- `accidental_blank_space`：未被视觉意图和预算解释的大面积空白。

页面必须保持标题与首段、图表与结论、步骤与说明、表格与注释的邻接关系。无法保持时应调整页型、拆分内容或重新分页，不能依靠缩小文字硬塞。

## 12. Hard Failures

以下任一项存在即阻止交付，不能用平均分抵消：

- `color_only_theme`
- `accidental_blank_space`
- `sentence_fragmentation`
- `paragraph_fragmentation`
- `page_continuity_failure`
- 标题分行锁失效。
- 文字安全区被视觉主体侵占。
- 必须可编辑的层被扁平化。
- 未声明唯一最终输出规则，或旧规则仍被作为并行标准。
- 旧规范文件仍在当前执行路径中被读取、索引或作为 hook 使用。
- 缺少设计源文件或设计源证据。
- 缺少排版规范，或未冻结载体专属字号、行高、段距、网格、安全区和分页 / 演示密度规则。
- 未引用当前 `ui-content-layout-practical-standard.md`，或继续把旧 v3.0 视觉排版细节作为并行审美标准。
- 请求 PPTX 但缺少 `pptx_layout_specification`、固定 16:9、封面/目录/章节/正文/结束页类型、页眉页脚、正文区、标题、字体、字号、颜色或主题规则。
- 请求 PPTX / PPT 但最终载体缺少配套 `web_deck`。
- 任一独立内容型 `local_editable` HTML 缺少 `html_edit_mode_specification`、`PAISHU_HTML_EDIT_MODE_V1` runtime revision 2、唯一编辑开关、六动作工具栏、素材替换与恢复、媒体预算、离线依赖内联、失败重试、真实 PNG/PDF/DOCX/MD 类型验证或可再次编辑的新 HTML；任一 `wechat_publish_no_script` HTML 含 script、编辑控件或未声明微信公众号目标与无脚本策略。
- 请求正式 PPTX 但缺少 `pptx_visual_enrichment`、美化排版阶段、写实视觉资产预算、GPT-Image-2 管线、图片槽位、无字图片边界、可编辑层边界、事实边界或逐页 QA。
- PPTX 配图绕过 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`，或允许外部图片 API、Gamma 生图、SVG、HTML/CSS、Canvas、Python 渲染、截图替代 GPT-Image-2。
- 生成图片烘焙了未获用户明确批准并冻结的标题、正文、数据、表格、图表、平台规则、品牌承诺、真实截图、用户原话或案例事实。
- 输出格式不是按用户需要选择，而是被旧四件套、三件套或某个历史组合强制扩大，或被误解为只能输出单一格式。
- `cross_format_conversion` 缺失、字段不完整，或将 HTML 当作 DOCX / PPTX 的通用布局母版。
- HTML / PPTX / PDF 使用 Kimi-first carrier generation 时，未冻结 agent
  inheritance、K3-256k / thinking high、完整视觉方案 prompt envelope 范围、
  本地 materialization / QA 边界或外发边界。
- PPTX / PPT / Web Deck 交付中声称实际调用了 `guizang-ppt`，或把
  `guizang-ppt` 写成 owner、provenance、execution evidence，而不是记录为
  PAISHU-ppt + PAISHU visual plans 的语义等效能力边界。
- PDF 未完成 per-page QA。
- PPTX 未完成 `PPTX -> PDF -> all-page images` QA，或未检查五类页面、页眉页脚、正文版心和标题分行。
- artifact 或逐页 evidence 文件缺失、为空、不可读、是 symlink、SHA-256 不匹配、无法解码、尺寸无效、重复、页序 / 页数不符，或逐页 evidence 没有绑定当前 artifact SHA-256。
- `producer_run_id` 与 `reviewer_run_id` 相同；或仍存在 open P0 / open P1 finding。
- 六维逐页评分（color / typography / spacing_alignment / hierarchy_flow / image_quality / consistency）低于 `90`，或声明分数与证据推导分数不一致。
- 超过 10 页的 PPTX 少于四种 `layout_family`，同一 family 连续超过三页，或单一正文 family 超过 40% 且没有独立 reviewer 批准、绑定当前 artifact SHA-256 / dominant family / observed ratio 的精确例外。
- B+ `artifact-manifest-v1`、`qa-evidence-v1`、`delivery-package-v1` 任一真实 JSON 文件缺失或 hash 不符，或三者没有交叉绑定同一 run、artifact ID、精确 artifact path 与 artifact SHA-256。
- PDF、DOCX、PPTX、HTML 或 Web Deck 没有各自载体原生的真实逐页渲染证据，却声明发布成功。
- 请求载体的证据推导质量分低于 `90`。

冻结包中的 `hard_failures` 必须是空数组。

## 13. Quality And Release Gate

- `quality_target` 必须 `>= 90`。
- 每个请求载体的 `quality_scores` 都必须达到 `quality_target`。
- `hard_failures` 必须为零。
- 所有适用载体 QA 必须覆盖全部页面，而不是首页或少量抽查。
- 每个真实页面的六维评分总分必须 `>=90`；载体分取逐页最低分，不能用平均分掩盖低质量页面。
- 发布时 open `P0=0`、open `P1=0`，且 `producer_run_id != reviewer_run_id`。
- PPTX 超过 10 页时必须通过四种 layout family、最多三页连续重复、正文 dominant family 40% 上限门。
- 每个载体必须校验 B+ 三凭证的真实文件 SHA-256，三凭证共同绑定同一 run 与同一 artifact。
- 分数只在硬失败为零后有效；任何硬失败都使结果为不通过。

使用 owned validator。设计冻结和发布验收是两个不同时间点，禁止用发布后的自评分倒填开工前门禁：

```text
python3 scripts/validate_document_visual_design_contract.py validate-spec
python3 scripts/validate_document_visual_design_contract.py validate-design path/to/contract.json
python3 scripts/validate_document_visual_design_contract.py validate-release path/to/contract.json
```

### Design Gate

`validate-design` 在写入正式载体文件前运行，要求视觉方向、页面系统、预算、标题锁、安全区、资产合同、可编辑层和四载体映射完整。此时不要求伪造尚未产生的渲染证据或质量分。

### Release Gate

`validate-release` 在所有请求载体已经导出后运行。声明字段不构成证据；每个载体必须记录并由 validator 现场验证：

- 非空、可读、非 symlink 的真实普通 `artifact_path` 与现场计算一致的 64 位 `artifact_sha256`；
- 覆盖全部 `page_id` 的 `checked_page_ids`；
- 覆盖全部页面且互不重复的真实 `evidence_paths`，每张图都必须可解码、hash 匹配、尺寸至少 640×360，并绑定当前 artifact SHA-256；
- 按页记录的 `title_line_checks`，实测分行必须与冻结锁完全一致；
- 载体专属页数、栅格化、可编辑性、内容抽取和分页保护证据。
- 不相同的 `producer_run_id` 与 `reviewer_run_id`；逐页 findings 达到 open P0=0、open P1=0。
- 六维逐页评分及证据推导的载体最低分，均不得低于 `90`。
- `artifact-manifest-v1`、`qa-evidence-v1`、`delivery-package-v1` 三份真实 JSON 凭证的路径、SHA-256 与同 run / 同 artifact cross-bind。
- PDF 使用 `pdf_raster`；DOCX 使用 `docx_to_pdf_to_image`；PPTX 使用 `pptx_to_pdf_to_image`；HTML / Web Deck 使用 `browser_screenshot`。不得用自由文本 render method 冒充载体原生渲染。

质量分只在证据完整、连续性硬失败为零后有效。

## 14. Minimum Packet Shape

```json
{
  "schema_version": "paishu-content-file-design/document-visual-design-contract-v1",
  "owner": "paishu-content-file-design",
  "visual_direction": {
    "frozen": true,
    "theme": "A16 作战手册",
    "scenario_engine": "operations",
    "visual_skin": "low-saturation field manual",
    "colors_background": "documented palette and background",
    "main_visual_strategy": "page-specific no-text visual anchors",
    "chart_skin": "documented chart rules",
    "design_source": {
      "path": "output/example.html",
      "role": "HTML design source and PDF print source",
      "validation": "mobile and print render check"
    },
    "carriers": ["html", "pdf", "docx", "pptx", "web_deck"]
  },
  "typography_layout_specification": {
    "standard_reference": "references/ui-content-layout-practical-standard.md plus references/design-spec.md v4.0 conflict-resolution layer",
    "typographic_hierarchy": "H1/H2/body/list/table/chart/caption/footer",
    "font_policy": "Noto Sans CJK SC / Noto Serif CJK SC with verified CJK coverage",
    "line_height_policy": "body 1.85 for HTML, 1.55-1.75 for PDF, native Word spacing for DOCX",
    "spacing_policy": "paragraph, section, table, chart, and note spacing are separate; no blank-line simulation",
    "grid_policy": "page safe area, content grid, card padding, and full-page background are separate layers",
    "pagination_policy": "keep title with first paragraph, repeat table headers, avoid widows/orphans and accidental blank pages",
    "carrier_typography": {
      "html": "15-16px body, h1 22-26px, mobile first",
      "pdf": "A4, 20-22mm safe area, 10.5-11.5pt body",
      "docx": "native Word styles, 10.5-11.5pt body, keepNext/widowControl/cantSplit",
      "pptx": "16:9 default, 5%-7% safe zone, 20-28pt body, editable text layers",
      "web_deck": "16:9 horizontal browser deck with editable visible text, complete top toolbar, asset replacement, and local multi-format exports"
    }
  },
  "cross_format_conversion": {
      "single_authoritative_output_rule": true,
      "legacy_rules_absorbed": true,
      "legacy_rules_non_authoritative": true,
      "legacy_rule_files_removed": true,
      "design_source_required": true,
      "output_formats_by_user_need": true,
      "no_parallel_format_standards": true,
      "shared_content_source": true,
      "shared_visual_contract": true,
      "design_source_artifact": {
        "path": "output/example.html",
        "role": "design_source",
        "also_delivery_format": true,
        "basic_render_check": true
      },
      "native_carrier_generation": true,
    "html_not_universal_layout_master": true,
    "pdf_from_validated_html_print_source": true,
    "docx_native_word_structure": true,
    "pptx_independent_editable_deck": true,
    "pptx_requires_web_deck": true,
    "theme_skin_not_fixed_to_single_style": true,
    "conversion_principle": "Final output rule selects carriers by user need; HTML/PDF/DOCX/PPTX/Web Deck share one content source and visual contract when requested, every PPTX includes Web Deck, and HTML is not the universal layout master for DOCX or PPTX.",
    "carrier_roles": {
      "html": "semantic mobile/web reading source",
      "pdf": "fixed A4 reading and print artifact",
      "docx": "native editable Word document",
      "pptx": "native editable presentation deck",
      "web_deck": "browser-delivered horizontal presentation with complete top HTML toolbar"
    }
  },
  "web_deck_layout_specification": {
    "design_aspect_ratio": "16:9",
    "viewport_policy": "responsive presentation viewport with frozen safe zones",
    "page_track_policy": "one screen per slide on a horizontal swipe track",
    "navigation_policy": "keyboard, wheel, touch swipe, and clickable pagination",
    "overview_policy": "ESC opens and closes the slide index",
    "motion_fallback_policy": "prefers-reduced-motion disables nonessential motion",
    "asset_delivery_policy": "entry HTML with declared local/CDN asset fallback",
    "qa_policy": "inspect every slide and interaction state"
  },
  "html_edit_mode_specification": {
    "enabled": true,
    "module_marker": "PAISHU_HTML_EDIT_MODE_V1",
    "runtime_revision": 2,
    "toolbar_buttons": ["替换素材", "导出海报", "导出 Word", "导出 MD", "下载 PDF", "保存新版 HTML"],
    "toggle_position": "top_right",
    "editable_text_scope": "all_generated_visible_text",
    "asset_replacement_policy": "替换素材 supports selecting a 本地图片 and 写入新版 HTML.",
    "save_policy": "browser_local_storage",
    "export_policy": "download_new_html_with_assets",
    "multi_export_policy": "Export MD, Word DOCX, 海报 PNG, and PDF while preserving target file types.",
    "export_exclusion_policy": "工具栏, 编辑模式开关, 状态提示, and 文件选择器 are excluded from every export.",
    "poster_pdf_visual_policy": "PDF and poster preserve 背景, 内容, 素材, 颜色, 排版, and prefer full HTML 视觉快照.",
    "canvas_fallback_policy": "When HTML snapshot fails, Canvas fallback continues to output PNG and PDF.",
    "canvas_text_fit_policy": "Canvas text uses 自动换行, 自动缩小字号, 容器 bounds, 省略, and prevents 重叠.",
    "document_identity_policy": "stable data-paishu-document-id on the HTML root",
    "editor_chrome_exclusion_policy": "editor chrome and temporary editing attributes stay out of print and content exports",
    "offline_dependency_policy": "固定版本 vendor bytes with SHA-256 and license verification are 内联 for 离线 use.",
    "media_budget_policy": "图片 and 视频 use per-file and 累计 budgets; over-budget files are 拒绝 without changing current media.",
    "format_validation_policy": "Validate PNG, PDF, and DOCX 签名 before download.",
    "retry_policy": "失败 exposes 重试 and 禁止降级 to another file type.",
    "editable_html_exception_policy": "保存新版 HTML must 保留 the 编辑器 runtime.",
    "qa_policy": "verify toolbar, toggle, direct editing, asset replacement, local save, HTML assets, MD, DOCX, PNG poster, PDF, chrome exclusion, Canvas fallback, and text fit"
  },
  "pptx_visual_enrichment": {
    "enabled_by_default": true,
    "beautification_stage": "Before native PPTX assembly, compress titles, assign page types, define the body live area, header/footer, visual well, grid, whitespace budget, hierarchy, and reading order.",
    "visual_asset_budget": {
      "cover": "one realistic no-text hero scene or visual anchor",
      "table_of_contents": "low-interference structural visual or motif",
      "section_divider": "chapter reset visual with no text",
      "body": "use realistic scene/object visuals only for slides where they clarify the judgment; normally 30%-60% of body slides",
      "closing": "quiet realistic end-state visual"
    },
    "realistic_style_policy": "Realistic visuals are selected by topic, brand, industry, audience, and scenario; no single skin such as guochao or consulting beige is global default.",
    "gpt_image_2_pipeline": {
      "vertical_owner": "gpt-image-2-ppt-expert",
      "engine": "gpt-image-2-visual-engine",
      "execution_path": "system-built-in-gpt-image-2",
      "external_or_code_fallback_allowed": false
    },
    "image_slot_policy": "Each image slot names slide id, purpose, ratio, crop anchor, subject direction, text avoidance zone, layer order, and fallback.",
    "no_text_image_policy": "Generated images contain no title, body, data, table, chart, platform rule, brand promise, or user quote unless the user explicitly requests a locked poster-style slide.",
    "editable_layer_boundary": "Titles, body copy, data, tables, charts, shapes, masks, gradients, overlays, page numbers, and layout elements remain editable in PPTX.",
    "factual_integrity_policy": "Without real source material, use only conditional scenes or objects; never fabricate real stores, brands, orders, platform screenshots, user conversations, results, or cases.",
    "qa_policy": "After PPTX export, run PPTX -> PDF -> all-page images and inspect crop, text avoidance, contrast, factual boundary, style consistency, header/footer, editable layers, and every slide."
  },
  "pages": [{
    "page_id": "01",
    "archetype": "cover",
    "layout_system": "asymmetric-split",
    "title_text": "页面改对一次后规则要写清四件事",
    "density_budget": {"min": 0.25, "max": 0.65, "actual": 0.45},
    "whitespace_budget": {
      "intent": "title-safe-zone and visual anchor",
      "max_unassigned_ratio": 0.15,
      "actual_unassigned_ratio": 0.08
    },
    "title_line_break_lock": ["页面改对一次后", "规则要写清四件事"],
    "text_safe_zone": {"left": 0.08, "top": 0.08, "right": 0.48, "bottom": 0.92},
    "visual_metaphor": "four locked rule gates",
    "assets": [{
      "type": "complete_scene",
      "purpose": "no-text visual anchor",
      "placement": "right-side anchor with title avoidance",
      "evidence_method": "rendered-page inspection"
    }],
    "editable_layers": ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
    "carrier_mappings": {
      "html": "semantic document blocks",
      "pdf": "validated HTML source via Chrome print",
      "docx": "native headings, paragraphs, and tables",
      "pptx": "independent editable deck page",
      "web_deck": "horizontal browser deck page with complete local HTML toolbar"
    }
  }],
  "theme_distinction": {
    "comparison_required": true,
    "color_only": false,
    "structure_distinct": true,
    "difference_axes": ["page_archetype", "layout_system", "density", "narrative_rhythm"]
  },
  "continuity": {
    "sentence_fragmentation": false,
    "paragraph_fragmentation": false,
    "page_continuity_failure": false,
    "accidental_blank_space": false
  },
  "quality_target": 90,
  "hard_failures": []
}
```

该示例是设计冻结阶段的最小形状。发布阶段必须再补齐 `carrier_qa`、`quality_scores`、实际 `hard_failures` 和完整 `carrier-visual-evidence-v2`，包括真实 artifact / SHA / page evidence、独立 producer / reviewer、P0/P1、六维评分、PPTX 布局门与 B+ 三凭证 cross-bind，并通过 `validate-release`。

<!-- PAISHU_META updated_at=2026-08-17T17:22+08:00 last_verified_at=2026-08-17T17:22+08:00 authority_scope=canonical-portable source_hash=unknown freshness_status=current supersedes=old-text-only-html-edit-rule -->
