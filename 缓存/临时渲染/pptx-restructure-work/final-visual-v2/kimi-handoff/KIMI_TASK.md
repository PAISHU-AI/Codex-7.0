# Kimi Full Handoff Task

You are supporting PAISHU/Codex as an external visual strategy reviewer for a formal HTML + PPTX product introduction package.

The user explicitly approved complete handoff of the local source package for this bounded task. You may inspect files under this handoff directory only. Do not read outside this directory. Do not write or mutate files. Output your recommendations in the response only.

## Source Package

- `source/AI内容工厂产品介绍.pptx`: original product introduction PPTX.
- `source/团队案例分享.pdf`: additional team case PDF.
- `source/AI内容工厂产品介绍_当前增强版.pptx`: current merged deck. It has the right materials but visual quality is not yet good enough.
- `source-assets/`: 40 extracted original PPTX images. These must all be used in the final output.
- `pdf-pages/`: 30 rendered pages from the team case PDF. These must all be used in the final output.
- `rendered-current/gallery-plus-team-rendered-montage.png`: montage of the current 47-slide PPTX.
- `rendered-current/team-case-montage.png`: montage of the 30-page team case PDF render.
- `source-image-dimensions.json`: dimensions and file sizes for source images.
- `gallery-plus-team-qa.json`: current material usage ledger.
- `build_gallery_plus_team_pdf_deck.mjs`: current local PPTX builder.

## User Corrections

- Final deliverables must be two formats: HTML design source and native editable PPTX.
- Current PPTX is only content integration; visual effect is below expectation.
- Theme must not be technology style.
- Case images and source case pictures must remain explicit and unobstructed.
- Original PPTX case images must all be used.
- Team case PDF pages must all be used.
- Case images may have visual flaws after migration; propose remediation.
- Main visual images may be generated, but must be no-text visual assets. Do not invent real brands, orders, platform screenshots, dashboards, cases, or performance facts.
- Final local materialization and QA will be done by Codex/PAISHU, not by Kimi.

## Required Output

Return a structured carrier source package in Chinese with these sections:

1. `视觉总判断`
   - Explain why the current deck still looks unfinished.
   - Identify 8-12 high-impact visual defects from the current montage.

2. `最终视觉方向`
   - Name one non-tech theme.
   - Define palette, typography, spacing, page rhythm, image treatment, and evidence style.
   - Avoid generic SaaS/tech gradients.

3. `HTML + PPTX 双载体方案`
   - Explain how HTML should serve as design source and browser preview.
   - Explain how PPTX should stay native/editable.
   - Define which elements stay editable versus image layers.

4. `主视觉资产清单`
   - Propose 4-6 GPT-Image-2 no-text visual prompts.
   - For each: slide/page use, aspect ratio, crop anchor, safe zone, negative prompt, and how it integrates with case evidence.
   - No in-image text.

5. `案例图瑕疵修复策略`
   - For original PPTX images: propose frame, scale, shadow, filter, background, caption and no-cover rules.
   - For PDF pages: propose render scale, white margin normalization, evidence-frame treatment, and appendix/page-grouping strategy.
   - Propose how to handle blurry or low-resolution images without fabricating new evidence.

6. `重构页序`
   - Propose a main narrative section of about 24-30 slides/pages.
   - Also propose a complete evidence appendix that still includes all 40 original PPTX images and all 30 PDF pages.
   - For each major section, include page type and visual treatment.

7. `关键页面版式`
   - Cover.
   - Table of contents.
   - Product capability.
   - Brand case proof wall.
   - Industry case.
   - Team case method.
   - Team case evidence.
   - Service model.
   - Closing.

8. `质量门禁`
   - HTML screenshot checks.
   - PPTX render checks.
   - Slides overflow checks.
   - Material usage checks.
   - Case image no-obstruction checks.
   - Text hierarchy and contrast checks.

## Constraints

- Do not invent claims or facts not present in source visuals.
- Do not summarize evidence pages in a way that hides the original case image.
- Do not recommend putting text overlays on case images.
- Do not turn the final deliverable into a tech-style dark dashboard.
- Do not request extra source files unless essential.
- Keep the output actionable for a local Codex implementation.
