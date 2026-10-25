# Exact three-target A2 Live sync plan

## Status

`WAITING_CQO_REVIEW_AND_A2_AUTHORIZATION`

```text
mutation_authority=false
authorized_now=false
platform_permission_confirmed=false
apply_performed=false
```

No authorization artifact exists. User A2 approval and independent Home
filesystem platform permission are separate mandatory gates.

## Plan bindings

| Binding | SHA-256 / value |
|---|---|
| Machine plan file | `7e45d8d98b1319c181060a46a9bae3fa9e6b5e5c15748d4fb4376f3863c11da2` |
| Embedded plan | `80697e0a64150f5f5868746c2ac493b22ca31c8a8d7b1648248d4033b9c32bf2` |
| Target set | `9daa7639753d8455fcc3d65179a01c5bce64429cf93cc91e3e041783f28d16a1` |
| Handler | `a9a7e6d68bf907b4d9399629f40a4ba80841080a8d343651d8346ce3331a31fb` |
| Authorization schema | `cdcfe006394fd4b4934f9d70977e663ceca282e00efa63861d3d062c172565b3` |
| Frozen preimages | `771e31070f35afa2cb571ba0f2a4b259ac6fc902a7dbb201fafda97d2dbdd58b` / 3 records |
| Portable source evidence | `6f6eff828829cdc0261d161fdeb3e04243cae9cb7b5d7f8a051e9cacbe656882` |

## Exact target allowlist

| Absolute Live target | Operation | Pre-binding | Post-binding |
|---|---|---|---|
| `/Users/hinchamtsang/.codex/skills/paishu-srt-whiteboard-animation/` | create exact tree | absent | `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff` |
| `/Users/hinchamtsang/.codex/skills/37-skill-distillation-pro/` | replace exact tree | `sha256:c4f90f79953c31500badee36e11e9fd495191c1c4c565a221071c5e65bc2aa40` | `sha256:8f47d7fad11972638b6f7a01d54a61174b5ddd9f7d55c470f5dcdb849faac0ba` |
| `/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md` | atomic file replace | `0e034e7fa2475c7b273c4d2d6870d1ebd2dfc2fa781901e39c295dac081c1279` | `c17b20e619f6229729c64845138c32b85f3fa693caa86c16b4f61cfca1c3e4dd` |

All per-file inventories, modes, sizes and SHA-256 values are embedded in the
machine plan. No other Live path is accepted.

## Handler contract

The standard-library Handler defaults to no-write `--check` and requires a
mode-0600 A2 authorization Artifact that binds:

- `user_approved=true`;
- `platform_permission_confirmed=true`;
- plan file, embedded plan, target set and Handler hashes;
- exact Live root `/Users/hinchamtsang/.codex/skills`;
- dynamic confirmation token `APPLY_EXACT_PLAN_<FULL_PLAN_SHA256>`.

The Handler rejects symlinks, special files, cross-root paths, non-allowlisted
targets, source/preimage/validation-asset drift and unavailable atomic
operations. It stages inside the Live Skill root on the same filesystem.

Any commit or postgate failure restores the frozen Distillation tree and index
bytes, removes only the new Whiteboard tree and never touches another Live path
or Current.

## Fixed postgates

1. Exact three-target Live parity and 335-Skill route check.
2. Live Whiteboard system quick validation.
3. Live Distillation system quick validation.
4. Whiteboard 14-case regression suite.
5. Distillation 12-case regression suite.
6. Full Runtime audit interpretation requiring all Skill scope to be green,
   while reporting only unrelated memory/sensitive-name residual evidence.

Every executable validation asset is hash-bound. Postgates use `shell=false`,
fixed argument arrays, fixed cwd and bounded timeouts.

## Exclusions

- All other Live Skills and files
- Project manifests
- Current and packaging
- Berkshire and Provider actions
- Cleanup or deletion outside exact transaction rollback
- Fresh-session discovery

Fresh-session discovery is required after an authorized successful Live apply,
but is a separate verification stage and not authorized by this plan.

This plan performs no apply.
