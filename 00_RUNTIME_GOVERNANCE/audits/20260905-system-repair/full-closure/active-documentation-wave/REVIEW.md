# Active build and restore documentation candidate

Status: candidate_ready_not_applied. Mutation authority false. No source, runtime, package or Queue was changed. This packet is independent of the engine promotion already being reviewed by Root.

## Exact scope

Eight current files are frozen in FROZEN-TARGETS.json with target prehashes and final candidate hashes in CANDIDATE-RECEIPT.json:

README.md, START_HERE.md, RESTORE_ON_NEW_MAC.md, project AGENTS.md, docs/release/V6.0_HARDENING.md, docs/V6.0_BILINGUAL_USER_MANUAL.md and the two active runtime/full prompt files selected by runtime-version.json.

The separate restore-observe-only-wave migration-document candidate is intentionally not overwritten or duplicated here. Apply/review that candidate under its existing frozen lineage. V5.5 hardening and historical operating-state/debug/evidence records remain unchanged. No additional bare build invocation was found under the scoped scripts directory; the Queue engine call site remains owned by the engine owner.

## Changes

- Three current build examples now require `--expected-prestate "$PAISHU_APPROVED_CURRENT_PRESTATE"`. The adjacent prerequisite requires an unchanged export of the approved Queue task's exact-six absolute target current_pre_hashes map, raw SHA256 or missing. It explicitly prohibits constructing approval from a current surface snapshot and preserves independent platform permission.
- V6.0 hardening no longer says --help executes a build. The description matches the reviewed argparse behavior: help is non-building, execution requires the prestate argument, and unknown/missing arguments are rejected.
- Current restore entries, project AGENTS and the active prompt pair state code/Skills/Agents/prompt scope, Host memory observe-only, absent memory not created, package-only generated note and memory_restored=false. They prohibit redirecting the note into notes or spreading project-private facts into global memory.
- RESTORE_ON_NEW_MAC uses the actual --portable-authority-guard-only option and describes sentinel preservation plus absent-root noncreation rather than claiming a memory sentinel blocks all code restore. Its user-facing action label is A2 with the existing legacy/internal A4 mapping.

CHANGES.diff is the complete 228-line review diff; no other current document content was rewritten.

## Validation

All **13 checks pass**. The three modified Bash command blocks pass bash -n. The changed docs contain no bare build command or retired guard argument. Both active prompts retain required runtime/route/version markers and the code-restore path marker; the unconditional Portable memories-to-Host copy instruction is absent.

The existing audit_runtime_version_contract.py was executed unchanged with only PROMPT_DIR overlaid onto the candidate active prompt pair. All other version/dependency inputs were read from current sources. Its result is green and recorded in VERSION-AUDIT.json. Runtime revision remains **6.0.4**, compatibility version **6.0**; no version contract, dependency declaration or validator was modified.

All eight current source prehashes still match. validate_candidates.py reproduces the candidate-overlay checks without applying sources or invoking any build/restore action. These checks prove documentation consistency with the reviewed candidate behavior, not production release or source application.

## Next action

Root may independently review CHANGES.diff and the exact prehashes, then apply the approved current-document changes in the appropriate source transaction. Reconcile the existing migration-doc packet separately rather than overwrite either lineage. After source application, rerun version/marker and applicable active-prompt validation; any Live mirror or Current rebuild remains separately approval-bound.
