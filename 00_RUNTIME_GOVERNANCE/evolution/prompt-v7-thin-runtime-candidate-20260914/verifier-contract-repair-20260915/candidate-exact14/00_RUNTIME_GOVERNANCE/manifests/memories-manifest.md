# Memories Manifest

Read When: Before memory refresh, migration, closeout, or global runtime audit.
Owner: Project assistant.
Update Trigger: Memory mirror is refreshed, live memory changes materially, or closeout policy changes.
Validation: Compare live and portable counts, then run `python3 scripts/audit_portable_runtime.py`.

| Memory Layer | Path | File Count | Purpose |
| --- | --- | --- | --- |
| Live long memory | /Users/hinchamtsang/.codex/memories | 195 | Actual current memory content files; excludes .git metadata. |
| Portable memory | /Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories | 325 | Migration mirror content files; excludes .git metadata. |
| Staged delivery notes | memory_staging/post-delivery | 164 | Project-local closeout records. |
