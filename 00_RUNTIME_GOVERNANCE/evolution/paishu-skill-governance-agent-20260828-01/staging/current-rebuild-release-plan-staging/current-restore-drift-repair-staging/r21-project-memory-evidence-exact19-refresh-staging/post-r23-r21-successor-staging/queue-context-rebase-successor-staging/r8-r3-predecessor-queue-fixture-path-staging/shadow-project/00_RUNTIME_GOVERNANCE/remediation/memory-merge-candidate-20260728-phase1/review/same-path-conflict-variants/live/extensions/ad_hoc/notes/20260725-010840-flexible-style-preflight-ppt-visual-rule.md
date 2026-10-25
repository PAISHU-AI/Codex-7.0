# Flexible Content Carrier Style Preflight And PPT Visual Rule

Status: Active
Date: 2026-07-25
Owner: User preference / content asset production
Related:
- `20260724-212540-content-carrier-style-system-v2.md`
- `20260725-010600-content-style-activation-correction.md`

## Flexible Execution Rule

For PDF / HTML / PPTX deliverables, the base style number only decides:

- structure;
- typography mood;
- information density;
- layout language;
- narrative rhythm.

The base style number must not lock colors, backgrounds, main visuals, chart treatment, or industry visual assets.

Colors, backgrounds, charts, visual skin, main visuals, and page atmosphere must be dynamically selected based on:

- theme;
- brand;
- industry;
- audience;
- use scenario / presentation context.

## Preflight Decision Rule

Before generating PDF / HTML / PPTX, Codex must first judge and state:

```text
本次适合哪套基础风格 + 哪类场景引擎 + 哪种视觉皮肤
```

Direction must be confirmed before formal design, rendering, export, or file generation starts.

## Standard PPT No-Text Main Visual Rule

Standard PPT generation defaults to no-text main visuals for:

- cover page;
- table-of-contents page;
- section divider page;
- body page;
- closing page.

Text, data, tables, charts, masks, gradients, translucent overlays, and layout elements must remain editable source layers.

Only an explicit user downgrade such as structure draft, pure-text draft, or no-image version may skip this rule.

## Activation Requirement

These rules must be active in executable content-production entrypoints, not only stored as long memory. Relevant entrypoints include:

- `user-skills/content-asset-production-style.md`
- `user-skills/ppt-trio-output-rule.md`
- `paishu-content-asset-guidelines/SKILL.md`
- `paishu-content-file-design/SKILL.md`
- referenced content-file design guidelines
