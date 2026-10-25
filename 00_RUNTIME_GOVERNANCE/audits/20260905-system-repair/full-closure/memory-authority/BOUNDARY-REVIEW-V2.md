# Memory classification v2: structure evidence and retained uncertainty

Status: complete for this bounded structure inspection; memory acceptance remains manual_check.
This is a new classification receipt, not a replacement or retroactive pass for v1. The original 107-difference snapshot and raw-line fingerprints are preserved unchanged.

## Exact result

The three aggregate entry names are exactly `MEMORY.md`, `memory_summary.md`, and `raw_memories.md`. Their location is a protected Host memory interface under the current platform instructions; names alone do not establish their historical author or semantic validity.

Inspected only the first 80 lines of each regular file within the two memory `rollout_summaries` and `skills` subtrees. Recorded presence of metadata keys and fixed generator patterns, without recording values, titles, body text, source URLs, IDs or paths. No referenced `rollout_path` was opened; no sessions were accessed. All inspected file hashes still match v1.

| Structure class | Portable | Live | Interpretation |
| --- | ---: | ---: | --- |
| Rollout metadata quartet: thread_id + updated_at + rollout_path + cwd | 204 | 119 | Host-generated **candidate**, recognizable thread-summary structure; historical generation not proven |
| Rollout missing quartet in bounded header | 3 | 0 | Unknown legacy; only schema_version among tested keys detected |
| Memory Skill name/description frontmatter | 6 | 6 | Recognizable Skill format, generator/ownership unknown |
| Exact aggregate entry names | 3 | 3 | Protected named interface; not evidence of content validity |
| extensions/ad_hoc/notes | 104 | 104 | User-request note append interface; no authorship or past-request proof inferred |
| Other extensions + automations | 5 | 5 | Unknown legacy, no direct-write permission |

No inspected header matched the fixed explicit `generator: codex/openai` or `generated_by: codex/openai` marker. Absence within 80 lines is not proof that a marker does not exist elsewhere. This review did not broaden into prose or full document interpretation to resolve it.

Across the original **107 differing paths**, the stricter v2 classification is:

- **100** structure-identifiable Host-generated candidates;
- **3** exact aggregate interfaces;
- **4** unknown legacy: three same-path rollout conflicts whose Portable header lacks the quartet, plus one memory Skill conflict.

Portable has 14 unknown legacy files overall (3 rollout + 6 memory Skill + 5 other); Live has 11 (6 memory Skill + 5 other). Equality elsewhere remains observational only. All 104 note files remain byte-identical between roots in v1. Structure classification does not validate their content or prior user authorization.

## Platform instruction basis

The current developer memory interface explicitly states:

> You can update the memories **only** when explicitly asked by the user.

> Write your update in /Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/

> Do not try to edit the memory files yourself, only add one update note in /Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/

These are active platform/developer instructions, not claims sourced from a memory artifact or a project file. The Host handoff additionally prohibits direct aggregate/summary/rollout writes and sessions access. Neither a project Portable authority assertion nor an A2/legacy A4 approval overrides these constraints. Current explicit note-writing permission is an append request interface; it does not authorize a mirror to overwrite its existing files.

Thus **write protection does not depend on proving that a file was Host-generated**. Even the four structurally unknown differing paths remain outside the current direct memory-write surface. Keep all 107 differences visible and unresolved; do not label the unknown group derived or exempt it to achieve parity.

## Exact attribution defect

Current `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py:7873-7876` computes:

```python
expected_host_side_effect = not incomplete and any(
    before[field] != after[field]
    for field in ("portable_digest", "live_digest", "difference_count")
)
```

Lines 7877-7879 then require `host_side_effect_observed` to equal that boolean. Therefore a change only to Portable digest requires a reported Host side effect. No writer provenance or Host event evidence enters this calculation. It establishes **observed memory inventory change**, not attribution to Host. The validation arithmetic is internally consistent; the field's actor attribution overstates its evidence. A future schema should preserve the raw changes and distinguish `memory_change_observed` from independently evidenced actor attribution, without rewriting old receipts.

## Consequence

The v1 authority warning remains valid but its provenance wording is narrowed: all 107 are outside the Agent's directly writable memory interface; only 100 are structurally recognizable generated-summary candidates. None are proven semantically wrong or stale by this inspection. Keep current full-root settlement manual_check and propose a separate acceptance-contract evolution. No allowlist, ignored group or changed status has been applied.

Evidence: STRUCTURE-V2-SUMMARY.json, STRUCTURE-V2-REDACTED.json and inspect_structure_v2.py. Original SUMMARY.json, REDACTED-INVENTORY.json and LEGACY-DIFF-REDACTED.json remain the v1 snapshot. Only this evidence directory was written. No memory, source, manifest, Live, Current or Queue was changed.
