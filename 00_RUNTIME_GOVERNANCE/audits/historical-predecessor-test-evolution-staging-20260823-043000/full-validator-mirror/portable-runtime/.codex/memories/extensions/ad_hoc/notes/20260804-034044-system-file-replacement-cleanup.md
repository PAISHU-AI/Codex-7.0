# System File Replacement Cleanup Preference

created_at: 2026-08-04T03:40:44+08:00
authority_scope: global-user-preference-candidate
freshness_status: current
evidence: User said: 以后修改系统文件，需要写完新文件后，核对无错误，立刻删除旧文件

## Preference

For future system/runtime/prompt/skill/governance file modifications, when the task creates or writes a replacement file for an old system file, Codex should verify the new file first, then immediately remove the superseded old file instead of leaving parallel stale copies.

## Safety Boundary

Apply this only when the old/new relationship is exact, the new file has passed the relevant validation, and deleting the old file will not remove unique current memory, required audit evidence, queue lineage, historical record, active references, rollback-independent Current blockers, secrets review material, or another protected authority surface. Deletion still requires exact path, current scope, and platform permission when the sandbox or runtime requires it. If verification fails, references are unresolved, or authority is ambiguous, keep the old file and report the blocker.

## Intended Behavior

Treat this as a durable cleanup preference for system-file replacement workflows and translate it into the applicable user-skill or project governance rule the next time that rule surface is edited.
