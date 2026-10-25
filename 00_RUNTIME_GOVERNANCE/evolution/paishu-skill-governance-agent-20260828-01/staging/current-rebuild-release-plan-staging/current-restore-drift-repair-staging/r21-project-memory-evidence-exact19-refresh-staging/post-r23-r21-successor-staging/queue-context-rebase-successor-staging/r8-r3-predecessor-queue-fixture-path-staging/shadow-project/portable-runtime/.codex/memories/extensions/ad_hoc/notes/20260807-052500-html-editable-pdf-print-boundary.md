# HTML文字可编辑与本地PDF导出边界规则

created_at: 2026-08-07T05:25:00+08:00
updated_at: 2026-08-07T05:25:00+08:00
last_verified_at: 2026-08-07T05:25:00+08:00
authority_scope: platform-memory-extension
freshness_status: current
evidence_level: E1 explicit user instruction
source: user provided final wording for future HTML editable toolbar and PDF export behavior
supersedes: 20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则

## Active preference

以后所有生成的 HTML 页面默认加入「文字可编辑」功能：右上角放编辑工具条，包含「编辑模式」「保存」「导出HTML」「导出PDF」。

功能要求：

- 开启编辑模式后，点击任意可见文字即可直接修改。
- 保存写入浏览器本地状态。
- 导出HTML生成新的自包含 HTML 文件。
- 导出PDF在本地 HTML 中默认实现为调用浏览器打印/保存为 PDF 流程，即点击后打开打印面板，由用户选择保存为 PDF。
- 不得承诺网页在无授权、无外部工具条件下静默一键写出 PDF 文件。
- 若需要终版高保真 PDF，仍以 Chrome / Playwright / headless 本地导出为正式交付路径。
- 编辑工具条、编辑高亮和状态提示必须在 print/PDF 中隐藏，不影响页面尺寸、分页、页眉页脚、主题 UI、图片和字体层级。

## Implementation default

- HTML 工具条默认按钮顺序：`编辑模式`、`保存`、`导出HTML`、`导出PDF`。
- `导出PDF`按钮默认调用 `window.print()`，不是无授权本地写文件。
- 交付型 HTML 若同时生成 PDF，正式 PDF 仍由 Codex 使用本地 Chrome/Playwright/headless 或等价高保真打印路径导出，并验证工具条没有进入 PDF。

<!-- PAISHU_META updated_at=2026-08-07T05:25:00+08:00 last_verified_at=2026-08-07T05:25:00+08:00 authority_scope=platform-memory-extension source_hash=unknown freshness_status=current supersedes=20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则 -->
