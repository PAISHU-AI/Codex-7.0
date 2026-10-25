# HTML Text Editing Default Preference

created_at: 2026-08-07T02:20:57+08:00
updated_at: 2026-08-07T02:20:57+08:00
last_verified_at: 2026-08-07T02:20:57+08:00
authority_scope: global-user-preference-candidate
freshness_status: current
source: explicit_user_request
sensitivity: normal

## User Preference

PAISHU wants all future generated HTML pages to include a built-in "文字可编辑" feature by default.

## Executable Rule

When generating any standalone HTML page, HTML design source, HTML report, HTML preview, HTML demo, or HTML delivery artifact for PAISHU, add an editor control cluster in the top-right corner:

- an "编辑模式" switch, off by default;
- when enabled, clicking visible text directly makes that text editable in place;
- edited text should preserve the current layout as much as possible and should not require opening developer tools;
- include one-click "保存" for the current edited state;
- include one-click "导出 HTML" that downloads or writes a new HTML file containing the edited text.

## Implementation Contract

- Prefer self-contained HTML/CSS/JS with no external runtime dependency unless the project stack already provides a better local mechanism.
- Use `contenteditable` or an equivalent safe in-app editing mechanism for text nodes/elements.
- Keep edit controls visually restrained and fixed in the upper-right corner.
- Exported HTML should include the current edited text and should not include transient selection/focus styling.
- If the target deliverable must be script-free, style-free, class-free, or platform-copyable, such as strict WeChat public-account body HTML, keep a separate editable source HTML with the editor controls and provide/export a clean publishable HTML variant that satisfies the platform constraints.
- Do not use this rule to change the user's locked source text, factual claims, or design theme unless the user edits the text or explicitly asks for content changes.

## Long Memory Summary

Default future PAISHU-generated HTML files should be text-editable by the user: top-right edit-mode switch, click-to-edit visible text, save, and export a new HTML file. For constrained publish channels that forbid scripts or editor chrome, preserve an editable source HTML and export a clean channel-compatible HTML.

<!-- PAISHU_META updated_at=2026-08-07T02:20+08:00 last_verified_at=2026-08-07T02:20+08:00 authority_scope=global-user-preference-candidate source_hash=unknown freshness_status=current supersedes=none -->
