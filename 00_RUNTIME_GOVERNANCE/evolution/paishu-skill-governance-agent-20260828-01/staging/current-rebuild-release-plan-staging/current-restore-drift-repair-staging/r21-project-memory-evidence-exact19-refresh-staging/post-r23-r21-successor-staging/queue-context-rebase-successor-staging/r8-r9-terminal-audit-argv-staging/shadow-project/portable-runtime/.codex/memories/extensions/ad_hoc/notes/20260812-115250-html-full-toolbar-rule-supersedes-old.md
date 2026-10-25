# HTML 完整顶部工具栏规则取代旧文字编辑规则

Status: Active
Evidence Level: E1
Created At: 2026-08-12T11:52:50+08:00
Authority Scope: platform-memory-extension
Freshness Status: current

## Supersedes

- 20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则
- 20260807-052500-html-editable-pdf-print-boundary.md
- 20260807-055800-html-editable-no-pdf.md
- rollout_summaries/2026-08-06T18-18-50-BAWb-html_text_editable_preference_and_demo.md 的旧文字可编辑偏好摘要
- rollout_summaries/2026-08-06T13-08-17-3DpB-health_solution_html_editable_toolbar_pdf_rollback.md 的旧 PDF 默认能力撤回结论
- portable-runtime/.codex/memories/rollout_summaries/2026-08-10T02-00-46-IPTg-ai_second_brain_issue_13_wechat_html.md 的旧“仅导出编辑版 HTML”本地编辑摘要
- portable-runtime/.codex/memories/rollout_summaries/2026-08-10T05-08-03-9jQV-global_web_deck_pptx_html_editing_preference.md 的旧 Web Deck / HTML 编辑偏好摘要
- MEMORY.md 中对应的旧 `local_editable HTML/Web Deck` 简化摘要
- raw_memories.md 中对应的旧 HTML 文字编辑 / 不默认 PDF 记忆片段

## Current Rule

以后所有生成的 `local_editable` HTML 页面和 Web Deck，默认内置 `PAISHU_HTML_EDIT_MODE_V1` 完整顶部功能工具栏：文字编辑、替换素材、导出海报、导出 Word、导出 MD、下载 PDF、保存新版 HTML。

右上角必须保留“编辑模式”开关。开启后，点击任意可编辑文字即可直接修改；工具栏、按钮、状态提示、文件选择器等编辑功能本身不能被编辑，也不能进入任何导出文件。

“替换素材”必须支持本地图片即时替换主图或指定素材；替换后的素材必须写入新版 HTML。导出 HTML 必须保留或内联图片、视频等源素材，保证离线打开正常显示。

导出海报必须生成 PNG；下载 PDF 必须生成 PDF；导出 Word 必须生成 DOCX；导出 MD 只提取正式正文结构；保存新版 HTML 必须生成 HTML。失败兜底不得改变目标文件类型。

PDF 和海报必须尽量保留 HTML 的背景、内容、素材、颜色和排版。优先使用完整 HTML 视觉快照；当前浏览器不支持完整快照时，自动启用 Canvas 兼容兜底。Canvas 兜底文字必须自动换行、自动缩小字号、限制在容器内，超长时省略，不能出框、重叠或遮挡。

## Operational Note

旧的“三按钮文字编辑”、PDF 默认能力撤回、素材导出按钮命名等口径均已失效。后续生成、审查或修复 HTML 时，以 `paishu-content-file-design/references/final-output-rule.md` 和 `document-visual-design-contract.md` 中的完整顶部工具栏规则为准。

<!-- PAISHU_META updated_at=2026-08-12T11:52+08:00 last_verified_at=2026-08-12T11:52+08:00 authority_scope=platform-memory-extension source_hash=unknown freshness_status=current supersedes=20260807-044650-data-assetization-html-editable.md#HTML文字可编辑规则,20260807-052500-html-editable-pdf-print-boundary.md,20260807-055800-html-editable-no-pdf.md -->
