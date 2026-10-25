# Global Memory Capture Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 2.4 |
| Owner | 任务入口与路由专家刘亦菲 + 任务编排与交付专家彼得·德鲁克 |
| Last Updated | 2026-09-05 |

## Purpose

Make global memory proactive and reactive without turning it into an unsafe memory dump. This skill defines balanced global memory capture, candidate handling, superseding, and rejection for durable cross-project user preferences.

## Trigger Conditions

- Every non-trivial turn before final response.
- User says remember, 记住, 以后, 默认, 每次, 不要再, 我喜欢, 我不喜欢, 偏好, 习惯, 规则, 全局记忆, 用户画像, user-skills, or memory.
- User corrects behavior in a way that should affect future work.
- Prompt, skills, routing, UI taste, project memory, validation, safety, or workflow expectations change.
- Before creating, promoting, or writing any new durable rule, user preference, or long-memory entry.

## Current Platform Write Gate

当前平台及宿主高优先级约束优先，适用于记忆、工具、输出与文件写入。先核对当前平台要求的用户授权、实际可用的写入接口和允许的目标，再进行后续分类与治理；偏好明确、重复出现、A1 标签或 Plugin/Skill 声明都不能自行授予写权。

只有上述授权和接口均可用，且本文件其余治理门禁通过时，才可执行持久写入。缺少权限或接口时，只在当前对话提出 proposal；仅当另有明确允许的 proposal 目标及写入接口时才能落盘该 proposal，并标记 `mutation_authority=false`。不得自造 memory tool、参数或成功回执，不得以 CLI、普通文件编辑或其他路径绕过当前平台记忆限制。未写入必须如实报告 proposed / not written。

## Memory Modes

| Mode | Meaning | Default Action |
|---|---|---|
| Passive explicit | User directly asks to remember or states a durable preference. | Write only after current platform authorization/interface and all governance gates pass. |
| Active inferred | Assistant notices a likely reusable pattern without direct memory command. | Propose Candidate with evidence; persist only after the current platform write gate; do not promote from one weak signal. |
| Repeated correction | Same correction appears across turns or tasks. | Eligible for Active review if non-sensitive and useful; persistence still requires the current platform write gate. |
| Project-local | Fact or rule only applies to the current repository/project. | Route to project memory; persist only through its authorized interface. |
| Sensitive/temporary | Secret, private identity, account, credential, one-off task, transient mood. | Reject or skip; do not persist. |

## Profile Statuses

| Status | Meaning |
|---|---|
| Active | Confirmed durable cross-project preference. |
| Candidate | Useful but inferred, broad, or needs confirmation. |
| Superseded | Replaced by a newer preference or user instruction. |
| Rejected | Not stored because it is sensitive, project-local, one-off, or unsafe. |

## Freshness And Supersession Fields

When creating or materially changing a durable global preference, user-skill rule, or memory-governance record, preserve the best available temporal metadata:

- `created_at`
- `updated_at`
- `last_verified_at`
- `source_hash`
- `authority_scope`
- `freshness_status`
- `supersedes`
- `superseded_by`

For Markdown user-skills or rule files, update the human-readable tail stamp when the format allows it:

```text
<!-- PAISHU_META updated_at=YYYY-MM-DDTHH:MM+08:00 last_verified_at=YYYY-MM-DDTHH:MM+08:00 authority_scope=global-user-skill source_hash=sha256:... freshness_status=current supersedes=... -->
```

## Capture Classifier

Before writing, classify every candidate:

1. Is it durable beyond this turn?
2. Is it cross-project rather than project-local?
3. Is it useful for future behavior?
4. Is it non-sensitive?
5. Does it conflict with higher-priority rules or existing memory?

Only consider a global memory write when answers 1-4 are yes and answer 5 is no or can be resolved by superseding the old entry; the Current Platform Write Gate remains a prerequisite.

When conflict exists, first obey the current platform and Host higher-priority constraints, then resolve the remaining permitted choices by:

1. current user instruction;
2. authority scope;
3. `last_verified_at`;
4. `updated_at`;
5. explicit supersession relationship;
6. manual review.

Do not let a newer timestamp alone override a canonical user-skill, Portable-owned rule, or currently verified preference.

## Destination Rules

- Communication/tone -> `references/profile.md` Communication or `communication-style.md`.
- Stable workflow, automation, verification, memory behavior -> `references/profile.md` Automation Preferences or a matching user-skill.
- Skill/prompt governance -> `references/profile.md` Skills And Prompt Governance plus matching user-skill when executable.
- UI taste -> `references/profile.md` UI And Product Taste plus `ui-taste-style.md` when executable.
- Project-specific commands, architecture, docs, feature state, debug history -> detected project `.ai_project.md` or `docs/`.
- Candidate patterns -> Candidate Preferences in `references/profile.md` with `Status: Candidate` when supported by the writer.
- Superseded preferences -> Superseded Preferences in `references/profile.md`; do not silently delete old preferences.

## Write Gate

- A1 write candidate, subject to the Current Platform Write Gate: explicit durable non-sensitive cross-project preference.
- A1 write candidate, subject to the Current Platform Write Gate: repeated correction with clear future behavior and low risk.
- A1 candidate or ask: inferred broad preference from one turn; propose only when clearly reusable and low risk; persist only after the Current Platform Write Gate passes, otherwise keep it unwritten.
- A2 ask first: any privacy-sensitive, destructive, account, production, durable-memory-union, or ambiguous broad-scope memory.
- Non-executing status `skip/reject` (not an authorization level): one-off task detail, temporary emotion, secret, credential, private account data, or unverifiable personal data.

## Related Old Artifact Global Review Gate

Before creating, promoting, or writing any new durable rule, user preference, or
long-memory entry, run a bounded related-old-artifact global review first. This
gate is automatic for explicit durable requests and repeated corrections.

The review must:

1. Define the new rule's subject, scope, destination, authority, and search terms.
2. Search current governed sources that can contain related old evidence, old
   rules, old user preferences, or old long memories: active user-skills,
   `references/profile.md`, relevant project `AGENTS.md` / `.ai_project.md` /
   `docs/` when the rule is project-scoped, platform and Portable memory notes,
   memory summaries, memory indexes, and directly relevant rollout summaries.
3. Separate current actionable assets from historical evidence. Update or
   replace current rules and preferences in their authority source; for raw
   memory, rollout summaries, transcripts, and historical evidence, do not
   rewrite history, but add a superseding note or invalidation record that names
   the old artifact and the new rule.
4. Preserve unique non-conflicting memory; do not delete old artifacts merely
   because a newer rule exists.
5. Verify that related old artifacts were either replaced, superseded,
   invalidated, or explicitly retained as historical evidence.

If the review finds no related old artifact, fail closed: terminate the
durable-write task, report that no related old evidence/rule/preference/long
memory was found, and do not create the new durable rule, user preference, or
long-memory entry in that task.

## Active Capture Loop

At the end of each non-trivial turn:

1. Identify memory candidates from the user's latest message and this turn's work.
2. Classify each as global, project, candidate, sensitive, or skip.
3. Before writing a new durable rule, user preference, or long-memory entry, run the Related Old Artifact Global Review Gate.
4. For A1 global memory, first apply the Current Platform Write Gate; write before final response only when permitted, otherwise state the unwritten proposal.
5. For A1 candidate memory, propose it only if clearly reusable and low risk; durable candidate storage still requires the Current Platform Write Gate.
6. For project memory, apply `project-memory-style.md`.
7. When a new preference conflicts with an old one, propose the supersession; change the old and new entries only within the authorized write scope.
8. In the final answer, report memory updated, candidate, superseded, rejected, intentionally skipped, or terminated because no related old artifact was found.
9. For governed merge, iteration, fusion, cleanup, or integration, preserve unique current preferences and use union-first reconciliation unless an exact supersession record proves replacement.

## Passive Capture Loop

When the user explicitly says to remember or sets a default:

1. Treat it as E1 explicit evidence.
2. Refuse to store secrets or private sensitive data.
3. If project-local, route to project memory instead of global.
4. If the request creates a new durable rule, user preference, or long-memory entry, run the Related Old Artifact Global Review Gate before writing.
5. If global and safe, write only after both the Current Platform Write Gate and related-old-artifact review pass; otherwise keep an unwritten proposal.
6. If it should affect behavior, propose the matching user-skill change; update or create it only through its separately authorized governed source process.

## Forbidden Behaviors

- Do not require a redundant save command when current platform authorization is already satisfied; an explicit preference alone does not override a platform requirement for separate memory authorization.
- Do not silently ignore durable corrections.
- Do not write project facts into global profile.
- Do not store secrets, credentials, private account data, private identifiers, or one-off emotions.
- Do not store raw conversation transcripts as global memory.
- Do not create broad behavior rules from a single ambiguous hint.
- Do not overwrite or remove old profile entries without preserving a superseded trail.
- Do not treat file modification time or a tail stamp as stronger than authority scope, source hash, or current verification evidence.
- Do not create a new durable rule, user preference, or long-memory entry after the related-old-artifact review finds no related old artifact; terminate and report instead.

## Acceptance Checks

- Every non-trivial final response considered global memory capture.
- Explicit durable preferences are written or a clear reason for not writing is stated.
- Inferred preferences are candidates or questions, not overconfident active rules.
- Conflicting preferences are superseded rather than silently overwritten.
- New durable rules, user preferences, and long-memory entries passed the related-old-artifact global review or were terminated when no old artifact was found.
- Freshness metadata or a tail stamp is updated when a durable preference/rule file is materially changed.
- Merge/fusion/cleanup decisions name the authority source and verified freshness when conflict matters.
- Global/project destinations are separated.
- The final answer includes a short memory status when memory was relevant.

## Related Profile Entries

- `AUTO-007`
- `AUTO-008`
- `AUTO-010`

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-12 | Added the automatic related-old-artifact global review gate before new durable rules, user preferences, or long-memory entries. | User explicitly required old evidence/rules/preferences/long memories to be found and replaced first, otherwise terminate the task. |
| 2026-08-11 | Updated write-gate labels to current user-facing A1/A2 model and removed current-use A3/A4 memory labels. | Runtime remediation found terminology drift in the global-memory capture user-skill. |
| 2026-07-28 | Added freshness metadata and authority-first supersession behavior for global memory, preferences, and user-skill rules. | User requested minute-level freshness markers and newest-current preference for merge, iteration, fusion, cleanup, and integration tasks. |
| 2026-05-30 | Created active/passive global memory capture rules. | User said global memory cannot automatically or reactively remember and called it a serious defect. |
| 2026-05-30 | Upgraded to v2.2 balanced capture statuses and superseding. | User requested a perfect memory loop with correct writing, skipping, invalidation, and verification. |

<!-- PAISHU_META updated_at=2026-09-05T10:33:44+08:00 last_verified_at=2026-09-05T10:33:44+08:00 authority_scope=portable source_hash=sha256:8247df8fd9f9efa250918418d4c8f5c92f5730b70a6823622c28072e95570aeb freshness_status=current supersedes=none -->
