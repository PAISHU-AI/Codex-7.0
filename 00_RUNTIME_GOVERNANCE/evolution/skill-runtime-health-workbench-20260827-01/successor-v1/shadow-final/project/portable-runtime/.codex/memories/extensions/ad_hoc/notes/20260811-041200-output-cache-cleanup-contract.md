# Output Cache Cleanup Contract

User preference update from 2026-08-11:

- In `GPT Codex PAISHU HONE`, future generated outputs should use one workspace output root only: `输出/`.
- Future caches, temporary render work, QA intermediates, probes, and build caches should use one workspace cache root only: `缓存/`.
- When a generated file or generated content is wrong and the user asks to correct it, remove the wrong generated file/content instead of leaving stale copies around.
- After each task completes, remove task-scoped temporary render, QA, and intermediate artifacts unless they have been explicitly promoted to a retained deliverable or governed evidence.
- Daily task outputs should continue under the daily output line now rooted at `输出/每日任务/电商运营公众号文章/`.

Validation note: This is an ad-hoc memory update request promoted to Canonical Portable and mirrored in Live memory for parity.
