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

<!-- PAISHU_META updated_at=2026-10-08T16:07:53+00:00 last_verified_at=2026-10-08T16:07:53+00:00 authority_scope=project source_hash=sha256:9d0be6e49ac1860c242e377c67460631bcbf274553210e334decd3924b47b398 freshness_status=candidate_verified_not_applied supersedes=none superseded_by=none -->
