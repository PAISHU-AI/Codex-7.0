# Repaired two-branch Portable-first promotion plan

## State

`WAITING_FRESH_INDEPENDENT_REVIEW`

This plan is staging-only and non-authorizing:

```text
mutation_authority=false
authorized_now=false
apply_performed=false
```

## Exact plan bindings

| Binding | SHA-256 / count |
|---|---|
| Machine plan file | `794cacc4705a49bd7cab3491e930b0fbb4f518924ee19b4d947cf7e321e544a6` |
| Embedded canonical plan | `d21df0ac2b9836d94e44be876a9d069d2e2cbbcaecba5149b5b2f21d431b4372` |
| Target set | `1827c0fd0adb94b143b9ba2c86638b2a37b58b00a8fc08fa22e72fbde048b49c` |
| Logical targets | 9: two Skill trees plus seven derived files |
| Frozen preimages manifest | `76997a384e08978d6a37e68ff31daeaf5cb2bb35d20c26320cd17fe54a90f661` / 9 records |
| Handler | `89d56f1915fd9c55d09546b9d34a4451361e56700ad14ee4287b7498c8e0f06d` |
| Authorization schema | `f6444241f12d1d2344b04afad5d2c0587686f57a28903c6b8601f2019bc73832` |

No authorization artifact exists.

## Skill targets

| Target | Operation | Pre-binding | Post-binding |
|---|---|---|---|
| `portable-runtime/.codex/skills/paishu-srt-whiteboard-animation/` | create exact tree | absent | `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff` |
| `portable-runtime/.codex/skills/37-skill-distillation-pro/` | replace exact tree | `sha256:c4f90f79953c31500badee36e11e9fd495191c1c4c565a221071c5e65bc2aa40` | `sha256:8f47d7fad11972638b6f7a01d54a61174b5ddd9f7d55c470f5dcdb849faac0ba` |

Folder identity and frontmatter name `skill-distillation-pro` remain fixed.

## Branch-only derived targets

| Target | Pre SHA-256 | Post SHA-256 |
|---|---|---|
| `installed-professional-skills-index.md` | `0e034e7fa2475c7b273c4d2d6870d1ebd2dfc2fa781901e39c295dac081c1279` | `c17b20e619f6229729c64845138c32b85f3fa693caa86c16b4f61cfca1c3e4dd` |
| `installed-skills-portable.json` | `1b52fde74c2da9aca34db3eb6dc2fbbc11319b3461aaf4566451231e5eb33e09` | `bb653bcdc5851afbad8a2212663bc0135a5fdf56a447663fe314a50850cba87c` |
| `skill-sources.json` | `99bddc4c2e22dbdbc1e48bdf70e2d4f8ba4db740680806be085a343aece6c582` | `de7df9e82ebb7c795d897fa000afc8eb2d34c834923b7f2b22d8bbf18a807513` |
| `skill-sources-manifest.md` | `2ac81227523933c693c651640bf614c71a32296aea1f633053d8e68be87c5038` | `05572756bf193b2ee4798861a733f798dada307ce00a6465fd2dd0db704581de` |
| `skill-execution-tiers.json` | `6468d10e1206d2d698216e97ee1b54d91bb726293720a7862aab6da2276686ec` | `b0fe7daf764ff86c01bc426949482b1227736f7db41c34104cfa0db866b7cabf` |
| `skill-source-review.json` | `f2114c8ca342cf8f55770d76c08537c17a32ec438634a3ad5f93271ced7bc775` | `a0cafe724741da14752e457a327cdd3cad144808d208c49c540bef89ff6c190e` |
| `skill-source-review.md` | `541ca166c4e4e3bb0f19fda9a493866d740cb13059126400e561f57fbb54fe7c` | `5649680671269c5c8170dfcbe275c8da616ec4c122769a6d65cdb1e0c8e4b92d` |

The minimal diff proves:

- source-review common 334 records remain byte-semantically unchanged; only
  Whiteboard is added with official MIT semantics;
- installed manifest changes only Distillation plus the Whiteboard addition;
- source inventory changes only the Whiteboard addition;
- tier and compatibility index change only for Whiteboard.

## Explicitly excluded reconciliation

`EXCLUDED-DRIFT-RECONCILIATION.md` SHA-256:
`70f693b55ff4dafa5c3915daad88453a0d0fcf9a6468d9f8d68b9c273ff218fa`.

The target set excludes:

- `print-image-reconstruction` catch-up;
- 89 unrelated description normalizations;
- 16 unrelated license changes;
- `runtime-governance-manifest.json` and memory-count drift;
- Berkshire, Live, Current and unrelated Runtime outputs.

Those items require a separate audit and authorization.

## Official semantics evidence

The isolated assembled candidate contains 335 Skills. Official
`generate_skill_source_review.py --check` returns:

```text
ok=true
record_count=335
reviewed_license_attribution_count=43
errors=[]
```

Evidence: `derived-analysis/official-derived-diff.json`, SHA-256
`f7d70697d6f0194aa1594b093f525aafe849adbec33bfd774739a1584461d3a9`.

## Handler and rollback

The standard-library handler defaults to no-write `--check`. A future apply
requires all of:

- exact mode-0600 authorization artifact;
- plan file, embedded plan, target set and handler hashes;
- dynamic confirmation token `APPLY_EXACT_PLAN_<FULL_PLAN_SHA256>`;
- exact target preimages, modes and hashes;
- exact validation-asset hashes;
- same-filesystem staging and atomic publish support.

It stages rollback only from the frozen plan-owned preimages. Any commit or
postgate failure restores all seven file preimages and the exact Distillation
pre-tree, removes only the new Whiteboard tree, and never touches Live or
Current. Incomplete rollback preserves its staging evidence and fails closed.

## No-write checks and future postgates

`check_argv` and `postgate_argv` contain exact plan-relative argument arrays—no
placeholder paths or shell strings. Every referenced Python/script asset is
hash-bound in `validation_assets`.

Current no-write checks cover:

- plan, target, handler, CQO, validation-asset and frozen-preimage hashes;
- official assembled source-review check;
- 335-Skill single-route and tier checks;
- both candidate quick validators and branch tests;
- real handler preflight over all nine targets.

Future postgates run via `shell=False`, fixed project cwd and per-command
timeouts. Any failure or timeout invokes rollback.

## Stop conditions

Stop before mutation on any drift, target/symlink/mode mismatch, missing
authorization, missing platform permission, official check failure, excluded
reconciliation entering scope, Berkshire/Live/Current target, or lack of atomic
same-filesystem support.

This plan performs no apply.
