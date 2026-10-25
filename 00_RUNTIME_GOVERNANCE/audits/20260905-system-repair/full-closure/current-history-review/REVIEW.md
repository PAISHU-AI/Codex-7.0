# Current historical-memory payload review

Status: complete for bounded ZIP/source-profile classification; exclusion proposal not applied. Mutation authority false. No source, history, Portable memory, Current ZIP or manifest was changed.

## Confirmed package exposure

The current ZIP SHA256 is bound in SUMMARY.json. All **7,039 file members** were enumerated. Although its canonical memories subtree contains only CURRENT_PACKAGE_RUNTIME.md, **402 historical memory-related files** are distributed across remediation candidate/review subtrees:

| Payload category | Members |
| --- | ---: |
| Exact named MEMORY.md / memory_summary.md / raw_memories.md | 21 |
| Rollout summaries | 183 |
| User note copies | 173 |
| Memory Skill candidates | 17 |
| Other legacy memory payloads | 5 |
| Standalone fused/aggregate candidate documents | 3 |
| Total | 402 |

All 402 corresponding project source files exist. **365** match ZIP bytes exactly; the other **37** match after applying the current pure package-brand transform. SOURCE-TRANSFORM-REVIEW.json records **402/402 explained, 0 unexplained**. The initial raw comparison remains unchanged in SUMMARY.json, where all_selected_source_hashes_match_zip=false correctly denotes byte-level source equality before transformation.

Compared only against previously captured memory hash evidence, **306** ZIP files match prior canonical Portable memory bytes and **226** match prior Live snapshot bytes. No HOME was accessed. These counts may overlap. Nonmatching historical versions are not declared worthless or safe to delete.

## Exact minimal profile proposal

EXCLUSION-PROPOSAL.json enumerates **9 exact project-relative directory prefixes and 3 exact file paths**, each with source/ZIP hashes and per-prefix file counts. Prefixes are the innermost identified memory payload roots, not entire remediation transactions:

- authority-hierarchy ... /candidate-portable-memory/portable-memory/ — 14 files
- g10-release-successor ... /staging-memory-union/candidate/ — 3
- memory-merge phase1 /review/same-path-conflict-variants/ — 316
- phase1-corrected /review/same-path-conflict-variants/ — 10
- motion-kimi ... /G08-lossless-candidate/portable-memory/ — 20
- phase1 /candidate/live-only-to-portable/ — 16
- phase1-corrected /candidate/live-only-to-portable/ — 16
- phase3-manual-candidates /candidate/skills/ — 2
- phase5-rebased-candidates /candidate/skills/ — 2

The three exact files under same-session-memory-fusion-review-20260822 are MEMORY.candidate.md, MEMORY.candidate-v2.md and FUSED-CANDIDATES.md. Their parent also contains governance records, so excluding the whole parent would exceed this minimum proposal.

Full exact paths, source payload SHA256, ZIP payload SHA256 and each member-to-source mapping are in EXCLUSION-PROPOSAL.json and MEMBERS.json. Prefix hashes are deterministic hashes of sorted relative-path/content-hash/size tuples, not unqualified directory hashes.

## Authority, uniqueness and unknowns

These are historical remediation candidate/review payloads outside portable-runtime/.codex/memories. Existing project sources and prior-memory hash matches establish that the ZIP is carrying historical copies/transforms, not a unique canonical runtime source. Canonical source authority remains at its declared Portable root, whose memory bytes are not edited by this proposal.

Five legacy payload files (automation memory and extension instructions) retain unknown semantic ownership. The original 96 files without an exact prior Portable hash match may contain unique historical details. The three aggregate candidate documents may contain fused historical claims. None receives a deletion, overwrite, factual invalidation or “safe to publish” classification. They should be excluded from the Current runtime source profile because that profile is not a historical private-memory export; the original project artifacts remain untouched.

This is packaging scope classification, not permission to delete historical evidence. A release can claim these payloads are absent only after the profile change, rebuild and real ZIP-member verification. Merely testing the profile predicate or canonical memories subtree is insufficient.

## Residual scan and acceptance

Additional structure scanning covered **587 remediation Markdown/JSONL/text members** for thread-summary quartet and aggregate-profile signatures; it found no extra candidates outside the 402 selected payloads. The sole uncovered memory-path name candidate is the intended canonical CURRENT_PACKAGE_RUNTIME.md. Structural heuristics do not identify arbitrary rewritten private prose; no claim of complete privacy clearance is made.

Required post-fix checks: the exact 9 prefixes and 3 files absent from a rebuilt ZIP; named aggregates and rollout_summaries absent throughout the ZIP; allowed CURRENT_PACKAGE_RUNTIME.md remains; governance receipts outside those roots stay present; current source-profile and rebuilt ZIP hashes bind the verification. Preserve fail-closed/manual_check for newly found unknown payloads, rather than silently distributing them.

No scripts in the ZIP were run. Only reviewed pure brand-transform functions were evaluated on bytes in memory. No secrets or memory prose were exported into the report. The project source copies were only read and hashed. No material was deleted or rewritten.
