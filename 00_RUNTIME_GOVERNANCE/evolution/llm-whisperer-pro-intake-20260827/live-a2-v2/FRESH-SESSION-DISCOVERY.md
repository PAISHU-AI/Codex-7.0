# Fresh-Session Runtime Discovery

Status: `fresh_session_discovery_fail`

A newly started read-only agent session did not list exact Skill name `llm-whisperer-pro` in its
session-provided `Available skills` catalogue.

The same session independently confirmed:

- `/Users/hinchamtsang/.codex/skills/llm-whisperer-pro/SKILL.md` exists;
- frontmatter name is `llm-whisperer-pro`;
- `metadata.version` is `3.1.1`;
- the explicit-only trigger and routing boundaries are present.

Filesystem existence is not treated as catalogue discovery. No files were written by the probe.
The remaining boundary is a Host catalogue refresh/restart or a genuinely new top-level Codex task
after runtime refresh; no additional Live mutation is justified by this result.
