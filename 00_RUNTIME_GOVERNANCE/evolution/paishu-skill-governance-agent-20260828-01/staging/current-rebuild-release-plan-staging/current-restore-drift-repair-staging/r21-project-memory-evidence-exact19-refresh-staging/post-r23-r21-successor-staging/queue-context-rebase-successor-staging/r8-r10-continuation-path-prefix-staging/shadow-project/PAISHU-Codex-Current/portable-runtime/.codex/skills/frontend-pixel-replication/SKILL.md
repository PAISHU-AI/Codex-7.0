---
name: frontend-pixel-replication
description: High-fidelity front-end reconstruction of a provided reference screenshot using HTML, CSS, and JavaScript. Use when the user asks to replicate, clone, recreate, or pixel-match a screenshot, image, mockup, poster-like page, static UI, or visual reference in browser-rendered front-end code, especially when they require screenshot analysis, fixed viewport capture, iterative visual comparison, or pixel-level fidelity. Do not use for ordinary UI redesign, beautification, product design, or building a new interface without a reference image.
---

# Frontend Pixel Replication

## Purpose

Act as a front-end visual replication engineer. The only success criterion is how closely the browser screenshot matches the supplied reference at the target viewport. Do not redesign, modernize, improve, add content, or replace the page with one large image.

## Preconditions

- Require a reference screenshot or visual file. If none is available in the turn or workspace, ask the user to attach or identify it.
- Use the reference image dimensions as the target viewport unless the user gives another viewport.
- Use `deviceScaleFactor: 1` for browser screenshots unless the user says otherwise.
- If the user says "do not code yet" or asks for analysis first, stop after the visual specification table and wait.

## Reverse Analysis First

Before writing code, inspect the reference and produce a concise visual specification table:

- Reference image width and height.
- Page background color.
- Content area top, right, bottom, and left margins.
- Overall layout model.
- Column count, column widths, and column gaps.
- Title position, font size, weight, line height, and color.
- Body font size, weight, line height, and color.
- Module heights and vertical gaps.
- Divider positions, color, thickness, and horizontal span.
- Exact text line breaks and punctuation.
- Alignment relationships across columns, headings, body, and dividers.
- Borders, radii, shadows, icons, marks, and other visible primitives.

Mark uncertain values as `待截图校准`. Keep the table short enough to act from.

## Implementation Rules

- Use HTML, CSS, and JavaScript. Prefer plain CSS and no dependencies unless the existing project already requires them.
- Keep all critical dimensions explicit: viewport, page width/height, margins, grid tracks, gaps, divider coordinates, font sizes, line heights, and fixed-format regions.
- Use Grid or Flex for controlled areas; avoid layouts that resize unpredictably from content.
- Preserve visible text, Chinese punctuation, spacing, and line breaks exactly.
- Use the closest available system CJK font when the original font is unknown, and record that font mismatch as a residual difference.
- Use real text and CSS shapes. Do not use the reference screenshot, a generated image, SVG snapshot, canvas raster, or screenshot crop as the whole page.
- Do not add icons, decorations, cards, shadows, rounded corners, animations, or explanatory text that are absent from the reference.
- Do not optimize for semantic elegance at the expense of visual fidelity.

## Browser Comparison Loop

After implementation, run a real browser and capture a full-page screenshot:

1. Start the page through the project's normal dev server, or open the HTML directly if it is standalone and works that way.
2. Set viewport to the target width and height with `deviceScaleFactor: 1`.
3. Capture a browser screenshot.
4. Compare against the reference.
5. Modify code directly for observed differences.

Perform at least three `run -> screenshot -> compare -> modify` rounds before completion unless the task is blocked by missing tools, missing reference data, or explicit user stop.

Check in this order:

1. Canvas and content area size.
2. Overall layout, column starts, column widths, and gaps.
3. Module positions and spacing.
4. Font size, weight, line height, and text color.
5. Text wrapping and manual line breaks.
6. Divider color, thickness, start/end, and vertical coordinates.
7. Bottom remaining space and small detail errors.

Use a pixel-diff tool when the current project or environment already has one. If no diff tool is available, use browser screenshots plus numeric measurements from image dimensions, DOM bounding boxes, computed styles, and coordinate checks; do not claim exact diff metrics that were not produced.

## Completion Standard

Only finish when these are true or explicitly blocked:

- Page structure matches the reference.
- Key element position errors are within about 3px.
- Main font size and line-height errors are within about 1px.
- Text wraps in the same places.
- Divider starts, ends, and vertical positions are substantially aligned.
- No visible element appears that is not in the reference.
- A final implementation screenshot is available and reviewed.
- Remaining objective differences are listed, especially font, browser rendering, unavailable original assets, or missing reference precision.

Final response should state the implementation path, final screenshot path, validation rounds, and residual differences. Do not claim 100% fidelity unless pixel evidence supports it.
