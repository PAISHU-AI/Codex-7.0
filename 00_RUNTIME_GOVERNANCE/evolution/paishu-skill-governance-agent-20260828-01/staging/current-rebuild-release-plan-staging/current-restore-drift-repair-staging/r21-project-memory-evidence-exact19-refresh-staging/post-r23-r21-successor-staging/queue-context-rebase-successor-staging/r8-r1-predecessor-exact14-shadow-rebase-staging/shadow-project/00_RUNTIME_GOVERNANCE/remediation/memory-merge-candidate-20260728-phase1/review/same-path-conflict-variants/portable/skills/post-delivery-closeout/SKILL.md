---
name: post-delivery-closeout
description: Run the GPT Codex PAISHU HONE post-delivery closeout after validation is done, especially when a delivery should stage memory, optionally sync live memory, and clean safe junk before the final response.
argument-hint: "[project-root] [title] [summary]"
disable-model-invocation: true
user-invocable: true
allowed-tools:
  - Read
  - Grep
  - Bash
---

# Post-Delivery Closeout

## When to use

Use this skill after a delivery in `/Users/hinchamtsang/GPT Codex PAISHU HONE` is validated and before sending the final response, especially for PPT, toolkit, runtime, skill, migration, prompt, source, or packaged-output work.

Typical triggers: "finish delivery", "close out", "sync memory", "cleanup after delivery", "stage durable memory", or when a task changed deliverables under the PAISHU workspace.

Do not use this skill for unrelated repositories or when the task explicitly says not to write memory notes or not to clean the workspace.

## Inputs / context to gather

1. Confirm the project root is `/Users/hinchamtsang/GPT Codex PAISHU HONE`.
2. Confirm validation is already complete and collect the exact validation result text.
3. Gather:
   - delivery title
   - short summary
   - one or more deliverable paths
   - one or more validation lines
   - optional durable memory line for future runs
4. Decide whether the memory is durable enough to sync into live Codex memory.
5. Decide whether cleanup should stay dry-run or use `--apply-clean`.

## Procedure

1. Read the local rule and commands first.
   - `docs/operations/post-delivery-automation.md`
   - `scripts/post_delivery_closeout.sh --help`
2. Build the closeout command.
   - Minimum:
     ```bash
     scripts/post_delivery_closeout.sh \
       --title "交付标题" \
       --summary "交付摘要" \
       --deliverable "output/path" \
       --validation "验证结果"
     ```
   - Add `--memory "..."` only for durable reusable memory.
   - Add `--sync-live-memory` only when the memory should affect future Codex sessions.
   - Add `--apply-clean` only when it is safe to delete known junk immediately.
   - Add `--include-output-junk` only when output folders should also be scanned for safe junk.
3. Run the command from the project root.
   - The command stages a note under `memory_staging/post-delivery/`.
   - With `--sync-live-memory`, it also writes the same note into `$HOME/.codex/memories/extensions/ad_hoc/notes/`.
   - Cleanup is dry-run by default.
4. Check the outputs.
   - Capture the staged note path.
   - If live sync was requested, capture the live note path.
   - Capture the cleanup summary (`cleanup_targets=...` or `cleanup_deleted=...`).
5. Apply the external-source boundary.
   - Keep large source clones such as `codex-paishu` under `/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/`.
   - Exclude those clones from `portable-runtime/`, colleague packs, and standard migration bundles.
6. Report the result in the final response.
   - State whether memory was only staged or also synced live.
   - State whether cleanup was dry-run or applied.
   - If side effects were blocked, report the command, the staged note path, and the dry-run cleanup output.

## Efficiency plan

1. Reuse the checked-in shell wrapper instead of calling the Python scripts separately unless debugging the closeout path.
2. Keep `--memory` to one dense durable sentence; do not dump long delivery notes into live memory.
3. Default cleanup to dry-run unless the task clearly benefits from immediate deletion.
4. Skip `--include-output-junk` unless output folders actually accumulated safe junk.
5. Stop after the wrapper reports staged/live note paths and cleanup status; do not inspect unrelated files.

## Pitfalls and fixes

- Symptom: final response is sent with no durable delivery note.
  - Likely cause: closeout was skipped after validation.
  - Fix: run `scripts/post_delivery_closeout.sh` before replying, or at minimum stage the note and report that live sync/cleanup did not run.
- Symptom: live memory gets cluttered with one-off details.
  - Likely cause: `--sync-live-memory` was used for temporary or low-signal notes.
  - Fix: sync live memory only for reusable rules, boundaries, or validated facts that should affect future sessions.
- Symptom: expected project files disappear.
  - Likely cause: `--apply-clean` was used without understanding the cleanup scope.
  - Fix: check the dry-run output first; the cleaner should only touch `.DS_Store`, `__pycache__/`, `.pytest_cache/`, `.pyc`, and `.pyo`.
- Symptom: migration bundles become oversized.
  - Likely cause: external source clones were treated as portable assets.
  - Fix: keep large clones under `Downloads/GPT-Codex-PAISHU-HONE-external-source/` and exclude them from portable packs.

## Verification checklist

1. Validation was already completed before closeout.
2. The command ran from `/Users/hinchamtsang/GPT Codex PAISHU HONE`.
3. A staged note path under `memory_staging/post-delivery/` was produced.
4. If `--sync-live-memory` was used, a live note path under `$HOME/.codex/memories/extensions/ad_hoc/notes/` was produced.
5. Cleanup status was reported as dry-run or applied.
6. Any durable memory synced live is concise and secret-free.
7. Large external source clones remain outside portable-runtime and normal migration bundles.
