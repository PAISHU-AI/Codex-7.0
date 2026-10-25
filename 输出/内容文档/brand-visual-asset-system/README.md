# Brand Visual Asset System

Read When: 以后需要把优秀品牌 PDF 的视觉方法复用到 HTML、PPT、PDF、Word、海报或品牌方案时先读。
Owner: PAISHU content production workflow.
Update Trigger: 新增参考 PDF、发现更好的版式类型、GPT Image 2 参数或生产流程变化。
Validation: 生成前检查源风格选择、版权边界、图片提示词、版式模板和目标文件格式。

## 这是什么

这是基于三份优秀品牌介绍 PDF 提炼出的可复用视觉资产包：

- `回力1927运动休闲品牌介绍.pdf`: 复古国潮、红黑白、产品矩阵、门店空间、竖排品牌条。
- `蕉内品牌介绍手册方案 .pdf`: 极简叙事、强章节色块、黑白照片、符号系统、少字大留白。
- `WonderLab品牌介绍方案.pdf`: 年轻快消、蓝红强色、数据背书、产品力拆解、KOL/媒体证明。

## 复用原则

这三份 PDF 只作为私有视觉参考，不直接复用原图、Logo、明星照片、品牌素材或具体商业数据。

以后生产新文件时，按这个顺序使用：

1. 先选一个视觉源型: `retro-street-retail`、`minimal-symbol-narrative`、`youth-fmcg-proof`。
2. 再选一个版式模板: 封面、章节页、叙事页、产品页、数据页、空间页、证明页。
3. 用 `prompts/gpt-image-2-briefs.md` 为配图生成新的原创视觉。
4. 用 `templates/layout-recipes.md` 套 HTML、PPT、PDF 或 Word 排版。
5. 交付前按 `workflows/reuse-pipeline.md` 做检查。

## 文件地图

- `_analysis/analysis.json`: 三份 PDF 的页面统计、主色、页面类型和源文件路径。
- `_analysis/contact-sheet-*.jpg`: 私有接触表，用于快速回看页面节奏。
- `_analysis/text-extracts.md`: PDF 文本抽取片段，用于理解叙事结构。
- `VISUAL_DNA.md`: 三套视觉 DNA 和混合使用规则。
- `templates/layout-recipes.md`: HTML、PPT、PDF、Word 复用版式模板。
- `prompts/gpt-image-2-briefs.md`: GPT Image 2 配图提示词库。
- `workflows/reuse-pipeline.md`: 从内容 brief 到多格式交付的生产 SOP。

## 推荐默认选择

- 做品牌介绍 PPT: `minimal-symbol-narrative` + `youth-fmcg-proof`。
- 做产品介绍 PDF: `retro-street-retail` + `youth-fmcg-proof`。
- 做高端 Word 报告: `minimal-symbol-narrative`，少图、强章节、稳定留白。
- 做 HTML 长页: `youth-fmcg-proof` 的数据/产品模块 + `minimal-symbol-narrative` 的章节节奏。

