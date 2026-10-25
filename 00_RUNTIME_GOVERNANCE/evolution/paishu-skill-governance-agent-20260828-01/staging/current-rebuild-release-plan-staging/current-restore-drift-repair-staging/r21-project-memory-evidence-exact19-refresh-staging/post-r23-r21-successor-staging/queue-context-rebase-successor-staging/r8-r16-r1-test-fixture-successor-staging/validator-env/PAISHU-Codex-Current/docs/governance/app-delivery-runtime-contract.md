# PAISHU Application Delivery Runtime Contract

## Read When

Before building, resuming, restoring, validating, or handing off a web, desktop,
local-service, preview, or other user-visible software application.

## Owner

CTO is the primary owner. CQO owns acceptance evidence and CIO/CCO support
security, identity, tenancy, permission, and sensitive-data boundaries when they
are in scope. This contract creates no new Agent, Skill, route, or permission.

## Update Trigger

The application startup/recovery model, participant capability boundary,
protected scaffold, user-visible delivery surface, browser/render acceptance,
or source/build binding changes.

## Validation

Run `python3 -B scripts/validate_app_delivery_contracts.py` and
`python3 -B -m unittest tests/test_app_delivery_contracts.py`. Application
instances additionally validate their three bound JSON documents and the real
project-specific build, render, security, and recovery evidence.

## Purpose

Turn application delivery from an implicit collection of commands into three
small, provider-neutral, machine-checkable contracts. A successful command,
HTTP response, process, build, or file does not prove that the user-visible
application renders, survives recovery, preserves its platform scaffold, or is
safe to hand off.

The source comparison that motivated this contract was the external Grok App
Builder `AGENTS.md` with SHA-256
`87d204baf6bf038f828af04965ccb3086da66332e517ceb62435c1720cbad3d3`.
That file is provenance only. Its fixed paths, ports, framework, provider,
branding, preview bridge, image fallback, and background-process rules are not
PAISHU runtime instructions.

## Contract Set

### `project-execution-profile-v1`

`00_RUNTIME_GOVERNANCE/contracts/application-delivery/project-execution-profile-v1.schema.json`
binds:

- a project root and source hash;
- `user_access_surface`, `agent_execution_surface`, and
  `user_visible_delivery_surface`;
- a named verification owner, unavailable user actions, and independent
  platform-permission requirement;
- a project-selected entrypoint, working directory, tokenized start command,
  health probe, recovery triggers, and optional environment bindings;
- `idempotent=true`, `non_blocking=true`, and
  `secret_policy=no-secrets-in-profile-or-entrypoint`;
- the exact protected-assets manifest path and hash.

The profile is declarative evidence. It does not authorize a command, keep a
server running, create a daemon, or make a project-specific entrypoint global.
`environment_bindings` is a `no-literal-values` list of variable names plus source, required, and
sensitivity metadata only. It may reference process env, host injection, a
secret manager, runtime generation, or configuration, but it must never contain
`value`, literal secret, token, password, default credential, or any other
resolved value.

### `app-delivery-evidence-v1`

`00_RUNTIME_GOVERNANCE/contracts/application-delivery/app-delivery-evidence-v1.schema.json`
binds the profile, source snapshot, development render, built-artifact render,
desktop and mobile viewports, screenshot hashes, console/resource errors,
blank-page and horizontal-overflow verdicts, baseline divergence, and build
artifact hash.

`passed` is valid only when both render surfaces use the bound source, desktop
and mobile contain visible content, neither is blank or horizontally
overflowing, error arrays are empty, and the built surface does not diverge
from the accepted development baseline. If source changes after the build, the
receipt becomes `invalidated`; rebuild and rerender are required.

This is a generic acceptance envelope, not a claim that every application uses
a browser. A native carrier may map equivalent real-render evidence into the
same desktop/mobile or project-declared user-visible surfaces.

When all three instance files are validated together, the validator computes
their actual bytes and requires `evidence.profile_sha256` to equal the
`actual profile bytes` and `profile.protected_assets_manifest.sha256` to equal
the `actual protected manifest bytes`. The declared protected manifest path must resolve
inside the declared project root and identify the exact file supplied with
`--protected-assets`; another same-shaped file is not accepted. Optional
`--current-source-sha256` independently compares the current source fingerprint
with the receipt snapshot and rejects an incorrect self-reported
`source_changed_after_build` flag or non-invalidated stale receipt.
The profile, protected manifest, and evidence receipt must also bind the same
source snapshot: `profile.source_sha256`, `protected.source_sha256`, and
`evidence.source_snapshot.sha256` must be identical. The dependency-free
validator enforces each schema's closed top-level field set so undeclared
execution, remote-action, deletion, permission, or provider fields cannot pass
silently when a full JSON Schema engine is unavailable.

### `protected-assets-manifest-v1`

`00_RUNTIME_GOVERNANCE/contracts/application-delivery/protected-assets-manifest-v1.schema.json`
binds `protected_assets`, `required_mounts`, `required_config_markers`,
`allowed_edit_scope`, `deletion_policy`, and a tokenized
`validation_command`. The manifest never authorizes deletion; it defaults to
deny or a separate exact-plan-bound path and always carries
`mutation_authority=false`.

## Security And Tenancy Gate

When an application has accounts, multiple tenants, private records, or
user-specific state, its implementation and evidence must use server-verified
identity and bind every protected read/write to that verified identity or
tenant. A client-supplied user or tenant identifier is input, not authority.
This conditional application rule does not force authentication onto public or
single-user tools.

## Ownership And Runtime Boundary

- These contracts belong to normal CTO-led application delivery, with bounded
  CQO/CIO/CCO support where needed.
- They do not add a startup router, professional Skill, Custom Agent, active
  route, background monitor, provider adapter, or global framework choice.
- Existing project rules, application-specific tests, security checks, native
  carrier QA, A1/A2 authorization, and platform permission remain authoritative.
- Canonical Portable remains the runtime source authority. Live and Current are
  unchanged until separately authorized and verified.

## Acceptance Checks

- All three schemas pass the standard-library validator.
- No schema contains a fixed Grok path, port, framework, provider, or branding
  dependency.
- The execution profile and protected manifest hashes match the files actually
  used for the run.
- Environment bindings contain names and reference metadata only, with no
  literal values or secrets.
- Combined instance validation proves actual profile bytes, actual protected
  manifest bytes, and exact protected-manifest path identity.
- All three instances bind the same source snapshot and reject undeclared
  top-level fields.
- The development and built artifacts are rendered independently on the
  declared user-visible surfaces.
- Any post-build source change invalidates the receipt.
- Missing native render, browser, viewport, identity, tenancy, recovery, or
  protected-asset evidence is `manual_check` or `failed`, never `passed`.

<!-- PAISHU_META updated_at=2026-08-20T02:52+08:00 last_verified_at=2026-08-20T02:52+08:00 authority_scope=project source_hash=sha256:87d204baf6bf038f828af04965ccb3086da66332e517ceb62435c1720cbad3d3 freshness_status=current supersedes=none -->
