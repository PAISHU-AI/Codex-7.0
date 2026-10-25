# PAISHU Skill Install Workflow

## Read When

Before creating, installing, importing, upgrading, merging, promoting,
mirroring, packaging, or retiring a user-managed Codex Skill.

## Owner

Rule Governor + selected Executive Owner + Project assistant.

## Update Trigger

Canonical Portable authority, Live mirror behavior, Skill discovery, execution
tier, source review, rights selection, Current packaging, or Host installation
semantics change.

## Validation

Verify the exact candidate, Portable and Live inventories; run strict
frontmatter, execution-tier, source-review, route, behavior, fresh-Host,
Current freshness, checksum, restore and release checks that apply to the
installed Skill.

## Authority

Canonical Portable is the only governed Skill source. Live is an execution
mirror and Current is a delivery derivative. Neither writes backward.

User authorization and platform filesystem permission are separate. An
ordinary edit never implies dependency installation, Live synchronization,
Current rebuild, provider access, cleanup, publication, or durable-memory
mutation.

## User-supplied material ownership

Read `user-supplied-material-ownership.md` for PAISHU-supplied text or files.
Applicable source-absent material has actual `rights_holder=PAISHU` and
`ownership_basis=user_declaration`, with reviewed exact scope; this affirmative
basis is distinct from local management and independent historical authorship.
Preserve known third-party authors/licenses/NOTICE and unread/composite limits.
License choice remains separate; Proprietary is not automatically MIT.

## Local management and contribution copyright defaults

Local management owner defaults to PAISHU. Management ownership does not
transfer third-party copyright or establish unknown historical title.

For PAISHU-original material and new task contributions that PAISHU owns or
may license, the default copyright holder is PAISHU. When MIT is selected for
those portions, use `Copyright (c) <actual contribution year> PAISHU`; use 2026
for the verified 2026 integration and repair contributions. This default does
not change the existing license of another asset or automatically select MIT.

Preserve every upstream copyright, full LICENSE and required NOTICE. Mixed
assets distinguish upstream portions from PAISHU-owned or PAISHU-licensable
contributions. Do not replace upstream holders, invent a rights transfer, or
convert unresolved provenance into verified rights. License scope, source
evidence, distribution eligibility and exact publication approval remain
separate; the complete-package public guard remains fail closed.

Record these defaults in the existing user-skill template when applicable and
in adjacent notices for reviewed contributions. Do not mass-edit historical
intakes, third-party licenses or existing proprietary assets.

## 1. Intake and staging

1. Resolve the runtime root from a valid absolute `CODEX_HOME`; if it is absent,
   use `path.join(os.homedir(), ".codex")`. Reject an explicitly empty or
   relative value.
2. Place external or generated candidates outside Canonical Portable and Live.
   Downloaders and extractors must use an explicit staging destination.
3. Record the source URL or supplied artifact, version/ref, SHA-256, file
   inventory, license, attribution, and whether redistribution is known,
   restricted, or unresolved.
4. Never stage credentials, browser profiles, tokens, login state, plugin
   caches, private session payloads, or unrelated repository content.

## 2. Static and behavioral review

Inspect every candidate `SKILL.md`, `agents/openai.yaml`, script, dependency
file, template, asset, hook, installer and network/provider entrypoint.

Fail closed on:

- instruction-hierarchy overrides or hidden-prompt requests;
- secret, credential or private-file collection;
- opaque downloads, remote shell execution or unexplained postinstall logic;
- launch agents, cron, shell-profile edits or persistence not explicitly
  requested;
- destructive operations, unbounded roots or symlink traversal;
- description/body mismatch, duplicate names, overbroad triggers, missing
  required tools, or a claimed license without evidence.

Validate frontmatter with the current project strict parser. Run candidate
scripts in an isolated temporary project and test meaningful positive,
negative, failure and drift cases. A folder scan or model self-report is not
behavior evidence.

## 3. Owner, route and execution tier

Choose exactly one primary Owner from the final artifact or decision domain.
Use one primary professional Skill and only necessary support Skills.

- A precise, non-competing intent may be eligible for bounded semantic
  invocation with negative controls.
- A broad, provider-bound, routing, governance, destructive, or overlapping
  capability defaults to explicit-only.
- Disk presence, an index row, a keyword match or the first search result does
  not create a route.
- An external meta-router never becomes a second routing authority.

Update the passive installed index, execution-tier manifest and route records
only after the semantic decision is made.

## 4. Canonical Portable promotion

Freeze an exact promotion plan before writing:

- source and target realpaths;
- target absent/pre-hash and file modes;
- source hashes and tree digest;
- allowed adaptations;
- license and attribution evidence;
- exclusions and validation commands.

Create-only promotion must reject any existing target. Updates must bind every
existing target pre-hash. Use same-directory temporary writes and atomic
replacement where practical; on failure, remove only transaction-created
temporary files or new targets. Do not create repository-local backup,
rollback, archive or quarantine copies.

After promotion, reread actual Portable bytes and run the focused behavior,
frontmatter, tier, source, route and lifecycle checks. Agent completion is only
candidate evidence; the Primary reviews the final files and real output.

## 5. Live mirror and fresh Host

Live synchronization is a separate exact target set with its own preflight and
platform permission. Mirror only verified Portable files and required passive
indexes. Preserve explicitly excluded dynamic state; do not read, copy, delete
or package operational state merely because it lives below a Skill folder.

Verify:

1. all targeted Portable and Live files are byte-identical;
2. unrelated Skill and Agent paths are unchanged;
3. the Skill's real scripts/tests run from Live;
4. a fresh ephemeral Host session discovers the declared Skill name;
5. at least one supported behavior works when activation is claimed.

Catalogue discovery alone does not prove semantic selection. Report
`manual_check` when the Host event stream cannot expose the selected Skill.

## 6. Evidence and generated manifests

Refresh only affected generated assets, normally:

- installed professional Skill index;
- execution-tier manifest;
- source-review JSON and Markdown;
- runtime governance manifests;
- Current condensed-runtime source manifest when runtime counts change;
- append-only project evidence and invalidation records.

Do not edit historical evidence rows. Invalidate stale hash records and append
current-byte replacements. Re-run Project Memory and knowledge-graph checks
after generated files settle.

## 7. Current and delivery derivatives

If Current must contain the Skill:

1. refresh any rights-selected inventory without expanding the approved rights
   boundary;
2. preserve pending-rights exclusions and dynamic-state exclusions;
3. build to an external stage-only directory first;
4. validate Portable-to-ZIP and source-to-ZIP freshness, layout and checksum;
5. publish exactly the six Current targets against their bound prestate;
6. run checksum, restore, runtime parity and final release validation.

A successful Portable or Live installation does not imply Current acceptance.

## 8. Closeout

Remove the reviewed staging duplicate after verified promotion. Run the
project closeout hook, which may only stage a `mutation_authority=false` memory
proposal and read-only residue report. Any cleanup continuation uses a fresh
bounded Cleaner scan and an exact plan.

Report separately:

- Canonical Portable status;
- Live byte parity;
- fresh-Host discovery and actual behavior;
- Current/package status;
- unresolved license, provider, memory, platform or rights boundaries.

<!-- PAISHU_META updated_at=2026-10-05T04:12:15.707694+00:00 last_verified_at=2026-10-05T04:12:15.707694+00:00 authority_scope=portable source_hash=sha256:55cd977d4167e0f0d71f35ba839d2a56a73e3831f299b356a6c4b8c9abb5bbb5 freshness_status=current supersedes=references/skill-install-workflow.md@sha256:cd370f3e82894e680caba8727d7630f492b1f39ed8cba8ee114f1f27adf351b8 superseded_by=none -->
