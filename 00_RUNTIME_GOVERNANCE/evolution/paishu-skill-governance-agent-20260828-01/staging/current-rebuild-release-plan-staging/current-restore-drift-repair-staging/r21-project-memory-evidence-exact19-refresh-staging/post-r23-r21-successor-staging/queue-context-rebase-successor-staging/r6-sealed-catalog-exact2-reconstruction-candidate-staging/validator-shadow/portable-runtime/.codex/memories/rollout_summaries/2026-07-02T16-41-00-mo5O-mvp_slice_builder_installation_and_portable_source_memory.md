thread_id: 019f23b4-8170-7c23-93f2-1f496a01b298
updated_at: 2026-07-14T22:08:42+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/03/rollout-2026-07-03T00-41-00-019f23b4-8170-7c23-93f2-1f496a01b298.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# The user asked to install two candidate MVP skills, then approved a safer merged replacement, and also asked to remember a portable-source-first workflow for future dragged-in skills.

Rollout context: workspace `/Users/hinchamtsang/GPT Codex PAISHU HONE `; the work centered on reviewed incoming skills, portable/live runtime sync, and skill-routing/memory governance. The user’s explicit preference during the earlier part of the thread was that when they drag in a new `.skill`, it should first be saved inside `GPT Codex PAISHU HONE` and only then installed.

## Task 1: Review and install the incoming MVP skill(s)
Outcome: success

Preference signals:
- The user said: "听你的，你执行吧" after being told the two candidate skills should not be installed as-is, indicating they wanted the assistant to take the recommended route without extra negotiation.
- The user also earlier said: "以后我拖进来的skill，你需要保存在“GPT Codex PAISHU HONE”然后再安装，这个你也要保存在长记忆中" -> this establishes a durable portable-source-first install preference for future skill imports.

Key steps:
- The assistant audited both candidate packages (`mvp-builder.skill` and `mvp skill.zip` / `prototype-war-room`) with static inspection and live execution.
- Findings from testing were that `prototype-war-room` was the better base but still had issues: risk content could be misclassified, Chinese extraction was weak, and the ingest path needed safety bounds.
- Rather than installing either raw package, the assistant created a new canonical skill `mvp-slice-builder` in the portable runtime, with `FRAME / SLICE / BUILD / RED-BLUE / REFRESH` modes, standard-library parsing, secret redaction, ZIP safety limits, packet validation, and tests.
- The assistant then synchronized that skill plus exact routing/index metadata to the live runtime and verified parity.

Failures and how to do differently:
- The first implementation pass misclassified a Chinese CRM workflow as `R1`; the assistant fixed the risk-tier logic and re-ran tests.
- Route-verification initially pointed at an outdated script name; the correct current audit scripts were then identified and used.
- Final release gate still showed pre-existing memory diffs, so the assistant did not overwrite global memories to hide them.

Reusable knowledge:
- `mvp-slice-builder` is now the canonical eval-first MVP vertical-slice skill in this workspace family.
- It is intentionally bounded to prototype slicing and should hand production ownership to `agent-product-delivery-lead`; broad roadmap/planning remains with `blueprint` / planning skills.
- Portable/live parity mattered: the assistant only synchronized the exact new skill and exact routing entries, not unrelated memory drift.

References:
- [1] Portable canonical skill: `portable-runtime/.codex/skills/mvp-slice-builder/SKILL.md`
- [2] Live installed skill: `/Users/hinchamtsang/.codex/skills/mvp-slice-builder/SKILL.md`
- [3] Regression coverage added under `portable-runtime/.codex/skills/mvp-slice-builder/tests/` (5 tests total, all passing on final run)
- [4] Final validation evidence: portable/live skill parity `ok: true`, runtime version `5.4`, role contract `ok: true`, and final release gate only blocked by pre-existing `codex_memories` drift

## Task 2: Record the portable-source-first install preference
Outcome: success

Preference signals:
- The user explicitly requested: "以后我拖进来的skill，你需要保存在“GPT Codex PAISHU HONE”然后再安装，这个你也要保存在长记忆中" -> this is a durable workflow preference, not a one-off task detail.
- Earlier context reinforced that they want the project folder to act as the transferable package they can carry to a new computer.

Key steps:
- The assistant wrote the preference into long-term memory as an ad hoc note, after confirming it was non-sensitive and cross-project.
- The stored rule says dragged-in `.skill` packages should first be saved into `/Users/hinchamtsang/GPT Codex PAISHU HONE /精品skill/` or the appropriate portable source folder in that project, and only then installed into `$CODEX_HOME/skills`.

Failures and how to do differently:
- None material; this was a clean explicit-memory write.

Reusable knowledge:
- Future skill imports should default to a portable-source-first workflow: save under the project root first, then install from the saved copy.
- Do not overwrite or delete existing saved skill packages without confirmation; preserve both on name conflicts until the user decides.

References:
- [1] Memory note path: `/Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/20260703-skill-import-portable-source.md`
- [2] The note records the rule: save incoming `.skill` packages into `GPT Codex PAISHU HONE` before installation, then install from that saved copy
- [3] The rollout also preserved evidence that `.skill` archives may store `SKILL.md` either at archive root or under a top-level folder, so validation should check `(^|/)SKILL\.md$`

