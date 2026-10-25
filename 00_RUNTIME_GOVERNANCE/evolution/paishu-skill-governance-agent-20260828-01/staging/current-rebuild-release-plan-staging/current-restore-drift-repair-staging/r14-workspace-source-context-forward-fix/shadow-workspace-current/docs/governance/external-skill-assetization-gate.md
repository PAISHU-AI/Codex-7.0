# External Skill Assetization Gate

## Read When

Before turning any external skill pack, prompt pack, script bundle, or reference repository into PAISHU runtime, source, colleague-pack, or commercial assets.

## Owner

Rule Governor + Project assistant.

## Update Trigger

External intake policy, route governance, redistribution policy, source-review fields, or package validation changes.

## Validation

Run `python3 scripts/generate_skill_source_review.py`, `python3 scripts/audit_skill_lifecycle.py`, `python3 scripts/audit_commercial_pack_content.py`, and `bash scripts/final_release_check.sh`.

## Conclusion

An external reference is not a PAISHU asset until it passes one of these controlled conversions:

| State | Meaning | Allowed Use |
|---|---|---|
| Reference | Read-only external material. | Study ideas; no install, copy, sale, or pack inclusion. |
| Governed source | Saved or described source with review metadata. | Re-audit, compare, or rewrite from ideas. |
| PAISHU-owned asset | Rewritten doc, script, prompt, skill, or manifest using PAISHU names and paths. | Use in this workspace after validation. |
| Distributable asset | PAISHU-owned asset with source, license, privacy, and route checks. | Include in colleague or commercial packages. |

## Intake Rules

1. Preserve runtime compatibility first: live installed skills remain flat under `$HOME/.codex/skills/<skill-name>/SKILL.md`.
2. Treat old `Engineering compatibility group` and `Content / Creative compatibility group` labels as migration metadata only when assetizing into the canonical portable runtime.
3. New PAISHU portable-runtime assets must use one route only: `PAISHU Source Route`.
4. Treat external personal overlays, owner addresses, assistant names, endings, private profiles, and local paths as non-transferable.
5. Separate `local_use_ok` from `redistribution_ok`; local use does not imply public resale or colleague distribution.
6. Prefer rewriting mechanisms into PAISHU-owned docs/scripts/skills over copying external text.
7. Use evidence records for cleaned canonical portable claims that must survive handoff: path, hash when useful, summary, linked asset ID, and sensitivity.
8. After a reference is integrated and re-verified, do not preserve the old external reference, old route package, or old asset copy as evidence unless the user explicitly asks for a separate provenance handoff.

## Cutover Checklist

Before an external reference can be considered a true PAISHU asset:

- The destination file uses PAISHU paths, PAISHU naming, and current project rules.
- No extra route is created; the canonical portable route remains `PAISHU Source Route`.
- No external owner identity or private overlay content remains.
- The source-review manifest reports the destination asset.
- Lifecycle audit reports no blocking suspicious instruction pattern.
- Commercial-pack content audit has no blocking leak findings.
- Runtime audit passes with no live/portable drift.
- The old reference-only document and index entries are removed once the PAISHU-owned portable asset replaces them and passes verification.

## Decision Labels

Use these labels in review notes and manifests:

| Label | Meaning |
|---|---|
| `skip` | Do not use. |
| `study` | Keep only as read-only inspiration. |
| `rewrite` | Implement a PAISHU-owned equivalent. |
| `install-local` | Install for local runtime after route and safety checks. |
| `distribute` | Include in colleague or commercial package after redistribution review. |

## Validation Commands

```bash
python3 scripts/generate_skill_source_review.py
python3 scripts/audit_skill_lifecycle.py
python3 scripts/audit_commercial_pack_content.py
python3 scripts/audit_project_memory_evidence.py
bash scripts/final_release_check.sh
```
