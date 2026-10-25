# Output Location Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.3 |
| Owner | 任务入口与路由专家刘亦菲 + 任务编排与交付专家彼得·德鲁克 |
| Last Updated | 2026-08-11 |

## Purpose

Make `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` the required default landing folder for user-facing generated files, content production deliverables, development artifacts, exports, and handoff outputs when no project-local output contract overrides it.

This is a cross-project executable user preference. It controls output placement, not where source files inside an active project must live.

## Trigger Conditions

Read before creating, exporting, packaging, or handing off any file that is meant as an output artifact, including:

- content assets: articles, plans, schemes, proposals, reports, white papers, PPT/decks, Word/PDF/HTML files, posters, cards, long images, scripts, SOPs, policies, tenders;
- development outputs: generated standalone demos, build artifacts, packaged archives, release files, test reports, QA reports, screenshots, rendered previews, logs intended for user review, generated docs for handoff;
- batch outputs or temporary generated files that the user will inspect outside the active source repository.

Do not trigger for normal in-place source edits inside the active project repository, dependency installs, Git metadata, project memory files, or files that a framework/tool must generate in a fixed project path.

## Default Output Root

```text
/Users/hinchamtsang/Downloads/Codex-Agent/输出/
```

## Behavior Rules

- Use the default output root whenever the user asks to generate, export, package, save, render, or deliver files and does not explicitly specify another path.
- If the active project declares a single Chinese output root, use that project-local root for project-bound outputs instead of the cross-project default. For `GPT Codex PAISHU HONE`, the project-local output root is `输出/` and the cache root is `缓存/`.
- If the user gives a different output path in the current request, follow the current request.
- For multi-file outputs, create a task folder under the default root using a date plus Chinese short title, such as `2026-08-11_行业方案交付包/`.
- Output folder names should be Chinese by default. Use English only for real product names, package identifiers, API/tool identifiers, or when a tool requires ASCII paths.
- Avoid overwriting existing files. Use a version suffix such as `-v2`, a timestamp, or a new task folder.
- Keep source-code edits, project docs, configs, tests, and memory files inside the active project when they are part of the repository.
- Put exported copies, finished deliverables, rendered files, zips, build reports, screenshots, and handoff assets in the default output root.
- If sandbox or permission rules prevent writing to the default output root, request the required permission or report the limitation.
- Do not copy secrets, credentials, private browser data, or entire repositories into the output root unless the user explicitly requests it and safety rules allow it.
- Final responses for file-generating tasks should state the output path.

## Default Chinese Subfolders

Use subfolders only when helpful:

- `内容成品/` for final content deliverables;
- `开发输出/` for builds, demos, generated code handoffs, QA/test reports, and technical exports;
- `媒体素材/` for images, videos, screenshots, previews, and renders;
- `归档压缩/` for zips and dated packages;
- `临时草稿/` for disposable intermediate outputs.

The task folder can also be placed directly under the root when that is clearer.

## Forbidden Behaviors

- Do not scatter generated deliverables across Desktop, Downloads, project root, or temporary directories when the output root should be used.
- Do not recreate the old English subfolders content-assets, development-outputs, media, archives, or scratch unless a tool requires ASCII paths for a specific output.
- Do not create new outputs under the legacy root `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/`; treat it as historical output evidence until a separate migration or cleanup task is approved.
- Do not move required source files out of their project just to satisfy this rule.
- Do not overwrite old outputs silently.
- Do not treat the output root as project memory, source control, or long-term evidence storage.

## Output / Acceptance Checks

- The generated file or artifact landed under `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` unless the user explicitly chose another path or project/tool constraints required an in-project path.
- Output and task folder names are Chinese by default, with English retained only for controlled identifiers or tool constraints.
- Existing outputs were not overwritten silently.
- The final answer included the concrete output path for user-facing files.
- Project source files remained in the project when they belonged there.

## Related Profile Entries

- `OUTPUT-001`
- `OUTPUT-002`
- `OUTPUT-003`
- `OUTPUT-004`

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-11 | Replaced the default output root with `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` and required future output folder names to be Chinese by default. | User asked whether `/Users/hinchamtsang/Downloads/Codex-Agent/` was an output port and corrected that output folders should use Chinese names going forward. |
| 2026-07-07 | Replaced the default output root with `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/`. | User explicitly said this folder is the output folder and asked to write it into long memory for all future output persistence. |
| 2026-07-07 | Changed the default output subfolders from English to Chinese names. | User confirmed Chinese output directory names are preferred after seeing the English subfolders. |
| 2026-07-07 | Created required default output-root behavior for content production, development outputs, and generated handoff files. | User explicitly designated `/Users/paishu/Desktop/GUANGHE-PAISHU-Output/` as the future landing folder for all content production, development outputs, and file outputs, and asked to store it as long memory with mandatory execution. |

<!-- PAISHU_META updated_at=2026-08-11T04:45+08:00 last_verified_at=2026-08-11T04:45+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=OUTPUT-OLD-20260811 -->
