# Post-Delivery Automation

## Read When

Before finishing any project delivery in this workspace, especially PPT, toolkit, runtime, skill, migration, prompt, source, or packaged output work.

## Owner

Project assistant + Rule Governor.

## Update Trigger

The closeout scripts, cleanup policy, memory update policy, or delivery folder structure changes.

## Validation

Run `scripts/post_delivery_closeout.sh --help`, then run the memory/report-only closeout; verify `--apply-clean` is rejected and no cleanup mutation path is exposed.

## Purpose

Every completed project delivery must close two loops:

1. Create a `mutation_authority=false` memory proposal for what changed, where the deliverable lives, and how it was validated.
2. Emit a read-only residue-candidate report. Any cleanup continuation belongs to a new bounded `paishu-cleaner-agent` workflow.

This is an intentional active project hook. It is not a precedent for proactively running unrelated professional skills, knowledge ingestion, or bundled skill scripts.

## One Command Closeout

Run this from the project root after a delivery is complete:

```bash
scripts/post_delivery_closeout.sh \
  --title "交付标题" \
  --summary "交付摘要" \
  --deliverable "输出/path-or-desktop/path" \
  --validation "验证命令或人工检查结果" \
  --memory "需要沉淀的长期规则或复用事实"
```

## Memory Update Mechanism

`scripts/post_delivery_memory_update.py` writes only an exclusive, mode-0600,
`mutation_authority=false` proposal under:

```text
memory_staging/post-delivery/
```

The updater and closeout reject legacy sync flags and never write either
Canonical Portable or Live memory. An owner must review the proposal, compile a
Portable-owned candidate with hash/provenance/classification and exact approval
binding, promote it through A3, then mirror verified Portable to Live through a
separate A4. Same-path conflicts fail closed. Do not store secrets, tokens,
accounts, private identifiers, one-off emotions, or temporary scratch details.

## Read-Only Residue Reporting

`scripts/clean_after_delivery.py` is a legacy-compatible read-only reporter. It
may list only the following residue names, but it exposes no apply path and
never classifies, approves, moves, or deletes them:

- `.DS_Store`
- `__pycache__/`
- `.pytest_cache/`
- `.pyc`
- `.pyo`

It avoids protected runtime and governance directories by default:

- `portable-runtime/`
- `skill_system/`
- `docs/`
- `scripts/`
- `memory_staging/`

By default, `输出/` and `缓存/` are not scanned for safe residue unless `--include-output-junk` is used. The legacy `output/`, `outputs/`, and `tmp/` roots are also treated as residue-scan roots when that flag is enabled, but they should not be recreated.

The report is not a Cleaner classification or deletion authorization. To act on
any candidate, open a new bounded foreground cleanup request so
`paishu-cleaner-agent` performs SCAN, produces its fixed Run ID and plan hash,
and applies the exact P0-P4/approval/platform/engine gates. The CEO, closeout
hook, legacy reporter, build scripts, and restore scripts cannot substitute for
that owner flow.

## Delivery Rule

For normal project delivery, the closeout command should run after validation and before final response. Report the staged proposal path and the read-only residue-report status. Do not claim memory synchronization or cleanup completed unless their separate governed flows prove it.

## Generated Content Version Rotation

When a task creates a new generated-content version for an existing deliverable
line, keep only two versions:

- the newest generated version;
- the immediately previous version.

Example: after generating `v3.0`, delete `v1.0` immediately and keep `v3.0` as
new plus `v2.0` as old. After generating `v4.0`, delete `v2.0` immediately and
keep `v4.0` as new plus `v3.0` as old.

Do not create local archive, backup, staging, rollback, comparison, or quarantine
copies for superseded generated-content versions. If the current/previous version
lineage cannot be proven from exact paths, stop before generating another
retained version and ask for the intended lineage.

This rule is not a general cleanup trigger. Apply it only to generated-content or
user-facing deliverable version residue that belongs to a proven same-line
version chain. Do not scan or delete unrelated caches, OS junk, source trees,
knowledge roots, memory staging, runtime assets, package artifacts, dependency
folders, governance records, or other non-deliverable material under this rule.
