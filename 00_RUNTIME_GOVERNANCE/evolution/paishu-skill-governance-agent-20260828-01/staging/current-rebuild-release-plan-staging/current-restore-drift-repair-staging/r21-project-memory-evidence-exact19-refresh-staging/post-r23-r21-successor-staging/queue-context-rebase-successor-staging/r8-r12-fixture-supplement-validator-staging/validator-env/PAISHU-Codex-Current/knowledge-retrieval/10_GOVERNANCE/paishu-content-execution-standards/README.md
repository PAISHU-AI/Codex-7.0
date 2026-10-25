# PAISHU Content Execution Standards

## Read When

Before creating, revising, validating, or routing PAISHU content deliverables, especially PDF, PPT, Word, Excel, HTML, poster, social-card, report, proposal, white-paper, diagnosis-document, table, chart, or other Office / Creative output.

## Owner

Rule Governor + Content Expert + Office Expert + Knowledge Base Architect.

## Update Trigger

The PAISHU content output standard, visual/file design guide, Office carrier rules, typography recipes, rendering route, or delivery QA checklist changes.

## Validation

Check the source file hash, then verify `paishu-content-file-design`, `paishu-content-asset-guidelines`, and `content-asset-production-style.md` point to the same current standard.

## Scope

This knowledge asset stores the user-provided PAISHU Office content generation knowledge base v3.0. It is the source material absorbed into the executable content-output standards.

Canonical execution references:

- `portable-runtime/.codex/skills/paishu-content-file-design/references/design-spec.md`
- `portable-runtime/.codex/skills/paishu-content-asset-guidelines/references/content-file-design-guidelines.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/content-asset-production-style.md`

Source:

- `source/PAISHU内容文件设计规范AI执行指令.md`

## Execution Summary

- Use Source Han / Noto CJK font families only unless a task gives a newer verified CJK-complete override.
- Treat missing Simplified Chinese glyphs as a hard failure.
- Default structure fallback is `01 经典咨询`, but the visual skin is not locked to 米白酒红墨金. Before producing PDF / HTML / PPTX, select from the 14 base styles and choose colors, background, main visuals, and chart treatment based on topic, brand, industry, audience, and use scenario.
- The current base style library contains `01 经典咨询`, `02 现代极简`, `03 杂志编辑`, `04 科技系统`, `05 文人书卷`, `06 运营执行`, `07 数据复盘`, `08 通讯简报`, `09 轻盈时尚`, `10 出版现代`, `11 投融资 IR`, `12 政企产业`, `13 品牌发布`, and `14 培训课程`.
- Keep page background, live area/content safe area, and paragraph/card indentation as separate layers.
- Preserve roughly 20-22mm document safe area for print-like files.
- Apply PAISHU attribution and remove internal traces before delivery.
- For Office carriers, apply the v3.0 Word, Excel, chart, contrast, font-weight-binding, PDF rendering, and shipment self-check rules.
