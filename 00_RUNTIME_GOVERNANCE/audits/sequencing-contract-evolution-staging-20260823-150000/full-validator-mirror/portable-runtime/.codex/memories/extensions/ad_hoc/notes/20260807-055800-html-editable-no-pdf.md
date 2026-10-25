# HTML文字可编辑规则撤回PDF按钮

created_at: 2026-08-07T05:58:00+08:00
updated_at: 2026-08-07T05:58:00+08:00
last_verified_at: 2026-08-07T05:58:00+08:00
authority_scope: platform-memory-extension
freshness_status: current
evidence_level: E1 explicit user instruction
source: user explicitly withdrew PDF export capability and restated the retained HTML editable capability
supersedes:
  - 20260807-052500-html-editable-pdf-print-boundary.md
  - 20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则

## Active preference

以后所有生成的 HTML 页面默认加入「文字可编辑」功能：右上角放一个编辑模式开关，开启后点击任意文字就能直接修改，并支持一键保存和导出成新的 HTML。

## Required behavior

- HTML 页面右上角默认放编辑工具条。
- 工具条只保留：`编辑模式`、`保存`、`导出HTML`。
- 开启编辑模式后，点击任意可见文字即可直接修改。
- 保存写入浏览器本地状态。
- 导出HTML生成新的自包含 HTML 文件。
- 不再默认加入 `导出PDF` 按钮。
- 不再把 `window.print()` 作为 HTML 编辑工具条的默认按钮能力。
- 如用户单独要求生成正式 PDF，仍按正式文件输出规则，由 Codex 使用本地 Chrome / Playwright / headless 或等价高保真打印路径另行导出，并验证编辑工具条不进入 PDF。

## Supersession note

本规则撤回上一条“HTML 编辑工具条包含导出PDF按钮”的偏好。未来以本文件为当前执行口径；旧的 PDF 按钮规则只保留历史证据价值，不再作为默认 HTML 生成要求。

<!-- PAISHU_META updated_at=2026-08-07T05:58:00+08:00 last_verified_at=2026-08-07T05:58:00+08:00 authority_scope=platform-memory-extension source_hash=unknown freshness_status=current supersedes=20260807-052500-html-editable-pdf-print-boundary.md,20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则 -->
