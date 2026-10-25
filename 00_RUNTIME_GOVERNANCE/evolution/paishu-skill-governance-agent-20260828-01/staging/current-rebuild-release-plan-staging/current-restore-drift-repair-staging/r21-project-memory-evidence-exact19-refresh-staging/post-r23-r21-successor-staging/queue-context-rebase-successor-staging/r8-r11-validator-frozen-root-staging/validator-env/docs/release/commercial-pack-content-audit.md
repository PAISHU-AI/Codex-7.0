# Commercial Pack Content Audit

## Read When

Before sharing, selling, uploading, or rebuilding colleague/commercial runtime packs.

## Owner

Rule Governor + Project assistant.

## Update Trigger

Personal marker policy, package contents, release scope, or privacy rules change.

## Validation

Run `python3 scripts/audit_commercial_pack_content.py --root <pack-or-project>`.

## Purpose

Commercial or colleague packs should not accidentally carry private owner overlays, secrets, prompt residue, placeholder copy, or non-distributable source material.

## Delivery Profiles

This commercial audit applies to the `colleague` profile, never to the private `personal` migration profile.

- `personal`: complete owner-local migration. It retains personal/profile/project memory and is validated by `python3 scripts/audit_asset_pack_profile.py --profile personal --delivery-dir <delivery>`; `.system`, credentials, OAuth/browser state, caches, and API keys remain excluded.
- `colleague`: a PAIHANG sanitized derivative generated only from a fresh staging copy. It keeps reusable skills plus generated runtime/rule memory, but excludes owner/profile identity, overlays, project memory/knowledge, historical task summaries, project docs, and absolute local paths.

For a colleague delivery, run the profile audit in addition to this policy's relevant content checks:

```bash
python3 scripts/audit_asset_pack_profile.py --profile colleague --delivery-dir <delivery>
```

The profile audit verifies `PAI总牛逼！/! -> PAIHANG Cool Job`, case-insensitive `PAISHU/paishu -> PAIHANG/paihang`, path/frontmatter/index/ZIP scanning, the runtime-rule-memory allowlist, `staging-copy` lineage, a package-external README, and ZIP/SHA256 parity. Do not use raw source-to-package byte equality for this intentionally transformed derivative.

This audit is intentionally separate from runtime validation:

- runtime validation checks whether the local system works;
- content audit checks whether the package is safe to share.

## Scan Policy

The default policy is stored in:

```text
docs/release/commercial-pack-marker-policy.json
```

It supports:

- `error_patterns`: block sharing;
- `warning_patterns`: report and review;
- `allow_paths`: skip known safe paths;
- `scan_roots`: which paths to scan under the selected root.

Every `warning_allow` entry must identify one project-relative file and one warning rule, plus a reason, owner, and ISO date expiry. The audit rejects malformed, duplicated, unknown-rule, or expired entries.

## Default Blocking Categories

- private keys;
- access or refresh tokens;
- OAuth token files;
- hardcoded API-key assignments;
- browser or plugin cache paths;
- session archive paths;
- shell snippets that pipe remote code directly into a shell.

## Default Warning Categories

- placeholder language;
- owner/profile wording;
- fixed-ending or assistant-persona residue;
- external provenance references that should not travel with commercial packages.

## Release Rule

For a commercial or colleague package:

1. Run the audit on the package directory before zipping.
2. Resolve every error finding.
3. Review every warning finding.
4. Re-run checksum verification after any package rebuild.

For the colleague profile additionally require the package-external `README.md` to specify checksum verification, restore `--dry-run` and exact-plan `--apply`, credential re-authentication, and a read-only profile-aware global audit routed by `CEO_SCOPE_V1` to the target owner's `paishu-ceo-agent`. The colleague payload excludes personal custom Agents, so an unavailable target CEO Agent is `manual_check`, never a fallback to a Skill.
