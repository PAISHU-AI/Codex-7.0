# A4 PDF 页面格式与分页出货门禁

用户明确要求：PDF 输出必定是 A4 纸格式，不管竖版还是横版。竖版使用 A4 portrait，横版使用 A4 landscape；不得输出非 A4 尺寸、浏览器长图式 PDF、随内容高度变化的页面，或让内容跨越 PDF viewer 的页缝显示。

执行偏好与门禁：

- 正式 PDF / HTML-to-PDF 输出必须使用 A4 页面模型；横版也必须是 A4 landscape，而不是任意宽高画布。
- 页面背景层必须铺满整张 A4；但正文页仍必须保留 20-22mm 左右的 live area / 版心安全区。不能为了满版背景把正文页 `@page margin` 改成 0。
- 正确结构：封面页可 `@page cover { size:A4; margin:0; }` 配固定 A4 满版容器；正文页应使用 `@page content { size:A4; margin:20mm 21mm 22mm; background:... }`，内容流式分页。
- 章节卡、引用框、问题框、表格、图表、重点块不得被分页切断；需设置 `break-inside: avoid` / `page-break-inside: avoid`。章节卡标题应尽量与紧随正文保持同页，避免卡片贴在页底或被页缝切开。
- 段落不得横跨 PDF viewer 的页缝造成用户截图中红圈那类断裂；普通短段落应设置 `break-inside: avoid`，并用 `widows` / `orphans` 控制孤行。
- 出货验证必须包含：`pdfinfo` 确认 A4 页尺寸与页数；渲染封面、正文开头、中段、结尾至少 3-4 页目检；若用户指出分页红圈类问题，必须先修复再交付。

本条是全局用户偏好和出货验收门禁，适用于未来所有正式 PDF 输出，不限当前电商文章。
