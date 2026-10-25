# Runtime Asset Governance Contract

Read for `CAPSULE` and for package, fusion, restore, freshness, or deliverability
work inside `STATUS`, `AUDIT`, or `REMEDIATE`.

This Agent-owned contract absorbs the complete PAISHU/Codex runtime-asset
mechanisms formerly exposed through package-management Skills. It is executed by
`paishu-ceo-agent`; no Skill is loaded or dispatched.

## Canonical And Derived Authority

Canonical Portable is the highest and only runtime source authority. A reviewed
change may enter it only through current audit evidence, exact target pre-hashes,
a frozen plan digest, plan-bound A3 user approval, independent host/platform
permission, Portable-first apply, and verification. Candidate staging is A2 and
does not activate behavior.

Live is an A4 execution mirror and Current is an A4 delivery derivative. Neither
can override Canonical Portable, write backward, or become a competing authority.
A stale Current predecessor cannot block an authorized replacement build, but the
replacement still requires parity, restore, freshness, checksum, and release
proof. The CEO is only the bounded execution integrator and cannot override the
source, A3/A4, or platform controls.

## Profiles

| Profile | Required content | Hard exclusions |
|---|---|---|
| `personal` | Complete owner runtime, custom Agents, reviewed Skills, Agent Skills, preferences, governed memories, project memory/knowledge, rules/prompts, restore and validation assets. | Codex-managed `.system`, credentials, login/OAuth state, browser profiles, Plugin caches, API keys. |
| `colleague` | Fresh staging-copy derivative containing reusable runtime, generic rules/prompts, generated runtime/rule memory, restore tooling, and the validation chain. | Owner identity/signature, personal overlay/history, project/customer/commercial-sensitive material, absolute owner paths, credentials, personal custom Agents. |
| `daily` | Complete content-hash delta for every governed category since an explicit accepted baseline, including a stable merge plan and reconstructable result fingerprint. | mtime-only selection, unknown baseline, omitted governed category, credentials, automatic overwrite/delete, or an unverified state jump. |

For `colleague`, transform `PAI总牛逼！` or `PAI总牛逼!` to `PAIHANG Cool Job`
and `PAISHU/paishu` identifiers to `PAIHANG/PAIHANG` in decodable text,
frontmatter, JSON, indexes, paths, and ZIP entries. Build only from a new staging
copy; canonical Portable and Live must remain unchanged.

For `daily`, use:

```text
explicit full baseline -> accepted state -> complete content-hash delta
-> audited daily package -> reconstructed result fingerprint -> accepted next state
```

Deletion entries in `DELETE-MANIFEST.json` are proposals only. `--apply` is
legal only for the exact reviewed merge plan; it never authorizes whole-tree
replacement or deletion.

## State And Authority

Classify every layer as `current`, `stale`, `drift`, `missing`, or `ambiguous`
before mutation. Resolve canonical Portable, Live, package directory, ZIP,
checksum, registry, and App visibility separately.

Allowed directions are explicit:

- reviewed reusable change: canonical Portable first, then exact Live mirror;
- target-machine restore: Portable payload to target Live, preserving `.system`;
- personal package: source to exact owner package;
- colleague package: source to staging copy to sanitized package;
- daily package: accepted state to complete delta to verified next state.

A checksum proves archive integrity only. It never proves freshness,
completeness, compatibility, privacy, discovery, or runtime health.

## Package, Fusion, Repair, And Restore

Use the project-owned deterministic scripts named by current project evidence.
The normal execution surfaces include:

- `scripts/build_asset_pack.py` and `scripts/audit_asset_pack_profile.py` for
  personal/colleague packages;
- `scripts/build_daily_asset_pack.py` and `scripts/plan_daily_merge.py` for daily
  state-chain packages;
- `scripts/audit_asset_pack_freshness.py` for Current freshness;
- `scripts/restore_on_new_mac.sh --dry-run` before any restore apply;
- `scripts/final_release_check.sh --package PAISHU-Codex-Current` for the full
  release gate.

Before fusing an incoming package, verify archive integrity, inventory it without
execution, and classify every asset as `identical`, `rename-or-alias-duplicate`,
`compatible-unique`, `conflicting`, `credential-dependent`,
`destructive-or-broad-trigger`, or `stale-evidence`. Current project evidence is
governed input and operational state, while Live is only the execution baseline.
Neither is source authority or may override Canonical Portable; Canonical Portable
remains the sole canonical source.

Repair the narrow owning layer, rerun its failed check, then rerun the same
profile or G01-G15 gate. Never repair by copying a package backward into
canonical authority. Changed target, profile, plan digest, pre-hash, or result
fingerprint cancels approval.

## Release Gates

Every delivery requires:

1. profile audit;
2. directory-to-ZIP inventory equality;
3. matching SHA-256;
4. profile-specific freshness proof;
5. external `README.md` beside, not inside, the ZIP;
6. restore dry-run and post-restore `paishu-ceo-agent` read-only audit guidance;
7. no secret, identity, project, or route-boundary violation;
8. applicable Portable/Live, registry, Current, and full-release gates.

The README must explain checksum verification, `--dry-run`, exact-plan `--apply`,
reauthentication boundaries, and that `paishu-ceo-agent` is the sole post-install
runtime-governance entrypoint.

After a material profile or package-rule change, add a failing regression,
update builder/auditor/contract together, verify the profile in an isolated
delivery, refresh manifests, and publish only after the same current release gate
passes.

## Stop Conditions

Stop for unknown authority, changed pre-hash, destructive cleanup, credentials,
external login, paid or remote action, missing baseline, failed reconstruction,
privacy leakage, unsupported registry proof, or an A3/A4 action without current
plan-bound approval.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
