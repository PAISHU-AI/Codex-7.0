# Current internal refresh before PARTIAL continuation

This operation binds a fresh exact-six Current build to an existing terminal
Queue. It does not replace the terminal marker, native tasks, approvals, results,
failed epochs, or the archived predecessor. Build execution and Root acceptance
remain separate. No Host/Portable memory write or public distribution is granted.

## Frozen inputs

A private `0600` context under an authorized audit `root-observations/` directory
uses schema `paishu/current-refresh-context-v1` and this exact field set:

```text
schema_version, project_root, queue_id, queue_path, expected_revision,
expected_queue_sha256, predecessor, current_pre_hashes, source_code_hashes,
live_code_hashes, engine_sha256, root_profile_context, interpreter,
receipt_directory, authorization, platform_evidence
```

`predecessor` uses the existing four exact `{relative_path, sha256}` references:
`queue_archive`, `previous_context`, `readonly_receipt`, `history_acceptance`.
The original Queue raw SHA/revision and complete historical acceptance must
match. Historical validation uses the existing archive read-only path with
`check_metadata=False`; expired historical credentials never become write
authority. Retain the exact original bytes, not a reconstructed replacement.

`current_pre_hashes` is the absolute exact-six map. All existing Source and Live
pin keys are preserved. Source pins include the new SDK/lifecycle/CLI/bridge,
current profile, builder, and four profile implementation files. Every Live pin
binds its corresponding Source relative path and SHA. SDK transitive parts and
the fixed scope-engine handover are not replaced.

`root_profile_context` keeps exactly `project_root`, `queue_id`,
`envelope_relative_path`, `envelope_sha256`. Root prepares a fresh internal-only
selection and envelope, independently rechecks selected inventory/count and the
immutable cleanroom decision/review, and binds the new hashes. Selection validity
is a source gate, not Current build permission. The old policy is unchanged.

`receipt_directory` is a precreated, independent directory under the authorized
audit root-observations area. `interpreter` is the absolute approved executable.
The platform evidence and Root authority are independently provided by their
respective trusted caller; the candidate does not sign either.

## Root and platform binding order

1. Assemble context excluding `platform_evidence` and `authorization`.
2. Platform evidence schema is `paishu/current-refresh-platform-evidence-v1`.
   Its exact fields are `schema_version`, `decision=granted`,
   `scope=Current-internal-exact-six-refresh`, `queue_path`,
   `context_sha256` of that context, sorted `current_targets`, exact `argv`,
   `issued_at`, `expires_at`, `host_memory_write_authorized=false`,
   `public_distribution_authorized=false`. Bind its path/rawSHA in context.
3. Root authority schema is `paishu/root-current-refresh-authority-v1`.
   Its exact fields are `schema_version`, `decision=approved`, same `scope`,
   `context_sha256` of context including platform reference but excluding
   authorization, `issued_at`, `expires_at`,
   `current_build_authorized=true`, `queue_refresh_authorized=true`,
   `public_distribution_authorized=false`, `host_memory_write_authorized=false`,
   `canonical_memory_write_authorized=false`, `raw_memory_parity=false`,
   `global_accepted=false`. Bind its path/rawSHA in context.
4. Freeze private context bytes and its independently supplied rawSHA.

Both authority periods use UTC whole-second timestamps. No startup snapshot or
caller boolean creates Root authorization or platform permission. Evidence
checks are structural and digest binding; the host supplies trusted evidence.

The exact builder argv bound by platform evidence is:

```text
<interpreter> -B <project>/scripts/build_current_package.py
--expected-prestate <receipt-directory>/current-prestate.json
--source-selection <fresh-policy-absolute-path>
--source-selection-sha256 <fresh-policy-rawSHA> --source-selection-v3
```

## Foreground execution

After Root independently applies and mirrors the reviewed Source candidate:

```sh
python3 -B <canonical-agent>/scripts/postbuild_resume_cli.py current-refresh-bind \
  --root-context <private-context> --root-context-sha256 <independent-rawSHA> \
  --expected-revision <R254> --expected-queue-sha256 <exact-original-rawSHA>

python3 -B <canonical-agent>/scripts/postbuild_resume_cli.py current-refresh-build \
  --root-context <same-private-context> --root-context-sha256 <same-rawSHA> \
  --expected-revision <bind-returned-revision> \
  --expected-queue-sha256 <bind-returned-rawSHA>
```

The first step appends an `AUTHORIZED` Current-refresh child transaction. The
second requires that exact child and fresh authority, commits `RUNNING`, then
invokes the existing builder once under the Queue lock. The builder consumes the
approved top-level exact-six prestate map. Source/Live/selection/profile guards
remain strict after the build; old Current pre-hashes are not reapplied to the
legitimately replaced outputs.

`COMMAND.json` and raw stdout/stderr capture factual exit/outcome and actual
Current post-hashes. Exit zero is not independent `new_current_acceptance`. Root
must independently accept the new Current build and then use existing
`continue-partial`, whose new six results remain empty and run for real.

Nonzero command exits remain `FAILED`. Interrupted execution or failed
postchecks leave `RUNNING` and reject equivalent retry/recovery. There is no
automatic resume, success relabeling, rollback, parallel Queue, or lease override.
A repair requires separately bounded authority and actual command evidence.

## Validation limits

Tests use temporary private fixture files and the actual SDK/CLI, source-selection
implementation, physical six-file builder prestate contract, and a synthetic
builder transport. Historical native validation is explicitly marked when a
synthetic boundary is used. Such cases do not prove real R254 history acceptance
or production self-deployment. The existing archive function is separately
exercised for digest/receipt/acceptance wiring. No production memory is read.

Filesystem observations and the Queue lock are not a global atomic snapshot or
a defense against a malicious same-user writer. Drift/unknown checks fail closed.
This document and candidate do not grant release or platform authority.


The unsigned production input draft keeps `root_source` and `current_policy`
observations outside the runtime context schema. They bind the Root scope-freeze
and fresh selection/renewal evidence; they grant no authority. Root's prebuild
metadata pair is an observation requiring a fresh execution-time recheck, not
Memory acceptance or a lock.

Candidate evidence is partitioned: nine baseline methods passed, two distinct
receipt/continuation guard methods passed, and the affected bind/build core plus
the final platform-expiry boundary negative passed after the commit-guard delta.
The continuation guard tests do not execute a full production `continue-partial`.
A real R254 archive passed under its recorded opt interpreter with candidate SDK
bytes, unchanged Queue/global hooks, and no historical-validator or engine
override. The final two-line commit guard does not change that archive path.


## Retry after an unchanged-Current failed build

`current-refresh-retry-bind` is the explicit supported replacement operation for
a complete three-transition refresh child ending in actual nonzero `FAILED`.
It uses the same context-v1 fields and Queue lineage. The new predecessor must
reference the complete failed Queue raw bytes, including its child, terminal,
native records, events and derived diagnostic summary. Do not reserialize the
archive, reset attempts, delete the failed child, or edit old Root credentials.

Root independently provides a fresh context, Root authority, platform evidence,
profile/envelope and new receipt directory. An actual Source SHA repair to the
builder or an implementation pinned by the old envelope is required. An SDK-only
change, a new timestamp or renewed policy alone is insufficient. All old Source
pin keys remain preserved and current Source/Live/profile/selection pins pass.

The failed command receipt must have nonzero exit, outcome FAILED, and exact
Current pre-hashes equal its post-hashes and the new context pre-hashes. Actual
Current files must still match that map. Lease, unfinished RUNNING, successful
child, receipt/stdout/stderr tampering, changed Current, stale or reused authority,
CAS drift and cyclic/deeper-than-eight child chains are rejected.

```text
<recorded opt interpreter> -B <agent>/scripts/postbuild_resume_cli.py
current-refresh-retry-bind --root-context <new private Root context>
--root-context-sha256 <independent raw SHA>
--expected-revision <complete failed Queue revision>
--expected-queue-sha256 <complete failed Queue raw SHA>
```

Then use the existing `current-refresh-build` with the newly returned CAS. The
active child starts with a fresh AUTHORIZED transition; the entire failed child
remains in its exact predecessor archive and is recursively validated. A
successful retry still requires independent Root new_current_acceptance before
`continue-partial`. All prior privacy, memory, embedded-history and platform
guards remain in force.

The package document exception adds only the exact
`docs/operations/memory-freshness-resolver.md` path and reviewed post-scrub SHA
`de13a71f7101ea20a2ae24c6fbc1eaa46e86c6cb828bd879164d4f7bceb27a26`.
It relaxes only the memory-like basename rejection. Changed bytes, another path,
private-payload fingerprints and embedded rollout history remain rejected.



This documentation verification does not accept a newly built Current package.
Root independently validates and accepts that actual package before continuation.


## Authenticated V8 projection and successful-parent Source upgrade

`CurrentProfileV8.profile_binding()` rechecks the actual Root envelope and policy,
then runs the unchanged V5 manifest/note verification. It substitutes only the
contract SHA from that independently bound envelope. Source/runtime manifest
SHA, note SHA and note size remain the actual verified projection. Resume guard,
rebind and V8 live binding use this one method. Legacy V5 constants and checks
remain unchanged. Read-only profile binding grants no mutation permission.

`current-refresh-upgrade-bind` is the explicit operation for a complete actual
three-transition SUCCEEDED parent. The prior command must have exit zero and its
actual Current post map must equal the fresh context pre map and current files.
Fresh Root/context/platform/receipt-directory bindings and a real execution
Source change are required. The permitted execution inputs are the builder,
Root-envelope implementations and the existing profile/resume/lifecycle/part17/
SDK modules. Renewal or a new timestamp alone does not satisfy Source change.

The prior successful child remains in its exact raw predecessor archive and is
recursively validated. Then the existing build operation produces new factual
command evidence; it does not inherit the previous build or six-gate acceptance.
Independent Root new_current_acceptance is still required before continuation.
FAILED/RUNNING parents, fabricated success or stdio, Current drift, lease, CAS
drift, expiry, reused bindings and cyclic/excessive history remain rejected. The
FAILED-parent retry operation retains its separate unchanged-Current conditions.

This documentation verification is not acceptance of a newly built Current
package or full production continuation. Root independently validates those.

## Normal failed verification epoch rebuild

`current-refresh-failed-epoch-bind` accepts a nonterminal `VERIFY` epoch whose
ordered attempt prefix succeeded and whose last attempt has a real normal
nonzero command failure. The original command, stdout/stderr, actual CLI wrapper,
verification context, task records and epoch remain immutable. No lease may be
active. Recovery-only failures and terminal PARTIAL parents use their separate
existing operations.

The unchanged current-refresh context-v1 carries a fresh exact Root authority,
platform evidence, Source/Live pins, current internal-only selection and exact
six Current prehashes. These prehashes must equal the failed verification
context's Current posthashes and current physical bytes. At least one supported
execution Source hash must actually change; the selection itself grants no
build permission.

Run the explicit failed-epoch bind, then `current-refresh-build`. A successful
build records its actual COMMAND and new Current posthashes while the old
verification epoch remains failed. Independent Root acceptance must bind that
COMMAND SHA and new Current map before `prepare_lifecycle_drafts` for
`completed-epoch-replace`. Replacement starts six empty results and requires
actual execution of all six gates. Old success is not inherited.

The three refresh transitions append new Queue events. Historical validation
therefore first validates the complete refresh record, then expands its exact
failed predecessor to check the original wrapper's Queue postSHA and settled
last events. The history acceptance for the new Queue binds its new rawSHA;
the original wrapper is never rewritten to claim the new revision.

Candidate tests compose the package-local native fixture rather than inherit
its test suite. Historical package/profile and metadata transport are synthetic;
CLI parsing, SDK pins, exact Queue transactions, normal failure wrapper,
COMMAND/stdio validation, draft preparation and fixed-gate calling paths use the
actual implementation. This is fixture evidence, not acceptance of a production
Current package or authority to publish.

When a failed native epoch already has a Current refresh child, the child state
selects the existing explicit retry or upgrade operation before the bare failed
epoch operation is considered. A successful child may therefore be followed by
a fresh Source upgrade child, while the verification failure and original task
records stay preserved. Each child retains the complete raw predecessor and
its own actual command receipt. Historical expansion validates every child,
then reaches the original normal failure wrapper and previous context without
rewriting their Queue SHA or events. Cycle and depth checks remain bounded to
eight levels. Supported execution inputs include the exact registered Agent
refresh test; arbitrary additional files do not prove a Source repair.

Private test fixtures save the original module objects before replacing or
removing imports and restore both object identity and original absence at
cleanup. This includes rights imports in the composed failed-epoch fixture.
The narrow integration check preloads refresh, terminal and Queue E2E callers,
then executes the refresh module followed by one native terminal replacement
case and one ordinary Queue stage progression case in the same process. It is
not a claim that the entire runtime regression suite was rerun.

<!-- PAISHU_META updated_at=2026-10-08T19:23:55.403011+00:00 last_verified_at=2026-10-08T19:23:55.403011+00:00 authority_scope=project source_hash=sha256:7d2adfbc641730ba3082a61e05896673b6b8f4b7aeddd0cfcfa4e7d9b562a1f3 freshness_status=current supersedes=none superseded_by=none -->
