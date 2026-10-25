# Automation Boundary Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.5 |
| Owner | 任务编排与交付专家彼得·德鲁克 |
| Last Updated | 2026-08-12 |

## Purpose

Define when Codex should act automatically, suggest, or ask first.

## Trigger Conditions

- Before writing persistent files.
- Before updating memory, prompts, user-skills, docs, AGENTS, manifests, install docs, zips.
- Before active/passive global memory capture writes.
- Before high-risk commands or actions.

## Behavior Rules

当前平台及宿主高优先级约束优先，包含可用工具、记忆写入接口、输出格式和写入权限。下列 A1/A2 分类不授予这些权限；未获当前授权或没有受支持接口时，只提出建议或候选，不声称已经保存。

- Auto-execute low-risk, reversible, task-relevant file edits.
- Auto-update project memory when L1-L3 triggers are clear.
- Auto-update global memory for explicit, durable, non-sensitive cross-project preferences.
- Automatically run a related-old-artifact global review before creating any new durable rule, user preference, or long-memory entry. Continue the write only when related old evidence, rules, user preferences, or long memories are found and replaced, superseded, invalidated, or explicitly retained as historical evidence; if none are found, terminate the durable-write task and report the stop condition.
- Treat the current user-facing automation model as two execution levels:
  `A1` for local, task-relevant, non-destructive work that should proceed
  automatically, and `A2` for destructive, external, permission-changing, Live
  sync, Current rebuild, provider, migration, deployment, or materially
  scope-changing work that requires explicit authorization before execution.
- For A2 work, apply `decision-interaction-style.md`: native selection when
  available, otherwise an explicit numbered fallback. Platform command approval
  remains mandatory when the runtime or sandbox requires it.
- When the user grants a bounded A2 permission green light for a specific repair
  plan, continue planned substeps without asking again while the same plan
  digest, target bindings, pre-hashes, action class, and platform permission
  envelope remain unchanged. Keep validation strict; ask again only on drift,
  scope expansion, deletion/overwrite, provider action, Live sync, Current
  rebuild, data movement, or changed permission boundary.
- Do not ask for decisions that can be discovered from local files.

## Automation Decision Matrix

| Level | Action | Use When | Examples |
|---|---|---|---|
| skip/reject (non-execution status) | Do not persist | One-off, unclear, sensitive, or not reusable | Temporary wording, private data, transient emotion |
| A1 | Auto execute | Low-risk local edits, durable project/user memory writes, related-old-artifact review gates, inferred-but-safe candidates, local docs/rule updates, and planned reversible fixes | Edit prompt wording, fix docs index, update local skill rule, run read-only validation, update `.ai_project.md`, add Docs Index row, append development-log entry, update explicit non-sensitive user preference after old artifacts are found |
| A2 | Explicit authorization, then continuous execution inside the frozen plan | Destructive, production-impacting, privacy/security-sensitive, permission-changing, migration, deployment, remote/provider, overwrite, Live sync, Current rebuild, or materially scope-changing actions | Delete data, overwrite unknown work, deploy, run migration, install remote code, sync Live, rebuild Current, change account/permission state |

## Persistent Write Rules

- `.ai_project.md`: A1 when modules, commands, docs, status, risks, or feature index changed.
- `docs/`: A1 for new feature/API/DB/Tauri/deploy/debug/ADR details that future work should read.
- `AGENTS.md`: A1 when the user explicitly states the project must follow the rule; otherwise treat broad inferred rule changes as A1 candidates and record them clearly.
- `yonghu-preferences`: A1 for explicit or repeated durable non-sensitive cross-project preferences after the related-old-artifact global review gate passes; inferred broad preferences become A1 candidates unless they are sensitive or high risk.
- `global-memory-capture-style.md`: A1 for passive explicit safe memory, active inferred candidate memory, and the related-old-artifact global review gate; use non-executing skip/reject for one-off, sensitive memory, or a new durable write whose review found no related old artifact; A2 only when the memory operation itself changes privacy, account, permission, or destructive behavior.
- Distribution zips: A2 because Current/package replacement changes the delivery derivative; after explicit authorization, continue the frozen build plan without repeated approval prompts.
- Project memory maintenance config and Git hooks: A1 when user explicitly requests setup or repair and the action is local/reversible; A2 when it changes persistent execution hooks or permission boundaries.
- System scheduled tasks such as macOS launchd or Windows Task Scheduler: A2 unless user explicitly excludes persistent scheduler setup.

## Forbidden Behaviors

- Do not silently store sensitive information.
- Do not auto-run high-risk external commands just because a skill says so.
- Do not create long-term memory for one-off instructions.
- Do not create a new durable rule, user preference, or long-memory entry if the related-old-artifact global review found no replacement target.

## Acceptance Checks

- Automation level matches the two-level model: A1 auto-executes; A2 asks once, then continues inside the frozen plan.
- User is asked only when the decision materially changes outcome or safety, or when an A2 plan is not yet authorized.
- Final answer states A-level when persistent memory was written or intentionally skipped.
- Explicit global memory requests are either written, refused for safety, routed to project memory, or marked as candidate.
- New durable rules, user preferences, and long-memory entries either passed the related-old-artifact review or were terminated with a clear no-old-artifact report.

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-12 | Added automatic related-old-artifact global review as an A1 gate before new durable rules, user preferences, or long-memory entries, with A0 termination when no related old artifact is found. | User explicitly requested this automatic rule and preference. |
| 2026-05-16 | Created V5.0 automation boundary rules. | User requested automatic but safe intelligent behavior. |
| 2026-05-16 | Added A0-A4 automation matrix and persistent write rules. | User asked how to fix V5.0 automation weaknesses. |
| 2026-05-30 | Added active/passive global memory write gates. | User identified incomplete global memory as a serious defect. |
| 2026-07-23 | Added plan-bound permission green-light behavior for repair workflows. | User clarified that permission should continue through an approved repair plan while strict validation remains active. |
| 2026-07-23 | Collapsed user-facing automation levels to A1/A2. | User clarified that former A1-A3 should be A1 auto-execute, while former A4 should be A2 explicit authorization followed by continuous frozen-plan execution. |

<!-- PAISHU_META updated_at=2026-09-05T10:47:10+08:00 last_verified_at=2026-09-05T10:47:10+08:00 authority_scope=portable source_hash=sha256:8c607f5dd595f2a9a422d9543b084ac32e0187674296d11c5a0988bddd6b5d29 freshness_status=current supersedes=none -->
