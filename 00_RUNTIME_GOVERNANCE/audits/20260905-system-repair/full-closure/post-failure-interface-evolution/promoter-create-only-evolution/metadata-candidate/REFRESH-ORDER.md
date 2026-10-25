# Metadata refresh ordering

Read When: Root resumes the bounded release metadata refresh after resolving the three-Skill source scope.
Owner: CEO coordinates one formal writer; Root freezes exact hashes.
Update Trigger: Source/Live scope, runtime counters, captured candidates or audit evidence changes.
Validation: REFRESH-PLAN.json pre/posthashes, exact source profile and restore dry-run, fresh G09 audit, fresh Current release evidence.

Current hold: Portable340/Live337; three unmatched names are recorded separately with attribution unknown. Do not apply this capture without Root resolving source scope. Candidate collection performed zero formal writes. The generator's sole destructive branch is installed-by-route rmtree, verified absent before capture and replaced with a raising guard during capture.

1. Finish and freeze all authorized source and Live changes, including exact ownership of the three unmatched Skills. No unrelated synchronization is implied.
2. Inspect/capture generator output once. Its complete write set is fourteen files; this capture has four changed files. Publish only these four candidate byte sequences after exact prehash/mode checks; leave ten identical files untouched. Never rerun generator and silently reuse this capture's posthashes: generated_at changes runtime-manifest bytes even when all source files are unchanged.
3. Render the package-only note from that exact captured runtime manifest. The note uses portable Skill/Agent/adapter counts only; generated_at and runtime-manifest SHA do not enter note text. There is no self-reference. Agent resource hash changes update custom-agents JSON but do not themselves change note counts.
4. If note row changes, derive current-package-source-manifest.json from exact note SHA/size and canonical inventory digest; supersedes points to the prior manifest byte SHA. Update precisely three restore pins: source manifest byte SHA, inventory digest, note row SHA (plus size only if changed). No general source-profile generation CLI exists; the explicit derivation is documented in REFRESH-PLAN.json. Conditional340 candidates are previews, not authority to apply.
5. After all above source bytes are final, run python3 -B scripts/audit_project_memory_evidence.py. Preserve existing historical rows; bind only real stale finding IDs and actual source hashes in a new reviewed append. Current observation has three findings. Repeat source changes invalidate that observation; do not reuse the old one-finding G09 supplement or mutate q178/old receipt.
6. Establish fresh release/profile evidence, fresh discovery/settlement where required, and approved exact-six Current prestate. Then run python3 -B scripts/build_current_package.py --expected-prestate <approved exact-six JSON> under actual platform permission. Old ZIP/execution pairing cannot authorize or validate the new ZIP.
7. Verify rebuilt ZIP, source freshness, exact six sidecars, actual restore, full release and new acceptance binding. New execution evidence must reference the new ZIP and new source hashes. Do not replay the historic q178 failed release or rewrite old accepted receipts.

The exact generator entry is python3 -B scripts/generate_runtime_governance_manifests.py, but this plan recommends publishing approved captured bytes rather than rerunning that writer. Required root/source rechecks are authorization prerequisites, not claims that the candidate capture itself granted permission.
