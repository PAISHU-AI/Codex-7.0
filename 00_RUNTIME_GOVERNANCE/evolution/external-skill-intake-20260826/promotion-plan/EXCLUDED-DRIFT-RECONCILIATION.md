# Explicitly excluded derived-state reconciliation

This report is evidence only. None of these rows belong to the two-branch
promotion target set, authorization scope or rollback set.

Official generators were executed only against an isolated 335-Skill assembled
candidate under `/private/tmp`. Evidence is recorded in
`derived-analysis/official-derived-diff.json` (SHA-256
`f7d70697d6f0194aa1594b093f525aafe849adbec33bfd774739a1584461d3a9`)
and `derived-analysis/REVIEW.md` (SHA-256
`e97a3efee6ea2bd0c7ce4a36229543e8ba1413618999b64084be734c332cb788`).

## Excluded drift

| Drift | Reason excluded |
|---|---|
| `print-image-reconstruction` catch-up in installed/source/count manifests | The Skill predates this transaction and is not Whiteboard or Distillation. |
| 89 unrelated description normalizations from the first custom staging builder | Parser drift, not official generator semantics and not approved business change. |
| 16 unrelated license-field changes from the first custom staging builder | Simplified license parsing differed from the official generator. |
| Runtime memory counts `267 -> 262` and `317 -> 324` | Unrelated current memory drift. |
| Generator timestamps and Live/Agent/Prompt/Rules/README outputs | Outside Portable two-Skill scope. |

## Minimal target policy

The repaired derived candidate starts from each current target byte sequence and
applies only:

- one Whiteboard compatibility/index/tier/source/source-review/installed record;
- the Distillation installed-manifest description change required by the new
  CQO-passed `SKILL.md`;
- no `print-image-reconstruction` reconciliation;
- no unrelated description or license normalization;
- no runtime-governance-manifest update.

The pre-existing excluded drift remains visible and requires a separate audit,
plan, review and authorization if it is ever reconciled.
