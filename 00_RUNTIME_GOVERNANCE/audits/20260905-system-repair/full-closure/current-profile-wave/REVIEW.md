# Current source-profile and prepublication candidate

Status: candidate_ready_not_applied. CIO privacy/propagation safety support; Root independently reviews and applies. Source ownership is restricted to the two named scripts and their existing test file. No other agent's sources were edited. Invoked Skill: security, for trust-boundary and fail-closed validation design.

## Changes and frozen hashes

FROZEN-TARGETS.json binds the original three target prehashes and the reviewed exclusion-proposal hash. CANDIDATE-RECEIPT.json and TEST-RESULT.json bind final candidates:

- scripts/current_package_contract.py: `11bde4949892726d08b4f75b98760587b4d7db105e8a03ccb695b405c4d6bd63`
- scripts/build_current_package.py: `bab8739d4f5d5e1a9bbce505015485a1449ad87d9e4cc7166a5e0e0084bb936e`
- tests/test_current_package_contract.py: `e3946bc4d3375020f2f48548ae467642d9f77e610c80a7366dbc1b2d229b6312`

The profile adds only the independently reviewed 9 historical memory prefixes and 3 exact documents. It does not exclude the remediation root or adjacent receipts. All **402/402** reviewed historical payload source paths match the new predicate. The existing real Current ZIP was inspected read-only and correctly rejected by the actual ZIP gate as `current_archive_excluded_source`; it was not rebuilt, deleted or changed.

## Actual ZIP and six-artifact gate

The builder omits canonical memory history and Codex .system while copying source, then generates the one condensed note from the copied manifest. It hashes denied project-held historical and canonical memory payloads (raw and brand-transformed bytes) without reading HOME. The real staged ZIP gate rejects:

- exact excluded prefixes/files anywhere in the expected archive root;
- named memory aggregates, candidate aggregate names, rollout/session paths and foreign .codex/memories paths;
- relocated/renamed files matching denied source fingerprints;
- embedded thread-summary structure;
- duplicate/case-colliding/non-normalized names, traversal, foreign roots, backslashes, control bytes, encrypted or nonregular members;
- manifest mismatch, missing/wrong condensed note and mismatch between the packaged runtime prompt and its external sidecar source.

It renders the expected condensed note deterministically from the exact bound runtime manifest bytes. Source and staged symlinks fail closed. Historical source bytes remain opaque; none is rewritten or deleted.

All six artifacts are created under the builder-owned temporary staging directory before touching Current. The exact filename set, three checksum sidecars, installer text, runtime prompt and actual ZIP are checked before calling remove_delivery_surface_contents. The Current builder passes the exact-six restriction to that helper; its legacy default behavior is retained for unrelated callers outside this change's ownership.

Current surface preflight permits only the six declared regular-file targets plus a regular .DS_Store. Unknown files/directories and any symlink (including .DS_Store or a parent) fail closed with no deletion. .DS_Store is preserved and reported. The old ZIP may have invalid/private/stale bytes and does not block generating its clean replacement merely for that content; it must still satisfy exact ownership/approval prestate.

## Approval/prestate integration requirement

The candidate builder requires `main(expected_prestate=...)`, or CLI `--expected-prestate PATH`. The JSON file is a raw object mapping the **exact six absolute Current target paths** to their externally approved **raw 64-character SHA256 or `missing`** values. This matches the Queue's current_pre_hashes value convention. It compares this map before staging and again immediately before publication, then compares the initial inode/content snapshot to detect additional concurrent changes.

**The caller must independently validate Queue ID, plan/approval binding, target set and platform permission, and copy that approved map without recomputing it from arbitrary current files.** This builder is not an approval authority and does not infer approval from its initial snapshot. Its old no-argument CLI now refuses to run; the parent/Queue invocation must supply the already-approved map. This review did not modify task_queue.py or manufacture a production approval file.

## Validation and limitations

**35/35 tests pass**: unchanged 13 baseline tests plus 22 new tests, with actual positive/negative ZIPs and isolated builder main runs. Tests cover sidecar failures/corruption, malicious ZIP injection, source changes, concurrent surface change, unknown entries, source/surface symlinks, missing/stale approved prestate, dirty old ZIP replacement, exact six-artifact ordering, preserved original memory fixture and preserved .DS_Store. All destructive fixture operations are confined to test-owned temporary directories.

Run `python3 -B 00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/current-profile-wave/run_candidate_tests.py` to reproduce against candidates. The runner leaves the existing read-only real-surface baseline pointed at the real project; every builder execution uses a patched temporary project.

The verified failure-invariance guarantee covers **prepublication** failures. Six files on the existing delivery surface cannot be replaced as one filesystem-atomic transaction; disk failure, process death or interference after deletion begins may produce a partial surface. No backup/rollback tree or extra release authority was invented to conceal that limit. The parent must retain exclusive foreground coordination during the exact publish action and report publication errors as failures.

Fingerprint and structure detection are defense in depth, not complete semantic detection of arbitrary transformed private prose. Newly discovered unclassified payloads still require a bounded review. This candidate does not prove the rebuilt production ZIP is clean because no production build ran here.

All three original target source prehashes remain unchanged. No Portable/Live memory, Current surface, source profile or runtime source has been applied. Root's next safe action is independent candidate review and exact source application using the frozen prehashes; later Current replacement still needs its own approved six-target prestate and verification.
