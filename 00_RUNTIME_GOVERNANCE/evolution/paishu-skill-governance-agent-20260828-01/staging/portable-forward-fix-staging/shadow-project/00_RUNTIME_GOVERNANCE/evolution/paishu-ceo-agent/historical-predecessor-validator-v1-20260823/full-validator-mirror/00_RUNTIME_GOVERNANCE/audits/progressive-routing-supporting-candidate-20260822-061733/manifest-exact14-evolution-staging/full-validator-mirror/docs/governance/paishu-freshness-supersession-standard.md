# PAISHU Freshness And Supersession Standard

## Read When

Before merging, iterating, fusing, cleaning, integrating, superseding, or reconciling long memory, user preferences, project rules, user-skills, governance docs, Portable, Live, or Current runtime assets.

## Owner

Rule Governor + Project assistant.

## Update Trigger

Freshness metadata, supersession policy, authority priority, memory evidence schema, or governed merge behavior changes.

## Validation

Check the edited asset keeps temporal metadata, source hash or fingerprint evidence, and explicit authority scope; run the focused memory/routing audits before release claims.

## Purpose

Give PAISHU governed memory and rules a deterministic conflict-resolution policy. The system must know which asset is newer, which asset is authoritative, which asset replaces another asset, and when a newer timestamp is only an intake signal rather than permission to overwrite the canonical source.

## Required Temporal Metadata

Every newly created or materially changed durable memory, user preference, project rule, user-skill, or governance document should carry these fields in the nearest structured surface available:

- `created_at`: first creation time in ISO-8601 with timezone or UTC.
- `updated_at`: latest material edit time in ISO-8601 with timezone or UTC.
- `last_verified_at`: latest time the content was checked against its source, command, hash, or active authority.
- `source_hash`: SHA-256 of the source file or `unknown` only for non-file evidence that cannot be hashed.
- `authority_scope`: one of `portable`, `live-intake`, `current-derivative`, `project`, `global-user-skill`, `platform-memory`, `external-source`, or a narrower documented scope.
- `supersedes`: stable ID/path of replaced memory or rule when this asset intentionally takes over.
- `superseded_by`: stable ID/path of the replacement when this asset is retired but retained as evidence.
- `freshness_status`: current, intake-candidate, stale, superseded, historical-evidence, or blocked-review.

## Human-Readable Tail Stamp

Markdown memory and rule files should add or update a compact tail stamp when they are materially changed:

```text
<!-- PAISHU_META updated_at=YYYY-MM-DDTHH:MM+08:00 last_verified_at=YYYY-MM-DDTHH:MM+08:00 authority_scope=... source_hash=sha256:... freshness_status=current supersedes=... -->
```

The tail stamp is a human-readable freshness hint. It does not replace the file's frontmatter, JSONL evidence, manifest, queue receipt, or release validator.

## Conflict Priority

When merge, iteration, fusion, cleanup, or integration finds conflicting memory or rules, resolve in this order:

1. Latest explicit user instruction in the current task, unless it conflicts with system/platform safety.
2. Current canonical authority for the asset class.
3. Higher `last_verified_at` with matching source hash or command evidence.
4. Higher `updated_at` when verification quality is equal.
5. Explicit `supersedes` / `superseded_by` relationship.
6. Manual review when authority, hash, references, or verification evidence disagree.

Never let a newer timestamp alone override a more authoritative source.

## Authority Rules

- Canonical Portable remains the source authority for portable runtime assets.
- Live-only bytes are intake candidates until reviewed, unioned, and promoted through Portable.
- Current package files are delivery derivatives; they can prove package state, not source authority.
- Project memory and docs can govern this workspace, but they do not override global user-skills unless the task is project-local.
- External packages, archives, old zips, and historical records are provenance or intake material, not current authority.

## Merge And Cleanup Rules

- Use union-first reconciliation for durable memory drift unless an exact supersession plan proves a safe replacement.
- Preserve unique current memory until it is reviewed; do not delete just because another copy is newer.
- Mark stale or replaced memory as superseded or invalidated before removal, unless the current-only lifecycle explicitly requires deleting retired generated assets.
- Cleanup may use freshness metadata to rank review priority, but deletion still requires exact path, fingerprint, replacement, no active references, no unique memory, no hold, and the correct A1/A2/platform gates.
- If metadata is missing, classify the asset as blocked-review or intake-candidate; do not silently infer that it is stale.

## Acceptance Checks

- The winning asset has an authority scope and current verification evidence.
- The losing asset is superseded, invalidated, retained as historical evidence, or explicitly removed under a current-only rule.
- A newer Live, Current, archive, or external-source asset does not overwrite Portable without a separate promotion and validation path.
- Any final release claim reruns the applicable parity, freshness, checksum, restore, and release gates after the source edits finish.

<!-- PAISHU_META updated_at=2026-07-28T22:17+08:00 last_verified_at=2026-07-28T22:17+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
